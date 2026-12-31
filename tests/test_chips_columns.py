#!/usr/bin/env python3
"""tools/chips_columns.py: the climate, field-statistic and subset columns of the chips table.

Checks, on a small stand-in for ftwd's table:

- the climate sidecar joins on ``id`` and the field statistics on (``dataset``, ``id``), with
  the sidecars' types, and the output keeps the geometry's GeoParquet metadata and the
  histogram's edges (``ftw:field_area_hist_edges_ha``);
- ``continent`` and the ranks are ftwd's ``chip_subsets`` of the joined table;
- ``--previous`` carries the columns forward, a sidecar row wins over a carried one, and a
  null climate zone that a sidecar computed (ocean) is not a missing row;
- a chip with no climate or no field statistics is an error, or null with ``allow_missing``;
- the clusters file joins on (``dataset``, ``id``), a repeat year takes its location's cluster,
  ``subset_diversity_open_rank`` is ftwd's rank of them, and without any cluster the cluster and
  the diversity rank are null (and not a rank by hash alone);
- a sidecar without a column or with a repeated key, edges that differ from the previous
  table's, and a table that already has the columns are refused.

Run: python3 tests/test_chips_columns.py
"""
import sys
import tempfile
from pathlib import Path

try:
    import duckdb
    import pyarrow.parquet as pq
    from ftw_dataset_tools.api import chip_subsets as ftwd_subsets
except ImportError as missing:
    print(f"skip   {missing.name} is not installed (uv sync to run this gate)")
    raise SystemExit(0) from None

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import chips_columns  # noqa: E402

errors: list[str] = []
EDGES = "[0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0]"


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def refused(fn, needle: str, message: str) -> None:
    try:
        fn()
        errors.append(f"not refused: {message}")
    except chips_columns.ColumnsError as err:
        check(needle in str(err), f"{message}: {err}")


def sql(con: duckdb.DuckDBPyConnection, query: str) -> list[tuple]:
    return con.execute(query).fetchall()


def con_with_spatial() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial")
    return con


def write_table(path: Path) -> None:
    """ftwd's table: two datasets of the same four locations, one background chip."""
    import geoparquet_io as gpio

    con = con_with_spatial()
    rows = ", ".join(
        f"('g', '{d}', 'c{n}', 'train', '{lic}', {'true' if n == 4 else 'false'}, "
        f"'{c}', {crops}, ST_Point({n}, 0))"
        for d in ("aa_2021", "aa_2022")
        for n, lic, c, crops in ((1, "public-domain", "AUT", 80.0), (2, "attribution", "AUT", 10.0),
                                 (3, "non-commercial", "BRA", 55.0), (4, "public-domain", "BRA", 0.0)))
    con.execute(f"""COPY (SELECT * FROM (VALUES {rows}) t("group", dataset, id, split_admin2_v1,
        license_category, background, admin0_iso3, landcover_crops_pct, geometry))
        TO '{path}.raw' (FORMAT parquet)""")
    gpio.read(f"{path}.raw").write(str(path))


def write_climate(path: Path, ids: list[str], zone: str = "Cfb", dup: bool = False,
                  drop: str | None = None) -> None:
    con = duckdb.connect()
    rows = [(i, zone if i != "c4" else None, 14 if i != "c4" else None,
             "Temperate" if i != "c4" else None) for i in ids]
    rows += rows[:1] if dup else []
    values = ", ".join(f"('{i}', {f'{z!r}' if z else 'NULL'}, {c if c else 'NULL'}, "
                       f"{f'{n!r}' if n else 'NULL'})" for i, z, c, n in rows)
    cols = [c for c in ("id", "climate_zone", "climate_zone_code", "climate_zone_name") if c != drop]
    con.execute(f"""COPY (SELECT {', '.join(cols)} FROM (VALUES {values})
        t(id, climate_zone, climate_zone_code, climate_zone_name))
        TO '{path}' (FORMAT parquet)""")


def write_fields(path: Path, keys: list[tuple[str, str]], edges: str | None = EDGES,
                 count: int = 3) -> None:
    con = duckdb.connect()
    values = ", ".join(f"('{d}', '{i}', {count}, 40, 5000, 2000, 4000, 8000, [0,1,2,0,0,0,0,0,0,0])"
                       for d, i in keys)
    meta = f", KV_METADATA {{'ftw:field_area_hist_edges_ha': '{edges}'}}" if edges else ""
    con.execute(f"""COPY (SELECT dataset, id, field_count::INTEGER AS field_count,
        field_coverage_pct::UTINYINT AS field_coverage_pct, field_area_mean_m2::INTEGER AS field_area_mean_m2,
        field_area_p25_m2::INTEGER AS field_area_p25_m2, field_area_median_m2::INTEGER AS field_area_median_m2,
        field_area_p75_m2::INTEGER AS field_area_p75_m2, h::INTEGER[] AS field_area_hist_ha
        FROM (VALUES {values}) t(dataset, id, field_count, field_coverage_pct, field_area_mean_m2,
        field_area_p25_m2, field_area_median_m2, field_area_p75_m2, h))
        TO '{path}' (FORMAT parquet{meta})""")


ALL_KEYS = [(d, f"c{n}") for d in ("aa_2021", "aa_2022") for n in (1, 2, 3, 4)]
ALL_IDS = ["c1", "c2", "c3", "c4"]

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    built, previous = tmp / "built.parquet", tmp / "previous.parquet"
    climate, fields = tmp / "climate.parquet", tmp / "fields.parquet"
    write_table(built)
    write_table(previous)  # the published table before these columns: no carried values
    write_climate(climate, ALL_IDS)
    write_fields(fields, ALL_KEYS)

    # sidecars only
    out = tmp / "out.parquet"
    got = chips_columns.add_chip_columns(built, previous, out, climate=climate, field_stats=fields)
    check(got == {"no_climate": 0, "no_field_stats": 0, "with_clusters": 0, "open_no_cluster": 0}, f"nothing missing: {got}")
    con = con_with_spatial()
    src = f"read_parquet('{out}')"
    check(sql(con, f"SELECT count(*) FROM {src}") == [(8,)], "every chip stays")
    names = [r[0] for r in sql(con, f"DESCRIBE SELECT * FROM {src}")]
    check(all(c in names for c in chips_columns.NEW_COLUMNS), f"every new column is there: {names}")
    types = dict(sql(con, f"SELECT column_name, column_type FROM (DESCRIBE SELECT * FROM {src})"))
    check(types["climate_zone_code"] == "TINYINT" and types["field_coverage_pct"] == "UTINYINT"
          and types["field_area_hist_ha"] == "INTEGER[]" and types["subset_random_rank"] == "INTEGER",
          f"the sidecars' types: {types}")
    check(sql(con, f"SELECT climate_zone, climate_zone_code FROM {src} WHERE id = 'c1' LIMIT 1")
          == [("Cfb", 14)], "climate joins on id")
    check(sql(con, f"SELECT count(*) FROM {src} WHERE id = 'c4' AND climate_zone IS NULL")
          == [(2,)], "a sidecar's null zone (ocean) stays null and is not missing")
    check(sql(con, f"SELECT field_count, field_area_hist_ha FROM {src} LIMIT 1")
          == [(3, [0, 1, 2, 0, 0, 0, 0, 0, 0, 0])], "field statistics join on (dataset, id)")
    check(sql(con, f"SELECT array_agg(dataset || '/' || id) FROM {src}")[0][0]
          == [f"{d}/{i}" for d, i in ALL_KEYS], "rows stay sorted by group, dataset, id")
    meta = pq.ParquetFile(out).schema_arrow.metadata
    check(meta.get(b"ftw:field_area_hist_edges_ha") == EDGES.encode(),
          f"the histogram edges stay on the file: {sorted(meta)}")
    check(b"geo" in meta, "the output is GeoParquet")
    check(sql(con, f"SELECT DISTINCT continent FROM {src} WHERE admin0_iso3 = 'AUT'") == [("Europe",)],
          "continent from the country")

    # the ranks are ftwd's chip_subsets of the joined table
    side = tmp / "ranks.parquet"
    ftwd_subsets.write_chip_subsets(out, side)
    cols = ", ".join(ftwd_subsets.OUTPUT_COLUMNS)
    same = sql(con, f"""SELECT count(*) FROM (SELECT {cols} FROM {src} EXCEPT
                        SELECT {cols} FROM read_parquet('{side}'))""")
    check(same == [(0,)], f"continent and ranks are chip_subsets of the table: {same}")
    check(sql(con, f"SELECT count(*) FROM {src} WHERE subset_random_rank IS NULL") == [(2,)],
          "the ranks are null outside the pool (the non-commercial chips)")

    # clusters: one row per round-1 location (aa_2021), in the sidecar's own types
    # (the round-1 row of each open location, which ftwd picks by hash, is the embedded one)
    clusters = tmp / "clusters.parquet"
    con.execute(f"CREATE VIEW chips_in AS SELECT * FROM read_parquet('{out}')")
    ftwd_subsets.round_one_rows(con, "chips_in").create_view("round_one")
    con.execute(f"""COPY (SELECT dataset, id, CASE id WHEN 'c1' THEN 7 WHEN 'c4' THEN NULL ELSE 3 END::INTEGER
        AS aef_cluster FROM round_one) TO '{clusters}' (FORMAT parquet)""")
    withc = tmp / "withc.parquet"
    got = chips_columns.add_chip_columns(built, previous, withc, climate=climate, field_stats=fields,
                                         clusters=clusters)
    check(got["with_clusters"] == 4, f"four chips have a cluster (c1 and c2 in both years): {got}")
    check(sql(con, f"""SELECT dataset, id, aef_cluster FROM read_parquet('{withc}')
                       WHERE id IN ('c1', 'c4') ORDER BY dataset, id""")
          == [("aa_2021", "c1", 7), ("aa_2021", "c4", None), ("aa_2022", "c1", 7),
              ("aa_2022", "c4", None)],
          "a cluster joins on (dataset, id) and the location's other year takes it")
    check(dict(sql(con, f"SELECT column_name, column_type FROM (DESCRIBE SELECT * FROM read_parquet('{withc}'))"
                   ))["aef_cluster"] == "INTEGER", "aef_cluster is an INTEGER")
    ranks_side = tmp / "ranks_c.parquet"
    ftwd_subsets.write_chip_subsets(out, ranks_side, clusters_file=clusters)  # out: no clusters
    same = sql(con, f"""SELECT count(*) FROM (SELECT dataset, id, subset_diversity_open_rank
        FROM read_parquet('{withc}') EXCEPT SELECT dataset, id, subset_diversity_open_rank
        FROM read_parquet('{ranks_side}'))""")
    check(same == [(0,)], f"the diversity rank is chip_subsets' with the clusters file: {same}")
    check(sql(con, f"""SELECT count(*) FROM read_parquet('{withc}')
                       WHERE subset_diversity_open_rank IS NOT NULL""") == [(6,)]
          and sql(con, f"""SELECT count(*) FROM read_parquet('{withc}') WHERE id = 'c3'
                           AND subset_diversity_open_rank IS NOT NULL""") == [(0,)],
          "the diversity rank is null outside the open pool, like the other open ranks")
    check(sql(con, f"SELECT count(*) FROM {src} WHERE aef_cluster IS NOT NULL "
                   "OR subset_diversity_open_rank IS NOT NULL") == [(0,)]
          , "without clusters, the cluster and the diversity rank are null")
    check(chips_columns.add_chip_columns(built, previous, out, climate=climate, field_stats=fields)
          ["with_clusters"] == 0, "no clusters: none counted")
    check(sql(con, f"""SELECT count(*) FROM read_parquet('{out}') WHERE subset_diversity_open_rank
                       IS NOT NULL OR subset_random_rank IS NULL AND license_category != 'non-commercial'""")
          == [(0,)], "the other ranks are unchanged by the missing clusters")
    carried_c = tmp / "carried_c.parquet"
    base2 = tmp / "base2.parquet"
    write_table(base2)
    chips_columns.add_chip_columns(base2, withc, carried_c)
    diff = sql(con, f"""SELECT count(*) FROM (SELECT dataset, id, aef_cluster,
        subset_diversity_open_rank FROM read_parquet('{withc}') EXCEPT SELECT dataset, id, aef_cluster,
        subset_diversity_open_rank FROM read_parquet('{carried_c}'))""")
    check(diff == [(0,)], f"--previous carries the clusters forward: {diff}")
    check(got["open_no_cluster"] == 2, f"the open chips of c4 have no cluster: {got}")
    new_k = tmp / "new_k.parquet"
    con.execute(f"""COPY (SELECT dataset, id, 9::INTEGER AS aef_cluster FROM round_one WHERE id = 'c1')
        TO '{new_k}' (FORMAT parquet)""")
    moved = tmp / "moved.parquet"
    chips_columns.add_chip_columns(base2, withc, moved, clusters=new_k)
    check(sql(con, f"""SELECT dataset, id, aef_cluster FROM read_parquet('{moved}')
                       WHERE id IN ('c1', 'c2') ORDER BY id, dataset""")
          == [("aa_2021", "c1", 9), ("aa_2022", "c1", 9), ("aa_2021", "c2", 3), ("aa_2022", "c2", 3)],
          "a new sidecar row replaces the location's carried cluster on every year; others stay carried")
    bad = tmp / "bad_clusters.parquet"
    con.execute(f"COPY (SELECT 'aa_2021' AS dataset, 'c1' AS id) TO '{bad}' (FORMAT parquet)")
    refused(lambda: chips_columns.add_chip_columns(built, previous, out, climate=climate,
                                                   field_stats=fields, clusters=bad),
            "has no aef_cluster", "a clusters file without aef_cluster")
    dup = tmp / "dup_clusters.parquet"
    con.execute(f"""COPY (SELECT * FROM (VALUES ('aa_2021', 'c1', 1), ('aa_2021', 'c1', 2))
        t(dataset, id, aef_cluster)) TO '{dup}' (FORMAT parquet)""")
    refused(lambda: chips_columns.add_chip_columns(built, previous, out, climate=climate,
                                                   field_stats=fields, clusters=dup),
            "more than one row for aa_2021", "a repeated cluster key")

    # carried forward, and a sidecar row wins
    carried = tmp / "carried.parquet"
    base = tmp / "base.parquet"
    write_table(base)
    chips_columns.add_chip_columns(base, out, carried)  # no sidecars: all from out
    cc = con_with_spatial()
    cols = ", ".join(chips_columns.NEW_COLUMNS)
    diff = sql(cc, f"""SELECT count(*) FROM (SELECT dataset, id, {cols} FROM read_parquet('{out}')
                       EXCEPT SELECT dataset, id, {cols} FROM read_parquet('{carried}'))""")
    check(diff == [(0,)], f"--previous carries every new column forward: {diff}")
    check(pq.ParquetFile(carried).schema_arrow.metadata.get(b"ftw:field_area_hist_edges_ha")
          == EDGES.encode(), "the edges are carried with the histogram")
    write_climate(tmp / "c2.parquet", ["c1"], zone="Dfb")
    write_fields(tmp / "f2.parquet", [("aa_2021", "c1")], count=9)
    chips_columns.add_chip_columns(base, out, carried, climate=tmp / "c2.parquet",
                                   field_stats=tmp / "f2.parquet")
    check(sql(cc, f"""SELECT dataset, id, climate_zone, field_count FROM read_parquet('{carried}')
                      WHERE id = 'c1' ORDER BY dataset""")
          == [("aa_2021", "c1", "Dfb", 9), ("aa_2022", "c1", "Dfb", 3)],
          "a sidecar row wins, and a carried row stays for the other dataset's c1")
    check(sql(cc, f"SELECT climate_zone FROM read_parquet('{carried}') WHERE id = 'c2' LIMIT 1")
          == [("Cfb",)], "a location with no sidecar row keeps its carried zone")

    # a rebuilt dataset's field statistics are never carried: its fields may have changed
    refused(lambda: chips_columns.add_chip_columns(base, out, carried, rebuilt=["aa_2021"]),
            "chips have no field statistics row (first: aa_2021/", "a rebuilt dataset without a sidecar")
    write_fields(tmp / "f2b.parquet", [k for k in ALL_KEYS if k[0] == "aa_2021"], count=9)
    chips_columns.add_chip_columns(base, out, carried, field_stats=tmp / "f2b.parquet", rebuilt=["aa_2021"])
    check(sql(cc, f"""SELECT dataset, field_count FROM read_parquet('{carried}') WHERE id = 'c1'
                      ORDER BY dataset""") == [("aa_2021", 9), ("aa_2022", 3)],
          "only the rebuilt dataset needs new field statistics")

    # missing rows
    write_climate(tmp / "c3.parquet", ["c1", "c2", "c4"])
    refused(lambda: chips_columns.add_chip_columns(built, previous, out, climate=tmp / "c3.parquet",
                                                   field_stats=fields),
            "2 chips have no climate zone row (first: aa_2021/c3)", "a location missing from climate")
    write_fields(tmp / "f3.parquet", ALL_KEYS[:-1])
    refused(lambda: chips_columns.add_chip_columns(built, previous, out, climate=climate,
                                                   field_stats=tmp / "f3.parquet"),
            "1 chips have no field statistics row (first: aa_2022/c4)", "a chip missing from field stats")
    refused(lambda: chips_columns.add_chip_columns(built, previous, out),
            "8 chips have no climate zone row", "no sidecar and nothing carried")
    got = chips_columns.add_chip_columns(built, previous, out, climate=climate,
                                         field_stats=tmp / "f3.parquet", allow_missing=True)
    check(got == {"no_climate": 0, "no_field_stats": 1, "with_clusters": 0, "open_no_cluster": 0}, f"allow_missing counts them: {got}")
    check(sql(con, f"""SELECT count(*) FROM read_parquet('{out}') WHERE field_count IS NULL
                       AND subset_random_rank IS NULL AND continent IS NULL""") == [(1,)] and
          sql(con, f"SELECT count(*) FROM read_parquet('{out}') WHERE subset_random_rank IS NOT NULL")
          == [(0,)], "allow_missing: null values and no ranks at all")

    # bad sidecars
    write_climate(tmp / "c4.parquet", ALL_IDS, drop="climate_zone_name")
    refused(lambda: chips_columns.add_chip_columns(built, previous, out, climate=tmp / "c4.parquet",
                                                   field_stats=fields),
            "has no climate_zone_name", "a climate file without a column")
    write_climate(tmp / "c5.parquet", ALL_IDS, dup=True)
    refused(lambda: chips_columns.add_chip_columns(built, previous, out, climate=tmp / "c5.parquet",
                                                   field_stats=fields),
            "more than one row for c1", "a repeated climate id")
    write_fields(tmp / "f4.parquet", ALL_KEYS, edges="[1.0, 2.0]")
    carried_fields = tmp / "carried_fields.parquet"
    chips_columns.add_chip_columns(built, previous, carried_fields, climate=climate, field_stats=fields)
    refused(lambda: chips_columns.add_chip_columns(built, carried_fields, out, climate=climate,
                                                   field_stats=tmp / "f4.parquet"),
            "differ from those of the previous table", "other histogram edges than the carried ones")
    write_fields(tmp / "f5.parquet", ALL_KEYS, edges=None)
    refused(lambda: chips_columns.add_chip_columns(built, previous, out, climate=climate,
                                                   field_stats=tmp / "f5.parquet"),
            "has no ftw:field_area_hist_edges_ha metadata", "field statistics without edges")
    nulls = tmp / "nulls.parquet"
    chips_columns.add_chip_columns(built, previous, nulls, allow_missing=True)
    refused(lambda: chips_columns.add_chip_columns(built, nulls, out),
            "built with --allow-missing", "a previous table written with --allow-missing")
    noedges = tmp / "noedges.parquet"
    con.execute(f"COPY (SELECT * FROM read_parquet('{carried_fields}')) TO '{noedges}' (FORMAT parquet)")
    refused(lambda: chips_columns.add_chip_columns(built, noedges, out),
            "bins are unknown", "carried histograms without edges")
    refused(lambda: chips_columns.add_chip_columns(carried_fields, previous, out),
            "already has", "a table that has the columns")
    refused(lambda: chips_columns.add_chip_columns(built, tmp / "none.parquet", out),
            "can't read the previous table", "an unreadable previous table")
    refused(lambda: chips_columns.add_chip_columns(built, previous, out, climate=tmp / "none.parquet"),
            "can't read the climate file", "an unreadable climate file")

if errors:
    for e in errors:
        print(f"error  {e}")
    raise SystemExit(1)
print("OK: tools/chips_columns.py joins the sidecars, carries them and ranks the subsets")
