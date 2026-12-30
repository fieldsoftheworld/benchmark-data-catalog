#!/usr/bin/env python3
"""Background chips per source: the region gate, the candidates and the frozen selection.

    uv run python tools/background.py check                 # regions.yaml against the manifest
    uv run python tools/background.py units                 # gaul_units.csv for the check (network)
    uv run python tools/background.py gate                  # every source, staged chips table
    uv run python tools/background.py gate at dk --chips <chips.parquet or URL>
    uv run python tools/background.py candidates at         # one candidates file per dataset
    uv run python tools/background.py select at             # pick, freeze in selection.csv
    uv run python tools/background.py fields es             # selected cells with a field in any register
    uv run python tools/background.py recipes at            # the background collections' recipes
    uv run python tools/background.py finalize at           # drop what staging must not upload
    uv run python tools/background.py verify at             # staged chips == selection, masks 0

A background chip is a grid cell of a source's region where no register of the source has a
field, after its class filter (fieldsoftheworld/benchmark-data-catalog#62). ``datasets/background/regions.yaml``
declares each wall-to-wall source's region as GAUL 2024 units, the units it leaves out,
and its datasets; this tool works from it:

- ``check``: every published dataset is in exactly one source or in ``not_eligible``,
  sources hold only wall-to-wall datasets (whose ``label_extent``, when set, matches
  their declared administrative region), the units parse.
  The regions of pooled datasets of one year must not overlap, compared by GAUL
  second-level unit from the committed ``gaul_units.csv`` (``units`` writes it), so a
  country and a unit inside it are caught. ``tests/test_background.py`` runs the same
  check.
- ``gate``: at least ``GATE_SHARE`` of each dataset's chips (a union source's chips
  together) must lie in its region (a union's: the union of its datasets'): a
  chip's centre inside the region's land (excluded units left out) or within the sea
  band of it. A wrong unit, or one left out that the data covers, fails here. The chips
  come from the root chips table (``staging/chips/chips.parquet`` by default, the
  published one with ``--chips``). It also lists the region's first-level units that
  hold no chip: a unit the register may not cover, which would need ``exclude``. Read
  only; needs the GAUL layer on Source Cooperative.
- ``candidates``: ``ftwd background-candidates`` per dataset, on the recipe's source
  file (ftwd's source cache) with its class filter, into
  ``work/background/<source>/<dataset>_candidates.parquet``; a pooled source's
  datasets also write the cells of their region (``<dataset>_cells.parquet``). A union
  source runs it once, on one file merging every dataset's polygons with whether its
  own class filter keeps them, in the union of their regions, and splits the cells
  among the datasets by the region holding their centre (else the nearest).
- ``select``: ``ftwd select-background`` over the source's candidates. The previous
  selection is the committed ``datasets/background/<source>/selection.csv`` (its chips
  are kept with their year, new picks never repeat one); left out are the committed
  ``exclude.csv`` (review rejections, decided stale picks; ``id``, optional ``year``,
  ``reason``) and, per year, the chips of every other dataset of that year (from the
  chips table). A pooled source passes each dataset's cells as its coverage, so a
  cell gets a year only from the datasets whose region holds it. A source with a region
  per dataset (pooled or union) also leaves out, in every year, the candidate cells
  that a polygon kept by any of its registers' class filters intersects, whatever that
  register's region or year: a pooled dataset's candidates were found only on its own
  file, and a register can hold parcels outside its region (es_2025's in Cataluña). They
  are listed in ``work/background/<source>/field_hits.csv``. The new selection is
  written to ``work/background/<source>/selection.parquet`` and, without its geometry,
  back to ``selection.csv``: review the diff and commit it.
- ``fields``: the same test on the committed ``selection.csv`` (geometry from the
  candidates files), for any source: lists each selected cell with a kept polygon in
  any register of the source, into ``field_hits.csv``; fails if there is one. Read only.

- ``recipes``, ``finalize``, ``verify``: the source's background collections, one per
  dataset with selected chips (``tools/background_collection.py`` has the details).

``candidates`` and ``select`` run ftwd's commands (ftwd with ``--region-cells`` and
``--coverage`` for pooled sources, ``--ftwd`` names the executable); ``gate`` imports ftwd's region code from this interpreter.
Nothing here builds a chip or writes to the bucket.
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import background_collection  # noqa: E402
import tracking  # noqa: E402
from common import PUBLIC_BASE, ROOT, STAGING, field_recipe_path, load_manifest  # noqa: E402

BACKGROUND = ROOT / "datasets" / "background"
REGIONS = BACKGROUND / "regions.yaml"
UNITS = BACKGROUND / "gaul_units.csv"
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
class Area:
    """A region as GAUL 2024 units, and the units of it left out."""

    region: tuple[str, ...]
    exclude: tuple[str, ...] = ()


@dataclass(frozen=True)
class Source:
    """One source's background region and datasets.

    The datasets share ``region`` and ``exclude``, unless ``dataset_areas`` gives each
    its own (``datasets`` written as a mapping in regions.yaml):

    - pooled (``union`` false): each dataset's candidates and gate use its own region,
      and a cell gets a year only from the datasets whose region holds it (es: the
      national register and the regional ones).
    - ``union``: the datasets are one register cut in pieces whose parcels cross the
      pieces' borders (ch: cantonal registers): the fields are the union of all their
      files, the region the union of their regions, and the gate is on that union. A
      picked cell goes to the dataset whose region holds its centre, else the nearest.
    """

    name: str
    region: tuple[str, ...]
    datasets: tuple[str, ...]
    exclude: tuple[str, ...] = ()
    band_km: float = 2.0
    dataset_areas: tuple[tuple[str, Area], ...] = ()
    union: bool = False

    @property
    def record_dir(self) -> Path:
        return BACKGROUND / self.name

    @property
    def pooled(self) -> bool:
        """Datasets with their own regions whose candidates are found one by one."""
        return bool(self.dataset_areas) and not self.union

    def own_area(self, dataset: str) -> Area:
        """The dataset's own region: its entry's, or the source's."""
        return dict(self.dataset_areas).get(dataset) or Area(self.region, self.exclude)

    @property
    def union_area(self) -> Area:
        """Every dataset's units together (the source's region for a shared one)."""
        if not self.dataset_areas:
            return Area(self.region, self.exclude)
        areas = [a for _, a in self.dataset_areas]
        return Area(tuple(dict.fromkeys(u for a in areas for u in a.region)),
                    tuple(dict.fromkeys(u for a in areas for u in a.exclude)))

    def area(self, dataset: str) -> Area:
        """The region a dataset's chips are gated on and its candidates found in."""
        return self.union_area if self.union else self.own_area(dataset)

    def area_groups(self) -> list[tuple[Area, tuple[str, ...]]]:
        """The source's distinct regions, each with its datasets, in dataset order."""
        groups: dict[Area, list[str]] = {}
        for dataset in self.datasets:
            groups.setdefault(self.area(dataset), []).append(dataset)
        return [(area, tuple(names)) for area, names in groups.items()]


@dataclass(frozen=True)
class Regions:
    """``regions.yaml``: the sources, the datasets that get no background chips, and the
    source datasets whose field labels can't be used as complete but whose reviewed chips stay."""

    sources: dict[str, Source]
    not_eligible: dict[str, str] = field(default_factory=dict)
    reviewed_only: dict[str, str] = field(default_factory=dict)


def _units(values) -> tuple[str, ...]:
    return tuple(str(u) for u in values or ())


def _source(name: str, entry, band: float, file: str) -> Source:
    """One ``sources`` entry; ``datasets`` is a list (one region) or a mapping (one each)."""
    if not isinstance(entry, dict):
        raise SystemExit(f"{file}: source {name} must be a mapping")
    datasets = entry.get("datasets") or ()
    union = bool(entry.get("union", False))
    if not isinstance(datasets, dict):
        if union:
            raise SystemExit(f"{file}: source {name}: union needs a region per dataset")
        return Source(str(name), _units(entry.get("region")), _units(datasets),
                      _units(entry.get("exclude")), band)
    if entry.get("region") or entry.get("exclude"):
        raise SystemExit(f"{file}: source {name}: give the region per dataset or for the source, not both")
    areas = []
    for dataset, own in datasets.items():
        if not isinstance(own, dict):
            raise SystemExit(f"{file}: source {name}: {dataset} needs a region")
        areas.append((str(dataset), Area(_units(own.get("region")), _units(own.get("exclude")))))
    source = Source(str(name), (), tuple(d for d, _ in areas), (), band, tuple(areas), union)
    if union:  # the union is the source's region
        source = replace(source, region=source.union_area.region, exclude=source.union_area.exclude)
    return source


def load_regions(path: Path = REGIONS) -> Regions:
    """Read ``regions.yaml``; raises SystemExit on a malformed entry."""
    import yaml

    data = yaml.safe_load(path.read_text()) or {}
    band = float(data.get("band_km", 2.0))
    sources = {str(name): _source(name, entry, band, path.name)
               for name, entry in (data.get("sources") or {}).items()}
    not_eligible = {str(k): str(v) for k, v in (data.get("not_eligible") or {}).items()}
    reviewed_only = {str(k): str(v) for k, v in (data.get("reviewed_only") or {}).items()}
    return Regions(sources, not_eligible, reviewed_only)


# --------------------------------------------------------------------------- check


def _source_problems(source: Source, rows: dict[str, dict], recipes: dict[str, dict],
                     units: UnitTable | None = None, reviewed_only=()) -> list[str]:
    problems = []
    if not _SOURCE.match(source.name):
        problems.append(f"{source.name}: source names are lower-case ids")
    if not source.datasets:
        problems.append(f"{source.name}: no datasets")
    for area, names in source.area_groups():
        if not area.region:
            problems.append(f"{source.name}: no region for {', '.join(names)}")
    areas = [source.own_area(d) for d in source.datasets]
    for unit in dict.fromkeys(u for a in areas for u in (*a.region, *a.exclude)):
        if not _UNIT.match(unit):
            problems.append(f"{source.name}: unit {unit!r} is not an ISO3 code or gaul1:/gaul2:<code>")
    years = []
    for dataset in source.datasets:
        row = rows.get(dataset)
        if row is None:
            problems.append(f"{source.name}: {dataset} has no tracking.csv row")
            continue
        years.append(row["year"])
        if dataset in reviewed_only:
            continue
        if row.get("wall_to_wall") != WALL_TO_WALL:
            problems.append(f"{source.name}: {dataset} is not wall-to-wall ({row.get('wall_to_wall')!r})")
        masks = ((recipes.get(dataset) or {}).get("stages") or {}).get("masks") or {}
        if masks.get("presence_only"):
            problems.append(f"{source.name}: {dataset} has presence-only labels")
        elif masks.get("label_extent"):
            from new_dataset import admin_extent_area

            expected_area = source.own_area(dataset)
            if admin_extent_area(dataset, row) != (expected_area.region, expected_area.exclude):
                problems.append(
                    f"{source.name}: {dataset} has a non-administrative label extent "
                    f"(does not match regions.yaml {expected_area.region})"
                )
    return problems + _year_problems(source, rows, units)


@dataclass(frozen=True)
class UnitTable:
    """Which GAUL 2024 second-level units each unit holds: ``gaul_units.csv``, the units
    of the countries regions.yaml uses (``background.py units`` writes it)."""

    rows: tuple[tuple[str, int, int], ...]  # (iso3, gaul1, gaul2)

    @classmethod
    def load(cls, path: Path | None = None) -> UnitTable:
        path = path or UNITS
        with path.open(newline="") as f:
            return cls(tuple((r["iso3_code"], int(r["gaul1_code"]), int(r["gaul2_code"])) for r in csv.DictReader(f)))

    def gaul2(self, unit: str) -> frozenset[int] | None:
        """The second-level units of ``unit`` (AUT, gaul1:1, gaul2:5); None when unknown."""
        if unit.startswith("gaul1:"):
            found = {g2 for _, g1, g2 in self.rows if g1 == int(unit[6:])}
        elif unit.startswith("gaul2:"):
            found = {g2 for _, _, g2 in self.rows if g2 == int(unit[6:])}
        else:
            found = {g2 for iso3, _, g2 in self.rows if iso3 == unit}
        return frozenset(found) or None

    def area(self, area: Area) -> frozenset[int]:
        """The second-level units of a region less those of its excluded units."""
        def units(values):
            return frozenset().union(*(self.gaul2(u) or () for u in values))
        return units(area.region) - units(area.exclude)


def _unknown_units(source: Source, units: UnitTable) -> list[str]:
    areas = [source.own_area(d) for d in source.datasets]
    return [f"{source.name}: unit {u} is not in {UNITS.name}; run `tools/background.py units`"
            for u in dict.fromkeys(u for a in areas for u in (*a.region, *a.exclude))
            if _UNIT.match(u) and units.gaul2(u) is None]


def _overlaps(source: Source, year: str, names: list[str], units: UnitTable | None) -> list[str]:
    """Pooled datasets of one year whose regions (less their excluded units) share land:
    a country and a unit inside it, or two units one inside the other, included."""
    problems = []
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            a, b = source.own_area(first), source.own_area(second)
            if units is None:  # without the table, only the unit codes are compared
                shared = len(set(a.region) & set(b.region))
            else:
                shared = len(units.area(a) & units.area(b))
            if shared:
                problems.append(f"{source.name}: {first} and {second} ({year}) overlap in {shared} "
                                "unit(s); a cell would have two datasets of its year")
    return problems


def _year_problems(source: Source, rows: dict[str, dict], units: UnitTable | None = None) -> list[str]:
    """Datasets sharing a region need a year each; a union is one year; the regions of
    pooled datasets of one year must not overlap (compared by second-level unit, so a
    country and a unit inside it are caught)."""
    years: dict[str, list[str]] = {}
    for dataset in source.datasets:
        if dataset in rows:
            years.setdefault(rows[dataset]["year"], []).append(dataset)
    if source.union:
        return [f"{source.name}: a union is one register in pieces, so one year ({sorted(years)})"] if len(years) > 1 else []
    problems = _unknown_units(source, units) if units is not None else []
    for year, names in sorted(years.items()):
        if len(names) < 2:
            continue
        if not source.pooled:
            problems.append(f"{source.name}: two datasets in one year ({', '.join(names)}); a cell gets one year")
            continue
        problems += _overlaps(source, year, names, units)
    return problems


def check_regions(
    regions: Regions, published: set[str], rows: dict[str, dict], recipes: dict[str, dict],
    units: UnitTable | None = None,
) -> list[str]:
    """What is wrong with ``regions`` against the published datasets; empty when nothing.

    With ``units`` the units must be in the table and pooled regions are compared by
    second-level unit; without it only by unit code.
    """
    problems = []
    placed: dict[str, str] = {}
    for source in regions.sources.values():
        problems += _source_problems(source, rows, recipes, units, regions.reviewed_only)
        for dataset in source.datasets:
            if dataset in placed:
                problems.append(f"{dataset} is in sources {placed[dataset]} and {source.name}")
            placed[dataset] = source.name
    for dataset in regions.not_eligible:
        if dataset in placed:
            problems.append(f"{dataset} is in source {placed[dataset]} and in not_eligible")
    listed = set(placed) | set(regions.not_eligible)
    problems += [f"{d} is published but in no source and not in not_eligible" for d in sorted(published - listed)]
    problems += [f"{d} is not a published dataset"
                 for d in sorted(listed - published - set(regions.reviewed_only))]
    problems += [f"{d} is reviewed_only but in no source" for d in sorted(set(regions.reviewed_only) - set(placed))]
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
    units = UnitTable.load() if UNITS.is_file() else None
    problems = [] if units else [f"{UNITS.relative_to(ROOT)} is missing; run `tools/background.py units`"]
    return problems + check_regions(regions, published, rows, _recipes(published), units)


def write_units(regions: Regions, path: Path | None = None) -> int:
    """Write ``gaul_units.csv``: the GAUL 2024 units of every country regions.yaml uses."""
    path = path or UNITS
    areas = [s.own_area(d) for s in regions.sources.values() for d in s.datasets]
    units = {u for a in areas for u in (*a.region, *a.exclude)}
    iso3 = sorted(u for u in units if not u.startswith("gaul"))
    codes = {lvl: sorted(int(u.split(":")[1]) for u in units if u.startswith(lvl + ":")) for lvl in ("gaul1", "gaul2")}
    con = _connect()
    try:
        return _write_units(con, path, iso3, codes)
    finally:
        con.close()


def _write_units(con, path: Path, iso3: list[str], codes: dict[str, list[int]]) -> int:
    from ftw_dataset_tools.api.admin_names import GAUL_SOURCE

    countries = con.execute(
        f"""SELECT DISTINCT iso3_code FROM read_parquet('{GAUL_SOURCE}')
            WHERE gaul1_code IN (SELECT unnest(?)) OR gaul2_code IN (SELECT unnest(?))""",
        [codes["gaul1"] or [-1], codes["gaul2"] or [-1]]).fetchall()
    iso3 = sorted(set(iso3) | {r[0] for r in countries})
    rows = con.execute(
        f"""SELECT DISTINCT iso3_code, gaul1_code, gaul2_code FROM read_parquet('{GAUL_SOURCE}')
            WHERE iso3_code IN (SELECT unnest(?)) ORDER BY ALL""", [iso3]).fetchall()
    with path.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["iso3_code", "gaul1_code", "gaul2_code"])
        writer.writerows(rows)
    return len(rows)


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


def _empty_units(con, area: Area, frame) -> list[str]:
    """First-level units of the region holding no chip centre, less excluded gaul1 units.

    Only gaul1 exclusions are recognised here; a unit with a gaul2 exclusion is listed.
    """
    from ftw_dataset_tools.api.admin_names import GAUL_SOURCE
    from ftw_dataset_tools.api.background import RegionUnits

    units = RegionUnits.parse(area.region)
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
    left_out = {int(u.split(":")[1]) for u in area.exclude if u.startswith("gaul1:")}
    return [f"gaul1:{code} {name}" for code, name, n in rows if n == 0 and code not in left_out]


def _in_area(con, area: Area, frame, band_km: float):
    """Per chip of ``frame``: inside ``area`` (or its band), and in its excluded units instead."""
    import numpy as np
    from ftw_dataset_tools.api.background import RegionUnits, load_region

    exclude = RegionUnits.parse(area.exclude) if area.exclude else None
    region = load_region(con, RegionUnits.parse(area.region), exclude=exclude, band_km=band_km)
    band_m = band_km * 1000
    inside = inside_region(_project_points(frame, region.crs), region.own, band_m)
    left_out = np.zeros(len(frame), bool)
    if exclude is not None:
        excluded = load_region(con, exclude, band_km=band_km)
        left_out = inside_region(_project_points(frame, excluded.crs), excluded.own, band_m) & ~inside
    return inside, left_out


def gate_source(con, source: Source, chips: str) -> tuple[list[GateRow], list[str]]:
    """The gate rows of ``source``'s datasets, and its first-level units without chips.

    Each dataset is gated on its region (:meth:`Source.area`): a pooled source's
    datasets each on their own, a union's all on the union.
    """
    frame = _centres(con, chips, source.datasets)
    rows, empty = {}, []
    for area, names in source.area_groups():
        part = frame[frame["dataset"].isin(names)].reset_index(drop=True)
        inside, left_out = _in_area(con, area, part, source.band_km)
        for row in gate_rows(source, part["dataset"].to_numpy(), inside, left_out, names):
            rows[row.dataset] = row
        prefix = f"{', '.join(names)}: " if source.pooled else ""
        empty += [prefix + unit for unit in _empty_units(con, area, part)]
    return [rows[d] for d in source.datasets], empty


def gate_rows(source: Source, datasets, inside, left_out, names=None) -> list[GateRow]:
    """Per dataset of ``source`` (or of ``names``): its chips outside the excluded units,
    and those in the region.

    Chips in units the source leaves out on purpose (``exclude``) are counted apart: the
    gate is about units missing from the region, not units left out of it.
    """
    rows = []
    for dataset in names or source.datasets:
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


def union_row(source: Source, rows: list[GateRow]) -> GateRow:
    """A union source's gate: all its datasets' chips together against the union.

    Each cantonal register also holds a few parcels abroad or in cantons without a
    dataset, which a small canton's share cannot absorb; the region is the union's, so
    the union's chips are what must lie in it.
    """
    return GateRow(source.name, "(union)", sum(r.chips for r in rows), sum(r.inside for r in rows),
                   sum(r.left_out for r in rows))


def gated_rows(source: Source, rows: list[GateRow]) -> tuple[list[tuple[str, GateRow]], list[str]]:
    """(verdict, row) to print, and what failed: per dataset, or for a union its total
    (its datasets then shown for information)."""
    if not source.union:
        lines = [("ok  " if r.passed else "FAIL", r) for r in rows]
        return lines, [r.dataset for r in rows if not r.passed]
    total = union_row(source, rows)
    lines = [("    ", r) for r in rows] + [("ok  " if total.passed else "FAIL", total)]
    return lines, [] if total.passed else [f"{source.name} (union)"]


def run_gate(regions: Regions, names: list[str], chips: str) -> int:
    con = _connect()
    failed = []
    for name in names:
        source = regions.sources[name]
        rows, empty = gate_source(con, source, chips)
        lines, failures = gated_rows(source, rows)
        for verdict, row in lines:
            extra = f" ({row.left_out:,} more in excluded units)" if row.left_out else ""
            print(f"{verdict} {row.source:8} {row.dataset:14} {row.inside:>8,}/{row.chips:<8,} "
                  f"{100 * row.share:6.2f}% in the region{extra}", flush=True)
        failed += failures
        if empty:
            print(f"note {name:8} first-level units without chips: {'; '.join(empty)}", flush=True)
    print(f"\n{len(failed)} under {100 * GATE_SHARE:g}%: {', '.join(failed) or 'none'}")
    return 1 if failed else 0


# --------------------------------------------------------------------------- candidates


def candidates_path(source: Source, dataset: str) -> Path:
    return WORK / source.name / f"{dataset}_candidates.parquet"


def cells_path(source: Source, dataset: str) -> Path:
    """The cells of a pooled dataset's region (``--region-cells``), for ``--coverage``."""
    return WORK / source.name / f"{dataset}_cells.parquet"


def coverage_path(source: Source, dataset: str) -> Path:
    """The cells a dataset covers: its region's for a pooled source; for a union, its
    share of the split candidates (the shares do not overlap)."""
    return candidates_path(source, dataset) if source.union else cells_path(source, dataset)


def union_path(source: Source, kind: str) -> Path:
    """A union source's merged ``fields``, its ``filter`` or its ``candidates``."""
    suffix = ".yaml" if kind == "filter" else ".parquet"
    return WORK / source.name / f"{source.name}_union_{kind}{suffix}"


def _recipe_stage(recipe: dict, stage: str) -> dict:
    return (recipe.get("stages") or {}).get(stage) or {}


def ftwd_candidates_argv(ftwd: str, area: Area, fields: Path, out: Path, *, band_km: float,
                         class_filter: Path | None = None, grid: str | None = None,
                         region_cells: Path | None = None) -> list[str]:
    """The ``ftwd background-candidates`` argv for one fields file and region."""
    argv = [ftwd, "background-candidates", str(fields)]
    for unit in area.region:
        argv += ["--region", unit]
    for unit in area.exclude:
        argv += ["--exclude-region", unit]
    if class_filter is not None:
        argv += ["--class-filter", str(class_filter)]
    if grid:
        argv += ["--grid-source", grid]
    if region_cells is not None:
        argv += ["--region-cells", str(region_cells)]
    return argv + ["--band-km", f"{band_km:g}", "-o", str(out)]


def candidates_argv(ftwd: str, source: Source, dataset: str, recipe: dict, fields: Path) -> list[str]:
    """The ``ftwd background-candidates`` argv for one dataset of ``source``.

    A pooled dataset also writes the cells of its region, for ``select --coverage``.
    """
    class_filter = _recipe_stage(recipe, "masks").get("class_filter")
    return ftwd_candidates_argv(
        ftwd, source.area(dataset), fields, candidates_path(source, dataset), band_km=source.band_km,
        class_filter=ROOT / "datasets" / class_filter if class_filter else None,
        grid=_recipe_stage(recipe, "chips").get("grid_source"),
        region_cells=cells_path(source, dataset) if source.pooled else None,
    )


def source_file(recipe: dict) -> Path:
    """The recipe's fields file on disk: a local path as is, a URL through ftwd's cache."""
    from ftw_dataset_tools.api.source import fetch_source

    ref = str(recipe["fields_file"])
    if "://" not in ref:
        return (ROOT / ref).resolve()
    cache = _recipe_stage(recipe, "fetch").get("cache_dir", "~/.cache/ftwd/sources")
    return fetch_source(ref, cache).local_path


def _recipe(dataset: str) -> dict:
    import yaml

    return yaml.safe_load(field_recipe_path(dataset, ROOT / "datasets").read_text())


def _run(argv: list[str]) -> int:
    print("$ " + " ".join(argv), flush=True)
    return subprocess.run(argv, cwd=ROOT, check=False).returncode


def run_candidates(source: Source, ftwd: str) -> int:
    if source.union:
        return run_union_candidates(source, ftwd)
    for dataset in source.datasets:
        recipe = _recipe(dataset)
        candidates_path(source, dataset).parent.mkdir(parents=True, exist_ok=True)
        if _run(candidates_argv(ftwd, source, dataset, recipe, source_file(recipe))):
            return 1
    return 0


# ---- union sources: one fields file from every register, the candidates split back


#: The merged fields file's column saying whether a register's class filter keeps a polygon.
UNION_COLUMN = "background_field"


def _q(value) -> str:
    """A value for a single-quoted SQL literal."""
    return str(value).replace("'", "''")


def union_fields_query(parts: list[tuple[str, Path, str, str, str]]) -> str:
    """SQL for the merged fields of a union: (dataset, file, geometry column, its CRS, kept
    condition) per register. Each polygon keeps its register and whether that register's
    class filter keeps it ('field', else 'other'), in OGC:CRS84."""
    selects = []
    for dataset, path, geom, crs, kept in parts:
        geometry = f'"{geom}"'
        if crs not in ("OGC:CRS84", "EPSG:4326"):  # GeoParquet's EPSG:4326 is lon/lat too
            geometry = f"ST_Transform({geometry}, '{_q(crs)}', 'OGC:CRS84', always_xy := true)"
        selects.append(
            f"SELECT '{_q(dataset)}' AS register, "
            f"CASE WHEN COALESCE(({kept}), FALSE) THEN 'field' ELSE 'other' END AS {UNION_COLUMN}, "
            f"{geometry} AS geometry FROM read_parquet('{_q(path)}') "
            f'WHERE "{geom}" IS NOT NULL'
        )
    return " UNION ALL ".join(selects)


def _union_part(dataset: str, recipe: dict) -> tuple[str, Path, str, str, str]:
    from ftw_dataset_tools.api import class_filter as cf
    from ftw_dataset_tools.api.config import ClassFilter
    from ftw_dataset_tools.api.geo import detect_geometry_column, geoparquet_crs

    path = source_file(recipe)
    geom = detect_geometry_column(path) or "geometry"
    crs = geoparquet_crs(path, geom)
    authority = crs.to_authority()
    crs_text = ":".join(authority) if authority else crs.to_wkt()
    kept = "TRUE"
    filter_file = _recipe_stage(recipe, "masks").get("class_filter")
    if filter_file:
        flt = ClassFilter.from_file(ROOT / "datasets" / filter_file)
        column = cf.resolve_column(path, flt)
        flt.validate_against(cf.get_distinct_classes(path, column))
        kept = cf.include_condition(flt, column)
    return dataset, path, geom, crs_text, kept


def write_union_fields(source: Source, con) -> tuple[Path, Path, str | None]:
    """The merged fields file and the class filter that keeps its fields, and the grid.

    Raises SystemExit if the registers' recipes name different grids.
    """
    import yaml
    from ftw_dataset_tools.api.geo import write_geoparquet

    recipes = {d: _recipe(d) for d in source.datasets}
    grids = {_recipe_stage(r, "chips").get("grid_source") for r in recipes.values()}
    if len(grids) > 1:
        raise SystemExit(f"{source.name}: the registers' recipes name different grids: {sorted(map(str, grids))}")
    fields = union_path(source, "fields")
    query = union_fields_query([_union_part(d, r) for d, r in recipes.items()])
    write_geoparquet(fields, conn=con, query=query)
    flt = union_path(source, "filter")
    flt.write_text(yaml.safe_dump({"column": UNION_COLUMN, "include": ["field"], "exclude": ["other"]}))
    return fields, flt, grids.pop()


def nearest_owner(points, parts, owners):
    """For each point, the owner of the part holding it, else of the nearest part.

    ``points`` and ``parts`` are shapely geometries in one metric CRS; ``owners`` names
    each part's dataset.
    """
    import numpy as np
    import shapely

    out = np.empty(len(points), dtype=object)
    if len(points):
        (idx, part), _ = shapely.STRtree(parts).query_nearest(points, return_distance=True, all_matches=False)
        out[idx] = np.asarray(owners, dtype=object)[part]
    return out


def _owner_parts(con, source: Source):
    """The polygon parts of every dataset's own region, their datasets, and a metric CRS."""
    import numpy as np
    import pyproj
    import shapely
    from ftw_dataset_tools.api.admin_names import GAUL_SOURCE
    from ftw_dataset_tools.api.background import RegionUnits
    from ftw_dataset_tools.api.chip_grid import reprojector

    rows = con.execute(
        f"""SELECT iso3_code, gaul1_code, gaul2_code, ST_AsWKB(geometry) AS wkb FROM read_parquet('{GAUL_SOURCE}')
            WHERE {RegionUnits.parse(source.union_area.region).condition()}""").fetchdf()
    geoms = shapely.from_wkb(rows["wkb"].map(bytes).to_numpy())
    xmin, ymin, xmax, ymax = shapely.total_bounds(geoms)
    crs = pyproj.CRS.from_proj4(f"+proj=laea +lat_0={(ymin + ymax) / 2} +lon_0={(xmin + xmax) / 2} "
                                "+datum=WGS84 +units=m")
    geoms = shapely.transform(geoms, reprojector("EPSG:4326", crs))
    parts, owners = [], []
    for dataset in source.datasets:
        area = source.own_area(dataset)
        mine = RegionUnits.parse(area.region).matches(rows)
        if area.exclude:
            mine &= ~RegionUnits.parse(area.exclude).matches(rows)
        for part in shapely.get_parts(shapely.make_valid(geoms[mine])):
            parts.append(part)
            owners.append(dataset)
    return np.asarray(parts), owners, crs


def split_union_candidates(source: Source, con) -> dict[str, int]:
    """Write each dataset's candidates: the union's cells whose centre its region holds
    (else whose region is nearest). Returns the cells per dataset."""
    import pandas as pd
    import shapely
    from ftw_dataset_tools.api.background import CANDIDATE_COLUMNS
    from ftw_dataset_tools.api.chip_grid import reprojector
    from ftw_dataset_tools.api.geo import write_geoparquet

    union = union_path(source, "candidates")
    cells = con.execute(f"""SELECT id, ST_X(ST_Centroid(geometry)) AS x, ST_Y(ST_Centroid(geometry)) AS y
                            FROM read_parquet('{union}')""").fetchdf()
    parts, owners, crs = _owner_parts(con, source)
    lonlat = cells[["x", "y"]].to_numpy(float)
    points = shapely.points(reprojector("EPSG:4326", crs)(lonlat)) if len(lonlat) else shapely.points([])
    con.register("_owners", pd.DataFrame({"id": cells["id"], "dataset": nearest_owner(points, parts, owners)}))
    columns = ", ".join(f"c.{c}" for c in ("id", *CANDIDATE_COLUMNS, "geometry"))
    counts = {}
    try:
        for dataset in source.datasets:
            write_geoparquet(candidates_path(source, dataset), conn=con, query=f"""
                SELECT {columns} FROM read_parquet('{union}') c JOIN _owners o ON o.id = c.id
                WHERE o.dataset = '{_q(dataset)}' ORDER BY c.id""")
            counts[dataset] = int(con.execute(
                "SELECT count(*) FROM _owners WHERE dataset = ?", [dataset]).fetchone()[0])
    finally:
        con.unregister("_owners")
    return counts


def run_union_candidates(source: Source, ftwd: str) -> int:
    """Candidates of a union source: once on the merged registers, then split by dataset."""
    con = _connect()
    union_path(source, "fields").parent.mkdir(parents=True, exist_ok=True)
    fields, flt, grid = write_union_fields(source, con)
    argv = ftwd_candidates_argv(ftwd, source.union_area, fields, union_path(source, "candidates"),
                                band_km=source.band_km, class_filter=flt, grid=grid)
    if _run(argv):
        return 1
    for dataset, n in split_union_candidates(source, con).items():
        print(f"{dataset}: {n:,} candidates", flush=True)
    return 0


# ---- every register of a source against its cells


#: Cells per pass over a register file: each pass reads only the polygons in its cells' bbox.
CELL_BATCH = 2000


def register_fields(source: Source) -> dict:
    """Each dataset's fields file with the SQL for the polygons its class filter keeps."""
    from ftw_dataset_tools.api.background import FieldsSource
    from ftw_dataset_tools.api.config import ClassFilter

    out = {}
    for dataset in source.datasets:
        recipe = _recipe(dataset)
        filter_file = _recipe_stage(recipe, "masks").get("class_filter")
        cf = ClassFilter.from_file(ROOT / "datasets" / filter_file) if filter_file else None
        out[dataset] = FieldsSource.open(source_file(recipe), cf)
    return out


def kept_field_hits(con, registers: dict, cells) -> list[tuple[str, str, int]]:
    """(cell id, register, kept polygons) for every cell that a polygon some register's
    class filter keeps intersects, whatever region or year that register has.

    ``cells`` has ``id`` and ``wkb`` (lon/lat). A pooled source finds each dataset's
    candidates on its own file in its own region, so a register's parcels outside its
    region (es_2025's in Cataluña) are seen only here. Cells go in batches of nearby ids
    (an id starts with its MGRS tile), each reading the polygons in its bbox.
    """
    import shapely
    from ftw_dataset_tools.api.background import _load_fields

    cells = cells.sort_values("id").reset_index(drop=True)
    geoms = shapely.from_wkb(cells["wkb"].map(bytes).to_numpy())
    hits = []
    for register, fields in registers.items():
        for start in range(0, len(cells), CELL_BATCH):
            _load_fields(con, fields, geoms[start:start + CELL_BATCH])
            rows = con.execute("""SELECT c.idx, count(*) FROM _cells c
                                  JOIN (SELECT geom FROM _fields WHERE kept) f ON ST_Intersects(c.geom, f.geom)
                                  GROUP BY c.idx ORDER BY c.idx""").fetchall()
            hits += [(cells["id"].iat[start + idx], register, int(n)) for idx, n in rows]
    return sorted(hits)


def candidate_cells(source: Source, con):
    """Every candidate cell of the source's datasets once: ``id`` and ``wkb`` (lon/lat)."""
    union = " UNION ALL ".join(
        f"SELECT id, geometry FROM read_parquet('{_q(candidates_path(source, d))}')" for d in source.datasets)
    return con.execute(f"SELECT id, ST_AsWKB(any_value(geometry)) AS wkb FROM ({union}) GROUP BY id").fetchdf()


def selected_cells(source: Source, con):
    """The cells of the committed selection with their geometry from the candidates, and
    the selected ids that are in no candidates file (not checked)."""
    ids = sorted({r["id"] for r in read_records(source.record_dir / "selection.csv")})
    cells = candidate_cells(source, con)
    return cells[cells["id"].isin(ids)].reset_index(drop=True), sorted(set(ids) - set(cells["id"]))


def write_field_hits(hits: list[tuple[str, str, int]], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["id", "register", "kept_polygons"])
        writer.writerows(hits)


def field_hits_path(source: Source) -> Path:
    return WORK / source.name / "field_hits.csv"


def run_fields(source: Source) -> int:
    """List the selected cells holding a polygon kept by any register of the source."""
    missing = [str(p) for p in (candidates_path(source, d) for d in source.datasets) if not p.is_file()]
    if missing:
        print(f"error  no candidates (run `candidates {source.name}` first): {', '.join(missing)}")
        return 1
    con = _connect()
    cells, unchecked = selected_cells(source, con)
    hits = kept_field_hits(con, register_fields(source), cells)
    write_field_hits(hits, field_hits_path(source))
    for chip_id, register, n in hits:
        print(f"error  {source.name}: {chip_id} holds {n:,} polygon(s) {register}'s class filter keeps")
    if unchecked:
        print(f"note   {source.name}: {len(unchecked):,} selected id(s) in no candidates file, not checked: "
              f"{', '.join(unchecked[:10])}{' ...' if len(unchecked) > 10 else ''}")
    ids = len({h[0] for h in hits})
    print(f"{source.name}: {len(cells):,} selected cells checked against {len(source.datasets)} register(s), "
          f"{ids:,} with a field")
    return 1 if hits else 0


# --------------------------------------------------------------------------- select


def read_records(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def _year(dataset: str) -> int:
    return int(dataset.rsplit("_", 1)[1])


def write_exclude(source: Source, con, chips: str, out: Path, extra: tuple[str, ...] = ()) -> int:
    """The ids to leave out: the committed exclude record, other datasets' chips per year,
    and ``extra`` (every year)."""
    rows = [(r["id"], r.get("year") or "") for r in read_records(source.record_dir / "exclude.csv")]
    rows += [(chip_id, "") for chip_id in extra]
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
        if source.dataset_areas:  # a cell gets a year only from the datasets covering it
            argv += ["--coverage", dataset, str(coverage_path(source, dataset))]
    argv += ["--exclude", str(exclude), "-o", str(out)]
    if previous is not None:
        argv += ["--previous", str(previous)]
    if drop_stale:
        argv.append("--drop-stale")
    return argv


def run_select(source: Source, ftwd: str, chips: str, drop_stale: bool) -> int:
    needed = [candidates_path(source, d) for d in source.datasets]
    needed += [cells_path(source, d) for d in source.datasets] if source.pooled else []  # union: candidates
    missing = [str(path) for path in needed if not path.is_file()]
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
    hit_ids = ()
    if source.dataset_areas:  # a register's parcels outside its own region
        hits = kept_field_hits(con, register_fields(source), candidate_cells(source, con))
        write_field_hits(hits, field_hits_path(source))
        hit_ids = tuple(sorted({h[0] for h in hits}))
        print(f"{len(hit_ids):,} candidate cells hold a field of a register (left out): "
              f"{field_hits_path(source)}")
    excluded = write_exclude(source, con, chips, work / "exclude.csv", hit_ids)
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


# --------------------------------------------------------------------------- collections

COLLECTION_COMMANDS = ("recipes", "finalize", "verify")


def _source_collections(source: str) -> list[str]:
    from common import background_recipes

    return sorted(i for i, path in background_recipes().items() if path.parent.name == source)


def _run_recipes(source: str) -> int:
    written, deleted, total = background_collection.write_recipes(source)
    for path in written:
        print(f"wrote  {path.relative_to(ROOT)}")
    for path in deleted:
        print(f"delete {path.relative_to(ROOT)} (no chips in selection.csv)")
    print(f"{source}: {total} recipes, {len(written)} written, {len(deleted)} deleted")
    return 0


def _run_finalize(source: str, dry_run: bool) -> int:
    verb = "would delete" if dry_run else "deleted"
    for dataset_id in _source_collections(source):
        done = background_collection.finalize(dataset_id, dry_run=dry_run)
        print(f"{dataset_id}: {verb} {len(done.chips_removed):,} unselected chips"
              + (f" ({', '.join(done.chips_removed[:5])}...)" if done.chips_removed else "")
              + f" and {len(done.files_removed)} unlisted files {done.files_removed}")
    if not dry_run:
        print(f"next: tools/build.py <id> --only docs for each of {source}'s collections, "
              f"then tools/background.py verify {source}")
    return 0


def _run_verify(source: str) -> int:
    failed = 0
    for dataset_id in _source_collections(source):
        problems = background_collection.verify(dataset_id)
        for problem in problems[:20]:
            print(f"error  {problem}")
        if len(problems) > 20:
            print(f"error  {dataset_id}: {len(problems) - 20:,} more")
        print(f"{dataset_id}: {'ok' if not problems else f'{len(problems):,} problem(s)'}")
        failed += bool(problems)
    return 1 if failed else 0


def run_collection_command(command: str, sources: list[str], *, dry_run: bool = False) -> int:
    code = 0
    for source in sources:
        try:
            if command == "recipes":
                code |= _run_recipes(source)
            elif command == "finalize":
                code |= _run_finalize(source, dry_run)
            else:
                code |= _run_verify(source)
        except background_collection.BackgroundCollectionError as err:
            print(f"error  {err}")
            code = 1
    return code


# --------------------------------------------------------------------------- main


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="check regions.yaml against the manifest")
    sub.add_parser("units", help=f"write {UNITS.name} from the GAUL layer (needs the network)")
    gate = sub.add_parser("gate", help="share of each dataset's chips inside its region")
    gate.add_argument("sources", nargs="*", help="sources (default: all)")
    for name in ("candidates", "select"):
        p = sub.add_parser(name)
        p.add_argument("sources", nargs="+")
        p.add_argument("--ftwd", default=str(Path(sys.executable).with_name("ftwd")),
                       help="ftwd executable (with --region-cells and --coverage)")
    for name, text in (("recipes", "write the source's background recipes"),
                       ("finalize", "delete staged chips no longer selected and unlisted files"),
                       ("verify", "check the staged collections against the selection")):
        p = sub.add_parser(name, help=text)
        p.add_argument("sources", nargs="+")
    sub.add_parser("fields", help="selected cells holding a polygon any register of the source keeps"
                   ).add_argument("sources", nargs="+")
    sub.choices["finalize"].add_argument("--dry-run", action="store_true",
                                         help="list what would be deleted")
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
    if args.command == "units":
        print(f"Wrote {write_units(regions):,} units to {UNITS.relative_to(ROOT)}")
        return 0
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
    if args.command == "fields":
        return max(run_fields(regions.sources[name]) for name in names)
    if args.command in COLLECTION_COMMANDS:
        return run_collection_command(args.command, names, dry_run=getattr(args, "dry_run", False))
    for name in names:
        source = regions.sources[name]
        code = (run_candidates(source, args.ftwd) if args.command == "candidates"
                else run_select(source, args.ftwd, _chips_table(args.chips), args.drop_stale))
        if code:
            return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
