#!/usr/bin/env python3
"""Contact sheets of built background chips, for the visual review (#62).

    uv run python tools/background_sheet.py <run output_dir> [...] -o work/background/sheets/at

Each built background run (``ftwd run`` with ``stages.chips.background_cells``) has a
chip directory per chip with its quarterly images. A sheet shows up to ``--per-sheet``
chips, each as two images side by side: Q3 and the clearest other quarter (the least
obscured: the smallest share of nodata and of white pixels, snow or cloud, in the
stretched image; ties in ftwd's quarter order), labelled with the chip's number on the sheet,
its id, class and source dataset. ``index.csv`` maps sheet and number to the chip id,
so a rejection can be written into ``datasets/background/<source>/exclude.csv``.

Every image gets the same fixed stretch, reflectance 0 to ``STRETCH_MAX`` to 0-255
per band with a gamma of ``GAMMA`` (so dark land is readable), not a per-chip
percentile stretch: a per-chip stretch amplifies the noise of
open water and of flat, uniform land until it looks like texture, while a fixed one
shows water dark and land as it is. ftwd's chip previews stretch each chip to its own
2nd-98th percentiles, which suits a field chip on its own but not a sheet compared
chip to chip. Nodata is drawn black.

Review rule: reject a chip if it shows any contained field-like shape: a parcel with
edges, the regular patches of cropland, a mown meadow or a meadow plot with a clear
outline, or regular harvest strips (such as reed strips). Keep as hard negatives
managed alpine pasture (Alm, Alp, summering pasture) and other land the class filters
treat as background, forestry clear-cut patchworks, lakes, sea, forest, rock and
built-up land.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

#: Reflectance (scaled by 10,000 as in the chips' images) drawn white.
STRETCH_MAX = 3000
#: Gamma on the 0-1 stretched reflectance; below 1 brightens dark land, the same for every chip.
GAMMA = 0.7
#: A pixel whose darkest band reaches this in the stretched image counts as white
#: (snow or cloud) when choosing the clearest quarter.
WHITE = 230
#: Quarters in the order that breaks a tie in how obscured they are (ftwd's QUARTER_PREVIEW_ORDER).
QUARTERS = ("q3", "q2", "q4", "q1")
TILE = 192
LABEL = 16
COLUMNS = 5


@dataclass(frozen=True)
class Chip:
    """One built background chip: its directory and what the label shows."""

    item_id: str
    directory: Path
    background_class: str = ""
    source_dataset: str = ""


def stretch(rgb: np.ndarray, nodata: float | None, vmax: float = STRETCH_MAX,
            gamma: float = GAMMA) -> np.ndarray:
    """(3, h, w) reflectance to an (h, w, 3) uint8 image: 0..vmax, then gamma; nodata black."""
    out = 255.0 * np.clip(np.nan_to_num(rgb.astype(np.float64)) / vmax, 0, 1) ** gamma
    missing = _missing(rgb, nodata)
    if missing is not None:
        out[:, missing] = 0
    return np.moveaxis(np.round(out).astype(np.uint8), 0, -1)


def _missing(rgb: np.ndarray, nodata: float | None) -> np.ndarray | None:
    """Pixels where any band is nodata (NaN nodata included), or None without nodata."""
    if nodata is None:
        return None
    return (np.isnan(rgb) if np.isnan(nodata) else rgb == nodata).any(axis=0)


def clearest_other(obscured: dict[str, float | None]) -> str | None:
    """The quarter other than Q3 that is least obscured (unknown last), ties in order."""
    others = [q for q in QUARTERS[1:] if q in obscured]
    if not others:
        return None
    return min(others, key=lambda q: (obscured[q] is None, obscured[q] or 0.0, QUARTERS.index(q)))


def obscured_share(rgb: np.ndarray, nodata: float | None) -> float:
    """Percent of pixels that are nodata or white (snow, cloud) at the sheets' stretch."""
    image = stretch(rgb, nodata)
    hidden = image.min(axis=-1) >= WHITE
    missing = _missing(rgb, nodata)
    if missing is not None:
        hidden |= missing
    return 100.0 * float(hidden.mean())


def image_path(chip: Chip, quarter: str) -> Path:
    return chip.directory / f"{chip.item_id}_{quarter}_image_s2.tif"


def read_rgb(path: Path) -> tuple[np.ndarray, float | None]:
    """The red, green and blue bands (found by name, else the first three) and nodata."""
    import rasterio

    with rasterio.open(path) as src:
        names = [str(d or "").lower() for d in src.descriptions]
        bands = [names.index(b) + 1 for b in ("red", "green", "blue")] if {"red", "green", "blue"} <= set(names) \
            else [1, 2, 3]
        return src.read(bands), src.nodata


def obscured_pct(path: Path) -> float | None:
    """The quarter image's :func:`obscured_share`, or None when it is missing."""
    if not path.is_file():
        return None
    return obscured_share(*read_rgb(path))


def tile_image(path: Path | None):
    """The quarter as a TILE-square image, or a grey square when it is missing."""
    from PIL import Image

    if path is None or not path.is_file():
        return Image.new("RGB", (TILE, TILE), (128, 128, 128))
    rgb, nodata = read_rgb(path)
    return Image.fromarray(stretch(rgb, nodata)).resize((TILE, TILE), Image.NEAREST)


def chips_in(run_dir: Path) -> list[Chip]:
    """The chips of a built run, with class and source dataset from its chips table."""
    import duckdb

    labels: dict[str, tuple[str, str]] = {}
    for table in run_dir.glob("*_chips.parquet"):
        columns = {r[0] for r in duckdb.sql(f"DESCRIBE SELECT * FROM read_parquet('{table}')").fetchall()}
        if {"background_class", "source_dataset"} <= columns:
            labels.update({i: (c, d) for i, c, d in duckdb.sql(
                f"SELECT id, background_class, source_dataset FROM read_parquet('{table}')").fetchall()})
    chips = []
    for directory in sorted(d for d in run_dir.glob("chips/*/*") if d.is_dir()):
        item_id = directory.name
        cls, dataset = labels.get(item_id.rsplit("_", 1)[0], ("", ""))
        chips.append(Chip(item_id, directory, cls, dataset))
    return chips


def draw_sheet(chips: list[Chip], out: Path, first: int) -> list[tuple[int, Chip, str | None]]:
    """One sheet of ``chips`` numbered from ``first``; returns (number, chip, other quarter)."""
    from PIL import Image, ImageDraw

    rows = -(-len(chips) // COLUMNS)
    sheet = Image.new("RGB", (COLUMNS * (2 * TILE + 8), rows * (TILE + LABEL + 8)), "white")
    draw = ImageDraw.Draw(sheet)
    placed = []
    for k, chip in enumerate(chips):
        x, y = (k % COLUMNS) * (2 * TILE + 8), (k // COLUMNS) * (TILE + LABEL + 8)
        other = clearest_other({q: obscured_pct(image_path(chip, q)) for q in QUARTERS[1:]})
        for j, quarter in enumerate(("q3", other)):
            sheet.paste(tile_image(image_path(chip, quarter) if quarter else None), (x + j * TILE, y + LABEL))
        number = first + k
        draw.text((x + 2, y + 2), f"{number} {chip.item_id} {chip.background_class} {chip.source_dataset} "
                                  f"q3|{other or '-'}", fill="black")
        placed.append((number, chip, other))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=85)
    return placed


def write_sheets(chips: list[Chip], out_dir: Path, per_sheet: int) -> int:
    """The sheets and their ``index.csv``; returns the number of sheets."""
    rows = []
    sheets = 0
    for start in range(0, len(chips), per_sheet):
        sheets += 1
        name = f"sheet_{sheets:03d}.jpg"
        for number, chip, other in draw_sheet(chips[start:start + per_sheet], out_dir / name, start + 1):
            rows.append([name, number, chip.item_id.rsplit("_", 1)[0], chip.item_id.rsplit("_", 1)[1],
                         chip.source_dataset, chip.background_class, other or ""])
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "index.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["sheet", "number", "id", "year", "source_dataset", "background_class", "other_quarter"])
        writer.writerows(rows)
    return sheets


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("runs", nargs="+", type=Path, help="output_dir of built background runs")
    parser.add_argument("-o", "--out", type=Path, required=True, help="directory for the sheets and index.csv")
    parser.add_argument("--per-sheet", type=int, default=20, help="chips per sheet (default 20)")
    args = parser.parse_args(argv)
    chips = [chip for run in args.runs for chip in chips_in(run)]
    if not chips:
        print("error  no chip directories under chips/ in the runs given")
        return 1
    sheets = write_sheets(chips, args.out, args.per_sheet)
    print(f"Wrote {sheets} sheet(s) of {len(chips):,} chips and index.csv to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
