#!/usr/bin/env python3
"""Build the chips table: every chip of every published dataset, with its splits.

    uv run python tools/chips_table.py                    # frozen splits from the published table
    uv run python tools/chips_table.py --staged pt_2021   # read pt_2021's chips from staging/

A wrapper over ``ftwd chips-table`` (``ftw_dataset_tools.api.chips_table``, which owns the
columns, the split schemes, the refusals and ``LICENSES``) with this catalog's inputs:
the root ``catalog/catalog.json``, data files served from ``PUBLIC_BASE``, and each
``--staged`` id read from ``staging/<id>`` as an ftwd ``--local`` directory. A staged id
not published yet goes in the group its recipe's ``source_via`` names. ftwd takes only
the collections in the root's groups as datasets, so the all-chips collection
(``catalog/chips/``, which holds this table and which the root links directly) is not one.

ftwd's table has the land cover. The climate, field-statistic, cluster and subset columns are
added to its output by ``tools/chips_columns.py`` (``--climate``, ``--field-stats``,
``--clusters``, carried from ``--previous`` where a chip has no sidecar row; README,
"Subsets").

Writes ``work/chips.parquet`` (``--out`` to change), so a dataset's upload never publishes
it; the previous table is read from the all-chips collection. Copy it to ``staging/chips/``
and upload it on its own (README, "Chips collection").
"""
from __future__ import annotations

import argparse
import sys

import duckdb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from catalog_stats import published_datasets  # noqa: E402
from chips_columns import ColumnsError, add_chip_columns  # noqa: E402
from common import (  # noqa: E402
    ALL_CHIPS,
    CATALOG,
    PUBLIC_BASE,
    ROOT,
    STAGING,
    LayoutError,
    recipe_group,
)
from ftw_dataset_tools.api.chips_table import (  # noqa: E402
    TABLE_NAME,
    ChipsTableError,
    build_chips_table,
    read_drop_chips,
    resolve_inputs,
)

__all__ = ["TABLE_NAME", "main", "staged_inputs"]


# Until the all-chips collection's data is first uploaded to chips/, the published table
# and tiles are not there: the one-time seeding step in README, "Chips collection".
SEED_HINT = ("if the published table is not at chips/ yet, seed the all-chips collection "
             "first (README, \"Chips collection\", one-time migration)")


def with_seed_hint(err: Exception, url: str) -> str:
    """``err``, with the seeding hint when it is a not-found for the published ``url``."""
    text = str(err)
    not_found = "404" in text or "not found" in text.lower()
    return f"{text}; {SEED_HINT}" if not_found and url in text else text


def staged_inputs(staged: list[str], *, catalog: Path = CATALOG, staging: Path = STAGING,
                  root: Path = ROOT) -> tuple[list[Path], dict[str, str]]:
    """ftwd's ``local_dirs`` and ``groups`` for the staged ids: a group only for the
    ids the catalog doesn't publish yet (ftwd takes a published one's group from it)."""
    published = {relpath.rpartition("/")[2] for relpath in published_datasets(catalog / "catalog.json")}
    local_dirs = [staging / dataset_id for dataset_id in staged]
    groups = {dataset_id: recipe_group(dataset_id, root)
              for dataset_id in staged if dataset_id not in published}
    return local_dirs, groups


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--staged", nargs="*", default=[],
                        help="dataset ids to read from staging/ instead of the bucket")
    parser.add_argument("--previous", default=f"{PUBLIC_BASE}/{ALL_CHIPS}/{TABLE_NAME}",
                        help="the table to carry frozen splits from (default: the published one)")
    parser.add_argument("--drop", nargs="*", default=[],
                        help="datasets whose frozen splits may be lost: left out entirely, or "
                             "chips a rebuild no longer has")
    parser.add_argument("--drop-chips", type=Path, default=None,
                        help="CSV (dataset, id) of chips that may go with their frozen splits, "
                             "e.g. the dropped.csv files of tools/add_chips.py, concatenated")
    parser.add_argument("--land-cover", type=Path, default=None,
                        help="output of ftwd chips-land-cover: its landcover_* columns win over "
                             "those carried from --previous (README, \"Land cover\")")
    parser.add_argument("--climate", type=Path, default=None,
                        help="output of ftwd chips-climate, joined on id; its rows win over those "
                             "carried from --previous (README, \"Subsets\")")
    parser.add_argument("--field-stats", type=Path, default=None,
                        help="output of ftwd chips-field-stats, joined on (dataset, id); its rows "
                             "win over those carried from --previous")
    parser.add_argument("--clusters", type=Path, default=None,
                        help="output of ftwd chips-clusters, joined on (dataset, id): aef_cluster, "
                             "the strata of subset_diversity_open_rank; its rows win over those "
                             "carried from --previous")
    parser.add_argument("--allow-missing", action="store_true",
                        help="write null climate and field statistics, and no subset ranks, for "
                             "chips that have neither a sidecar row nor a carried value (the "
                             "table the sidecars are computed from); otherwise they are an error")
    parser.add_argument("--out", type=Path, default=ROOT / "work" / TABLE_NAME)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args(argv)
    try:
        drop_chips = read_drop_chips(args.drop_chips) if args.drop_chips else None
        local_dirs, groups = staged_inputs(sorted(set(args.staged)))
        inputs = resolve_inputs(CATALOG / "catalog.json", PUBLIC_BASE, local_dirs, groups)
        rows = build_chips_table(inputs, args.out, args.previous, drop=args.drop,
                                 workers=args.workers, drop_chips=drop_chips,
                                 land_cover=args.land_cover)
        missing = add_chip_columns(args.out, args.previous, climate=args.climate,
                                   field_stats=args.field_stats, clusters=args.clusters,
                                   allow_missing=args.allow_missing)
    except (ChipsTableError, ColumnsError, LayoutError, OSError, duckdb.Error) as err:
        sys.exit(f"chips table: {with_seed_hint(err, args.previous)}")
    print(f"wrote {args.out}: {rows:,} chips from {len(inputs)} datasets")
    if missing["no_climate"] or missing["no_field_stats"]:
        print(f"warning: {missing['no_climate']:,} chips have no climate zone and "
              f"{missing['no_field_stats']:,} no field statistics, so the subset columns are null: "
              "compute the sidecars from this table and build again (README, \"Subsets\")")
    if missing.get("open_no_cluster"):
        print(f"warning: {missing['open_no_cluster']:,} openly licensed chips have no AlphaEarth "
              "cluster and are ranked last in subset_diversity_open_rank; chips without an "
              "AlphaEarth tile are expected, but chips added since the clusters were made are "
              "not: rerun chips-embeddings and chips-clusters (README, \"Subsets\")")
    if not missing.get("with_clusters", 1):
        print("warning: no chip has an AlphaEarth cluster, so aef_cluster and "
              "subset_diversity_open_rank are null: compute them from this table (ftwd "
              "chips-embeddings, chips-clusters) and build again with --clusters "
              "(README, \"Subsets\")")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
