"""The chips table's climate, field-statistics and subset columns, added to a built table.

``ftwd chips-table`` writes the table with the land cover; the three sidecars that came
later are joined here, on its output (``tools/chips_table.py`` calls ``add_chip_columns``):

- ``chips-climate`` file, by ``id``: ``climate_zone``, ``climate_zone_code``, ``climate_zone_name``;
- ``chips-field-stats`` file, by (``dataset``, ``id``): the ``field_count`` and ``field_area_*``
  columns, with the histogram's bin edges in the file metadata (``ftw:field_area_hist_edges_ha``,
  kept on the output);
- ``chips-clusters`` file, by (``dataset``, ``id``): ``aef_cluster``, one row per embedded
  round-1 location. The other rows of a location (its repeat years, in the same split) get its
  cluster here, so every chip of a location has the same one;
- ``continent`` and the seven ``subset_*_rank`` columns (the last is the diversity rank,
  ``subset_diversity_open_rank``), computed here on the joined table by ftwd's ``chip_subsets``
  (they depend on the whole table, so they are never carried).

A row of a sidecar wins over the value carried from the previous table. A chip with neither
is an error (``allow_missing`` writes null and skips the ranks, for the table the sidecars are
computed from). Clusters are the exception: a chip may have none (no AlphaEarth tile, or a
chip added since the clusters were made), and a table without any gets null ``aef_cluster``
and diversity rank. Nothing here reads the network except a ``previous`` URL.
"""
from __future__ import annotations

import json
from collections.abc import Collection
from pathlib import Path

import duckdb
import geoparquet_io as gpio
from ftw_dataset_tools.api.chip_subsets import (
    CLUSTER_COLUMN,
    CONTINENT_COLUMN,
    DIVERSITY_COLUMN,
    OPEN_LICENSES,
    RANK_COLUMNS,
    ChipSubsetsError,
    chip_subsets,
)
from ftw_dataset_tools.api.chips_climate import VALUE_COLUMNS as CLIMATE_COLUMNS
from ftw_dataset_tools.api.chips_field_stats import (
    HIST_METADATA_KEY,
    VALUE_COLUMNS as FIELD_STAT_COLUMNS,
)
from ftw_dataset_tools.api.geo import sql_path

__all__ = [
    "CLIMATE_COLUMNS",
    "FIELD_STAT_COLUMNS",
    "NEW_COLUMNS",
    "SUBSET_COLUMNS",
    "ColumnsError",
    "add_chip_columns",
]

HIST_KEY = HIST_METADATA_KEY.decode()
HIST_COLUMN = "field_area_hist_ha"
SUBSET_COLUMNS = (CONTINENT_COLUMN, *RANK_COLUMNS, DIVERSITY_COLUMN)
NEW_COLUMNS = (*CLIMATE_COLUMNS, *FIELD_STAT_COLUMNS, CLUSTER_COLUMN, *SUBSET_COLUMNS)
# DuckDB types, matching the sidecars' (ftwd's schemas) and the ranks' INTEGER.
TYPES = {
    "climate_zone": "VARCHAR",
    "climate_zone_code": "TINYINT",
    "climate_zone_name": "VARCHAR",
    "field_count": "INTEGER",
    "field_coverage_pct": "UTINYINT",
    "field_area_mean_m2": "INTEGER",
    "field_area_p25_m2": "INTEGER",
    "field_area_median_m2": "INTEGER",
    "field_area_p75_m2": "INTEGER",
    HIST_COLUMN: "INTEGER[]",
    CLUSTER_COLUMN: "INTEGER",
    CONTINENT_COLUMN: "VARCHAR",
    **dict.fromkeys((*RANK_COLUMNS, DIVERSITY_COLUMN), "INTEGER"),
}


class ColumnsError(Exception):
    """A sidecar is unusable, edges disagree, or chips have no climate or field statistics."""


def _src(path: Path | str) -> str:
    return f"read_parquet('{sql_path(path)}')"


def _columns(con: duckdb.DuckDBPyConnection, path: Path | str) -> set[str]:
    return {row[0] for row in con.execute(f"DESCRIBE SELECT * FROM {_src(path)}").fetchall()}


def _edges(con: duckdb.DuckDBPyConnection, path: Path | str) -> str | None:
    """The histogram edges of a parquet file's metadata, as the JSON text it holds."""
    row = con.execute(
        f"SELECT value FROM parquet_kv_metadata('{sql_path(path)}') WHERE key = ?", [HIST_KEY]
    ).fetchone()
    return row[0].decode() if row else None


def _empty(view: str, keys: tuple[str, ...], values: tuple[str, ...]) -> str:
    """SQL for the view ``view`` with the columns of a sidecar and no rows."""
    select = ", ".join([*(f"NULL::VARCHAR AS {k}" for k in keys),
                        *(f"NULL::{TYPES[c]} AS {c}" for c in values)])
    return f"CREATE VIEW {view} AS SELECT {select} WHERE false"


def _sidecar(con, path, name: str, view: str, keys: tuple[str, ...], values: tuple[str, ...]):
    """View ``view`` over a sidecar file: its keys and values, one row per key."""
    try:
        have = _columns(con, path)
    except duckdb.Error as err:
        raise ColumnsError(f"can't read the {name} file {path}: {err}") from err
    missing = [c for c in (*keys, *values) if c not in have]
    if missing:
        raise ColumnsError(f"the {name} file {path} has no {', '.join(missing)}")
    cols = ", ".join(f'"{c}"' for c in (*keys, *values))
    con.execute(f"CREATE VIEW {view} AS SELECT {cols} FROM {_src(path)}")
    group = ", ".join(keys)
    dup = con.execute(
        f"SELECT {group} FROM {view} GROUP BY {group} HAVING count(*) > 1 LIMIT 1"
    ).fetchone()
    if dup:
        raise ColumnsError(f"the {name} file {path} has more than one row for {', '.join(dup)}")


def _previous(con, previous, keys: tuple[str, ...], values: tuple[str, ...], view: str,
              pcols: set[str]) -> tuple[str, ...]:
    """View ``view`` of ``previous``: its keys and those of ``values`` it has, one row per key
    (empty when it has none). Returns the values it has. A row carries a value, or a null
    that was computed (ocean, no fields)."""
    cols = tuple(c for c in values if c in pcols) if all(k in pcols for k in keys) else ()
    if not cols:
        con.execute(_empty(view, keys, values))
        return ()
    select = ", ".join([*keys, *(f"max({c}) AS {c}" for c in cols)])
    con.execute(
        f"CREATE VIEW {view} AS SELECT {select} FROM {_src(previous)} GROUP BY {', '.join(keys)}"
    )
    return cols


def _values(values: tuple[str, ...], carried: tuple[str, ...], side: str, prev: str) -> str:
    """Each value from the sidecar row (alias ``side``), else the previous table's (``prev``)."""
    out = []
    for c in values:
        old = f"{prev}.{c}" if c in carried else "NULL"
        out.append(f'CAST(CASE WHEN {side}.id IS NOT NULL THEN {side}."{c}" ELSE {old} END '
                   f"AS {TYPES[c]}) AS {c}")
    return ", ".join(out)


def _unique_edges(con, previous, field_stats, pcols) -> str | None:
    new = _edges(con, field_stats) if field_stats else None
    old = _edges(con, previous) if HIST_COLUMN in pcols else None
    if new and old and json.loads(new) != json.loads(old):
        raise ColumnsError(
            f"the histogram edges of the field statistics ({new}) differ from those of the "
            f"previous table ({old}): rebuild them with chips-field-stats, without --known"
        )
    if HIST_COLUMN in pcols and old is None:
        raise ColumnsError(f"the previous table {previous} has {HIST_COLUMN} but no {HIST_KEY} "
                           "metadata, so its bins are unknown: rebuild it with chips-field-stats")
    edges = new or old
    if field_stats and not new:
        raise ColumnsError(f"the field statistics file {field_stats} has no {HIST_KEY} metadata")
    return edges


def _cluster_views(con, clusters, previous, pcols) -> tuple[str, ...]:
    """Views ``side_clusters`` (the file, or empty) and ``prev_clusters`` (see ``_previous``)."""
    keys, values = ("dataset", "id"), (CLUSTER_COLUMN,)
    if clusters:
        _sidecar(con, clusters, "clusters", "side_clusters", keys, values)
    else:
        con.execute(_empty("side_clusters", keys, values))
    return _previous(con, previous, keys, values, "prev_clusters", pcols)


def _rank(con, allow_missing: bool) -> int:
    """Create ``subsets`` from ``sidecars``; returns the chips with a cluster.

    The diversity rank needs clusters: with none, it is null (and ``chip_subsets`` is given the
    table without the column, so it does not rank by hash alone under that name).
    """
    with_clusters = con.execute(f"SELECT count({CLUSTER_COLUMN}) FROM sidecars").fetchone()[0]
    if allow_missing:
        ranks = ", ".join(f"NULL::{TYPES[c]} AS {c}" for c in SUBSET_COLUMNS)
        con.execute(f"CREATE TABLE subsets AS SELECT dataset, id, {ranks} FROM sidecars")
        return with_clusters
    source = "sidecars"
    if not with_clusters:
        con.execute(f"CREATE VIEW sidecars_unclustered AS SELECT * EXCLUDE ({CLUSTER_COLUMN}) "
                    "FROM sidecars")
        source = "sidecars_unclustered"
    try:
        chip_subsets(con, source)
    except ChipSubsetsError as err:
        raise ColumnsError(str(err)) from err
    null_div = "" if with_clusters else f", NULL::INTEGER AS {DIVERSITY_COLUMN}"
    con.execute(f"CREATE TABLE subsets AS SELECT *{null_div} FROM chip_subsets")
    return with_clusters


def _check_found(con, table: str, flag: str, what: str, hint: str, allow: bool) -> int:
    row = con.execute(f"SELECT count(*), min(dataset || '/' || id) FROM {table} WHERE NOT {flag}").fetchone()
    missing, first = row
    if missing and not allow:
        raise ColumnsError(f"{missing:,} chips have no {what} (first: {first}); {hint}")
    return missing


def add_chip_columns(
    table: Path | str,
    previous: Path | str,
    out: Path | str | None = None,
    *,
    climate: Path | str | None = None,
    field_stats: Path | str | None = None,
    clusters: Path | str | None = None,
    allow_missing: bool = False,
    rebuilt: Collection[str] = (),
) -> dict[str, int]:
    """Add ``NEW_COLUMNS`` to the chips table ``table`` and write it to ``out`` (default:
    over ``table``). Returns the number of chips without climate, without field statistics,
    with a cluster, and openly licensed without one (when any has).

    The climate, field-statistic and cluster values come from the ``climate``, ``field_stats``
    and ``clusters`` sidecars, else from ``previous`` (a path or URL; columns it lacks are not
    carried); a location has one cluster: its sidecar row's, else the carried one, on all its rows
    (repeat years in the same split). The subset columns
    are always computed, on the joined table. A chip without climate or field
    statistics raises ``ColumnsError``; with ``allow_missing`` its values are null and the
    subset columns are null for every chip.

    Field statistics are never carried for the ``rebuilt`` datasets: a rebuild can change a
    chip's fields without changing its id, so theirs must come from ``field_stats``.
    """
    table, out = Path(table), Path(out or table)
    con = duckdb.connect(":memory:")
    try:
        con.execute("INSTALL spatial; LOAD spatial")
        if str(previous).startswith(("http://", "https://")):
            con.execute("INSTALL httpfs; LOAD httpfs")
        have = _columns(con, table)
        if clash := [c for c in NEW_COLUMNS if c in have]:
            raise ColumnsError(f"{table} already has {', '.join(clash)}")
        con.execute(f"""CREATE VIEW chips AS SELECT dataset, id, split_admin2_v1, license_category,
            admin0_iso3, background, landcover_crops_pct FROM {_src(table)}""")
        if climate:
            _sidecar(con, climate, "climate", "side_climate", ("id",), CLIMATE_COLUMNS)
        else:
            con.execute(_empty("side_climate", ("id",), CLIMATE_COLUMNS))
        if field_stats:
            _sidecar(con, field_stats, "field statistics", "side_fields",
                     ("dataset", "id"), FIELD_STAT_COLUMNS)
        else:
            con.execute(_empty("side_fields", ("dataset", "id"), FIELD_STAT_COLUMNS))
        try:
            pcols = _columns(con, previous)
        except duckdb.Error as err:
            raise ColumnsError(f"can't read the previous table {previous}: {err}") from err
        old_climate = _previous(con, previous, ("id",), CLIMATE_COLUMNS, "prev_climate", pcols)
        old_fields = _previous(con, previous, ("dataset", "id"), FIELD_STAT_COLUMNS,
                               "prev_fields", pcols)
        con.execute("CREATE TEMP TABLE rebuilt AS SELECT unnest(?::VARCHAR[]) AS dataset", [list(rebuilt)])
        for view, cols, probe in ((old_climate, "prev_climate", "climate_zone_code"),
                                  (old_fields, "prev_fields", "field_count")):
            if cols and probe in view and not con.execute(
                    f"SELECT count({probe}) FROM {cols}").fetchone()[0]:
                raise ColumnsError(f"the previous table {previous} has no {probe} values: it was "
                                   "built with --allow-missing, so it can't be carried forward")
        old_clusters = _cluster_views(con, clusters, previous, pcols)
        edges = _unique_edges(con, previous, field_stats, pcols)
        con.execute(f"""
            CREATE TABLE sidecars AS
            WITH j AS (SELECT c.dataset, c.id, c.split_admin2_v1, c.license_category, c.admin0_iso3,
                   c.background, c.landcover_crops_pct,
                   (sc.id IS NOT NULL OR pc.id IS NOT NULL) AS has_climate,
                   (sf.id IS NOT NULL OR pf.id IS NOT NULL) AS has_fields,
                   {_values(CLIMATE_COLUMNS, old_climate, 'sc', 'pc')},
                   {_values(FIELD_STAT_COLUMNS, old_fields, 'sf', 'pf')},
                   sk.{CLUSTER_COLUMN} AS side_cluster, sk.id IS NOT NULL AS has_side,
                   {'pk.' + CLUSTER_COLUMN if old_clusters else 'NULL'} AS prev_cluster
            FROM chips c
            LEFT JOIN side_climate sc ON sc.id = c.id
            LEFT JOIN prev_climate pc ON pc.id = c.id
            LEFT JOIN side_fields sf ON sf.dataset = c.dataset AND sf.id = c.id
            LEFT JOIN prev_fields pf ON pf.dataset = c.dataset AND pf.id = c.id
                AND pf.dataset NOT IN (SELECT dataset FROM rebuilt)
            LEFT JOIN side_clusters sk ON sk.dataset = c.dataset AND sk.id = c.id
            LEFT JOIN prev_clusters pk ON pk.dataset = c.dataset AND pk.id = c.id)
            SELECT * EXCLUDE (side_cluster, has_side, prev_cluster), CASE
                WHEN bool_or(has_side) OVER w THEN min(side_cluster) OVER w
                ELSE min(prev_cluster) OVER w END::INTEGER AS {CLUSTER_COLUMN}
            FROM j WINDOW w AS (PARTITION BY split_admin2_v1, id)
        """)
        no_climate = _check_found(
            con, "sidecars", "has_climate", "climate zone row",
            "run ftwd chips-climate on this table and pass the file as --climate", allow_missing)
        no_fields = _check_found(
            con, "sidecars", "has_fields", "field statistics row",
            "run ftwd chips-field-stats on this table and pass the file as --field-stats", allow_missing)
        with_clusters = _rank(con, bool(no_climate or no_fields))
        open_list = ", ".join(f"'{lic}'" for lic in OPEN_LICENSES)
        open_no_cluster = con.execute(
            f"SELECT count(*) FROM sidecars WHERE {CLUSTER_COLUMN} IS NULL "
            f"AND license_category IN ({open_list})").fetchone()[0] if with_clusters else 0
        new = ", ".join(f"n.{c}" for c in (*CLIMATE_COLUMNS, *FIELD_STAT_COLUMNS, CLUSTER_COLUMN))
        subset = ", ".join(f"u.{c}" for c in SUBSET_COLUMNS)
        quoted = edges.replace("'", "''") if edges else ""
        meta = f", KV_METADATA {{'{HIST_KEY}': '{quoted}'}}" if edges else ""
        joined = out.with_name(out.name + ".joined")
        tmp = out.with_name(out.name + ".tmp")
        con.execute(f"""COPY (
            SELECT t.*, {new}, {subset}
            FROM {_src(table)} t
            JOIN sidecars n USING (dataset, id) JOIN subsets u USING (dataset, id)
            ORDER BY t."group", t.dataset, t.id
        ) TO '{sql_path(joined)}' (FORMAT parquet{meta})""")
        total = con.execute(f"SELECT count(*) FROM {_src(table)}").fetchone()[0]
        written = con.execute(f"SELECT count(*) FROM {_src(joined)}").fetchone()[0]
        if written != total:
            raise ColumnsError(f"wrote {written:,} rows from {total:,} chips")
        gpio.read(str(joined)).write(str(tmp))
        tmp.replace(out)
        joined.unlink()
    except duckdb.Error as err:
        raise ColumnsError(f"can't add the columns to {table}: {err}") from err
    finally:
        con.close()
    return {"no_climate": no_climate, "no_field_stats": no_fields, "with_clusters": with_clusters,
            "open_no_cluster": open_no_cluster}
