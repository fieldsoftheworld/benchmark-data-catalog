"""Check that a staged build is complete before it is uploaded.

    uv run python tools/check_staging.py <id>              # after the metadata pass
    uv run python tools/check_staging.py <id> --imagery    # after the imagery pass

The chips file, the chip folders and ``items.parquet`` must have the same chips, and each
folder must have every mask type the collection declares and its field outlines, non-empty
(and all four quarterly images and their items with ``--imagery``). ftwd carries on past a chip whose mask or outlines fail and leaves the asset
out of its item, and a rerun over old output can leave the folders of chips the dataset no
longer has; neither shows in the metadata gates. ``run_batch.py`` runs this at the end of
both passes. It only reads ``staging/<id>/``.
"""

from __future__ import annotations

import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import STAGING, read_json  # noqa: E402

QUARTERS = ("q1", "q2", "q3", "q4")


def _some(names: set[str]) -> str:
    listed = sorted(names)
    return f"{len(listed):,} ({', '.join(listed[:3])}{', ...' if len(listed) > 3 else ''})"


def _missing_files(folder: Path, suffixes: list[str]) -> list[str]:
    """The ``suffixes`` for which the chip folder has no file, or an empty one."""
    sizes = {entry.name: entry.stat().st_size for entry in os.scandir(folder)}
    return [s for s in suffixes if not sizes.get(f"{folder.name}_{s}")]


def _chip_items(con: duckdb.DuckDBPyConnection, dataset_dir: Path) -> set[str]:
    """The chip items in ``items.parquet``; the images' own items end in ``_s2``."""
    rows = con.execute(
        "SELECT id FROM read_parquet(?) WHERE NOT ends_with(id, '_s2')",
        [str(dataset_dir / "items.parquet")],
    ).fetchall()
    return {row[0] for row in rows}


def problems(dataset_id: str, *, imagery: bool, staging: Path = STAGING) -> list[str]:
    """What is wrong with ``staging/<dataset_id>``, one line each; empty when complete."""
    dataset_dir = staging / dataset_id
    needed = [dataset_dir / n for n in
              (f"{dataset_id}_chips.parquet", "items.parquet", "collection.json", "chips")]
    if absent := [p.name for p in needed if not p.exists()]:
        return [f"no {', '.join(absent)} in {dataset_dir}"]

    con = duckdb.connect()
    try:
        chips = {r[0] for r in con.execute("SELECT id FROM read_parquet(?)", [str(needed[0])]).fetchall()}
        items = _chip_items(con, dataset_dir)
    finally:
        con.close()
    folders = {p.name: p for p in (dataset_dir / "chips").glob("*/*") if p.is_dir()}
    by_chip = {name.rpartition("_")[0] for name in folders}

    found = []
    for what, have in (("a folder", by_chip), ("an item", {i.rpartition("_")[0] for i in items})):
        if lost := chips - have:
            found.append(f"chips without {what}: {_some(lost)}")
        if extra := have - chips:
            found.append(f"{what} for chips not in the chips file (delete their folders): {_some(extra)}")

    collection = read_json(needed[2])
    suffixes = [f"{t}.tif" for t in collection.get("ftw:mask_types") or ()]
    if not suffixes:
        found.append("collection.json has no ftw:mask_types")
    if not collection.get("ftw:background"):  # background chips have no fields to outline
        suffixes.append("fields.parquet")
    if imagery:
        suffixes += [f"{q}_{name}" for q in QUARTERS for name in ("image_s2.tif", "s2.json")]
    with ThreadPoolExecutor(16) as pool:
        lacking = zip(folders, pool.map(lambda p: _missing_files(p, suffixes), folders.values()), strict=True)
    missing: dict[str, set[str]] = {}
    for name, files in lacking:
        for file in files:
            missing.setdefault(file, set()).add(name)
    found += [f"no {file} (or an empty one): {_some(names)}" for file, names in sorted(missing.items())]
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dataset_id")
    parser.add_argument("--imagery", action="store_true", help="also require the four quarterly images")
    args = parser.parse_args(argv)
    found = problems(args.dataset_id, imagery=args.imagery)
    for line in found:
        print(f"{args.dataset_id}: {line}")
    if not found:
        print(f"{args.dataset_id}: complete")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
