#!/usr/bin/env python3
"""Upload staged data files to the same bucket prefix the catalog publishes to.

``tools/publish.py`` walks ``publish_dir`` and nothing else. That boundary is
the publish contract and this script does not widen it. GeoParquet partitions
and PMTiles archives are too large for git, so they live outside ``catalog/``
and never reach the bucket. This script carries them there.

Every rule the two scripts share comes from ``publish.py``. This file imports
the content types, the change detection, the AWS session,
and the upload pool. It adds one thing, a second walk root.

    python3 tools/upload_data.py            # dry run: what would change
    python3 tools/upload_data.py --confirm  # upload; needs AWS credentials
    python3 tools/upload_data.py --confirm --force   # re-upload everything

``data_dir`` in ``catalog.publish.yaml`` names the staging directory that
holds the data; without it this script exits with a message.

Two gates decide what uploads. The path gate admits only files under
``data_dir``. The extension gate admits only the suffixes in
PUBLISHABLE_SUFFIXES. Both apply. A third rule then removes anything git
already owns: when the same relative path exists under ``publish_dir``, the
git-tracked copy always wins and the staged one is skipped rather than
uploaded over it (``git_owned``). It never deletes, exactly as ``publish.py``
never deletes.

``is_unchanged`` compares a multipart object by recomputing its compound ETag
from the local file, so a staged file of the same size but other bytes is
uploaded. That reads every same-size file once. Use ``--force`` to re-upload
everything without asking the bucket.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from publish import (  # noqa: E402
    ROOT,
    Upload,
    aws_session,
    content_type_for,
    is_publishable,
    DEFAULT_HASH_WORKERS,
    MAX_UPLOAD_WORKERS,
    changed_uploads,
    load_config,
    head_index,
    split_s3_uri,
    upload_all,
    worker_count,
)
from common import ALL_CHIPS, dataset_relpath  # noqa: E402

# The suffixes that may reach the bucket. This is an allow-list, and it names
# what may pass rather than what may not. A staging tree grows new scratch
# files over time. An allow-list stays correct when it does, and a deny-list
# does not. One catalog staged 45 GB of GeoJSON that tippecanoe reads and
# nobody should download. An allow-list keeps that 45 GB out with no edit.
#
# .json is here because ftwd stages STAC item trees and sub-catalogs
# (chips/<square>/<item>/<item>.json, chips/<square>/catalog.json) as data,
# not as git-owned catalog metadata. .yaml, .md, .geojsonseq and .txt stay
# barred: resolved configs, run summaries, tippecanoe scratch and notes are
# not publishable data.
PUBLISHABLE_SUFFIXES = {
    ".parquet",
    ".pmtiles",
    ".tif",
    ".tiff",
    ".json",
    # Chip previews. Without these the item JSON advertises a thumbnail the
    # browser then 404s on, which is what every chip card showed until now.
    # .webp is admitted ahead of ftwd emitting it, so the switch needs no edit here.
    ".jpg",
    ".jpeg",
    ".webp",
}


def data_root(config: dict[str, str], root: Path = ROOT) -> Path:
    """The staging directory this script walks.

    Reads the optional ``data_dir`` key. A relative value resolves against the
    repository root. Exits with a message when the key is absent or when the
    directory does not exist.
    """
    configured = config.get("data_dir", "")
    if not configured:
        sys.exit(
            "catalog.publish.yaml sets no data_dir, so there is nothing to "
            "upload.\nSet data_dir to the directory that holds your data "
            "files."
        )
    base = Path(configured)
    if not base.is_absolute():
        base = root / base
    base = base.resolve()
    if not base.is_dir():
        sys.exit(f"data_dir does not exist: {base}")
    return base


def is_data_publishable(rel: Path) -> bool:
    """True for a staged file that both gates admit.

    The path gate runs in ``collect_data_uploads``. This is the second gate.
    It applies the dotfile rule of ``publish.py`` and then the suffix
    allow-list.
    """
    return is_publishable(rel) and rel.suffix.lower() in PUBLISHABLE_SUFFIXES


def is_staged_style(rel: Path) -> bool:
    """True for a ``<id>/styles/*`` file in staging.

    Styles are git-owned only: ``catalogize.py`` copies the ones the collection
    references into ``catalog/`` and deletes the rest. A staged style it left
    out (v1's ``split.json``, which ftwd never deletes) has no catalog copy to
    shadow it under ``git_owned``, so without this rule it would be uploaded,
    and ``prune_bucket.py`` would keep it.
    """
    return len(rel.parts) > 2 and rel.parts[1] == "styles"


def is_staged_subcatalog(rel: Path) -> bool:
    """True for a ``<id>/chips/<square>/catalog.json`` file in staging.

    Chip sub-catalogs are git-owned only: ``catalogize.py`` copies the ones the
    staged collection links into ``catalog/`` and deletes the rest. A staged one
    it left out (a square an earlier build had, which ftwd never deletes, or one a
    backfill fetched back) has no catalog copy to shadow it under ``git_owned``,
    so without this rule it would be uploaded, and ``prune_bucket.py`` would keep it.
    ``collect_data_uploads`` checks it after ``git_owned``, so a linked one is still
    reported as skipped.
    """
    return len(rel.parts) == 4 and rel.parts[1] == "chips" and rel.parts[3] == "catalog.json"


def is_uploadable(rel: Path) -> bool:
    """True for a ``staging``-relative ``<id>/...`` file this script would consider uploading.

    Both gates of ``is_data_publishable``, minus the git-owned-only styles; the
    ``git_owned`` check still runs after. ``backfill.check_staging`` uses this
    too, so the two never disagree on what staging would publish.
    """
    return is_data_publishable(rel) and not is_staged_style(rel)


def published_rel(rel: Path, places: dict[str, str], root: Path, config: dict[str, str]) -> Path:
    """``staging``-relative ``<id>/...`` as its published ``<source>/<id>/...``.

    ``staging/<id>/`` is flat; ``catalog/`` and the bucket group each dataset
    under its harmonized source (``common.dataset_relpath``). ``places``
    caches the lookup per dataset id. A file directly under ``data_dir`` is
    not inside any dataset and keeps its path, and so does the all-chips collection
    (``staging/chips/`` is published at ``chips/``, in no source group).
    """
    if len(rel.parts) < 2 or rel.parts[0] == ALL_CHIPS:
        return rel
    dataset_id = rel.parts[0]
    if dataset_id not in places:
        places[dataset_id] = dataset_relpath(
            dataset_id, catalog=root / config["publish_dir"], root=root
        )
    return Path(places[dataset_id], *rel.parts[1:])


def git_owned(rel: Path, root: Path, config: dict[str, str]) -> bool:
    """True when the git-owned catalog already has this relative path.

    ``catalog/`` always wins: a STAC item tree or sub-catalog that ftwd
    regenerated in staging is skipped here, not uploaded over the tracked
    file at the same path under ``publish_dir``.
    """
    return (root / config["publish_dir"] / rel).exists()


def collect_data_uploads(
    config: dict[str, str],
    root: Path = ROOT,
    *,
    skipped: list[Path] | None = None,
    only: set[str] | None = None,
) -> list[Upload]:
    """Every staged data file that would be uploaded, in sorted order.

    ``only`` restricts the walk to the named dataset directories directly
    under ``data_dir`` (``{"at_2024"}`` uploads ``staging/at_2024/**`` alone), so one
    dataset can be published while another is still being built.
    ``staging/chips/`` (the all-chips collection's table and tiles) uploads only when
    ``only`` names it (``--only chips``), and nothing directly under ``data_dir`` ever does.

    The walk is rooted at ``data_dir`` and nothing else. Keys go under the
    same ``write_prefix`` the catalog publishes to, at the dataset's
    published ``<source>/<id>/`` (``published_rel``), so the data sits beside
    the metadata that describes it. A staged file whose published path is
    already git-owned (see ``git_owned``) is skipped rather than uploaded;
    pass ``skipped`` to collect the published relative paths that were.
    """
    _, prefix = split_s3_uri(config["write_prefix"])
    base = data_root(config, root)
    uploads = []
    places: dict[str, str] = {}
    for path in sorted(base.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(base)
        if only is not None and (not rel.parts or rel.parts[0] not in only):
            continue
        # Nothing directly under data_dir has a place in the bucket.
        if len(rel.parts) == 1:
            continue
        # The all-chips collection's table and tiles are shared by every dataset: upload
        # them only when --only names it, never as a side effect of a dataset's upload.
        if only is None and rel.parts[0] == ALL_CHIPS:
            continue
        if not is_uploadable(rel):
            continue
        staged_subcatalog = is_staged_subcatalog(rel)
        rel = published_rel(rel, places, root, config)
        if git_owned(rel, root, config):
            if skipped is not None:
                skipped.append(rel)
            continue
        if staged_subcatalog:  # one catalogize left out: the collection doesn't link it
            continue
        key = f"{prefix}/{rel.as_posix()}" if prefix else rel.as_posix()
        uploads.append(Upload(path, key, content_type_for(path, rel=rel)))
    return uploads


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Upload staged data files to the catalog's bucket prefix.",
        epilog="Dry run by default. Never deletes.",
    )
    parser.add_argument(
        "--confirm", action="store_true", help="actually upload"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="re-upload everything; skip the comparison with the bucket",
    )
    parser.add_argument(
        "--only",
        action="append",
        metavar="DATASET",
        help="upload only this dataset directory under data_dir (repeatable); "
             "'chips' uploads the all-chips collection's table and tiles",
    )
    args = parser.parse_args()

    config = load_config()
    base = data_root(config)

    bucket, prefix = split_s3_uri(config["write_prefix"])
    skipped: list[Path] = []
    only = set(args.only) if args.only else None
    uploads = collect_data_uploads(config, skipped=skipped, only=only)
    if skipped:
        print(f"{len(skipped)} staged file(s) skipped because catalog/ owns them")
    if not uploads:
        print(f"nothing under {base}/ to upload", file=sys.stderr)
        return 1

    index = {} if args.force else head_index(bucket, config, [u.key for u in uploads])
    if not args.force and not index and args.confirm:
        print("cannot read the bucket, so cannot tell what is uploaded; not uploading",
              file=sys.stderr)
        return 1
    changed = uploads if args.force else changed_uploads(
        uploads, index, worker_count(config, "hash_workers", DEFAULT_HASH_WORKERS))

    print(f"data_dir:    {base}/")
    print(f"target:      s3://{bucket}/{prefix}")
    print(f"aws profile: {config.get('profile') or '(default session)'}")
    print(f"suffixes:    {', '.join(sorted(PUBLISHABLE_SUFFIXES))}")
    print(f"{len(uploads)} file(s) staged, {len(changed)} to upload")
    print("this never deletes; removing a file here does not unpublish it")

    if not args.confirm:
        for upload in changed[:20]:
            print(f"  would upload  {upload.key}")
        if len(changed) > 20:
            print(f"  ... and {len(changed) - 20} more")
        print("\ndry run. re-run with --confirm to upload.")
        return 0

    if not changed:
        print("nothing to upload")
        return 0

    # A dry run tolerates a broken session, but an upload cannot. Report the
    # reason here instead of raising a traceback out of the pool.
    try:
        session = aws_session(config)
    except ImportError:
        sys.exit("boto3 is required to upload. Run: pip install boto3")
    except Exception as exc:  # noqa: BLE001 - stop before any upload
        sys.exit(f"cannot build an AWS session: {exc}")

    failed = upload_all(session, bucket, changed, config.get("endpoint_url"),
                        worker_count(config, "upload_workers", MAX_UPLOAD_WORKERS))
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
