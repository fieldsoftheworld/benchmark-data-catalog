#!/usr/bin/env python3
"""Sync the published directory to object storage, 1:1.

``catalog/`` *is* the published catalog: everything under it is published, and
nothing outside it ever is. That boundary is the whole publish contract, and it
is enforced structurally — this script walks ``publish_dir`` and has no flag,
argument, or config key that widens the walk. Config lives in
``catalog.publish.yaml``.

    python3 tools/publish.py            # dry run: what would change
    python3 tools/publish.py --confirm  # upload; needs AWS credentials
    python3 tools/publish.py --confirm --force   # re-upload everything

Change detection compares local size and MD5 against the object's size and
ETag, so a normal publish uploads only what changed. Three caveats, all
inherited from what a HEAD request can tell you:

- A HEAD answer carries no Content-Type here, so a file whose bytes are unchanged but
  whose content-type mapping changed is skipped. Run ``--force`` after editing
  CONTENT_TYPES.
- Multipart-uploaded objects have a compound ETag that is not an MD5. Those are
  compared by recomputing that ETag from the file in this script's part size
  (or boto3's default). One whose part count neither gives is uploaded again.
- ``--force`` skips the comparison for the diff (the data checks still read the bucket).

**It never deletes.** Removing a file from the published directory does not
unpublish it. Delete the object yourself if that is what you meant.

The bucket is never listed: each local file is compared with its own object by a HEAD
request, ``head_workers`` at a time (default DEFAULT_HEAD_WORKERS). A 404 means the object
is missing; any other failure (403 included) means the bucket is unreadable. If boto3 is
missing or a HEAD fails, every file is treated as changed and
a dry run still works offline. It never silently skips. A dry run also runs the
checks that refuse a publish (data the collections link but the bucket lacks).

Both AWS calls go through one session, built by ``aws_session`` from the
optional ``profile`` and ``region`` keys. Source Cooperative wants a named
profile, and the default session can select the wrong account without one.
Clients built from that session honour the optional ``endpoint_url`` key too
(see ``s3_client``), which addresses Source Cooperative through its data
proxy instead of AWS's own S3 endpoints.

Uploads run on a bounded thread pool of ``upload_workers`` threads (default
MAX_UPLOAD_WORKERS); local files are hashed ``hash_workers`` at a time. A failed
object is named on stderr and the run exits non-zero. One failure does not
stop the other uploads.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import queue
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "catalog.publish.yaml"

CONTENT_TYPES = {
    ".json": "application/json",
    ".geojson": "application/geo+json",
    ".parquet": "application/vnd.apache.parquet",
    ".pmtiles": "application/vnd.pmtiles",
    ".md": "text/markdown; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
    ".tif": "image/tiff; application=geotiff; profile=cloud-optimized",
    ".tiff": "image/tiff; application=geotiff; profile=cloud-optimized",
    ".xml": "application/xml",
    ".yaml": "application/yaml",
}
DEFAULT_TYPE = "application/octet-stream"

# MapLibre style documents are .json but carry a more specific type, which is
# what lets a browser dispatch on them.
STYLE_TYPE = "application/vnd.mapbox.style+json"

# A STAC Item is .json but is itself GeoJSON, which is what lets a browser or
# a STAC client dispatch on it instead of treating it as opaque JSON.
ITEM_TYPE = "application/geo+json"

# A catalog is thousands of small JSON objects, and one round trip to
# us-west-2 costs about 238 ms. A serial loop leaves the link idle for that
# whole time. Measured on a real catalog: 4,035 objects took 23 minutes in
# serial, and 16 workers moved the remaining 1,786 objects in 46 seconds.
MAX_UPLOAD_WORKERS = 16  # the default of ``upload_workers`` in catalog.publish.yaml

# Progress is printed every this many objects, not once per object, so a
# publish of thousands of files stays readable.
PROGRESS_EVERY = 100


@dataclass(frozen=True)
class Upload:
    """One local file and the object key it publishes to."""

    local: Path
    key: str
    content_type: str


def load_config(path: Path = CONFIG) -> dict[str, str]:
    """Read the flat scalar map in catalog.publish.yaml.

    Deliberately not a YAML parser. The file is a flat map of strings by
    design, so reading it needs no dependencies at all. Do not add
    nesting to it.

    ``write_prefix``, ``public_base`` and ``publish_dir`` are required.
    ``region``, ``profile`` and ``endpoint_url`` are optional scalars and may
    be absent or empty; every key present in the file passes through
    unfiltered, so no key needs whitelisting here to reach ``aws_session``.
    """
    config: dict[str, str] = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        config[key.strip()] = value.strip().strip("'\"")
    missing = {"write_prefix", "public_base", "publish_dir"} - config.keys()
    if missing:
        sys.exit(f"{path.name} is missing: {', '.join(sorted(missing))}")
    return config


def split_s3_uri(uri: str) -> tuple[str, str]:
    """Split s3://bucket/some/prefix into ("bucket", "some/prefix")."""
    if not uri.startswith("s3://"):
        sys.exit(f"write_prefix must start with s3:// — got {uri!r}")
    rest = uri[len("s3://"):].strip("/")
    bucket, _, prefix = rest.partition("/")
    if not bucket:
        sys.exit(f"write_prefix names no bucket — got {uri!r}")
    return bucket, prefix


def _is_item_json(parts: tuple[str, ...]) -> bool:
    """True when ``parts`` places a file at least two directories below a square.

    A STAC Item lives at ``<id>/chips/<square>/<item>/<item>.json``: the
    segment right after ``chips`` is the square, the next is the item
    directory, and the file itself sits inside that. Anything deeper (an
    imagery child item under the chip directory) is an Item too.
    ``chips/<square>/catalog.json`` is one level shallower and does not
    match — it stays plain JSON.
    """
    if "chips" not in parts:
        return False
    return parts.index("chips") + 4 <= len(parts)


def content_type_for(path: Path, *, rel: Path | None = None) -> str:
    """The Content-Type an object gets, by suffix and by location.

    ``rel`` is the path relative to the walk root (``publish_dir`` for
    ``publish.py``, ``data_dir`` for ``upload_data.py``) and is what the
    item-JSON rule below is positional on. Both uploaders pass it. When it is
    omitted, the location rules fall back to reading ``path`` itself, which
    keeps this usable on a bare filename.
    """
    parts = rel.parts if rel is not None else path.parts
    if path.suffix == ".json" and (
        path.name.endswith(".style.json") or "styles" in parts
    ):
        return STYLE_TYPE
    if path.suffix == ".json" and _is_item_json(parts):
        return ITEM_TYPE
    return CONTENT_TYPES.get(path.suffix.lower(), DEFAULT_TYPE)


def is_publishable(rel: Path) -> bool:
    """False for paths the publisher skips inside the published directory.

    Dotfiles and dot-directories are skipped, which covers .gitkeep and any
    .portolan tooling state; none of it is published.
    """
    return not any(part.startswith(".") for part in rel.parts)


def collect_uploads(
    config: dict[str, str], root: Path = ROOT, *, only: set[str] | None = None
) -> list[Upload]:
    """Every file that would be uploaded, in sorted order.

    The walk is rooted at publish_dir and nothing else. This is the function
    that makes "nothing outside the published directory is published" true.
    ``only`` narrows it further, to those datasets' ``<source>/<id>/`` folders
    and their source groups' own files (``<source>/catalog.json``, README,
    AGENTS: a new dataset changes its group's child links), with no root files;
    ``chips`` in ``only`` is the all-chips collection's folder, ``catalog/chips/``.
    """
    _, prefix = split_s3_uri(config["write_prefix"])
    base = root / config["publish_dir"]
    if not base.is_dir():
        sys.exit(f"publish_dir does not exist: {base}")
    groups = _groups_of(only, base)
    uploads = []
    for path in sorted(base.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(base)
        if only is not None and not _in_only(rel.parts, only, groups):
            continue
        if not is_publishable(rel):
            continue
        key = f"{prefix}/{rel.as_posix()}" if prefix else rel.as_posix()
        uploads.append(Upload(path, key, content_type_for(path, rel=rel)))
    return uploads


def root_uploads(config: dict[str, str], root: Path = ROOT) -> list[Upload]:
    """The root files (``catalog.json``, README, AGENTS, llms.txt...), directly under publish_dir."""
    return [u for u in collect_uploads(config, root) if "/" not in u.local.relative_to(
        root / config["publish_dir"]).as_posix()]


def new_groups(
    only: set[str], index: dict[str, tuple[int, str]], config: dict[str, str], root: Path = ROOT
) -> set[str]:
    """The ``only`` datasets' source groups whose ``catalog.json`` the bucket does not have yet.

    A new group is reachable only once the root catalog links it, so an
    ``--only`` publish of its first dataset has to carry the root files too.
    """
    _, prefix = split_s3_uri(config["write_prefix"])
    head = f"{prefix}/" if prefix else ""
    return {
        group for group in _groups_of(only, root / config["publish_dir"])
        if f"{head}{group}/catalog.json" not in index
    }


def plan_root_files(
    uploads: list[Upload],
    only: set[str] | None,
    index: dict[str, tuple[int, str]],
    config: dict[str, str],
    root: Path = ROOT,
) -> tuple[list[Upload], str | None]:
    """``uploads`` with the root files added, and a line saying why.

    ``--only`` adds them when a dataset's group is new, or the all-chips collection
    (``--only chips``) is, so the root links it.
    """
    if only is None:
        return uploads, None
    from common import ALL_CHIPS

    _, prefix = split_s3_uri(config["write_prefix"])
    head = f"{prefix}/" if prefix else ""
    fresh = new_groups(only, index, config, root)
    if ALL_CHIPS in only and f"{head}{ALL_CHIPS}/collection.json" not in index:
        fresh.add(ALL_CHIPS)
    if not fresh:
        return uploads, None
    return uploads + root_uploads(config, root), (
        f"new source group(s) or collection {', '.join(sorted(fresh))}: publishing the root "
        "files too, so the root catalog links them")


def missing_data(
    uploads: list[Upload],
    listing: dict[str, tuple[int, str]],
    config: dict[str, str],
    root: Path = ROOT,
) -> dict[str, list[str]]:
    """Data a changed collection links that is neither staged nor in the bucket.

    For each dataset with a changed file in this publish, every relative asset
    href and ``rel: pmtiles`` link of its ``collection.json`` must resolve:
    to a file under ``catalog/<source>/<id>/`` (published by this run), under
    ``staging/<id>/`` (``upload_data.py`` carries it), or to an object at
    ``<prefix>/<source>/<id>/<href>``. Publishing a collection before its data
    is uploaded would put links to missing objects live.

    The all-chips collection's data (``catalog/chips/``'s ``chips.parquet`` and
    ``chips.pmtiles``, and ``chips_aef.parquet`` once it has one) is checked when one of its
    files or the root catalog (which links it) changes, under ``chips``. It must already be
    in the bucket at ``<prefix>/chips/<href>``: staging it is not enough, because a dataset upload never
    carries it (``upload_data.py --only chips`` does).
    """
    from common import ALL_CHIPS

    _, prefix = split_s3_uri(config["write_prefix"])
    head = f"{prefix}/" if prefix else ""
    base = root / config["publish_dir"]
    staging = Path(config.get("data_dir") or "staging")
    staging = staging if staging.is_absolute() else root / staging
    changed = {
        u.local.relative_to(base).parts[:2] for u in uploads
        if len(u.local.relative_to(base).parts) >= 3 and not is_unchanged(u, listing)
        and u.local.relative_to(base).parts[0] != ALL_CHIPS
    }
    missing: dict[str, list[str]] = {}
    wanted = []
    for group, dataset_id in sorted(changed):
        coll = base / group / dataset_id / "collection.json"
        if coll.is_file():
            wanted += [f"{head}{group}/{dataset_id}/{h.removeprefix('./')}"
                       for h in _data_hrefs(json.loads(coll.read_text()))]
    _prefetch(listing, wanted)
    for group, dataset_id in sorted(changed):
        collection = base / group / dataset_id / "collection.json"
        if not collection.is_file():
            continue
        for href in _data_hrefs(json.loads(collection.read_text())):
            rel = href.removeprefix("./")
            if (collection.parent / rel).exists() or (staging / dataset_id / rel).exists():
                continue
            if f"{head}{group}/{dataset_id}/{rel}" not in listing:
                missing.setdefault(dataset_id, []).append(rel)
    collection = base / ALL_CHIPS / "collection.json"
    chips_changed = any(
        u.local.relative_to(base).parts[0] in (ALL_CHIPS, "catalog.json")
        and not is_unchanged(u, listing) for u in uploads
    )
    if chips_changed and collection.is_file():
        for href in _data_hrefs(json.loads(collection.read_text())):
            rel = href.removeprefix("./")
            if not (collection.parent / rel).exists() and f"{head}{ALL_CHIPS}/{rel}" not in listing:
                missing.setdefault(ALL_CHIPS, []).append(rel)
    return missing


def stale_chips_sizes(
    listing: dict[str, tuple[int, str]], config: dict[str, str], root: Path = ROOT
) -> list[str]:
    """The all-chips data whose bucket size differs from ``catalog/chips/``'s ``file:size``.

    ``catalogize.py --root`` carries the committed measurements, so after a new table or
    tiles are uploaded without rerunning ``tools/chips_collection.py``, the collection
    would describe the old files. Checked on every publish: the listing always covers
    ``chips/``. A file missing from the bucket is ``missing_data``'s finding, not this.
    """
    from common import ALL_CHIPS

    _, prefix = split_s3_uri(config["write_prefix"])
    head = f"{prefix}/" if prefix else ""
    collection = root / config["publish_dir"] / ALL_CHIPS / "collection.json"
    if not collection.is_file():
        return []
    stale = []
    for key in ("chips", "chips_tiles", "chips_aef"):
        asset = (json.loads(collection.read_text()).get("assets") or {}).get(key) or {}
        rel = asset.get("href", "").removeprefix("./")
        entry = listing.get(f"{head}{ALL_CHIPS}/{rel}") if rel else None
        if entry is not None and asset.get("file:size") != entry[0]:
            stale.append(f"{rel}: bucket has {entry[0]:,} bytes, collection.json says "
                         f"{asset.get('file:size')}")
    return stale


def _data_hrefs(doc: dict) -> list[str]:
    """The relative hrefs of a collection's assets and ``rel: pmtiles`` links."""
    hrefs = [a.get("href", "") for a in (doc.get("assets") or {}).values()]
    hrefs += [l.get("href", "") for l in doc.get("links", []) if l.get("rel") == "pmtiles"]
    return sorted({h for h in hrefs if h and "://" not in h and not h.startswith(("#", "/"))})


def _groups_of(only: set[str] | None, base: Path) -> set[str]:
    """The source groups the ``only`` datasets are published under."""
    if only is None:
        return set()
    from common import published_collections

    return {
        path.parent.parent.name
        for dataset_id, path in published_collections(base).items()
        if dataset_id in only
    }


def _in_only(parts: tuple[str, ...], only: set[str], groups: set[str]) -> bool:
    """True for a file inside an ``only`` dataset, or one of its group's own files.

    ``chips`` in ``only`` names the all-chips collection, ``catalog/chips/``.
    """
    from common import ALL_CHIPS

    if parts[0] == ALL_CHIPS and len(parts) >= 2:
        return ALL_CHIPS in only
    if len(parts) >= 3:
        return parts[0] in groups and parts[1] in only
    return len(parts) == 2 and parts[0] in groups


def md5(path: Path) -> str:
    digest = hashlib.md5()  # noqa: S324 - matches S3 ETag, not a security use
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def multipart_etag(path: Path, part_size: int) -> str:
    """The ETag S3 gives ``path`` uploaded in ``part_size`` parts: md5 of the parts' md5s.

    Reads one part at a time, so memory stays at one part however large the file.
    """
    digests = []
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(part_size), b""):
            digests.append(hashlib.md5(block).digest())  # noqa: S324 - S3's ETag, not security
    joined = hashlib.md5(b"".join(digests)).hexdigest()  # noqa: S324
    return f"{joined}-{len(digests)}"


# An S3 ETag of plain MD5s: one hex digest, and the part count of a multipart upload.
S3_ETAG = re.compile(r"[0-9a-f]{32}(-[1-9][0-9]*)?")


def _part_sizes(size: int, parts: int) -> list[int]:
    """The part sizes this repo uploads with that split ``size`` bytes into ``parts`` parts.

    Those are ``MULTIPART_CHUNK_BYTES`` and 8 MiB, boto3's default. One part fits any
    part size, so the file's own size stands in for it.
    """
    if parts == 1:
        return [max(size, 1)]
    return [chunk for chunk in (MULTIPART_CHUNK_BYTES, 8 << 20) if -(-size // chunk) == parts]


def etag_matches(path: Path, size: int, etag: str) -> bool:
    """True when ``path`` holds the bytes of an object of this size and ETag.

    A multipart ETag is recomputed from the file in each known part size that gives its
    part count. An ETag of another form, or of a part count no known part size gives,
    counts as a mismatch, so the file uploads again rather than being skipped.
    """
    if path.stat().st_size != size:
        return False
    etag = etag.strip('"')
    if not S3_ETAG.fullmatch(etag):
        return False
    digest, _, count = etag.partition("-")
    if not count:
        return md5(path) == digest
    return any(multipart_etag(path, chunk) == etag for chunk in _part_sizes(size, int(count)))


# Comparisons made so far in one run, keyed by file, size, mtime and the bucket's ETag, so a
# file is hashed once however many checks ask about it. Off (None) outside ``compared``,
# so a library caller or a test that rewrites a file always gets a fresh answer.
_COMPARED: dict[tuple, bool] | None = None

# Files hashed at once. Hashing releases the GIL, so threads scale with the disk.
DEFAULT_HASH_WORKERS = 16


@contextlib.contextmanager
def compared():
    """Remember ``is_unchanged`` answers inside the block (one command run)."""
    global _COMPARED
    previous, _COMPARED = _COMPARED, {}
    try:
        yield
    finally:
        _COMPARED = previous


def is_unchanged(upload: Upload, index: dict[str, tuple[int, str]]) -> bool:
    """True when the object already matches the local bytes (see ``etag_matches``)."""
    entry = index.get(upload.key)
    if entry is None:
        return False
    size, etag = entry
    if _COMPARED is None:
        return etag_matches(upload.local, size, etag)
    stat = upload.local.stat()
    memo = (str(upload.local), stat.st_size, stat.st_mtime_ns, size, etag)
    if memo not in _COMPARED:
        _COMPARED[memo] = etag_matches(upload.local, size, etag)
    return _COMPARED[memo]


def changed_uploads(
    uploads: list[Upload], index: dict[str, tuple[int, str]], workers: int = DEFAULT_HASH_WORKERS
) -> list[Upload]:
    """The uploads whose object is absent from ``index`` or differs, in their order.

    Files are hashed ``workers`` at a time. The answers are kept for the rest of the
    ``compared`` block, so later checks of the same files read them back.
    """
    todo = [u for u in uploads if u.key in index]
    if workers > 1 and len(todo) > 1:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(lambda u: is_unchanged(u, index), todo))
    return [u for u in uploads if not is_unchanged(u, index)]


def worker_count(config: dict[str, str], key: str, default: int) -> int:
    """A positive worker count from the publish config, or ``default`` when it is absent."""
    value = config.get(key)
    if value in (None, ""):
        return default
    try:
        count = int(value)
    except ValueError:
        count = 0
    if count < 1:
        sys.exit(f"{key} in {CONFIG.name} must be a positive integer, got {value!r}")
    return count


def aws_session(config: dict[str, str]):
    """The one boto3 session every AWS call in this script is built from.

    ``profile`` and ``region`` are optional. An absent or empty value means
    "let boto3 decide", which is the behavior this script had before profiles
    existed. Raises ImportError when boto3 is missing, and ProfileNotFound
    when the named profile is not in the AWS config.

    Returns a ``boto3.Session``, not a client: ``endpoint_url`` is a
    per-client argument, not a session one, so it is applied where clients
    are actually built (``remote_index`` and ``upload_all``) via
    ``s3_client`` below, rather than here.
    """
    import boto3

    return boto3.Session(
        profile_name=config.get("profile") or None,
        region_name=config.get("region") or None,
    )


def s3_client(session, endpoint_url: str | None = None, *, pool_size: int | None = None):
    """An S3 client from ``session``, honouring an optional ``endpoint_url``.

    Source Cooperative is addressed through its data proxy (``endpoint_url``
    in ``catalog.publish.yaml``) rather than AWS's own S3 endpoints. Passing
    ``endpoint_url=None`` to boto3 is safe and means "use the default", but
    the keyword is added only when a value is actually set so that test
    doubles standing in for ``session`` (which only need to support the
    single-argument call boto3 itself accepts) keep working unchanged.

    ``pool_size`` raises the connection pool (botocore's default is 10) for a
    client shared by that many threads.
    """
    kwargs = {}
    config = _client_config(retry=bool(endpoint_url), pool_size=pool_size)
    if endpoint_url:
        kwargs["endpoint_url"] = endpoint_url
    if config is not None:
        kwargs["config"] = config
    return session.client("s3", **kwargs)


def _client_config(*, retry: bool, pool_size: int | None):
    """The botocore Config for s3_client, or None when nothing is set."""
    settings = {}
    if retry:
        settings["retries"] = {"max_attempts": RETRY_MAX_ATTEMPTS, "mode": "standard"}
    if pool_size:
        settings["max_pool_connections"] = pool_size
    if not settings:
        return None
    try:
        from botocore.config import Config
    except ImportError:
        return None
    return Config(**settings)


# Source Cooperative's data proxy occasionally answers a multipart part with a
# 5xx (a 520 on a 1.5 GB parquet was the first real failure). boto3's default
# retry policy gives up quickly and does not classify every proxy error as
# retryable; the standard mode with more attempts does.
RETRY_MAX_ATTEMPTS = 8
# The proxy closed the connection mid-part on 64 MB parts of a 1.5 GB file
# (SSL EOF on part 9, twice); 16 MB parts with little concurrency get through.
MULTIPART_CHUNK_BYTES = 16 * 1024 * 1024


def _transfer_config():
    """A boto3 TransferConfig with large multipart chunks, or None without boto3."""
    try:
        from boto3.s3.transfer import TransferConfig
    except ImportError:
        return None
    return TransferConfig(multipart_chunksize=MULTIPART_CHUNK_BYTES, max_concurrency=2)


# A listing is one page of 1,000 keys per round trip. Listed serially, the
# whole bucket (every collection's chips) took about 7 hours by November 2026.
# The walk lists each folder level with a "/" delimiter and fans out over the
# subfolders, so pages are fetched LIST_WORKERS at a time.
LIST_WORKERS = 32
# Folder levels below write_prefix that are split before a flat listing:
# <source>/<dataset>/chips/<tile>/ in this bucket. Deeper, the folders are single
# chips of a few files each, and one request per chip would cost more than it saves.
LIST_SPLIT_DEPTH = 4
# How deep a dataset's own folder sits below write_prefix: <source>/<dataset>/.
DATASET_DEPTH = 2
# The proxy answers some requests with a 520, which botocore does not retry.
# One failed folder fails the whole listing, so each folder is retried from its
# first page this many times, waiting LIST_RETRY_SECONDS * 2**attempt between.
LIST_ATTEMPTS = 6
LIST_RETRY_SECONDS = 2.0


def remote_index(
    bucket: str,
    prefix: str,
    config: dict[str, str],
    *,
    only: set[str] | None = None,
    root: Path = ROOT,
) -> dict[str, tuple[int, str]]:
    """Size and ETag for every object under the prefix, or {} when unreadable.

    Every key this tool writes is ``<prefix>/<rel>``. The listing covers the
    root files at ``<prefix>/`` and the source groups ``catalog/`` publishes
    (``<prefix>/<source>/``, recursively); any other top-level folder is never
    walked, so it is not split chip by chip. The all-chips collection's folder
    (``<prefix>/chips/``) is always listed: it holds a few objects, and a publish that
    changes the root catalog checks them. ``only`` narrows the rest to those datasets'
    ``<source>/<id>/`` folders plus their groups' own files and the root files
    (placed by ``common.dataset_relpath`` against ``root``'s publish_dir).
    """
    from common import ALL_CHIPS, dataset_relpath, published_collections

    top = f"{prefix.rstrip('/')}/" if prefix else ""
    catalog = root / config["publish_dir"]
    if only is None:
        groups = sorted({p.parent.parent.name for p in published_collections(catalog).values()})
        roots = [(f"{top}{group}/", 1) for group in groups]
        levels = [top]
    else:
        datasets = sorted(name for name in only if name != ALL_CHIPS)
        rels = [dataset_relpath(dataset_id, catalog=catalog, root=root) for dataset_id in datasets]
        roots = [(f"{top}{rel}/", DATASET_DEPTH) for rel in rels]
        levels = [top, *sorted({f"{top}{rel.split('/')[0]}/" for rel in rels})]
    if (catalog / ALL_CHIPS).is_dir():  # a few objects; the root catalog links them
        roots.append((f"{top}{ALL_CHIPS}/", 1))
    try:
        session = aws_session(config)
        _skip_timestamps(session)
        client = s3_client(session, config.get("endpoint_url"), pool_size=LIST_WORKERS)
        index = _parallel_listing(client, bucket, roots)
        for level in levels:  # the files at this level only, not its folders
            index.update(_list_folder(client, bucket, level, False)[0])
        return index
    except ImportError:
        print("note: boto3 is not installed; treating every file as changed")
        return {}
    except Exception as exc:  # noqa: BLE001 - any failure means "unknown"
        print(f"note: could not list s3://{bucket}/{prefix} ({exc});")
        print("      treating every file as changed")
        return {}


def _skip_timestamps(session) -> None:
    """Make ``session``'s clients leave timestamps as the raw strings S3 sent.

    A listing never reads ``LastModified``, and parsing it was 70% of botocore's time
    on each page: the parse of the full bucket is bound to one core by the GIL. A test
    double standing in for ``session`` has no botocore session and is left alone.
    """
    core = getattr(session, "_session", None)
    if core is not None:
        core.get_component("response_parser_factory").set_parser_defaults(
            timestamp_parser=lambda value: value)


def _list_folder(
    client, bucket: str, prefix: str, flat: bool
) -> tuple[dict[str, tuple[int, str]], list[str]]:
    """The objects under ``prefix``: all of them when flat, else this level and its subfolders.

    A failed request restarts the folder from its first page, up to LIST_ATTEMPTS times.
    """
    for attempt in range(LIST_ATTEMPTS):
        try:
            return _list_folder_once(client, bucket, prefix, flat)
        except Exception:  # noqa: BLE001 - any error is retried, the last one raised
            if attempt == LIST_ATTEMPTS - 1:
                raise
            time.sleep(LIST_RETRY_SECONDS * 2**attempt)
    raise AssertionError("unreachable")


def _list_folder_once(
    client, bucket: str, prefix: str, flat: bool
) -> tuple[dict[str, tuple[int, str]], list[str]]:
    """One attempt at _list_folder."""
    kwargs = {"Bucket": bucket, "Prefix": prefix}
    if not flat:
        kwargs["Delimiter"] = "/"
    objects: dict[str, tuple[int, str]] = {}
    folders: list[str] = []
    for page in client.get_paginator("list_objects_v2").paginate(**kwargs):
        for obj in page.get("Contents", []):
            objects[obj["Key"]] = (obj["Size"], obj["ETag"])
        folders.extend(p["Prefix"] for p in page.get("CommonPrefixes", []))
    return objects, folders


def _parallel_listing(
    client, bucket: str, roots: list[tuple[str, int]]
) -> dict[str, tuple[int, str]]:
    """List each (prefix, depth) root, splitting folders down to LIST_SPLIT_DEPTH.

    Any failed request fails the whole listing: a partial index would make
    files that are in the bucket look missing.
    """
    done: queue.Queue = queue.Queue()
    pool = ThreadPoolExecutor(max_workers=LIST_WORKERS)
    outstanding = 0

    def submit(prefix: str, depth: int) -> None:
        nonlocal outstanding
        outstanding += 1
        future = pool.submit(_list_folder, client, bucket, prefix, depth >= LIST_SPLIT_DEPTH)
        future.add_done_callback(lambda f, d=depth: done.put((f, d)))

    index: dict[str, tuple[int, str]] = {}
    try:
        for prefix, depth in roots:
            submit(prefix, depth)
        while outstanding:
            future, depth = done.get()
            outstanding -= 1
            objects, folders = future.result()
            index.update(objects)
            for folder in folders:
                submit(folder, depth + 1)
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    return index


# The bucket holds about 33M objects, nearly all of them chips; the files a publish
# compares are some tens of thousands. Listing the bucket to find them took 2 hours, so
# the publish asks about each file instead: one HEAD request per key, HEAD_WORKERS at a
# time. A key a few hundred requests long costs the same however large the bucket is.
DEFAULT_HEAD_WORKERS = 64
HEAD_ATTEMPTS = 5
HEAD_RETRY_SECONDS = 1.0


class BucketUnreadable(Exception):
    """A HEAD request failed for a reason other than "no such object"."""


class BucketHeads:
    """Size and ETag of bucket objects, looked up by key with HEAD requests.

    Reads like the dict ``remote_index`` returns (``get``, ``in``, ``[]``), but only the
    keys asked about are looked up, once each. ``prefetch`` asks for many at a time. A
    missing object (404) is answered as absent. Any other failure, 403 included, is
    retried and then raised as ``BucketUnreadable``: an object that could not be read
    must not look missing, because the publish would then upload it over what is there.
    """

    def __init__(self, client, bucket: str, workers: int = DEFAULT_HEAD_WORKERS):
        self.client = client
        self.bucket = bucket
        self.workers = workers
        self._found: dict[str, tuple[int, str] | None] = {}

    def _head(self, key: str) -> tuple[int, str] | None:
        for attempt in range(HEAD_ATTEMPTS):
            try:
                head = self.client.head_object(Bucket=self.bucket, Key=key)
                return head["ContentLength"], head["ETag"]
            except Exception as exc:  # noqa: BLE001 - classified below
                status = _http_status(exc)
                if status == 404:
                    return None
                if status == 403 or attempt == HEAD_ATTEMPTS - 1:
                    raise BucketUnreadable(f"HEAD s3://{self.bucket}/{key}: {exc}") from exc
                time.sleep(HEAD_RETRY_SECONDS * 2**attempt)
        raise AssertionError("unreachable")

    def prefetch(self, keys) -> None:
        """Look up every key not seen yet, ``workers`` at a time; raises BucketUnreadable."""
        todo = sorted({k for k in keys if k not in self._found})
        if not todo:
            return
        with ThreadPoolExecutor(max_workers=min(self.workers, len(todo))) as pool:
            try:
                for key, found in zip(todo, pool.map(self._head, todo)):
                    self._found[key] = found
            except BaseException:
                pool.shutdown(wait=False, cancel_futures=True)
                raise

    def get(self, key: str, default=None):
        if key not in self._found:
            self._found[key] = self._head(key)
        found = self._found[key]
        return default if found is None else found

    def __contains__(self, key: str) -> bool:
        return self.get(key) is not None

    def __getitem__(self, key: str) -> tuple[int, str]:
        found = self.get(key)
        if found is None:
            raise KeyError(key)
        return found


def _http_status(exc: Exception) -> int | None:
    """The HTTP status of a botocore ClientError, or None for any other exception."""
    response = getattr(exc, "response", None) or {}
    status = (response.get("ResponseMetadata") or {}).get("HTTPStatusCode")
    if status is None and (response.get("Error") or {}).get("Code") in ("404", "NoSuchKey", "NotFound"):
        return 404
    return status


def head_index(bucket: str, config: dict[str, str], keys=()):
    """A ``BucketHeads`` for the bucket with ``keys`` already looked up; {} when unreadable.

    The replacement for ``remote_index`` where the keys are known up front (every local
    file to publish). Like it, an unreadable bucket answers {} after saying so, and the
    callers treat every file as changed.
    """
    try:
        session = aws_session(config)
        workers = worker_count(config, "head_workers", DEFAULT_HEAD_WORKERS)
        client = s3_client(session, config.get("endpoint_url"), pool_size=workers)
        heads = BucketHeads(client, bucket, workers)
        heads.prefetch(keys)
        return heads
    except ImportError:
        print("note: boto3 is not installed; treating every file as changed")
        return {}
    except Exception as exc:  # noqa: BLE001 - any failure means "unknown"
        print(f"note: could not read s3://{bucket} ({exc});")
        print("      treating every file as changed")
        return {}


def _prefetch(index, keys) -> None:
    """Look up ``keys`` in parallel when ``index`` is a ``BucketHeads``; a dict has them all."""
    prefetch = getattr(index, "prefetch", None)
    if prefetch is not None:
        prefetch(keys)


def upload_all(
    session, bucket: str, uploads: list[Upload], endpoint_url: str | None = None,
    workers: int = MAX_UPLOAD_WORKERS,
) -> list[str]:
    """Upload every object on a bounded pool. Returns the keys that failed.

    Every upload is attempted. One failure does not cancel the rest, so the
    caller reports all of them at once.

    A botocore client is safe to *call* from many threads, but the Session is
    not safe to create clients from concurrently. So each worker thread builds
    its own client once, and a lock covers only that creation. ``workers`` is the pool
    size (``upload_workers`` in the publish config). ``endpoint_url``
    is optional so a caller (and a test double standing in for ``session``)
    that never sets it sees no change in behavior.
    """
    thread_state = threading.local()
    new_client = threading.Lock()

    def client() -> object:
        existing = getattr(thread_state, "client", None)
        if existing is not None:
            return existing
        with new_client:
            thread_state.client = s3_client(session, endpoint_url)
        return thread_state.client

    transfer = _transfer_config()

    def put(upload: Upload) -> None:
        kwargs = {"ExtraArgs": {"ContentType": upload.content_type}}
        if transfer is not None:
            kwargs["Config"] = transfer
        client().upload_file(str(upload.local), bucket, upload.key, **kwargs)

    failures: list[str] = []
    done = 0
    total = len(uploads)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(put, u): u for u in uploads}
        for future in as_completed(futures):
            upload = futures[future]
            done += 1
            try:
                future.result()
            except Exception as exc:  # noqa: BLE001 - report, do not abort
                failures.append(upload.key)
                print(f"  FAILED  {upload.key}: {exc}", file=sys.stderr,
                      flush=True)
            if done % PROGRESS_EVERY == 0 or done == total:
                print(f"  {done}/{total} done", flush=True)
    return failures


def pending_data(
    config: dict[str, str],
    index: dict[str, tuple[int, str]],
    root: Path = ROOT,
    *,
    only: set[str] | None = None,
) -> dict[str, int]:
    """Collections in the published directory with staged data not yet in the bucket.

    Keyed by dataset id, valued by how many data files are missing or differ.
    Publishing a collection whose data is not there yet would put links to
    missing objects live (and, for a new collection, its row in the root README tables).
    ``split_pending`` decides which of these block a publish.
    """
    # Imported here: upload_data imports this module.
    from upload_data import collect_data_uploads

    from common import ALL_CHIPS, published_collections

    published = published_collections(root / config["publish_dir"])
    ids = set(published)
    if (root / config["publish_dir"] / ALL_CHIPS / "collection.json").is_file():
        ids.add(ALL_CHIPS)  # its staged table and tiles, when staging/chips/ has them
    if only is not None:
        ids &= only
    if not ids:
        return {}
    pending: dict[str, int] = {}
    _, prefix = split_s3_uri(config["write_prefix"])
    _prefetch(index, (
        f"{prefix}/{published[d].parent.parent.name}/{d}/items.parquet" if prefix
        else f"{published[d].parent.parent.name}/{d}/items.parquet"
        for d in ids - {ALL_CHIPS} if not (data_root(config, root) / d).is_dir()))
    for dataset_id in sorted(ids - {ALL_CHIPS}):
        # Staging pruned after upload, or never here: the bucket must hold its mirror.
        if not (data_root(config, root) / dataset_id).is_dir():
            rel = f"{published[dataset_id].parent.parent.name}/{dataset_id}/items.parquet"
            key = f"{prefix}/{rel}" if prefix else rel
            if key not in index:
                pending[dataset_id] = 1
    staged = collect_data_uploads(config, root, only=ids)
    _prefetch(index, (u.key for u in staged))
    workers = worker_count(config, "hash_workers", DEFAULT_HASH_WORKERS)
    for upload in changed_uploads(staged, index, workers):
        dataset_id = upload.local.relative_to(data_root(config, root)).parts[0]
        pending[dataset_id] = pending.get(dataset_id, 0) + 1
    return pending


def pending_advice(dataset_id: str) -> str:
    """What to do about a collection's staged data that is not in the bucket.

    A dataset's staging is its latest build. ``staging/chips/`` may instead be an older
    table left behind, so uploading it could replace a newer published one.
    """
    from common import ALL_CHIPS

    if dataset_id == ALL_CHIPS:
        return (f"staging/{ALL_CHIPS}/ differs from the bucket: upload it with upload_data.py "
                f"--only {ALL_CHIPS} only if it is the newer table, else remove it")
    return f"upload_data.py --only {dataset_id}"


def collections_to_check(
    uploads: list[Upload],
    listing: dict[str, tuple[int, str]],
    config: dict[str, str],
    root: Path = ROOT,
) -> set[str] | None:
    """The collections whose data must be in the bucket before this publish; None for all.

    A collection whose published files all match the bucket puts nothing new live,
    so a rebuild staging beside it does not hold up the others. The root files are
    the exception: catalogize measures every collection's row in the root README tables
    from its staging, so when any root file changes, every collection is checked.
    Compared against the bucket listing, not the upload list, so --force (which
    re-uploads everything) checks the same collections as a normal publish.
    """
    from common import ALL_CHIPS

    base = root / config["publish_dir"]
    parts = [u.local.relative_to(base).parts for u in uploads if not is_unchanged(u, listing)]
    if any(len(p) == 1 for p in parts):
        return None
    # <source>/<id>/...; a group's own files (<source>/catalog.json) measure nothing.
    # chips/...: the all-chips collection, whose staged table and tiles it describes.
    ids = {p[1] for p in parts if len(p) >= 3 and p[0] != ALL_CHIPS}
    return ids | ({ALL_CHIPS} if any(p[0] == ALL_CHIPS for p in parts) else set())


def split_pending(
    uploads: list[Upload],
    listing: dict[str, tuple[int, str]],
    config: dict[str, str],
    root: Path = ROOT,
    *,
    only: set[str] | None = None,
) -> tuple[dict[str, int], dict[str, int]]:
    """Pending data as (blocking this publish, in collections this publish leaves alone).

    With ``only``, the listing covers those datasets alone, so no other is checked.
    """
    pending = pending_data(config, listing, root, only=only)
    only = collections_to_check(uploads, listing, config, root)
    if only is None:
        return pending, {}
    blocking = {k: v for k, v in pending.items() if k in only}
    return blocking, {k: v for k, v in pending.items() if k not in only}


def data_root(config: dict[str, str], root: Path = ROOT) -> Path:
    """The staged data directory (``data_dir``), as upload_data.py walks it."""
    from upload_data import data_root as upload_data_root

    return upload_data_root(config, root)


def check_data(
    uploads: list[Upload],
    index: dict[str, tuple[int, str]],
    config: dict[str, str],
    only: set[str] | None,
    force: bool,
    root: Path = ROOT,
    *,
    dry_run: bool = False,
) -> int:
    """The checks that decide whether a publish may go ahead; 0 when it may, else 1.

    A publish that links data the bucket lacks puts broken links live, so this runs on a
    dry run too: it reports the same refusals ``--confirm`` would. ``index`` is the
    bucket index, and ``force`` (which skipped it) reads the bucket here. A dry run that
    cannot read the bucket says so and goes on, as it always has.
    """
    # The data check needs the bucket's answers even when --force skipped them for the diff.
    bucket, _ = split_s3_uri(config["write_prefix"])
    listing = head_index(bucket, config, [u.key for u in uploads]) if force else index
    if not listing and dry_run:
        print("\nthe bucket could not be read, so the data checks were skipped")
        return 0
    if not listing:
        print("cannot read the bucket, so cannot confirm the data is uploaded; not publishing",
              file=sys.stderr)
        return 1
    try:
        return _data_checks(uploads, listing, config, only, root)
    except BucketUnreadable as exc:
        if dry_run:
            print(f"\nthe bucket could not be read ({exc}), so the data checks were skipped")
            return 0
        print(f"cannot read the bucket ({exc}), so cannot confirm the data is uploaded; "
              "not publishing", file=sys.stderr)
        return 1


def _data_checks(
    uploads: list[Upload],
    listing,
    config: dict[str, str],
    only: set[str] | None,
    root: Path,
) -> int:
    """The checks of ``check_data`` once the bucket is readable."""
    missing = missing_data(uploads, listing, config, root)
    if missing:
        print("\nnot publishing: these collections (or the root) link data that is neither "
              "staged nor at its new bucket key; copy or upload the data first:", file=sys.stderr)
        for dataset_id, hrefs in sorted(missing.items()):
            shown = ", ".join(hrefs[:5]) + (f" and {len(hrefs) - 5} more" if len(hrefs) > 5 else "")
            print(f"  {dataset_id}: {shown}", file=sys.stderr)
        return 1
    stale = stale_chips_sizes(listing, config, root)
    if stale:
        print("\nnot publishing: catalog/chips/collection.json describes other files than the "
              "bucket's; stage the published table and tiles in staging/chips/ and run "
              "tools/chips_collection.py, then commit:", file=sys.stderr)
        for line in stale:
            print(f"  {line}", file=sys.stderr)
        return 1
    pending, unchanged_pending = split_pending(uploads, listing, config, root, only=only)
    if pending and collections_to_check(uploads, listing, config, root) is None:
        print("\na root file changed, and the root README tables are measured from staging, so every "
              "collection's data is checked", file=sys.stderr)
    if unchanged_pending:
        print("\nnot checked (this publish leaves their catalog as it is), data not all in the "
              "bucket:", file=sys.stderr)
        for dataset_id, count in sorted(unchanged_pending.items()):
            print(f"  {dataset_id}: {count} file(s)", file=sys.stderr)
    if pending:
        print("\nnot publishing: these collections' data is not all uploaded yet:",
              file=sys.stderr)
        for dataset_id, count in sorted(pending.items()):
            print(f"  {dataset_id}: {count} file(s)  ({pending_advice(dataset_id)})",
                  file=sys.stderr)
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sync the published directory to object storage, 1:1.",
        epilog="Dry run by default (it runs the checks --confirm would, and exits 1 when they refuse). Never deletes.",
    )
    parser.add_argument(
        "--confirm", action="store_true", help="actually upload"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="re-upload everything; skip the comparison with the bucket for the diff (the data checks still read it)",
    )
    parser.add_argument(
        "--only",
        action="append",
        metavar="DATASET",
        help="publish only this dataset's folder and its source group's files, reading only "
             "them (repeatable; root files only when the group is new); 'chips' publishes the "
             "all-chips collection's folder",
    )
    args = parser.parse_args()
    only = set(args.only) if args.only else None

    with compared():
        return run(args, only)


def run(args: argparse.Namespace, only: set[str] | None, root: Path = ROOT) -> int:
    config = load_config()
    hash_workers = worker_count(config, "hash_workers", DEFAULT_HASH_WORKERS)
    upload_workers = worker_count(config, "upload_workers", MAX_UPLOAD_WORKERS)

    bucket, prefix = split_s3_uri(config["write_prefix"])
    uploads = collect_uploads(config, root, only=only)
    if not uploads:
        print(f"nothing under {config['publish_dir']}/ to publish",
              file=sys.stderr)
        return 1

    index = {} if args.force else head_index(bucket, config, [u.key for u in uploads])
    try:
        uploads, why = plan_root_files(uploads, only, index, config, root)
        if why:
            print(why)
        changed = uploads if args.force else changed_uploads(uploads, index, hash_workers)
    except BucketUnreadable as exc:
        print(f"note: could not read s3://{bucket} ({exc});")
        print("      treating every file as changed")
        index, changed = {}, uploads

    print(f"publish_dir: {config['publish_dir']}/")
    print(f"target:      s3://{bucket}/{prefix}")
    print(f"aws profile: {config.get('profile') or '(default session)'}")
    print(f"{len(uploads)} file(s) published, {len(changed)} to upload")
    print("this never deletes; removing a file here does not unpublish it")

    if not args.confirm:
        for upload in changed[:20]:
            print(f"  would upload  {upload.key}")
        if len(changed) > 20:
            print(f"  ... and {len(changed) - 20} more")
        if changed and check_data(uploads, index, config, only, args.force, root, dry_run=True):
            print("\ndry run. --confirm would not publish.", file=sys.stderr)
            return 1
        print("\ndry run. re-run with --confirm to upload.")
        return 0

    if not changed:
        print("nothing to upload")
        return 0

    if check_data(uploads, index, config, only, args.force, root):
        return 1

    # A dry run tolerates a broken session, but an upload cannot. Report the
    # reason here instead of raising a traceback out of the pool.
    try:
        session = aws_session(config)
    except ImportError:
        sys.exit("boto3 is required to upload. Run: pip install boto3")
    except Exception as exc:  # noqa: BLE001 - stop before any upload
        sys.exit(f"cannot build an AWS session: {exc}")

    failed = upload_all(session, bucket, changed, config.get("endpoint_url"), upload_workers)
    if failed:
        print(f"\n{len(failed)} of {len(changed)} file(s) failed:",
              file=sys.stderr)
        for key in sorted(failed):
            print(f"  {key}", file=sys.stderr)
        return 1
    print(f"\nuploaded {len(changed)} file(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
