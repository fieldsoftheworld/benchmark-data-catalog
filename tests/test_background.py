#!/usr/bin/env python3
"""Background chips: datasets/background/regions.yaml and tools/background.py.

Checks the committed regions against the manifest (every published dataset in one
source or in not_eligible, sources wall-to-wall only, units well formed), and the
tool's pieces on local stand-ins (no network): the check's findings, the region test
the gate applies, the ftwd argvs, the exclude list, and the committed selection record
round trip.

Run: python3 tests/test_background.py
"""
import csv
import sys
import tempfile
from pathlib import Path

try:
    import duckdb
    import numpy as np
    import shapely
except ImportError as missing:
    print(f"skip   {missing.name} is not installed (uv sync to run this gate)")
    raise SystemExit(0) from None

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import background  # noqa: E402
from background import Regions, Source  # noqa: E402

errors: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


# ---- the committed regions -------------------------------------------------------

regions = background.load_regions()
problems = background.run_check(regions)
check(not problems, "regions.yaml: " + "; ".join(problems))
check(len(regions.sources) > 0, "regions.yaml has no sources")
for name, source in regions.sources.items():
    check(source.band_km == 2.0, f"{name}: the sea band is 2 km (#62)")
es = regions.sources.get("es")
table = background.UnitTable.load()
check(es is not None and es.pooled
      and set(es.datasets) == {"es_cat_2024", "es_cm_2024", "es_ib_2024", "es_vc_2024"}
      and es.area("es_cat_2024") == background.Area(("gaul1:3886",)),
      "es pools the four regional registers, each with its own region")
check(es is not None and all(table.area(es.own_area(d)) for d in es.datasets),
      "every es register has a region")
check(regions.not_eligible.get("es_2025") is not None and "es_2025" not in (es.datasets if es else ()),
      "es_2025 is not eligible: the national register declares farmers' parcels only")
ch = regions.sources.get("ch")
check(ch is not None and ch.union and len(ch.datasets) == 18 and len(ch.region) == 18
      and all(ch.area(d) == ch.union_area for d in ch.datasets),
      "ch is the union of the 18 cantonal registers, gated on the union")
check(not any(name.startswith("ch_") for name in regions.sources), "no canton is a source of its own")
lt = regions.sources.get("lt")
check(lt is not None and set(lt.datasets) == {"ec_lt_2021", "lt_2024", "lt_2025"}, "lt is one source")
check(regions.not_eligible.get("za_fusion_ml_2017") is not None, "za_fusion_ml is not eligible")
check(all(regions.not_eligible.get(f"cz_{y}") for y in range(2019, 2026)) and "cz" not in regions.sources,
      "cz is not eligible: its register lacks most permanent grassland")
dropped = {f"bg_{y}" for y in range(2021, 2026)} | {f"de_sh_{y}" for y in (2023, 2024, 2025)} | {"ec_lt_2021"}
kept = dropped | {f"pt_{y}" for y in (2017, 2018, 2019, 2020, 2021, 2022, 2023, 2025)}
check(set(regions.reviewed_only) == kept
      and all(any(d in s.datasets for s in regions.sources.values()) for d in kept),
      "bg, de_sh, ec_lt and the presence-only pt keep their reviewed background chips")
pt = regions.sources.get("pt")
check(pt is not None and {"gaul1:3722", "gaul1:3723", "gaul1:3720"} <= set(pt.exclude),
      "pt leaves out Madeira and the Azores")
for dataset in ("ai4sf_ml_2021", "rw_rwanda_ml_2021", "wri_trazo_ml_2022", "glocab_2019", "lacuna_2020"):
    check(dataset in regions.not_eligible, f"{dataset} (label extent or presence-only) is not eligible")

# ---- check_regions on stand-ins -------------------------------------------------------

ROWS = {
    "aa_2020": {"year": "2020", "wall_to_wall": "Yes"},
    "ab_2020": {"year": "2020", "wall_to_wall": "Yes"},
    "ac_2021": {"year": "2021", "wall_to_wall": "Yes"},
    "aa_2021": {"year": "2021", "wall_to_wall": "Yes"},
    "bb_2020": {"year": "2020", "wall_to_wall": "Presence-only"},
    "cc_2020": {"year": "2020", "wall_to_wall": "Yes"},
}
RECIPES = {"cc_2020": {"stages": {"masks": {"label_extent": "work/extents/cc_2020.parquet"}}}}


def findings(sources: dict, not_eligible: dict, published: set[str]) -> list[str]:
    return background.check_regions(Regions(sources, not_eligible), published, ROWS, RECIPES)


good = {"aa": Source("aa", ("AAA",), ("aa_2020", "aa_2021"))}
check(findings(good, {"bb_2020": "presence-only", "cc_2020": "label extent"},
               {"aa_2020", "aa_2021", "bb_2020", "cc_2020"}) == [],
      "a clean regions file gives no findings")
found = findings(good, {}, {"aa_2020", "aa_2021", "bb_2020"})
check(any("bb_2020 is published but in no source" in p for p in found), f"unplaced dataset: {found}")
found = findings({"bb": Source("bb", ("BBB",), ("bb_2020",))}, {}, {"bb_2020"})
check(any("not wall-to-wall" in p for p in found), f"presence-only source: {found}")
found = findings({"cc": Source("cc", ("CCC",), ("cc_2020",))}, {}, {"cc_2020"})
check(any("label extent" in p for p in found), f"label-extent source: {found}")
found = findings({"aa": Source("aa", ("AAA",), ("aa_2020", "cc_2020"))}, {}, {"aa_2020", "cc_2020"})
check(any("two datasets in one year" in p for p in found), f"two datasets in a year: {found}")
found = findings({"aa": Source("aa", ("Austria", "gaul3:1"), ("aa_2020",))}, {}, {"aa_2020"})
check(sum("is not an ISO3 code" in p for p in found) == 2, f"malformed units: {found}")
found = findings({"aa": Source("aa", ("AAA",), ("aa_2020",)), "ab": Source("ab", ("AAA",), ("aa_2020",))},
                 {"aa_2020": "x"}, {"aa_2020"})
check(any("in sources aa and ab" in p for p in found) and any("in not_eligible" in p for p in found),
      f"a dataset placed twice: {found}")
found = findings(good, {}, {"aa_2020"})
check(any("aa_2021 is not a published dataset" in p for p in found), f"unpublished dataset: {found}")

# A source dataset whose reviewed chips stay needs neither a published field collection nor complete labels.
kept = {"aa": Source("aa", ("AAA",), ("aa_2020", "aa_2021"))}
check(background.check_regions(Regions(kept, {}, {"aa_2021": "field blocks"}), {"aa_2020"}, ROWS, RECIPES) == [],
      "a dropped dataset can keep its reviewed chips")
kept = {"bb": Source("bb", ("BBB",), ("bb_2020",))}
check(background.check_regions(Regions(kept, {}, {"bb_2020": "presence-only"}), {"bb_2020"}, ROWS, RECIPES) == [],
      "a presence-only dataset can keep its reviewed chips")
found = background.check_regions(Regions(good, {}, {"zz_2020": "x"}), {"aa_2020", "aa_2021"}, ROWS, RECIPES)
check(any("zz_2020 is reviewed_only but in no source" in p for p in found), f"a stray reviewed_only entry: {found}")

# ---- pooled and union sources ------------------------------------------------------------

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "regions.yaml"
    path.write_text("""band_km: 2
sources:
  aa:
    region: [AAA]
    datasets: [aa_2020]
  es:
    datasets:
      ab_2020: {region: [AAA], exclude: ["gaul1:1"]}
      ac_2021: {region: ["gaul1:1"]}
  ch:
    union: true
    datasets:
      aa_2020: {region: ["gaul1:2"]}
      ab_2020: {region: ["gaul1:3"]}
""")
    loaded = background.load_regions(path).sources
    check(not loaded["aa"].pooled and loaded["aa"].area("aa_2020") == background.Area(("AAA",)),
          "a list of datasets shares the source's region")
    es_like, ch_like = loaded["es"], loaded["ch"]
    check(es_like.pooled and es_like.area("ab_2020") == background.Area(("AAA",), ("gaul1:1",))
          and es_like.area("ac_2021") == background.Area(("gaul1:1",)), f"pooled areas: {es_like}")
    check([names for _, names in es_like.area_groups()] == [("ab_2020",), ("ac_2021",)], "a group per region")
    check(ch_like.union and not ch_like.pooled and ch_like.region == ("gaul1:2", "gaul1:3")
          and [names for _, names in ch_like.area_groups()] == [("aa_2020", "ab_2020")],
          f"a union is gated as one region: {ch_like}")
    for bad, match in (("  xx:\n    union: true\n    datasets: [aa_2020]\n", "union needs a region"),
                       ("  xx:\n    region: [AAA]\n    datasets:\n      aa_2020: {region: [AAA]}\n", "not both"),
                       ("  xx:\n    datasets:\n      aa_2020:\n", "needs a region")):
        path.write_text("sources:\n" + bad)
        try:
            background.load_regions(path)
            check(False, f"accepted: {bad}")
        except SystemExit as err:
            check(match in str(err), f"{match}: {err}")

A, B = background.Area(("AAA",)), background.Area(("gaul1:1",))
pooled = Source("es", (), ("aa_2020", "ab_2020", "ac_2021"), dataset_areas=(("aa_2020", A), ("ab_2020", B), ("ac_2021", A)))
check(findings({"es": pooled}, {}, {"aa_2020", "ab_2020", "ac_2021"}) == [],
      "pooled datasets of one year with their own regions are fine")
clash = Source("es", (), ("aa_2020", "ab_2020"), dataset_areas=(("aa_2020", A), ("ab_2020", A)))
found = findings({"es": clash}, {}, {"aa_2020", "ab_2020"})
check(any("overlap in 1 unit(s)" in p for p in found), f"pooled datasets of one year sharing a unit: {found}")
union = Source("ch", ("AAA", "gaul1:1"), ("aa_2020", "ac_2021"), dataset_areas=(("aa_2020", A), ("ac_2021", B)),
               union=True)
found = findings({"ch": union}, {}, {"aa_2020", "ac_2021"})
check(any("one year" in p for p in found), f"a union over two years: {found}")
# Containment, by second-level unit: AAA holds gaul1:1 (gaul2 11, 12) and gaul1:2 (gaul2 21).
UNITS = background.UnitTable((("AAA", 1, 11), ("AAA", 1, 12), ("AAA", 2, 21), ("BBB", 3, 31)))
check(UNITS.gaul2("AAA") == {11, 12, 21} and UNITS.gaul2("gaul1:1") == {11, 12} and UNITS.gaul2("gaul2:21") == {21}
      and UNITS.gaul2("gaul1:9") is None, "units expand to their second-level units")
NAT = background.Area(("AAA",))


def pooled_pair(first: background.Area, second: background.Area) -> list[str]:
    source = Source("es", (), ("aa_2020", "ab_2020"), dataset_areas=(("aa_2020", first), ("ab_2020", second)))
    return background.check_regions(Regions({"es": source}, {}), {"aa_2020", "ab_2020"}, ROWS, RECIPES, UNITS)


found = pooled_pair(NAT, B)
check(any("aa_2020 and ab_2020 (2020) overlap in 2 unit(s)" in p for p in found),
      f"a country and a unit inside it in one year: {found}")
found = pooled_pair(background.Area(("gaul1:1",)), background.Area(("gaul2:12",)))
check(any("overlap in 1 unit(s)" in p for p in found), f"a gaul1 and a gaul2 inside it: {found}")
check(pooled_pair(background.Area(("AAA",), ("gaul1:1",)), B) == [],
      "a country less the unit, next to the unit, is fine")
check(pooled_pair(background.Area(("gaul1:2",)), background.Area(("BBB",))) == [], "disjoint units are fine")
found = pooled_pair(NAT, background.Area(("gaul1:9",)))
check(any("gaul1:9 is not in gaul_units.csv" in p for p in found), f"a unit missing from the table: {found}")
years_apart = Source("es", (), ("aa_2020", "ac_2021"), dataset_areas=(("aa_2020", NAT), ("ac_2021", B)))
check(background.check_regions(Regions({"es": years_apart}, {}), {"aa_2020", "ac_2021"}, ROWS, RECIPES, UNITS) == [],
      "pooled datasets of different years may overlap")
table = background.UnitTable.load()
check(table.gaul2("gaul1:3886") is not None and table.gaul2("gaul1:3886") <= table.gaul2("ESP"),
      "the committed table puts Cataluña inside Spain")

empty = Source("es", (), ("aa_2020",), dataset_areas=(("aa_2020", background.Area(())),))
check(any("no region for aa_2020" in p for p in findings({"es": empty}, {}, {"aa_2020"})), "a dataset without region")

# ---- the gate's region test -------------------------------------------------------------

own = np.array([shapely.box(0, 0, 10_000, 10_000)])
points = shapely.points([(5_000, 5_000), (11_500, 5_000), (12_500, 5_000), (-1_999, -1)])
inside = background.inside_region(points, own, 2_000)
check(inside.tolist() == [True, True, False, True], f"inside or within the band: {inside.tolist()}")
check(background.inside_region(shapely.points(np.zeros((0, 2))), own, 2_000).size == 0, "no points")
row = background.GateRow("aa", "aa_2020", 1000, 990)
check(row.passed and not background.GateRow("aa", "aa_2020", 1000, 989).passed, "the gate is 99%")
check(not background.GateRow("aa", "aa_2020", 0, 0).passed, "a dataset without chips fails")
two = Source("aa", ("AAA",), ("aa_2020", "aa_2021"), exclude=("gaul1:1",))
rows = background.gate_rows(
    two,
    np.array(["aa_2020"] * 4 + ["aa_2021"]),
    np.array([True, True, False, False, True]),
    np.array([False, False, True, False, False]),
)
check([(r.dataset, r.chips, r.inside, r.left_out) for r in rows]
      == [("aa_2020", 3, 2, 1), ("aa_2021", 1, 1, 0)],
      f"chips in excluded units are counted apart: {rows}")

union_rows = [background.GateRow("ch", "aa_2020", 44, 43), background.GateRow("ch", "ac_2021", 1000, 1000)]
lines, failed = background.gated_rows(union, union_rows)
check(failed == [] and lines[-1][1].chips == 1044 and lines[-1][1].inside == 1043 and lines[0][0].strip() == "",
      f"a union is gated on its chips together, its datasets shown: {lines}")
lines, failed = background.gated_rows(union, [background.GateRow("ch", "aa_2020", 100, 90)])
check(failed == ["ch (union)"], f"a union under 99% fails: {failed}")
lines, failed = background.gated_rows(two, union_rows)
check(failed == ["aa_2020"], f"other sources are gated per dataset: {failed}")

# ---- ftwd argvs ----------------------------------------------------------------------------

pt_like = Source("pt", ("PRT",), ("pt_2023",), exclude=("gaul1:3722",), band_km=2.0)
recipe = {"stages": {"masks": {"class_filter": "filters/portugal_filter.yaml"}}}
argv = background.candidates_argv("ftwd", pt_like, "pt_2023", recipe, Path("/src/pt-2023.parquet"))
check(argv[:3] == ["ftwd", "background-candidates", "/src/pt-2023.parquet"], f"candidates argv: {argv}")
check(argv[argv.index("--region") + 1] == "PRT" and argv[argv.index("--exclude-region") + 1] == "gaul1:3722",
      f"region and exclude: {argv}")
check(argv[argv.index("--class-filter") + 1] == str(ROOT / "datasets/filters/portugal_filter.yaml"),
      f"class filter from the recipe: {argv}")
check("--grid-source" not in argv and argv[argv.index("--band-km") + 1] == "2", f"band, default grid: {argv}")
grid_recipe = {"stages": {"chips": {"grid_source": "s3://grid/v0.3/*.parquet"}}}
argv = background.candidates_argv("ftwd", pt_like, "pt_2023", grid_recipe, Path("/f.parquet"))
check(argv[argv.index("--grid-source") + 1] == "s3://grid/v0.3/*.parquet", "the recipe's grid source")

argv = background.candidates_argv("ftwd", pooled, "ab_2020", recipe, Path("/f.parquet"))
check(argv[argv.index("--region") + 1] == "gaul1:1" and argv.count("--region") == 1
      and argv[argv.index("--region-cells") + 1] == str(background.cells_path(pooled, "ab_2020")),
      f"a pooled dataset: its own region and its cells: {argv}")
argv = background.candidates_argv("ftwd", pt_like, "pt_2023", recipe, Path("/f.parquet"))
check("--region-cells" not in argv, "a shared region needs no cells")
argv = background.select_argv("ftwd", pooled, {}, Path("ex.csv"), None, Path("o.parquet"), False)
check(argv.count("--coverage") == 3 and argv[argv.index("--coverage") + 1:][:2]
      == ["aa_2020", str(background.cells_path(pooled, "aa_2020"))], f"pooled coverage: {argv}")
argv = background.select_argv("ftwd", union, {}, Path("ex.csv"), None, Path("o.parquet"), False)
check(argv[argv.index("--coverage") + 1:][:2] == ["aa_2020", str(background.candidates_path(union, "aa_2020"))],
      f"a union's datasets cover their share of the split candidates: {argv}")
argv = background.ftwd_candidates_argv("ftwd", union.union_area, Path("u.parquet"), Path("o.parquet"), band_km=2,
                                       class_filter=Path("u.yaml"))
check(argv.count("--region") == 2 and argv[argv.index("--class-filter") + 1] == "u.yaml", f"union argv: {argv}")

aa = Source("aa", ("AAA",), ("aa_2020", "aa_2021"))
argv = background.select_argv("ftwd", aa, {"aa_2020": 5}, Path("ex.csv"), None, Path("o.parquet"), False)
check(argv.count("--candidates") == 2 and argv[argv.index("--candidates") + 1:][:4][:2] == ["aa_2020", "2020"],
      f"select argv: {argv}")
check("--previous" not in argv and "--drop-stale" not in argv, f"no previous: {argv}")
check(argv[argv.index("--candidates") + 4] == "5" and argv[argv.index("aa_2021") + 3] == "0", f"counts: {argv}")
argv = background.select_argv("ftwd", aa, {}, Path("ex.csv"), Path("p.parquet"), Path("o.parquet"), True)
check(argv[argv.index("--previous") + 1] == "p.parquet" and "--drop-stale" in argv, f"previous: {argv}")

# ---- exclude list and selection record --------------------------------------------------

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    con = duckdb.connect()
    chips = tmp / "chips.parquet"
    con.execute(f"""COPY (SELECT * FROM (VALUES ('aa_2020', 'c1'), ('zz_2020', 'c2'), ('zz_2021', 'c3'),
                                               ('yy_2019', 'c4')) t(dataset, id))
                    TO '{chips}' (FORMAT parquet)""")
    background.BACKGROUND = tmp / "records"
    (tmp / "records" / "aa").mkdir(parents=True)
    (tmp / "records" / "aa" / "exclude.csv").write_text("id,year,reason\nr1,,review\nr2,2021,review\n")
    n = background.write_exclude(aa, con, str(chips), tmp / "work" / "exclude.csv")
    with (tmp / "work" / "exclude.csv").open() as f:
        rows = sorted((r["id"], r["year"]) for r in csv.DictReader(f))
    check(rows == [("c2", "2020"), ("c3", "2021"), ("r1", ""), ("r2", "2021")],
          f"exclude: the record plus other datasets' chips of the source's years: {rows}")
    check(n == 4, f"exclude count: {n}")

    # A selection as select-background writes it, round-tripped through the record.
    selection = tmp / "selection.parquet"
    con.execute("INSTALL spatial; LOAD spatial;")
    con.execute(f"""COPY (SELECT * FROM (VALUES
        ('c9', 'aa_2021', 2021, 'ocean', 0.0::DOUBLE, 1.5::DOUBLE, 0, 0.0::DOUBLE, 3.25::DOUBLE, false, ST_GeomFromText('POLYGON((0 0,1 0,1 1,0 1,0 0))')),
        ('c8', 'aa_2020', 2020, 'land', 100.0, 0.0, 2, 12.5, 0.0, true, ST_GeomFromText('POLYGON((1 0,2 0,2 1,1 1,1 0))'))
        ) t(id, source_dataset, year, background_class, land_pct, distance_to_land_km, source_polygons,
            unfiltered_coverage_pct, distance_to_field_km, stale, geometry)) TO '{selection}' (FORMAT parquet)""")
    record = tmp / "records" / "aa" / "selection.csv"
    check(background.write_record(selection, record, con) == 2, "record rows")
    lines = record.read_text().splitlines()
    check(lines[0] == ",".join(background.SELECTION_COLUMNS), f"record header: {lines[0]}")
    check(lines[1] == "c8,aa_2020,2020,land,100.0,0.0,2,12.5,0.0,true", f"record sorted by dataset: {lines[1]}")
    check("POLYGON" not in record.read_text(), "the record has no geometry")

    # The record back as a previous selection: geometry from the candidates (c9 only).
    background.WORK = tmp / "work"
    cand = background.candidates_path(aa, "aa_2021")
    cand.parent.mkdir(parents=True, exist_ok=True)
    con.execute(f"COPY (SELECT 'c9' AS id, ST_GeomFromText('POLYGON((0 0,1 0,1 1,0 1,0 0))') AS geometry) "
                f"TO '{cand}' (FORMAT parquet)")
    con.execute(f"COPY (SELECT 'c7' AS id, ST_GeomFromText('POLYGON((5 0,6 0,6 1,5 1,5 0))') AS geometry) "
                f"TO '{background.candidates_path(aa, 'aa_2020')}' (FORMAT parquet)")
    previous = background.write_previous(aa, con, tmp / "work" / "previous.parquet")
    got = con.execute(f"""SELECT id, year, stale, land_pct, geometry IS NULL FROM read_parquet('{previous}')
                          ORDER BY id""").fetchall()
    check(got == [("c8", 2020, True, 100.0, True), ("c9", 2021, False, 0.0, False)],
          f"previous from the record: {got}")
    record.unlink()
    check(background.write_previous(aa, con, tmp / "work" / "p2.parquet") is None, "no record, no previous")

# ---- union fields and owners ------------------------------------------------------------

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    lv95 = tmp / "a.parquet"  # Swiss LV95 metres, as the cantonal files
    con.execute(f"""COPY (SELECT * FROM (VALUES ('wheat', ST_Point(2600000, 1200000)), ('forest', ST_Point(2600100, 1200000)),
                                                (NULL, ST_Point(2600200, 1200000))) t(crop, geom)) TO '{lv95}' (FORMAT parquet)""")
    lonlat = tmp / "b.parquet"
    con.execute(f"COPY (SELECT 'maize' AS crop, ST_Point(8.5, 47.4) AS geometry) TO '{lonlat}' (FORMAT parquet)")
    query = background.union_fields_query([
        ("aa_2025", lonlat, "geometry", "EPSG:4326", "crop IN ('maize')"),
        ("bb_2025", lv95, "geom", "EPSG:2056", "crop IN ('wheat')"),
    ])
    got = con.execute(f"SELECT register, {background.UNION_COLUMN}, round(ST_X(geometry), 2), round(ST_Y(geometry), 2) "
                      f"FROM ({query}) ORDER BY register, ST_X(geometry)").fetchall()
    check(got == [("aa_2025", "field", 8.5, 47.4), ("bb_2025", "field", 7.44, 46.95),
                  ("bb_2025", "other", 7.44, 46.95), ("bb_2025", "other", 7.44, 46.95)],
          f"union fields: each register's filter, a NULL class is not a field, LV95 to lon/lat: {got}")

parts = np.array([shapely.box(0, 0, 10, 10), shapely.box(10, 0, 20, 10), shapely.box(30, 0, 40, 10)])
owners = background.nearest_owner(shapely.points([(5, 5), (15, 5), (25, 5), (28, 5), (50, 50)]), parts, ["a", "b", "c"])
check(owners.tolist() == ["a", "b", "b", "c", "c"], f"centre's region, else the nearest: {owners.tolist()}")
check(background.nearest_owner(shapely.points(np.zeros((0, 2))), parts, ["a", "b", "c"]).size == 0, "no cells")

# ---- every register of a pooled source against its cells --------------------------------

from ftw_dataset_tools.api.background import FieldsSource  # noqa: E402
from ftw_dataset_tools.api.config import ClassFilter  # noqa: E402
from ftw_dataset_tools.api.geo import write_geoparquet  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    background.BACKGROUND, background.WORK = tmp / "records", tmp / "work"
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    # aa_2020's region holds c1 and c2 (x 0-2), ab_2021's c3 (x 10-11). ab_2021's file
    # also holds a wheat parcel in c1, outside its region, and forest (not kept) in c2.
    west = Source("es", (), ("aa_2020", "ab_2021"),
                  dataset_areas=(("aa_2020", background.Area(("AAA",))), ("ab_2021", background.Area(("BBB",)))))

    def cell(x: float) -> str:
        return f"ST_GeomFromText('POLYGON(({x} 0,{x + 1} 0,{x + 1} 1,{x} 1,{x} 0))')"

    def fields_file(name: str, rows: str) -> Path:
        path = tmp / f"{name}.parquet"
        write_geoparquet(path, conn=con, query=f"SELECT * FROM (VALUES {rows}) t(crop, geometry)")
        return path

    flt = tmp / "filter.yaml"
    flt.write_text("column: crop\ninclude: [wheat]\nexclude: [forest]\n")
    cf = ClassFilter.from_file(flt)
    registers = {
        "aa_2020": FieldsSource.open(fields_file("aa", "('wheat', ST_GeomFromText('POLYGON((5 5,6 5,6 6,5 6,5 5))'))"), cf),
        "ab_2021": FieldsSource.open(fields_file("ab", (
            "('wheat', ST_GeomFromText('POLYGON((0.4 0.4,0.6 0.4,0.6 0.6,0.4 0.6,0.4 0.4))')), "
            "('forest', ST_GeomFromText('POLYGON((1.4 0.4,1.6 0.4,1.6 0.6,1.4 0.6,1.4 0.4))')), "
            "('wheat', ST_GeomFromText('POLYGON((20 0,21 0,21 1,20 1,20 0))'))")), cf),
    }
    for dataset, ids in (("aa_2020", ("c1", "c2")), ("ab_2021", ("c3",))):
        path = background.candidates_path(west, dataset)
        path.parent.mkdir(parents=True, exist_ok=True)
        xs = {"c1": 0, "c2": 1, "c3": 10}
        write_geoparquet(path, conn=con, query=" UNION ALL ".join(
            f"SELECT '{i}' AS id, {cell(xs[i])} AS geometry" for i in ids))
    cells = background.candidate_cells(west, con)
    check(sorted(cells["id"]) == ["c1", "c2", "c3"], f"candidate cells of every dataset: {cells}")
    hits = background.kept_field_hits(con, registers, cells)
    check(hits == [("c1", "ab_2021", 1)],
          f"a cell of aa_2020's region holding a parcel ab_2021's filter keeps, outside ab_2021's region: {hits}")
    background.CELL_BATCH = 1  # one cell per pass gives the same hits
    check(background.kept_field_hits(con, registers, cells) == hits, "batches of cells")
    background.CELL_BATCH = 2000

    # `fields`: the committed selection against every register; c9 is in no candidates file.
    (tmp / "records" / "es").mkdir(parents=True)
    with (tmp / "records" / "es" / "selection.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(background.SELECTION_COLUMNS)
        for chip_id, dataset in (("c1", "aa_2020"), ("c2", "aa_2020"), ("c9", "aa_2020")):
            writer.writerow([chip_id, dataset, "2020", "land", 100, 0, 0, 0, 1, "false"])
    selected, unchecked = background.selected_cells(west, con)
    check(sorted(selected["id"]) == ["c1", "c2"] and unchecked == ["c9"], f"selected cells: {selected}, {unchecked}")
    real_register_fields, real_connect = background.register_fields, background._connect
    background.register_fields = lambda source: registers
    background._connect = lambda: con
    check(background.run_fields(west) == 1, "fields fails on a selected cell with a field")
    with background.field_hits_path(west).open() as f:
        got = [(r["id"], r["register"], r["kept_polygons"]) for r in csv.DictReader(f)]
    check(got == [("c1", "ab_2021", "1")], f"field_hits.csv: {got}")

    # `select` leaves the cell out in every year, before ftwd picks.
    chips = tmp / "chips.parquet"
    con.execute(f"""COPY (SELECT * FROM (VALUES ('aa_2020', 'k1'), ('ab_2021', 'k2')) t(dataset, id))
                    TO '{chips}' (FORMAT parquet)""")
    for dataset in west.datasets:
        background.cells_path(west, dataset).write_bytes(b"")
    seen = {}

    def fake_run(argv, **kwargs):
        exclude = Path(argv[argv.index("--exclude") + 1])
        with exclude.open() as f:
            seen["exclude"] = sorted((r["id"], r["year"]) for r in csv.DictReader(f))
        return background.subprocess.CompletedProcess(argv, 1)

    real_run = background.subprocess.run
    background.subprocess.run = fake_run
    try:
        background.run_select(west, "ftwd", str(chips), False)
    finally:
        background.subprocess.run = real_run
        background.register_fields, background._connect = real_register_fields, real_connect
    check(seen.get("exclude") == [("c1", "")], f"select leaves out c1 in every year: {seen}")

# ---- contact sheets -----------------------------------------------------------------------

import background_sheet  # noqa: E402

rgb = np.array([[[0, 1500], [3000, 6000]], [[0, 1500], [3000, -32768]], [[0, 1500], [3000, 100]]], dtype=np.int16)
img = background_sheet.stretch(rgb, -32768)
check(img.shape == (2, 2, 3) and img[0, 0].tolist() == [0, 0, 0] and img[0, 1].tolist() == [157, 157, 157]
      and img[1, 0].tolist() == [255, 255, 255] and img[1, 1].tolist() == [0, 0, 0],
      f"fixed stretch 0-3000 with gamma 0.7, nodata black: {img.tolist()}")
dark = background_sheet.stretch(np.full((3, 2, 2), 150, dtype=np.int16), None)
check(dark.max() == 31, f"a dark chip (water) stays dark, not stretched to its own range: {dark.max()}")
nan = background_sheet.stretch(np.array([[[np.nan, 3000.0]]] * 3), float("nan"))
check(nan[0].tolist() == [[0, 0, 0], [255, 255, 255]], f"NaN nodata black: {nan.tolist()}")
check(background_sheet.clearest_other({"q1": 0.0, "q2": 5.0, "q4": 0.0}) == "q4", "least obscured, ties in order")
snow = np.full((3, 10, 10), 6000, dtype=np.int16)  # white everywhere
clear = np.full((3, 10, 10), 800, dtype=np.int16)
clear[:, 0, :] = -32768  # one row of nodata: 10%
check(background_sheet.obscured_share(snow, -32768) == 100.0 and background_sheet.obscured_share(clear, -32768) == 10.0,
      "snow and cloud count as obscured, like nodata")
bright_rock = np.full((3, 10, 10), 2000, dtype=np.int16)
check(background_sheet.obscured_share(bright_rock, None) == 0.0, "bright land under the white threshold is not obscured")
scores = {"q2": background_sheet.obscured_share(snow, -32768), "q4": background_sheet.obscured_share(clear, -32768)}
check(background_sheet.clearest_other(scores) == "q4", "a snowy quarter without nodata loses to a clear one with some")
check(background_sheet.clearest_other({"q1": None, "q2": 50.0}) == "q2", "unknown nodata last")
check(background_sheet.clearest_other({}) is None, "no other quarter")

try:
    import rasterio
    from rasterio.transform import from_origin
except ImportError:
    rasterio = None
if rasterio is not None:
    with tempfile.TemporaryDirectory() as tmp:
        run = Path(tmp) / "run"
        for k in range(3):
            chip_dir = run / "chips" / "32UNA" / f"ftw-32UNA000{k}_2023"
            chip_dir.mkdir(parents=True)
            for quarter in ("q1", "q2", "q3", "q4"):
                with rasterio.open(chip_dir / f"ftw-32UNA000{k}_2023_{quarter}_image_s2.tif", "w", driver="GTiff",
                                   width=4, height=4, count=4, dtype="int16", nodata=-32768,
                                   transform=from_origin(0, 4, 1, 1)) as dst:
                    dst.write(np.full((4, 4, 4), 500 * (k + 1), dtype=np.int16))
                    dst.descriptions = ("red", "green", "blue", "nir")
        con = duckdb.connect()
        con.execute(f"""COPY (SELECT * FROM (VALUES ('ftw-32UNA0000', 'land', 'xx_2023'), ('ftw-32UNA0001', 'ocean', 'xx_2023'))
                        t(id, background_class, source_dataset)) TO '{run / "xx_chips.parquet"}' (FORMAT parquet)""")
        chips = background_sheet.chips_in(run)
        check([(c.item_id, c.background_class) for c in chips]
              == [("ftw-32UNA0000_2023", "land"), ("ftw-32UNA0001_2023", "ocean"), ("ftw-32UNA0002_2023", "")],
              f"chips of a run with their labels: {chips}")
        out = Path(tmp) / "sheets"
        check(background_sheet.write_sheets(chips, out, per_sheet=2) == 2, "two sheets of two")
        with (out / "index.csv").open() as f:
            index = list(csv.DictReader(f))
        check([(r["sheet"], r["number"], r["id"], r["year"], r["other_quarter"]) for r in index]
              == [("sheet_001.jpg", "1", "ftw-32UNA0000", "2023", "q2"), ("sheet_001.jpg", "2", "ftw-32UNA0001", "2023", "q2"),
                  ("sheet_002.jpg", "3", "ftw-32UNA0002", "2023", "q2")], f"index: {index}")
        check((out / "sheet_002.jpg").is_file(), "sheets written")

# A dataset's recipe calls unlabelled land background only inside its ADMIN_EXTENTS units,
# which must hold the whole region its background chips come from.
import new_dataset  # noqa: E402

for _source in regions.sources.values():
    for _dataset in _source.datasets:
        if _dataset in regions.reviewed_only:  # its labels aren't used as complete
            continue
        _region = _source.own_area(_dataset)
        _units, _left_out = new_dataset.admin_extent_area(_dataset) or ((), ())
        check(set(_region.region) <= set(_units) and set(_left_out) <= set(_region.exclude),
              f"{_dataset}: ADMIN_EXTENTS {_units} less {_left_out} doesn't cover its region {_region}")
        if _source.name not in ("de_nds", "fi"):
            check((_units, _left_out) == (_region.region, _region.exclude),
                  f"{_dataset}: ADMIN_EXTENTS differs from its region {_region}")

if errors:
    for e in errors:
        print(f"FAIL   {e}")
    raise SystemExit(1)
print("ok     background regions and tool")
