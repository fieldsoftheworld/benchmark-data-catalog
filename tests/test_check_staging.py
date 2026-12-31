#!/usr/bin/env python3
"""tools/check_staging.py finds a build with missing masks, images or leftover chips.

Builds a three-chip staging folder in a temporary directory, breaks it one way at a
time, and checks what is reported. No network.
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import check_staging  # noqa: E402

errors: list[str] = []
MASKS = ["instance", "semantic_2_class"]
CHIPS = ["ftw-33UWP0000", "ftw-33UWP0002", "ftw-33UWP0004"]


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def ids_parquet(path: Path, ids: list[str]) -> None:
    duckdb.connect().execute(
        f"COPY (SELECT unnest({ids!r}) AS id) TO '{path}' (FORMAT parquet)")


def folder(root: Path, chip: str) -> Path:
    return root / "xx_2022" / "chips" / chip[4:9] / f"{chip}_2022"


def build(root: Path, *, imagery: bool = True) -> Path:
    shutil.rmtree(root, ignore_errors=True)
    for chip in CHIPS:
        folder(root, chip).mkdir(parents=True)
        names = [*(f"{m}.tif" for m in MASKS), "fields.parquet",
                 *(f"q{q}_{n}" for q in range(1, 5) if imagery for n in ("image_s2.tif", "s2.json"))]
        for name in names:
            (folder(root, chip) / f"{chip}_2022_{name}").write_bytes(b"x")
    dataset = root / "xx_2022"
    ids_parquet(dataset / "xx_2022_chips.parquet", CHIPS)
    ids_parquet(dataset / "items.parquet",
                [f"{c}_2022" for c in CHIPS] + [f"{c}_2022_q{q}_s2" for c in CHIPS for q in range(1, 5)])
    (dataset / "collection.json").write_text(json.dumps({"ftw:mask_types": MASKS}))
    return dataset


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)

    def found(imagery: bool = True) -> str:
        return "\n".join(check_staging.problems("xx_2022", imagery=imagery, staging=root / "s"))

    dataset = build(root / "s")
    check(found() == "", f"a complete build has no problems: {found()}")

    mask = folder(root / "s", CHIPS[1]) / f"{CHIPS[1]}_2022_instance.tif"
    mask.unlink()
    check("no instance.tif" in found() and "1 (ftw-33UWP0002_2022)" in found(), f"a missing mask: {found()}")
    mask.write_bytes(b"")
    check("no instance.tif" in found(), "an empty mask counts as missing")
    mask.write_bytes(b"x")
    outlines = mask.with_name(mask.name.replace("instance.tif", "fields.parquet"))
    outlines.unlink()
    check("no fields.parquet" in found(), f"missing field outlines: {found()}")
    collection = root / "s" / "xx_2022" / "collection.json"
    collection.write_text(json.dumps({"ftw:mask_types": MASKS, "ftw:background": True}))
    check("no fields.parquet" not in found(), "background chips have no outlines")
    collection.write_text(json.dumps({"ftw:mask_types": MASKS}))
    outlines.write_bytes(b"x")

    build(root / "s", imagery=False)
    check(found(imagery=False) == "", "the metadata pass doesn't need images")
    check("no q3_image_s2.tif" in found(), "the imagery pass needs every quarter")

    build(root / "s")
    ids_parquet(dataset / "xx_2022_chips.parquet", CHIPS[:2])
    check("a folder for chips not in the chips file (delete their folders): 1" in found()
          and "an item for chips not in the chips file (delete their folders): 1" in found(), f"a leftover chip: {found()}")

    build(root / "s")
    ids_parquet(dataset / "items.parquet", [f"{c}_2022" for c in CHIPS[:2]])
    shutil.rmtree(folder(root / "s", CHIPS[2]))
    check("chips without a folder: 1" in found() and "chips without an item: 1" in found(), found())

    (dataset / "items.parquet").unlink()
    check("no items.parquet" in found(), "an unfinished build is reported, not a traceback")

if errors:
    for error in errors:
        print(f"FAIL  {error}")
    raise SystemExit(1)
print("PASS  check_staging.py finds missing masks and images, and leftover chips")
