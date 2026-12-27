#!/usr/bin/env python3
"""Build the two Spain 2025 inputs from the national and regional SIGPAC 2025 parcels.

    uv run python tools/merge_es_2025.py [work_dir]            # download, merge, write
    uv run python tools/merge_es_2025.py [work_dir] --stats    # print the overlap numbers only

``work_dir`` defaults to ``work/`` in the repository, where the recipes
``datasets/es_2025.yaml`` and ``datasets/es_po_2025.yaml`` read their inputs.
Spain 2025 is split in two by province:

- ``es_2025.parquet`` (dataset ``es_2025``, wall-to-wall, CC-BY-4.0): national parcels
  plus regional SIGPAC gap parcels in the regions listed in ``REGIONS`` (currently País
  Vasco, ``es_pv``), excluding ``DROPPED_PROVINCES``.
- ``es_po_2025.parquet`` (dataset ``es_po_2025``, presence-only masks): national
  parcels in every other non-dropped province, where no regional SIGPAC gap parcels are
  merged. Undeclared land there is not labelled, so it is unknown, not background.

Galicia and Cantabria (``DROPPED_PROVINCES``) are in neither dataset. Their national
parcels are mostly pasture (86% of Galicia's labelled area) and most of their chips are
under 20% labelled field (Galicia 67%, Cantabria 53%), so they add little even as
presence-only labels (2026-11 review of es_po_2025).

The national edition (``es``, farmers' declarations, 385 crop codes) covers all of
Spain but only declared land. The País Vasco regional edition (``es_pv``: SIGPAC land
use, ~20 classes) covers every parcel there, where the national edition alone leaves
about a quarter of the farmland unlabelled. The union keeps every national parcel in
the merged regions and adds a regional parcel only where
the national edition has nothing: less than ``OVERLAP_MAX`` of the regional parcel's
area overlaps any national parcel, whatever its class, and the parcel is at least
``MIN_GAP_M2`` (smaller gap parcels are garden plots and edge slivers, not visible
fields at 10 m). Whole parcels are added or skipped, never cut.

Provinces outside ``REGIONS`` get no gap parcels: in Andalucía, Castilla y León and
Galicia they include strips along roads, canals and railways, patches in scrub, and in
Galicia mostly micro-plots and overgrown plots under tree cover (2026-11 visual review);
Cantabria's gap parcels looked right, but its SIGPAC data is not CC-BY; and the
remaining autonomous communities have no merged regional SIGPAC file yet, leaving
undeclared orchards, vineyards and fallow unlabelled (~14% of candidate background
chips rejected for undeclared fields). Every non-dropped province without merged
regional gap parcels therefore goes to the presence-only dataset ``es_po_2025``, while
Galicia and Cantabria stay dropped.

Columns of both outputs:

- ``id``: unique. ``es:<national id>``, or ``<region>:<row in the regional file>``
  because regional ids repeat (es_pv reuses one id for up to 143 parcels).
- ``source_id``: the id in the source file.
- ``ftw:source``: ``es`` or the regional collection id.
- ``crop:code``, ``crop:name``, ``hcat:code``, ``hcat:name_en``: national crop type,
  with the source's own crop name; NULL on regional parcels.
- ``landuse:code``, ``landuse:name_en``: SIGPAC land use. On regional parcels, their
  own; on national parcels that overlap a País Vasco parcel, the land use
  of the regional parcel they overlap most (a few of these lie just across the border,
  in es_po_2025); NULL elsewhere. National parcels on both sides of the split take part
  in the overlap test, so a regional parcel over one is never added as a gap.
- ``admin_province_code``, ``metrics:area``, ``irrigation_system`` where the source has
  them.
- ``ftw:class``: the value the class filter reads (``es_merged_filter.yaml`` in ftwd).
  ``es:<crop code>`` for national parcels, except permanent and young pasture
  (62, 63) in the Atlantic provinces, which is ``es:<code>:atlantic`` (field there,
  background elsewhere; see docs/grassland-review.md in ftwd). ``<region>:<land use>``
  for regional parcels.

Geometry is written in lon/lat (the national edition's ETRS89, within a metre of
WGS 84) with a ``bbox`` covering column.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

import duckdb

HARMONIZED = "https://data.source.coop/ftw/harmonized-field-data"
YEAR = 2025
NATIONAL = "es"
# Regional collection -> the ftwd class filter its land-use codes follow.
REGIONS = {
    "es_pv": "es_uso_north_filter.yaml",
}
# Regional collection -> INE two-digit province codes it covers wall-to-wall.
# Only provinces covered by the merged ``--regions`` enter ``es_2025``; every other
# non-dropped province has farmer declarations only and goes to ``es_po_2025``.
REGION_PROVINCES = {
    "es_an": ("04", "11", "14", "18", "21", "23", "29", "41"),
    "es_ar": ("22", "44", "50"),
    "es_as": ("33",),
    "es_cat": ("08", "17", "25", "43"),
    "es_cb": ("39",),
    "es_cl": ("05", "09", "24", "34", "37", "40", "42", "47", "49"),
    "es_cm": ("02", "13", "16", "19", "45"),
    "es_cn": ("35", "38"),
    "es_ex": ("06", "10"),
    "es_ga": ("15", "27", "32", "36"),
    "es_ib": ("07",),
    "es_md": ("28",),
    "es_mu": ("30",),
    "es_na": ("31",),
    "es_pv": ("01", "20", "48"),
    "es_ri": ("26",),
    "es_vc": ("03", "12", "46"),
}
# Galicia, Asturias, Cantabria, País Vasco: pasture parcels are hedge-bounded meadows.
ATLANTIC = ("15", "27", "32", "36", "33", "39", "01", "20", "48")
PASTURE = ("62", "63")
OVERLAP_MAX = 0.10
# Smallest regional parcel added as a gap: 0.1 ha, about ten Sentinel-2 pixels.
MIN_GAP_M2 = 1000.0
# Galicia, Cantabria: in neither dataset (mostly pasture, sparse chips).
DROPPED_PROVINCES = ("15", "27", "32", "36", "39")
OUTPUTS = {"es_2025": "es_2025.parquet", "es_po_2025": "es_po_2025.parquet"}
# Metric CRS for areas (UTM 30N covers mainland Spain; ratios only).
METRIC = "EPSG:25830"


def source_url(hid: str) -> str:
    return f"{HARMONIZED}/{hid}/year={YEAR}/{hid}-{YEAR}.parquet"


def download(url: str, dest: Path) -> Path:
    """Fetch ``url`` to ``dest`` once; a finished download is reused."""
    if dest.exists():
        return dest
    tmp = dest.with_suffix(".part")
    request = urllib.request.Request(url, headers={"User-Agent": "benchmark-data-catalog"})
    with urllib.request.urlopen(request, timeout=60) as resp, tmp.open("wb") as out:
        while chunk := resp.read(1 << 24):
            out.write(chunk)
    tmp.rename(dest)
    return dest


def geo_crs(con: duckdb.DuckDBPyConnection, path: Path) -> str:
    """The file's declared CRS as ``AUTH:CODE``; absent means lon/lat."""
    row = con.execute(
        "SELECT value FROM parquet_kv_metadata(?) WHERE key = 'geo'", [str(path)]
    ).fetchone()
    if not row:
        return "OGC:CRS84"
    column = json.loads(row[0])["columns"]["geometry"]
    crs = column.get("crs")
    if crs is None:
        return "OGC:CRS84"
    ident = crs.get("id", {}) if isinstance(crs, dict) else {}
    if not ident:
        raise SystemExit(f"{path}: CRS without an id; add it to merge_es_2025.geo_crs")
    return f"{ident['authority']}:{ident['code']}"


def connect(threads: int | None = None) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.install_extension("spatial")
    con.load_extension("spatial")
    if threads:
        con.execute(f"SET threads = {threads}")
    con.execute("SET preserve_insertion_order = false")
    return con


def _metric(geom: str, crs: str) -> str:
    """SQL for ``geom`` (valid) in the metric CRS."""
    valid = f"ST_MakeValid({geom})"
    if crs == METRIC:
        return valid
    src = "EPSG:4326" if crs in ("OGC:CRS84", "EPSG:4326", "EPSG:4258") else crs
    return f"ST_Transform({valid}, '{src}', '{METRIC}', always_xy := true)"


def _lonlat(geom: str, crs: str) -> str:
    """SQL for ``geom`` in lon/lat, as a plain GEOMETRY with no CRS attached.

    DuckDB types a GeoParquet column by its declared CRS (``GEOMETRY('EPSG:4258')``)
    and would write that CRS back out; the merged file mixes sources, and ftwd treats
    an unlabelled (CRS84) file as already lon/lat, so the label is dropped.
    """
    if crs not in ("OGC:CRS84", "EPSG:4326", "EPSG:4258"):
        geom = f"ST_Transform({geom}, '{crs}', 'EPSG:4326', always_xy := true)"
    return f"ST_GeomFromWKB(ST_AsWKB({geom}))"


def load_national(con: duckdb.DuckDBPyConnection, path: Path) -> None:
    crs = geo_crs(con, path)
    atlantic = ", ".join(f"'{p}'" for p in ATLANTIC)
    pasture = ", ".join(f"'{c}'" for c in PASTURE)
    con.execute(
        f"""CREATE OR REPLACE TABLE nat AS
            SELECT 'es:' || id AS id, id AS source_id, CAST("crop:code" AS VARCHAR) AS crop_code,
                   "crop:name" AS crop_name,
                   "hcat:code" AS hcat_code, "hcat:name_en" AS hcat_name_en,
                   admin_province_code, "metrics:area" AS area, irrigation_system,
                   CASE WHEN CAST("crop:code" AS VARCHAR) IN ({pasture})
                             AND admin_province_code IN ({atlantic})
                        THEN 'es:' || CAST("crop:code" AS VARCHAR) || ':atlantic'
                        ELSE 'es:' || CAST("crop:code" AS VARCHAR) END AS ftw_class,
                   {_lonlat("geometry", crs)} AS geom,
                   {_metric("geometry", crs)} AS g
            FROM read_parquet('{path}') WHERE geometry IS NOT NULL"""
    )


def load_region(con: duckdb.DuckDBPyConnection, hid: str, path: Path) -> int:
    """Load one region as ``reg``, keyed by file row; returns how many zero-area rows it dropped.

    Regional ids are not unique (es_pv reuses one id for up to 143 unrelated parcels), so
    rows are keyed by ``rid``, their row number in the file, and the output id is
    ``<region>:<rid>`` with the source id kept in ``source_id``. A parcel with no area
    after ``ST_MakeValid`` can't be a field and has no share to measure, so it is dropped.
    """
    crs = geo_crs(con, path)
    cols = {r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{path}')").fetchall()}
    name = '"crop:name_en"' if "crop:name_en" in cols else "NULL"
    prov = "admin_province_code" if "admin_province_code" in cols else "NULL"
    area = '"metrics:area"' if "metrics:area" in cols else "NULL"
    con.execute(
        f"""CREATE OR REPLACE TABLE reg AS
            SELECT * FROM (
                SELECT file_row_number AS rid, '{hid}:' || file_row_number AS id,
                       CAST(id AS VARCHAR) AS source_id,
                       CAST("crop:code" AS VARCHAR) AS landuse_code,
                       {name} AS landuse_name_en, CAST({prov} AS VARCHAR) AS admin_province_code,
                       CAST({area} AS FLOAT) AS area,
                       '{hid}:' || CAST("crop:code" AS VARCHAR) AS ftw_class,
                       {_lonlat("geometry", crs)} AS geom,
                       {_metric("geometry", crs)} AS g
                FROM read_parquet('{path}', file_row_number = true) WHERE geometry IS NOT NULL
            ) WHERE ST_Area(g) > 0"""
    )
    con.execute("ALTER TABLE reg ADD COLUMN g_area DOUBLE")
    con.execute("UPDATE reg SET g_area = ST_Area(g)")
    total = con.execute(f"SELECT count(*) FROM read_parquet('{path}')").fetchone()[0]
    return total - con.execute("SELECT count(*) FROM reg").fetchone()[0]


def overlap_region(con: duckdb.DuckDBPyConnection) -> None:
    """Pairs of intersecting regional/national parcels with their shared area.

    Only national parcels whose bbox meets the region's extent take part, so the
    spatial join's R-tree stays the size of one region.
    """
    xmin, ymin, xmax, ymax = con.execute(
        "SELECT min(ST_XMin(g)), min(ST_YMin(g)), max(ST_XMax(g)), max(ST_YMax(g)) FROM reg"
    ).fetchone()
    con.execute(
        f"""CREATE OR REPLACE TABLE pairs AS
            WITH n AS (SELECT id, g FROM nat
                       WHERE ST_XMax(g) >= {xmin} AND ST_XMin(g) <= {xmax}
                         AND ST_YMax(g) >= {ymin} AND ST_YMin(g) <= {ymax})
            SELECT r.rid, n.id AS nid,
                   -- A GEOS failure counts as full overlap, so it can never add a duplicate.
                   coalesce(TRY(ST_Area(ST_Intersection(r.g, n.g))),
                            least(r.g_area, ST_Area(n.g))) AS shared
            FROM reg r JOIN n ON ST_Intersects(r.g, n.g)"""
    )


def classify_region(con: duckdb.DuckDBPyConnection, hid: str) -> dict[str, float]:
    """Mark the region's gap parcels and give national parcels their land use."""
    con.execute(
        """CREATE OR REPLACE TABLE cover AS
           SELECT r.rid, coalesce(s.shared, 0) / r.g_area AS covered
           FROM reg r LEFT JOIN (SELECT rid, sum(shared) AS shared FROM pairs GROUP BY rid) s
                USING (rid)"""
    )
    con.execute(
        f"""INSERT INTO gaps
            SELECT r.id, r.source_id, '{hid}' AS source, r.landuse_code, r.landuse_name_en,
                   r.admin_province_code, r.area, r.ftw_class, r.geom
            FROM reg r JOIN cover c USING (rid)
            WHERE c.covered < {OVERLAP_MAX} AND r.g_area >= {MIN_GAP_M2}"""
    )
    con.execute(
        """INSERT INTO nat_landuse
           SELECT p.nid, arg_max({'code': r.landuse_code, 'name': r.landuse_name_en}, p.shared),
                  max(p.shared)
           FROM pairs p JOIN reg r USING (rid) GROUP BY p.nid"""
    )
    gap = f"covered < {OVERLAP_MAX} AND r.g_area >= {MIN_GAP_M2}"
    small = f"covered < {OVERLAP_MAX} AND r.g_area < {MIN_GAP_M2}"
    total, gaps, small_gaps, gap_area, all_area = con.execute(
        f"""SELECT count(*), count(*) FILTER (WHERE {gap}), count(*) FILTER (WHERE {small}),
                   sum(r.g_area) FILTER (WHERE {gap}), sum(r.g_area)
            FROM reg r JOIN cover USING (rid)"""
    ).fetchone()
    return {
        "regional_parcels": total,
        "gap_parcels": gaps,
        "small_gaps_dropped": small_gaps,
        "gap_area_pct": round(100 * (gap_area or 0) / (all_area or 1), 1),
    }


def _national_sql(where: str) -> str:
    """National parcels matching ``where`` (on ``n``), with land use where known."""
    return f"""
        SELECT n.id, n.source_id, 'es' AS "ftw:source", n.crop_code AS "crop:code",
               n.crop_name AS "crop:name",
               n.hcat_code AS "hcat:code", n.hcat_name_en AS "hcat:name_en",
               l.landuse.code AS "landuse:code", l.landuse.name AS "landuse:name_en",
               n.admin_province_code, n.area AS "metrics:area", n.irrigation_system,
               n.ftw_class AS "ftw:class", n.geom AS geometry
        FROM nat n LEFT JOIN (
            -- A parcel on a regional border has a row per region: keep the larger overlap.
            SELECT nid, arg_max(landuse, shared) AS landuse FROM nat_landuse GROUP BY nid
        ) l ON l.nid = n.id
        WHERE {where}"""


GAPS_SQL = """
        SELECT g.id, g.source_id, g.source AS "ftw:source", g.landuse_code AS "landuse:code",
               g.landuse_name_en AS "landuse:name_en", g.admin_province_code,
               g.area AS "metrics:area", g.ftw_class AS "ftw:class", g.geom AS geometry
        FROM gaps g"""


def _write(con: duckdb.DuckDBPyConnection, query: str, out: Path) -> int:
    """Write ``query`` as lon/lat GeoParquet with a bbox covering column."""
    tmp = out.with_suffix(".tmp.parquet")
    con.execute(f"COPY ({query}) TO '{tmp}' (FORMAT parquet, COMPRESSION zstd)")
    import geoparquet_io as gpio

    gpio.read(str(tmp)).add_bbox().write(str(out))
    tmp.unlink()
    return con.execute(f"SELECT count(*) FROM read_parquet('{out}')").fetchone()[0]


def wall_to_wall_provinces(regions: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    """Non-dropped province codes covered wall-to-wall by ``regions``."""
    unknown = [hid for hid in regions if hid not in REGION_PROVINCES]
    if unknown:
        raise SystemExit(
            f"Unknown regional collection(s) {unknown}; add their province codes to "
            "merge_es_2025.REGION_PROVINCES"
        )
    provs = [p for hid in regions for p in REGION_PROVINCES[hid] if p not in DROPPED_PROVINCES]
    return tuple(dict.fromkeys(provs))


def write_outputs(
    con: duckdb.DuckDBPyConnection,
    work_dir: Path,
    regions: list[str] | tuple[str, ...] = tuple(REGIONS),
) -> dict[str, int]:
    """Write both datasets' inputs; returns parcels written per dataset."""
    w2w_provs = wall_to_wall_provinces(regions)
    dropped_sql = ", ".join(f"'{p}'" for p in DROPPED_PROVINCES)
    active_sources = [
        hid for hid in regions if any(p not in DROPPED_PROVINCES for p in REGION_PROVINCES[hid])
    ]
    if active_sources:
        src_sql = ", ".join(f"'{hid}'" for hid in active_sources)
        gaps_where = (
            f" WHERE g.source IN ({src_sql}) "
            f"AND coalesce(g.admin_province_code, '') NOT IN ({dropped_sql})"
        )
    else:
        gaps_where = " WHERE FALSE"
    if w2w_provs:
        w2w_sql = ", ".join(f"'{p}'" for p in w2w_provs)
        in_w2w = f"coalesce(n.admin_province_code, '') IN ({w2w_sql})"
        in_po = (
            f"coalesce(n.admin_province_code, '') NOT IN ({w2w_sql}, {dropped_sql})"
        )
    else:
        in_w2w = "FALSE"
        in_po = f"coalesce(n.admin_province_code, '') NOT IN ({dropped_sql})"
    queries = {
        "es_2025": _national_sql(in_w2w) + "\n        UNION ALL BY NAME" + GAPS_SQL + gaps_where,
        "es_po_2025": _national_sql(in_po),
    }
    return {name: _write(con, queries[name], work_dir / OUTPUTS[name]) for name in OUTPUTS}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("work_dir", type=Path, nargs="?", default=Path(__file__).resolve().parent.parent / "work")
    parser.add_argument("--stats", action="store_true", help="print overlap numbers only")
    parser.add_argument("--threads", type=int, default=None)
    parser.add_argument("--regions", nargs="*", default=list(REGIONS))
    args = parser.parse_args(argv)
    args.work_dir.mkdir(parents=True, exist_ok=True)

    paths = {hid: download(source_url(hid), args.work_dir / f"{hid}-{YEAR}.parquet")
             for hid in (NATIONAL, *args.regions)}
    con = connect(args.threads)
    con.execute(f"SET temp_directory = '{args.work_dir / 'duckdb_tmp'}'")
    t0 = time.time()
    load_national(con, paths[NATIONAL])
    print(f"national loaded: {con.execute('SELECT count(*) FROM nat').fetchone()[0]:,} parcels "
          f"({time.time() - t0:.0f}s)", flush=True)
    con.execute("""CREATE OR REPLACE TABLE gaps (id VARCHAR, source_id VARCHAR, source VARCHAR,
                   landuse_code VARCHAR,
                   landuse_name_en VARCHAR, admin_province_code VARCHAR, area FLOAT,
                   ftw_class VARCHAR, geom GEOMETRY)""")
    con.execute("""CREATE OR REPLACE TABLE nat_landuse (nid VARCHAR,
                   landuse STRUCT(code VARCHAR, name VARCHAR), shared DOUBLE)""")
    stats = {}
    for hid in args.regions:
        t = time.time()
        dropped = load_region(con, hid, paths[hid])
        overlap_region(con)
        stats[hid] = {**classify_region(con, hid), "zero_area_dropped": dropped}
        print(f"{hid}: {stats[hid]} ({time.time() - t:.0f}s)", flush=True)
    (args.work_dir / "merge_stats.json").write_text(json.dumps(stats, indent=1))
    if args.stats:
        return 0
    for name, n in write_outputs(con, args.work_dir, args.regions).items():
        print(f"wrote {OUTPUTS[name]}: {n:,} parcels ({time.time() - t0:.0f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
