#!/usr/bin/env python3
"""Every relative link and asset href resolves to a file that exists.

This catches the most common hand-edit mistake: adding a child link before the
directory it points at exists. Dependency-free and offline, so it runs in
milliseconds on a clean checkout.

Resolution order for a relative href found in ``catalog/<source>/<rel_dir>/<doc>``:

1. ``catalog/<source>/<rel_dir>/<href>`` — the normal case.
2. ``staging/<rel_dir>/<href>`` — staging is flat (``staging/<id>/``, no source
   group). A committed sub-catalog's ``rel: item`` link
   (``./<item>/<item>.json``) and a collection's data-suffixed asset href
   (``./chips.pmtiles``, ``./items.parquet``, ...) point at files ftwd wrote
   into ``staging/<id>/``, never committed. The all-chips collection
   (``catalog/chips/``) is staged at ``staging/chips/``. Checked only when
   ``staging/`` exists at all — locally, where the bytes are on disk.

CI clones the metadata and not the bytes, because .gitignore keeps data out of
git and staging/ is never checked out. Set CI_LIGHT=1 there: a href still
missing after step 1 is *skipped* (counted, not checked against staging) when
it is a ``rel: item`` link or a data-suffixed href (an asset, or a link such
as ``rel: pmtiles``) — exactly the hrefs
step 2 exists for. Every other missing href is still an error; CI_LIGHT never
widens what structural links must resolve.

A batch run (BDC_SCOPE_DATASETS) also skips the all-chips collection's data files
when ``staging/chips/`` does not exist, since a builder holds only its own datasets.

BDC_SCOPE_GROUPS / BDC_SCOPE_BASE limit which groups are read; see
tests/scope.py. Links from what is read still resolve against the whole tree,
so a root link to a group out of scope must still resolve.

Run: python3 tests/test_links.py
"""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from common import ALL_CHIPS, CATALOG as BASE, STAGING  # noqa: E402

from scope import gate_scope  # noqa: E402

errors: list[str] = []
skipped = 0

CI_LIGHT = os.environ.get("CI_LIGHT") == "1"
# The exemption reads the suffix and nothing else. A directory rule or a path
# prefix rule widens on its own as the catalog grows. This tuple does not.
DATA_SUFFIXES = (
    ".parquet", ".pmtiles", ".tif", ".tiff", ".copc.laz", ".laz", ".gpkg",
    ".zarr", ".geojsonl", ".shp", ".zip",
)


def is_remote(href: str) -> bool:
    return "://" in href or href.startswith(("#", "mailto:"))


def is_data_href(href: str) -> bool:
    return href.lower().endswith(DATA_SUFFIXES)


def resolve_href_status(
    path: Path, href: str, *, is_item: bool, is_data: bool,
    base: Path, staging: Path, ci_light: bool, batch: bool = False,
) -> str:
    """Where ``href`` (found in the document at ``path``) resolves.

    Returns ``"ok"`` when it exists under ``base`` (or, failing that and
    ``ci_light`` is false, under the matching directory in ``staging``);
    ``"skip"`` when it is missing under ``base``, ``ci_light`` is set, and it
    is a ``rel: item`` link or a data-suffixed asset href — the two kinds of
    href step 2 exists to check, which CI_LIGHT cannot do because the bytes
    are not on disk; ``"missing"`` otherwise, which the caller must treat as
    an error. ``batch`` (a BDC_SCOPE_DATASETS run) also skips the all-chips
    collection's data when ``staging/chips/`` does not exist: a builder holds
    only its own datasets.
    """
    if (path.parent / href).resolve().exists():
        return "ok"
    if ci_light:
        return "skip" if (is_item or is_data) else "missing"
    if staging.exists():
        # catalog/<source>/<id>/... is staging/<id>/...; catalog/chips/ (the all-chips
        # collection) is staging/chips/; the root and the group catalogs have no staging copy.
        parts = path.parent.relative_to(base).parts
        if len(parts) >= 2 and (staging / Path(*parts[1:]) / href).resolve().exists():
            return "ok"
        name = href.removeprefix("./")
        if parts == (ALL_CHIPS,) and "/" not in name and name not in ("", ".", ".."):
            if (staging / ALL_CHIPS / name).exists():
                return "ok"
            if batch and is_data and not (staging / ALL_CHIPS).exists():
                return "skip"
    return "missing"


def _self_check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(f"self-test: {message}")


def _self_test() -> None:
    """Exercise resolve_href_status's three outcomes against a temp tree.

    Proves the resolution order and the CI_LIGHT skip/error split without
    needing a built collection, so this gate's own rules are tested even on
    the skeleton, before the repo scan below runs.
    """
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        base = tmp_path / "catalog"
        staging = tmp_path / "staging"
        doc_dir = base / "g" / "lu" / "chips" / "32UNA"
        doc_dir.mkdir(parents=True)
        doc_path = doc_dir / "catalog.json"
        doc_path.write_text("{}")

        # Outcome 1: resolves directly under catalog/ (step 1).
        (doc_dir / "sibling.json").write_text("{}")
        _self_check(
            resolve_href_status(
                doc_path, "./sibling.json", is_item=False, is_data=False,
                base=base, staging=staging, ci_light=False,
            ) == "ok",
            "an href present under catalog/ resolves there",
        )

        # Outcome 2: missing under catalog/, resolves under staging/<rel_dir>/
        # (step 2), without CI_LIGHT.
        staging_item_dir = staging / "lu" / "chips" / "32UNA" / "ftw-1"
        staging_item_dir.mkdir(parents=True)
        (staging_item_dir / "ftw-1.json").write_text("{}")
        _self_check(
            resolve_href_status(
                doc_path, "./ftw-1/ftw-1.json", is_item=True, is_data=False,
                base=base, staging=staging, ci_light=False,
            ) == "ok",
            "a rel:item href missing under catalog/ resolves under staging/",
        )
        _self_check(
            resolve_href_status(
                doc_path, "./chips.pmtiles", is_item=False, is_data=True,
                base=base, staging=staging, ci_light=False,
            ) == "missing",
            "staging fallback follows the document's own rel_dir, not just any match",
        )

        # The all-chips collection's data is staged at staging/chips/.
        chips_doc = base / ALL_CHIPS / "collection.json"
        for doc, href, batch, expected in (
            (chips_doc, "./chips.parquet", True, "skip"),
            (chips_doc, "./chips.parquet", False, "missing"),
            (chips_doc, "./lu/chips.parquet", True, "missing"),
            (chips_doc, "./README.md", True, "missing"),
            (doc_path, "./chips.parquet", True, "missing"),
        ):
            _self_check(
                resolve_href_status(
                    doc, href, is_item=False, is_data=is_data_href(href),
                    base=base, staging=staging, ci_light=False, batch=batch,
                ) == expected,
                f"without staging/chips/, {href} in {doc.parent.name} is {expected} (batch={batch})",
            )
        (staging / ALL_CHIPS).mkdir()
        (staging / ALL_CHIPS / "chips.parquet").write_text("x")
        _self_check(
            resolve_href_status(
                chips_doc, "./chips.parquet", is_item=False, is_data=True,
                base=base, staging=staging, ci_light=False,
            ) == "ok",
            "the all-chips collection's data resolves under staging/chips/",
        )
        _self_check(
            resolve_href_status(
                chips_doc, "./chips.pmtiles", is_item=False, is_data=True,
                base=base, staging=staging, ci_light=False, batch=True,
            ) == "missing",
            "a batch still reports a file missing from an existing staging/chips/",
        )
        _self_check(
            resolve_href_status(
                doc_path, "./chips.parquet", is_item=False, is_data=True,
                base=base, staging=staging, ci_light=False,
            ) == "missing",
            "a dataset's asset does not resolve against staging/chips/",
        )
        root_doc = base / "catalog.json"
        (staging / "chips.parquet").write_text("x")
        _self_check(
            resolve_href_status(
                root_doc, "./chips.parquet", is_item=False, is_data=True,
                base=base, staging=staging, ci_light=False,
            ) == "missing",
            "the root has no staged data: a root link to staging/chips.parquet is not ok",
        )
        (staging / "lu" / "lu_chips.parquet").write_text("x")
        for nested in ("./lu/lu_chips.parquet", "../chips.parquet"):
            _self_check(
                resolve_href_status(
                    chips_doc, nested, is_item=False, is_data=True,
                    base=base, staging=staging, ci_light=False,
                ) == "missing",
                f"an all-chips href that upload_data can't publish there ({nested}) is not ok",
            )

        # Outcome 3: missing everywhere. CI_LIGHT skips item/data hrefs and
        # still errors on everything else; without CI_LIGHT, anything missing
        # after staging is an error, exemption or not.
        _self_check(
            resolve_href_status(
                doc_path, "./missing/missing.json", is_item=True, is_data=False,
                base=base, staging=staging, ci_light=True,
            ) == "skip",
            "CI_LIGHT skips a missing rel:item href",
        )
        _self_check(
            resolve_href_status(
                doc_path, "./chips.pmtiles", is_item=False, is_data=True,
                base=base, staging=staging, ci_light=True,
            ) == "skip",
            "CI_LIGHT skips a missing data-suffixed asset href",
        )
        _self_check(
            resolve_href_status(
                doc_path, "./missing.json", is_item=False, is_data=False,
                base=base, staging=staging, ci_light=True,
            ) == "missing",
            "CI_LIGHT still errors on an ordinary missing href",
        )
        _self_check(
            resolve_href_status(
                doc_path, "./gone/gone.json", is_item=True, is_data=False,
                base=base, staging=staging, ci_light=False,
            ) == "missing",
            "without CI_LIGHT, a rel:item href missing from both trees is still an error",
        )


_errors_before_self_test = len(errors)
_self_test()
if len(errors) == _errors_before_self_test:
    print("self-test ok  resolve_href_status: catalog hit, staging fallback, CI_LIGHT skip/error")


def stac_documents() -> list[Path]:
    """Every STAC object under the published directory."""
    out = []
    for path in sorted(BASE.rglob("*.json")):
        rel = path.relative_to(BASE)
        if any(part.startswith(".") for part in rel.parts):
            continue
        if SCOPE is not None and not SCOPE.includes(rel):
            continue
        if path.name.endswith(".style.json") or "styles" in path.parts:
            continue
        try:
            doc = json.loads(path.read_text())
        except json.JSONDecodeError as exc:
            errors.append(f"{path.relative_to(ROOT)}: invalid JSON ({exc})")
            continue
        if isinstance(doc, dict) and doc.get("type") in {
            "Catalog", "Collection", "Feature"
        }:
            out.append(path)
    return out


SCOPE = gate_scope(ROOT, BASE)
BATCH = SCOPE is not None and SCOPE.datasets is not None
documents = stac_documents()
checked = 0

for path in documents:
    doc = json.loads(path.read_text())
    rel_path = path.relative_to(ROOT)

    for link in doc.get("links", []):
        href = link.get("href", "")
        if not href or is_remote(href):
            continue
        status = resolve_href_status(
            path, href, is_item=link.get("rel") == "item", is_data=is_data_href(href),
            base=BASE, staging=STAGING, ci_light=CI_LIGHT, batch=BATCH,
        )
        if status == "skip":
            skipped += 1
            continue
        checked += 1
        if status == "missing":
            errors.append(f"{rel_path}: rel:{link.get('rel')} -> {href} does not exist")

    for key, asset in (doc.get("assets") or {}).items():
        href = asset.get("href", "")
        if not href or is_remote(href):
            continue
        status = resolve_href_status(
            path, href, is_item=False, is_data=is_data_href(href),
            base=BASE, staging=STAGING, ci_light=CI_LIGHT, batch=BATCH,
        )
        if status == "skip":
            skipped += 1
            continue
        checked += 1
        if status == "missing":
            errors.append(f"{rel_path}: asset {key} -> {href} does not exist")

if skipped:
    print(
        f"note   {skipped} item/data href(s) not checked: they live in object "
        "storage, not git.\n       Run without CI_LIGHT and BDC_SCOPE_DATASETS "
        "locally to check them."
    )

if errors:
    print("\n".join(f"error  {e}" for e in errors))
    raise SystemExit(1)

print(f"OK: {checked} relative href(s) across {len(documents)} object(s)")
