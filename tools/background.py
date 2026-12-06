#!/usr/bin/env python3
"""Background chips per source: the region gate, the candidates and the frozen selection.

    uv run python tools/background.py check                 # regions.yaml against the manifest
    uv run python tools/background.py gate                  # every source, staged chips table
    uv run python tools/background.py gate at dk --chips <chips.parquet or URL>
    uv run python tools/background.py candidates at         # one candidates file per dataset
    uv run python tools/background.py select at             # pick, freeze in selection.csv

A background chip is a grid cell of a source's region with no field after the class
filter (fieldsoftheworld/benchmark-data-catalog#62). ``datasets/background/regions.yaml``
declares each wall-to-wall source's region as GAUL 2024 units, the units it leaves out,
and its datasets; this tool works from it:

- ``check``: every published dataset is in exactly one source or in ``not_eligible``,
  sources hold only wall-to-wall datasets without a label extent, the units parse.
  ``tests/test_background.py`` runs the same check.
- ``gate``: at least ``GATE_SHARE`` of each dataset's chips must lie in its region: a
  chip's centre inside the region's land (excluded units left out) or within the sea
  band of it. A wrong unit, or one left out that the data covers, fails here. The chips
  come from the root chips table (``staging/chips/chips.parquet`` by default, the
  published one with ``--chips``). It also lists the region's first-level units that
  hold no chip: a unit the register may not cover, which would need ``exclude``. Read
  only; needs the GAUL layer on Source Cooperative.
- ``candidates``: ``ftwd background-candidates`` per dataset, on the recipe's source
  file (ftwd's source cache) with its class filter, into
  ``work/background/<source>/<dataset>_candidates.parquet``.
- ``select``: ``ftwd select-background`` over the source's candidates. The previous
  selection is the committed ``datasets/background/<source>/selection.csv`` (its chips
  are kept with their year, new picks never repeat one); left out are the committed
  ``exclude.csv`` (review rejections, decided stale picks; ``id``, optional ``year``,
  ``reason``) and, per year, the chips of every other dataset of that year (from the
  chips table). The new selection is written to ``work/background/<source>/
  selection.parquet`` and, without its geometry, back to ``selection.csv``: review the
  diff and commit it.

``candidates`` and ``select`` run ftwd's commands (ftwd 546433a or later, ``--ftwd``
names the executable); ``gate`` imports ftwd's region code from this interpreter.
Nothing here builds a chip or writes to the bucket.
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tracking  # noqa: E402
from common import PUBLIC_BASE, ROOT, STAGING, load_manifest  # noqa: E402

BACKGROUND = ROOT / "datasets" / "background"
REGIONS = BACKGROUND / "regions.yaml"
WORK = ROOT / "work" / "background"
STAGED_CHIPS = STAGING / "chips" / "chips.parquet"
PUBLISHED_CHIPS = f"{PUBLIC_BASE}/chips/chips.parquet"

#: Share of a dataset's chips that must lie in its declared region.
GATE_SHARE = 0.99
#: tracking.csv's wall_to_wall value for a source labelled everywhere.
WALL_TO_WALL = "Yes"
#: Columns of the committed selection record: the selection without its geometry.
SELECTION_COLUMNS = (
    "id",
    "source_dataset",
    "year",
    "background_class",
    "land_pct",
    "distance_to_land_km",
    "source_polygons",
    "unfiltered_coverage_pct",
    "distance_to_field_km",
    "stale",
)
_UNIT = re.compile(r"^(?:gaul[12]:\d+|[A-Za-z]{3})$")
_SOURCE = re.compile(r"^[a-z][a-z0-9_]*$")


@dataclass(frozen=True)
class Source:
    """One source's background region and datasets."""

    name: str
    region: tuple[str, ...]
    datasets: tuple[str, ...]
    exclude: tuple[str, ...] = ()
    band_km: float = 2.0

    @property
    def record_dir(self) -> Path:
        return BACKGROUND / self.name


@dataclass(frozen=True)
class Regions:
    """``regions.yaml``: the sources and the datasets that get no background chips."""

    sources: dict[str, Source]
    not_eligible: dict[str, str] = field(default_factory=dict)


def load_regions(path: Path = REGIONS) -> Regions:
    """Read ``regions.yaml``; raises SystemExit on a malformed entry."""
    import yaml

    data = yaml.safe_load(path.read_text()) or {}
    band = float(data.get("band_km", 2.0))
    sources = {}
    for name, entry in (data.get("sources") or {}).items():
        if not isinstance(entry, dict):
            raise SystemExit(f"{path.name}: source {name} must be a mapping")
        sources[name] = Source(
            name=str(name),
            region=tuple(str(u) for u in entry.get("region") or ()),
            datasets=tuple(str(d) for d in entry.get("datasets") or ()),
            exclude=tuple(str(u) for u in entry.get("exclude") or ()),
            band_km=band,
        )
    not_eligible = {str(k): str(v) for k, v in (data.get("not_eligible") or {}).items()}
    return Regions(sources, not_eligible)


# --------------------------------------------------------------------------- check


def _source_problems(source: Source, rows: dict[str, dict], recipes: dict[str, dict]) -> list[str]:
    problems = []
    if not _SOURCE.match(source.name):
        problems.append(f"{source.name}: source names are lower-case ids")
    if not source.region:
        problems.append(f"{source.name}: no region")
    if not source.datasets:
        problems.append(f"{source.name}: no datasets")
    for unit in (*source.region, *source.exclude):
        if not _UNIT.match(unit):
            problems.append(f"{source.name}: unit {unit!r} is not an ISO3 code or gaul1:/gaul2:<code>")
    years = []
    for dataset in source.datasets:
        row = rows.get(dataset)
        if row is None:
            problems.append(f"{source.name}: {dataset} has no tracking.csv row")
            continue
        years.append(row["year"])
        if row.get("wall_to_wall") != WALL_TO_WALL:
            problems.append(f"{source.name}: {dataset} is not wall-to-wall ({row.get('wall_to_wall')!r})")
        masks = ((recipes.get(dataset) or {}).get("stages") or {}).get("masks") or {}
        if masks.get("label_extent") or masks.get("presence_only"):
            problems.append(f"{source.name}: {dataset} has a label extent or presence-only labels")
    if len(set(years)) != len(years):
        problems.append(f"{source.name}: two datasets in one year ({sorted(years)}); a cell gets one year")
    return problems


def check_regions(
    regions: Regions, published: set[str], rows: dict[str, dict], recipes: dict[str, dict]
) -> list[str]:
    """What is wrong with ``regions`` against the published datasets; empty when nothing."""
    problems = []
    placed: dict[str, str] = {}
    for source in regions.sources.values():
        problems += _source_problems(source, rows, recipes)
        for dataset in source.datasets:
            if dataset in placed:
                problems.append(f"{dataset} is in sources {placed[dataset]} and {source.name}")
            placed[dataset] = source.name
    for dataset in regions.not_eligible:
        if dataset in placed:
            problems.append(f"{dataset} is in source {placed[dataset]} and in not_eligible")
    listed = set(placed) | set(regions.not_eligible)
    problems += [f"{d} is published but in no source and not in not_eligible" for d in sorted(published - listed)]
    problems += [f"{d} is not a published dataset" for d in sorted(listed - published)]
    return problems


def _recipes(datasets: set[str]) -> dict[str, dict]:
    import yaml

    out = {}
    for dataset in datasets:
        path = ROOT / "datasets" / f"{dataset}.yaml"
        if path.is_file():
            out[dataset] = yaml.safe_load(path.read_text()) or {}
    return out


def run_check(regions: Regions) -> list[str]:
    published = set(load_manifest()["datasets"])
    rows = {r["dataset_id"]: r for r in tracking.load()}
    return check_regions(regions, published, rows, _recipes(published))


# --------------------------------------------------------------------------- gate


@dataclass(frozen=True)
class GateRow:
    """One dataset's chips against its source's region."""

    source: str
    dataset: str
    chips: int
    inside: int
    left_out: int = 0  # in the source's excluded units, not counted in ``chips``

    @property
    def share(self) -> float:
        return self.inside / self.chips if self.chips else 0.0

    @property
    def passed(self) -> bool:
        return self.chips > 0 and self.share >= GATE_SHARE


def inside_region(points, own, band_m: float):
    """Whether each point (shapely points in the region's metric CRS) lies in ``own`` or
    within ``band_m`` of it. ``own`` holds the region's polygon parts."""
    import numpy as np
    import shapely

    out = np.zeros(len(points), bool)
    if len(points) and len(own):
        tree = shapely.STRtree(own)
        out[tree.query(points, predicate="dwithin", distance=band_m)[0]] = True
    return out


def _centres(con, chips: str, datasets: tuple[str, ...]):
    """Dataset and chip centre (lon, lat) of each chip of ``datasets`` in the chips table."""
    return con.execute(
        f"""SELECT dataset, ST_X(ST_Centroid(geometry)) AS x, ST_Y(ST_Centroid(geometry)) AS y
            FROM read_parquet('{chips}') WHERE dataset IN (SELECT unnest(?))""",
        [list(datasets)],
    ).fetchdf()


def _project_points(frame, crs):
    import shapely
    from ftw_dataset_tools.api.chip_grid import reprojector

    lonlat = frame[["x", "y"]].to_numpy(float)
    return shapely.points(reprojector("EPSG:4326", crs)(lonlat)) if len(lonlat) else shapely.points([])


def _empty_units(con, source: Source, frame) -> list[str]:
    """First-level units of the region holding no chip centre, less excluded gaul1 units.

    Only gaul1 exclusions are recognised here; a unit with a gaul2 exclusion is listed.
    """
    from ftw_dataset_tools.api.admin_names import GAUL_SOURCE
    from ftw_dataset_tools.api.background import RegionUnits

    units = RegionUnits.parse(source.region)
    con.register("_gate_centres", frame)
    try:
        rows = con.execute(
            f"""SELECT u.gaul1_code, any_value(u.gaul1_name) AS name, count(c.x) AS chips
                FROM read_parquet('{GAUL_SOURCE}') u
                LEFT JOIN _gate_centres c ON ST_Contains(u.geometry, ST_Point(c.x, c.y))
                WHERE {units.condition()} GROUP BY u.gaul1_code ORDER BY u.gaul1_code"""
        ).fetchall()
    finally:
        con.unregister("_gate_centres")
    left_out = {int(u.split(":")[1]) for u in source.exclude if u.startswith("gaul1:")}
    return [f"gaul1:{code} {name}" for code, name, n in rows if n == 0 and code not in left_out]


def gate_source(con, source: Source, chips: str) -> tuple[list[GateRow], list[str]]:
    """The gate rows of ``source``'s datasets, and its first-level units without chips."""
    import numpy as np
    from ftw_dataset_tools.api.background import RegionUnits, load_region

    region = load_region(
        con,
        RegionUnits.parse(source.region),
        exclude=RegionUnits.parse(source.exclude) if source.exclude else None,
        band_km=source.band_km,
    )
    frame = _centres(con, chips, source.datasets)
    band_m = source.band_km * 1000
    inside = inside_region(_project_points(frame, region.crs), region.own, band_m)
    left_out = np.zeros(len(frame), bool)
    if source.exclude:
        excluded = load_region(con, RegionUnits.parse(source.exclude), band_km=source.band_km)
        left_out = inside_region(_project_points(frame, excluded.crs), excluded.own, band_m) & ~inside
    return gate_rows(source, frame["dataset"].to_numpy(), inside, left_out), _empty_units(con, source, frame)


def gate_rows(source: Source, datasets, inside, left_out) -> list[GateRow]:
    """Per dataset of ``source``: its chips outside the excluded units, and those in the region.

    Chips in units the source leaves out on purpose (``exclude``) are counted apart: the
    gate is about units missing from the region, not units left out of it.
    """
    rows = []
    for dataset in source.datasets:
        mine = datasets == dataset
        counted = mine & ~left_out
        rows.append(GateRow(source.name, dataset, int(counted.sum()), int((inside & counted).sum()),
                            int((mine & left_out).sum())))
    return rows


def _connect():
    import duckdb
    from ftw_dataset_tools.api.geo import configure_source_coop_s3, ensure_spatial_loaded

    con = duckdb.connect()
    con.execute("SET enable_progress_bar = false")
    ensure_spatial_loaded(con)
    configure_source_coop_s3(con)
    return con


def run_gate(regions: Regions, names: list[str], chips: str) -> int:
    con = _connect()
    failed = []
    for name in names:
        rows, empty = gate_source(con, regions.sources[name], chips)
        for row in rows:
            verdict = "ok  " if row.passed else "FAIL"
            extra = f" ({row.left_out:,} more in excluded units)" if row.left_out else ""
            print(f"{verdict} {row.source:8} {row.dataset:14} {row.inside:>8,}/{row.chips:<8,} "
                  f"{100 * row.share:6.2f}% in the region{extra}", flush=True)
            if not row.passed:
                failed.append(row.dataset)
        if empty:
            print(f"note {name:8} first-level units without chips: {'; '.join(empty)}", flush=True)
    print(f"\n{len(failed)} dataset(s) under {100 * GATE_SHARE:g}%: {', '.join(failed) or 'none'}")
    return 1 if failed else 0


# --------------------------------------------------------------------------- candidates


def candidates_path(source: Source, dataset: str) -> Path:
    return WORK / source.name / f"{dataset}_candidates.parquet"


def candidates_argv(ftwd: str, source: Source, dataset: str, recipe: dict, fields: Path) -> list[str]:
    """The ``ftwd background-candidates`` argv for one dataset of ``source``."""
    argv = [ftwd, "background-candidates", str(fields)]
    for unit in source.region:
        argv += ["--region", unit]
    for unit in source.exclude:
        argv += ["--exclude-region", unit]
    class_filter = ((recipe.get("stages") or {}).get("masks") or {}).get("class_filter")
    if class_filter:
        argv += ["--class-filter", str(ROOT / "datasets" / class_filter)]
    grid = ((recipe.get("stages") or {}).get("chips") or {}).get("grid_source")
    if grid:
        argv += ["--grid-source", grid]
    return argv + ["--band-km", f"{source.band_km:g}", "-o", str(candidates_path(source, dataset))]


def source_file(recipe: dict) -> Path:
    """The recipe's fields file on disk: a local path as is, a URL through ftwd's cache."""
    from ftw_dataset_tools.api.source import fetch_source

    ref = str(recipe["fields_file"])
    if "://" not in ref:
        return (ROOT / ref).resolve()
    cache = ((recipe.get("stages") or {}).get("fetch") or {}).get("cache_dir", "~/.cache/ftwd/sources")
    return fetch_source(ref, cache).local_path


def run_candidates(source: Source, ftwd: str) -> int:
    import yaml

    for dataset in source.datasets:
        recipe = yaml.safe_load((ROOT / "datasets" / f"{dataset}.yaml").read_text())
        candidates_path(source, dataset).parent.mkdir(parents=True, exist_ok=True)
        argv = candidates_argv(ftwd, source, dataset, recipe, source_file(recipe))
        print("$ " + " ".join(argv), flush=True)
        if subprocess.run(argv, cwd=ROOT, check=False).returncode != 0:
            return 1
    return 0


# --------------------------------------------------------------------------- select


def read_records(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def _year(dataset: str) -> int:
    return int(dataset.rsplit("_", 1)[1])


def write_exclude(source: Source, con, chips: str, out: Path) -> int:
    """The ids to leave out: the committed exclude record and other datasets' chips per year."""
    rows = [(r["id"], r.get("year") or "") for r in read_records(source.record_dir / "exclude.csv")]
    for dataset in source.datasets:
        year = _year(dataset)
        taken = con.execute(
            f"""SELECT DISTINCT id FROM read_parquet('{chips}')
                WHERE dataset NOT IN (SELECT unnest(?)) AND regexp_extract(dataset, '_(\\d{{4}})$', 1) = ?""",
            [list(source.datasets), str(year)],
        ).fetchall()
        rows += [(chip_id, str(year)) for (chip_id,) in taken]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "year"])
        writer.writerows(sorted(set(rows)))
    return len(set(rows))


def write_previous(source: Source, con, out: Path) -> Path | None:
    """The committed selection as the GeoParquet ``select-background --previous`` reads.

    The geometry comes from the source's candidates files; a cell in none of them (no
    longer a candidate in any year) gets none, and comes back stale.
    """
    record = source.record_dir / "selection.csv"
    if not read_records(record):
        return None
    union = " UNION ALL ".join(
        f"SELECT id, geometry FROM read_parquet('{candidates_path(source, d)}')" for d in source.datasets
    )
    from ftw_dataset_tools.api.geo import write_geoparquet

    casts = {"year": "BIGINT", "source_polygons": "BIGINT", "land_pct": "DOUBLE",
             "distance_to_land_km": "DOUBLE", "unfiltered_coverage_pct": "DOUBLE",
             "distance_to_field_km": "DOUBLE"}
    columns = ", ".join(
        "r.stale = 'true' AS stale" if c == "stale"
        else f"CAST(r.{c} AS {casts[c]}) AS {c}" if c in casts else f"r.{c}"
        for c in SELECTION_COLUMNS
    )
    write_geoparquet(
        out,
        conn=con,
        query=f"""
            SELECT {columns}, g.geometry FROM read_csv('{record}', all_varchar=true) r
            LEFT JOIN (SELECT id, any_value(geometry) AS geometry FROM ({union}) GROUP BY id) g
              ON g.id = r.id""",
    )
    return out


def write_record(selection: Path, record: Path, con) -> int:
    """Write the selection without its geometry as the committed record; returns its rows."""
    rows = con.execute(
        f"SELECT {', '.join(SELECTION_COLUMNS)} FROM read_parquet('{selection}') "
        "ORDER BY source_dataset, year, id"
    ).fetchall()
    record.parent.mkdir(parents=True, exist_ok=True)
    with record.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(SELECTION_COLUMNS)
        for row in rows:
            writer.writerow([_cell(v) for v in row])
    return len(rows)


def _cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def select_argv(ftwd: str, source: Source, counts: dict[str, int], exclude: Path,
                previous: Path | None, out: Path, drop_stale: bool) -> list[str]:
    argv = [ftwd, "select-background"]
    for dataset in source.datasets:
        argv += ["--candidates", dataset, str(_year(dataset)), str(candidates_path(source, dataset)),
                 str(counts.get(dataset, 0))]
    argv += ["--exclude", str(exclude), "-o", str(out)]
    if previous is not None:
        argv += ["--previous", str(previous)]
    if drop_stale:
        argv.append("--drop-stale")
    return argv


def run_select(source: Source, ftwd: str, chips: str, drop_stale: bool) -> int:
    missing = [str(candidates_path(source, d)) for d in source.datasets if not candidates_path(source, d).is_file()]
    if missing:
        print(f"error  no candidates (run `candidates {source.name}` first): {', '.join(missing)}")
        return 1
    con = _connect()
    work = WORK / source.name
    counts = dict(con.execute(
        f"SELECT dataset, count(*) FROM read_parquet('{chips}') WHERE dataset IN (SELECT unnest(?)) GROUP BY 1",
        [list(source.datasets)],
    ).fetchall())
    missing = [d for d in source.datasets if not counts.get(d)]
    if missing:
        print(f"error  no chips in {chips} for {', '.join(missing)}: stage the chips table first")
        return 1
    excluded = write_exclude(source, con, chips, work / "exclude.csv")
    previous = write_previous(source, con, work / "previous.parquet")
    out = work / "selection.parquet"
    argv = select_argv(ftwd, source, counts, work / "exclude.csv", previous, out, drop_stale)
    print(f"{excluded:,} ids left out; previous selection: {previous or 'none'}")
    print("$ " + " ".join(argv), flush=True)
    if subprocess.run(argv, cwd=ROOT, check=False).returncode != 0:
        return 1
    n = write_record(out, source.record_dir / "selection.csv", con)
    print(f"Wrote {n:,} chips to {(source.record_dir / 'selection.csv').relative_to(ROOT)}: review and commit it")
    return 0


# --------------------------------------------------------------------------- main


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="check regions.yaml against the manifest")
    gate = sub.add_parser("gate", help="share of each dataset's chips inside its region")
    gate.add_argument("sources", nargs="*", help="sources (default: all)")
    for name in ("candidates", "select"):
        p = sub.add_parser(name)
        p.add_argument("sources", nargs="+")
        p.add_argument("--ftwd", default=str(Path(sys.executable).with_name("ftwd")),
                       help="ftwd executable (546433a or later)")
    sub.choices["select"].add_argument("--drop-stale", action="store_true",
                                       help="leave out stale previous chips (add them to exclude.csv too)")
    for name in ("gate", "select"):
        sub.choices[name].add_argument(
            "--chips", default=None,
            help=f"chips table (default: {STAGED_CHIPS.relative_to(ROOT)} if present, else {PUBLISHED_CHIPS})")
    return parser.parse_args(argv)


def _chips_table(arg: str | None) -> str:
    if arg:
        return arg
    return str(STAGED_CHIPS) if STAGED_CHIPS.is_file() else PUBLISHED_CHIPS


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    regions = load_regions()
    problems = run_check(regions)
    if problems or args.command == "check":
        for p in problems:
            print(f"error  {p}")
        print("regions.yaml: ok" if not problems else f"{len(problems)} problem(s)")
        return 1 if problems else 0
    names = getattr(args, "sources", None) or sorted(regions.sources)
    unknown = [n for n in names if n not in regions.sources]
    if unknown:
        raise SystemExit(f"not a source in regions.yaml: {', '.join(unknown)}")
    if args.command == "gate":
        return run_gate(regions, names, _chips_table(args.chips))
    for name in names:
        source = regions.sources[name]
        code = (run_candidates(source, args.ftwd) if args.command == "candidates"
                else run_select(source, args.ftwd, _chips_table(args.chips), args.drop_stale))
        if code:
            return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
