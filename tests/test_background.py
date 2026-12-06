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
check(es is not None and set(es.exclude) == {"gaul1:3880", "gaul1:3883", "gaul1:3884", "gaul1:3892"},
      "es leaves out Andalucía, Cantabria, Castilla y León and Galicia")
pt = regions.sources.get("pt")
check(pt is not None and {"gaul1:3722", "gaul1:3723", "gaul1:3720"} <= set(pt.exclude),
      "pt leaves out Madeira and the Azores")
for dataset in ("ai4sf_ml_2021", "rw_rwanda_ml_2021", "wri_trazo_ml_2022", "glocab_2019", "lacuna_2020"):
    check(dataset in regions.not_eligible, f"{dataset} (label extent or presence-only) is not eligible")

# ---- check_regions on stand-ins -------------------------------------------------------

ROWS = {
    "aa_2020": {"year": "2020", "wall_to_wall": "Yes"},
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

if errors:
    for e in errors:
        print(f"FAIL   {e}")
    raise SystemExit(1)
print("ok     background regions and tool")
