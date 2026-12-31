#!/usr/bin/env python3
"""STAC validity, via stac-check.

Validates every STAC object under the published directory against the official
STAC 1.1.0 schemas. This answers a different question from rashid: stac-check
asks whether the JSON is valid STAC, rashid asks whether the catalog conforms
to Portolan. A catalog can pass one and fail the other, so both run.

Three notes on how this is wired:

- Per-file, with recursive=False. stac-validator's recursive mode trips over
  relative links in a directory tree, and per-file gives a usable error anyway.
- Best-practice notes print as warnings and never fail the build. Some of them
  contradict Portolan on purpose: stac-check recommends a rel:'self' link,
  which Portolan forbids, because a static catalog that hardcodes its own
  location cannot be mirrored or moved. rashid is the gate; this is advisory.
- One stac-check failure is exempted, and the exemption expires by itself. See
  below and docs/conformance.md.
- A committed sub-catalog's `rel: item` links, and the items themselves, live
  only in staging/ until uploaded (see tests/overlay.py). Once any collection
  is built and its item tree exists there, this gate runs against a temp
  overlay of catalog/ with that JSON copied in, so items get validated too;
  otherwise (CI, and the skeleton with no collections yet) it runs against
  catalog/ unchanged.

## The exempted failure

stac-validator hardcodes the JSON Schema 2020-12 dialect and ignores the
$schema a schema declares. The Portolan profile schema declares draft-07 and
uses the draft-07 tuple form of `items` in `valid_bbox`. Under 2020-12 that
keyword takes a single schema, so the library hands a list to code expecting an
object and raises:

    'list' object has no attribute 'get'
    [Schema: https://schemas.portolan-sdi.org/portolan/vX.Y.Z/schema.json].
    Error in Extensions.

The schema is correct draft-07 and rashid validates it cleanly, so nothing on
the Portolan side changes. Tracked upstream at
https://github.com/stac-utils/stac-check/issues/159.

The exemption is narrow: that exact message, and only when the failing schema
is a Portolan profile schema. Every other stac-check error still fails.

## Why it expires

An exemption that outlives its bug is indistinguishable from a catalog that
never had the problem. So this gate also fails when the crash STOPS happening
on an object the bug can reach — stac-check has been fixed, and the exemption
has to go.

"Reachable" is exact: stac-validator extension-validates collections and items
only (validate.py, `stac_upper == "ITEM" or stac_upper == "COLLECTION"`).
Catalogs get the core schema alone and never crash. A catalog with no
collections yet has nothing reachable, so the expiry check stays quiet.

CI installs stac-check unpinned on purpose. That is what makes this work: the
next stac-check release flips this gate without anyone watching for it.

## Scope and speed

stac-check spends seconds of JSON Schema work on a large sub-catalog, so the
files are linted in parallel, one process per core. BDC_SCOPE_GROUPS /
BDC_SCOPE_BASE limit which groups are read; see tests/scope.py.

Fails when stac-check is absent. A skip reports a green run for objects
that no validator read. The failure message gives the install command.

Run: python3 tests/test_stac_valid.py
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from common import CATALOG, PORTOLAN_SCHEMA_RE, STAGING  # noqa: E402

from overlay import resolve_target  # noqa: E402
from scope import gate_scope, scoped_tree  # noqa: E402

INSTALL = "python -m pip install stac-check"


def fail(message: str) -> None:
    """Report the problem, name the fix, and exit non-zero."""
    print(f"error  {message}")
    print(f"       install stac-check with: {INSTALL}")
    raise SystemExit(1)


# No version floor, and no pin. The conformance gate takes a rashid floor
# because it asserts named rules. This gate asserts no stac-check rule. It
# depends on the opposite property. The exemption below expires when a new
# stac-check stops emitting the crash, so CI must take each new release. A pin
# or a floor with an upper bound holds the exemption open after the fix ships.
try:
    from stac_check.lint import Linter
    from stac_validator import utilities as stac_utilities
except ImportError:
    fail("stac-check is not installed, so this gate checks nothing")

STAC_TYPES = {"Catalog", "Collection", "Feature"}

# stac-validator applies declared extension schemas to these types only.
EXTENSION_VALIDATED = {"Collection", "Feature"}

UPSTREAM_ISSUE = "https://github.com/stac-utils/stac-check/issues/159"

DIALECT_CRASH = "'list' object has no attribute 'get'"


def is_dialect_crash(message: str) -> bool:
    """The known stac-validator dialect crash on a Portolan profile schema."""
    return DIALECT_CRASH in message and bool(PORTOLAN_SCHEMA_RE.search(message))


def declares_profile(doc: dict) -> bool:
    extensions = doc.get("stac_extensions")
    if not isinstance(extensions, list):
        return False
    return any(
        isinstance(uri, str) and PORTOLAN_SCHEMA_RE.fullmatch(uri.rstrip("#"))
        for uri in extensions
    )


#: Each worker loads the schemas again, so more than this buys little.
MAX_WORKERS = min(8, os.cpu_count() or 1)


#: One item needs 17 remote schemas. stac-validator keeps 16, so it would download them
#: again for every item, until the schema server answers 429 and every check fails.
SCHEMA_CACHE_SIZE = 256


def keep_schemas() -> None:
    """Let this process keep every schema. stac-validator before 4.0 keeps enough already."""
    resize = getattr(stac_utilities, "set_schema_cache_size", None)
    if resize is not None:
        resize(SCHEMA_CACHE_SIZE)


def lint(path: str) -> tuple[bool, str, list[str]]:
    """stac-check's verdict on one file: valid, the error, the best-practice notes."""
    try:
        linter = Linter(path, recursive=False)
    except Exception as exc:  # report it against the file, not as a bare traceback
        return False, f"stac-check raised {exc!r}", []
    if not linter.valid_stac:
        return False, linter.error_msg, []
    return True, "", [n.strip() for n in linter.best_practices_msg[1:] if n.strip()]


def stac_objects(base: Path, scope, errors: list[str]) -> list[tuple[Path, bool]]:
    """Every STAC object under ``base`` that ``scope`` includes.

    Each comes with whether the dialect crash can reach it. The JSON itself is
    not kept: the whole catalog is gigabytes of it.
    """
    out = []
    for path in sorted(base.rglob("*.json")):
        rel = path.relative_to(base)
        if any(part.startswith(".") for part in rel.parts):
            continue
        if scope is not None and not scope.includes(rel):
            continue
        if path.name.endswith(".style.json") or "styles" in path.parts:
            continue
        try:
            doc = json.loads(path.read_text())
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: invalid JSON ({exc})")
            continue
        if isinstance(doc, dict) and doc.get("type") in STAC_TYPES:
            reachable = doc["type"] in EXTENSION_VALIDATED and declares_profile(doc)
            out.append((rel, reachable))
    return out


def main() -> None:
    errors: list[str] = []
    exempted: list[str] = []

    scope = gate_scope(ROOT, CATALOG)
    with scoped_tree(CATALOG, scope) as scoped, resolve_target(scoped, STAGING) as BASE:
        objects = stac_objects(BASE, scope, errors)
        reachable = [rel for rel, can_crash in objects if can_crash]
        paths = [str(BASE / rel) for rel, _ in objects]
        with ProcessPoolExecutor(max_workers=MAX_WORKERS, initializer=keep_schemas) as pool:
            verdicts = list(pool.map(lint, paths, chunksize=4))

    for (rel, _), (valid, error_msg, notes) in zip(objects, verdicts):
        if not valid:
            if is_dialect_crash(error_msg):
                exempted.append(str(rel))
            else:
                errors.append(f"{rel}: {error_msg}")
            continue
        for note in notes:
            print(f"note   {rel}: {note}")

    if exempted:
        for rel_str in exempted:
            print(f"exempt {rel_str}: known stac-check dialect crash")
        print(
            f"exempt {len(exempted)} object(s) carried the exemption for {UPSTREAM_ISSUE}"
        )

    # The crash stopped on objects it can reach: stac-check is fixed.
    expired = bool(reachable) and not exempted
    if expired:
        print(
            f"error  stac-check no longer emits the Portolan dialect crash on "
            f"{len(reachable)} reachable object(s). Upstream is fixed. Delete the "
            f"exemption in tests/test_stac_valid.py and the section in "
            f"docs/conformance.md. Tracking: {UPSTREAM_ISSUE}"
        )

    if errors:
        print("\n".join(f"error  {e}" for e in errors))

    if errors or expired:
        raise SystemExit(1)
    print(f"OK: {len(objects)} STAC object(s) valid")


# Guarded: the worker processes import this file to reach lint().
if __name__ == "__main__":
    main()
