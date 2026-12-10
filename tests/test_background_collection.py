#!/usr/bin/env python3
"""Background collections: their recipes, the staging finalize and verify steps, the group.

Checks that the committed background recipes are what ``tools/background.py recipes``
writes, that the pinned ftwd accepts them, and the pieces on local stand-ins: a recipe
from a field recipe, the drift check, finalize (unselected chips and unlisted files go,
the rest stays), verify (staged == selected, masks all 0), the recipe lookup and
placement in ``common``, build.py and thumbnail.py on a background id, and the group
docs catalogize writes for ``catalog/background/``.

Run: python3 tests/test_background_collection.py
"""
import json
import sys
import tempfile
from pathlib import Path

try:
    import numpy as np
    import rasterio
    import yaml
    from rasterio.transform import from_origin
except ImportError as missing:
    print(f"skip   {missing.name} is not installed (uv sync to run this gate)")
    raise SystemExit(0) from None

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import background  # noqa: E402
import background_collection as bc  # noqa: E402
import build  # noqa: E402
import catalogize  # noqa: E402
import common  # noqa: E402
import thumbnail  # noqa: E402

errors: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def exit_message(fn) -> str | None:
    try:
        fn()
    except SystemExit as exc:
        return str(exc.code)
    return None


# ---- the committed recipes ---------------------------------------------------------

regions = background.load_regions()
drift = bc.recipe_drift(sorted(regions.sources))
check(not drift, "committed background recipes: " + "; ".join(drift[:5]))
recipes = common.background_recipes()
check(len(recipes) > 0, "no background recipes committed")
for dataset_id, path in recipes.items():
    source = regions.sources.get(path.parent.name)
    dataset = dataset_id.removesuffix(common.BACKGROUND_SUFFIX)
    check(source is not None and dataset in source.datasets,
          f"{dataset_id}: {dataset} is a dataset of source {path.parent.name}")

try:
    from ftw_dataset_tools.api.config import load_config
except ImportError:
    load_config = None
if load_config is not None:
    for dataset_id, path in recipes.items():
        try:
            config = load_config(path)
        except Exception as err:  # noqa: BLE001 - any refusal is the finding
            errors.append(f"the pinned ftwd refuses {path.relative_to(ROOT)}: {err}")
            continue
        check(config.name == dataset_id and config.output_dir == f"staging/{dataset_id}",
              f"{dataset_id}: name and output_dir")
        cells = Path(config.stages.chips.background_cells)
        check(cells == ROOT / "work" / "background" / path.parent.name / "selection.parquet",
              f"{dataset_id}: background_cells resolves to the source's selection: {cells}")

# ---- a recipe from a field recipe ----------------------------------------------------

FIELD = {
    "version": 1,
    "fields_file": "https://data.source.coop/ftw/harmonized-field-data/aa/year=2022/aa-2022.parquet",
    "source_via": "https://data.source.coop/ftw/harmonized-field-data/aa/collection.json",
    "output_dir": "staging/aa_2022",
    "name": "aa_2022",
    "year": 2022,
    "metadata": {"title": "Aa — 2022", "license": "CC-BY-4.0", "keywords": ["aa", 2022]},
    "stages": {
        "chips": {"min_coverage": 0.01, "drop_border_chips": True, "field_embeddings": True,
                  "admin_names": True, "grid_file": "g.parquet", "border_gap_chips": []},
        "masks": {"class_filter": "filters/aa_filter.yaml", "mask_types": ["instance"],
                  "resolution": 2.5},
        "scale": {"percent": 50},
        "splits": {"split_type": "predefined"},
        "select_images": {"enabled": True},
    },
}
recipe = bc.background_recipe(FIELD, "aa", "aa_2022")
chips = recipe["stages"]["chips"]
check(recipe["name"] == "aa_2022_background" and recipe["output_dir"] == "staging/aa_2022_background",
      f"name and output_dir: {recipe['name']}, {recipe['output_dir']}")
check(chips == {"min_coverage": 0, "drop_border_chips": False, "field_embeddings": False,
                "admin_names": True,
                "background_cells": "../../../work/background/aa/selection.parquet"},
      f"chips stage: {chips}")
check(recipe["stages"]["masks"]["class_filter"] == "../../filters/aa_filter.yaml"
      and recipe["stages"]["masks"]["field_vectors"] is False,
      f"masks stage: {recipe['stages']['masks']}")
check("scale" not in recipe["stages"] and "splits" not in recipe["stages"]
      and recipe["stages"]["select_images"] == {"enabled": True}, f"stages: {list(recipe['stages'])}")
check(recipe["metadata"]["title"] == "Aa — 2022, background chips"
      and recipe["metadata"]["keywords"] == ["aa", 2022, "background"]
      and recipe["metadata"]["license"] == "CC-BY-4.0", f"metadata: {recipe['metadata']}")
check(FIELD["stages"]["chips"]["min_coverage"] == 0.01, "the field recipe is left as it was")
try:
    bc.background_recipe(FIELD, "aa", "aa_2023")
    errors.append("a recipe naming another dataset is refused")
except bc.BackgroundCollectionError:
    pass
text = bc.recipe_text(FIELD, "aa", "aa_2022")
check(text.startswith("# Background chips of aa_2022") and yaml.safe_load(text) == recipe,
      "recipe text: header, then the recipe")


# ---- write, drift, finalize and verify on a stand-in repository -----------------------

SELECTION = "id,source_dataset,year,background_class\n"


def stand_in(tmp: Path) -> Path:
    datasets = tmp / "datasets"
    (datasets / "background" / "aa").mkdir(parents=True)
    for year in (2021, 2022):
        field = {**FIELD, "name": f"aa_{year}", "year": year}
        (datasets / f"aa_{year}.yaml").write_text(yaml.safe_dump(field))
    (datasets / "background" / "aa" / "selection.csv").write_text(
        SELECTION + "ftw-33TUN0000,aa_2022,2022,land\nftw-33TUN0002,aa_2022,2022,ocean\n")
    return datasets


def write_mask(path: Path, value: int = 0) -> None:
    data = np.full((1, 4, 4), value, dtype=np.uint8)
    with rasterio.open(path, "w", driver="GTiff", width=4, height=4, count=1, dtype="uint8",
                       crs="EPSG:32633", transform=from_origin(0, 4, 1, 1)) as dst:
        dst.write(data)


def stage(staging: Path, dataset_id: str, chip_ids: list[str]) -> Path:
    staged = staging / dataset_id
    staged.mkdir(parents=True)
    collection = {"id": dataset_id, "assets": {
        "chips": {"href": f"./{dataset_id}_chips.parquet"}, "items": {"href": "./items.parquet"}}}
    (staged / "collection.json").write_text(json.dumps(collection))
    for name in (f"{dataset_id}_chips.parquet", "items.parquet", f"{dataset_id}_fields.parquet",
                 f"{dataset_id}_grid.parquet"):
        (staged / name).write_bytes(b"x")
    for chip_id in chip_ids:
        chip_dir = staged / "chips" / "33TUN" / f"{chip_id}_2022"
        chip_dir.mkdir(parents=True)
        (chip_dir / f"{chip_dir.name}.json").write_text("{}")
        for suffix in bc.MASK_SUFFIXES:
            write_mask(chip_dir / f"{chip_dir.name}{suffix}")
    return staged


with tempfile.TemporaryDirectory() as tmp_name:
    tmp = Path(tmp_name)
    datasets = stand_in(tmp)
    record_dir = datasets / "background" / "aa"
    check(bc.recipe_drift(["aa"], datasets=datasets)
          == ["aa: aa_2022_background.yaml is missing (run background.py recipes aa)"],
          f"drift before writing: {bc.recipe_drift(['aa'], datasets=datasets)}")
    (record_dir / "aa_2021_background.yaml").write_text("stale")
    written, deleted = bc.write_recipes("aa", datasets=datasets)
    check([p.name for p in written] == ["aa_2022_background.yaml"]
          and [p.name for p in deleted] == ["aa_2021_background.yaml"],
          f"write: one recipe per dataset with chips, the other deleted: {written}, {deleted}")
    check(bc.recipe_drift(["aa"], datasets=datasets) == [], "no drift after writing")
    check(bc.write_recipes("aa", datasets=datasets) == ([], []), "a rerun changes nothing")
    (record_dir / "aa_2022_background.yaml").write_text("edited")
    check(any("not what" in p for p in bc.recipe_drift(["aa"], datasets=datasets)),
          "an edited recipe is drift")
    bc.write_recipes("aa", datasets=datasets)
    (datasets / "background" / "zz").mkdir()
    (datasets / "background" / "zz" / "zz_2020_background.yaml").write_text("x")
    check(any("not under a source" in p for p in bc.recipe_drift(["aa"], datasets=datasets)),
          "a recipe outside the sources is drift")
    (datasets / "background" / "zz" / "zz_2020_background.yaml").unlink()
    (record_dir / "selection.csv").write_text(SELECTION + "ftw-33TUN0000,aa_2030,2030,land\n")
    try:
        bc.expected_recipes("aa", datasets=datasets)
        errors.append("a selection naming a dataset without a recipe is refused")
    except bc.BackgroundCollectionError as err:
        check("aa_2030" in str(err), f"names the dataset: {err}")
    (record_dir / "selection.csv").write_text(
        SELECTION + "ftw-33TUN0000,aa_2022,2022,land\nftw-33TUN0002,aa_2022,2022,ocean\n")

    check(bc.selected_ids("aa_2022_background", datasets=datasets) == {"ftw-33TUN0000", "ftw-33TUN0002"},
          "selected ids of the collection")
    try:
        bc.selected_ids("bb_2022_background", datasets=datasets)
        errors.append("a collection without a recipe is refused")
    except bc.BackgroundCollectionError:
        pass

    staging = tmp / "staging"
    staged = stage(staging, "aa_2022_background", ["ftw-33TUN0000", "ftw-33TUN0002", "ftw-33TUN0404"])
    problems = bc.verify("aa_2022_background", staging=staging, datasets=datasets)
    check(sorted(problems) == sorted([
        "aa_2022_background: chip ftw-33TUN0404 is staged but not selected",
        "aa_2022_background: aa_2022_background_fields.parquet is not a collection asset",
        "aa_2022_background: aa_2022_background_grid.parquet is not a collection asset",
    ]), f"verify before finalize: {problems}")
    dry = bc.finalize("aa_2022_background", staging=staging, datasets=datasets, dry_run=True)
    check(dry.chips_removed == ["ftw-33TUN0404"] and (staged / "chips/33TUN/ftw-33TUN0404_2022").is_dir(),
          "a dry run deletes nothing")
    done = bc.finalize("aa_2022_background", staging=staging, datasets=datasets)
    check(done.chips_removed == ["ftw-33TUN0404"]
          and done.files_removed == ["aa_2022_background_fields.parquet", "aa_2022_background_grid.parquet"],
          f"finalize: {done}")
    check(not (staged / "chips/33TUN/ftw-33TUN0404_2022").exists()
          and (staged / "chips/33TUN/ftw-33TUN0000_2022").is_dir()
          and (staged / "items.parquet").is_file() and (staged / "aa_2022_background_chips.parquet").is_file(),
          "finalize keeps the selected chips and the listed files")
    check(bc.verify("aa_2022_background", staging=staging, datasets=datasets) == [], "verify after finalize")

    chip = staged / "chips/33TUN/ftw-33TUN0002_2022"
    write_mask(chip / f"{chip.name}_semantic_2_class.tif", 1)
    (chip / f"{chip.name}_fields.parquet").write_bytes(b"x")
    import shutil
    shutil.rmtree(staged / "chips/33TUN/ftw-33TUN0000_2022")
    problems = bc.verify("aa_2022_background", staging=staging, datasets=datasets)
    check(sorted(problems) == sorted([
        "aa_2022_background: selected chip ftw-33TUN0000 is not staged",
        "aa_2022_background: ftw-33TUN0002_2022_semantic_2_class.tif: not all 0",
        "aa_2022_background: ftw-33TUN0002_2022: has a field outline file",
    ]), f"verify finds a missing chip, a mask with field pixels and an outline file: {problems}")
    check(bc.verify("aa_2021_background", staging=staging, datasets=datasets)
          == [f"aa_2021_background: {staging}/aa_2021_background/collection.json is not built"],
          "verify of an unbuilt collection")
    try:
        bc.finalize("aa_2021_background", staging=staging, datasets=datasets)
        errors.append("finalize of an unbuilt collection is refused")
    except bc.BackgroundCollectionError:
        pass

    # common: recipe lookup and placement
    root = tmp
    check(common.is_background("aa_2022_background") and not common.is_background("aa_2022"), "is_background")
    check(common.recipe_path("aa_2022_background", root) == record_dir / "aa_2022_background.yaml",
          "a background recipe is found under its source")
    check(common.recipe_path("aa_2022", root) == datasets / "aa_2022.yaml", "a field recipe stays flat")
    check(common.recipe_group("aa_2022_background", root) == common.BACKGROUND_GROUP,
          "a background collection goes in the background group")
    check(common.recipe_group("aa_2022", root) == "aa", "a field collection in its source's group")
    check(common.dataset_relpath("aa_2022_background", catalog=tmp / "catalog", root=root)
          == "background/aa_2022_background", "a new background collection's place")
    (datasets / "background" / "bb").mkdir()
    (datasets / "background" / "bb" / "aa_2022_background.yaml").write_text("x")
    try:
        common.background_recipes(root)
        errors.append("two recipes for one background collection are refused")
    except common.LayoutError:
        pass


# ---- build.py and thumbnail.py on a background id -------------------------------------

some_id, some_path = next(iter(recipes.items()))
check(build.command(some_id)[1:] == ["run", str(some_path.relative_to(ROOT))],
      f"build runs the background recipe: {build.command(some_id)}")
check(build._check_recipe(some_id)["name"] == some_id, "a committed background recipe builds")
message = exit_message(lambda: build._check_recipe("zz_2020_background"))
check(message is not None and "tools/background.py recipes" in message,
      f"an unknown background id names the recipes command: {message}")
manifest = common.load_manifest()
check(thumbnail.thumbnail_config(manifest, some_id) == manifest["background"]["thumbnail"],
      "a background collection takes the background thumbnail framing")
check(manifest["background"]["thumbnail"]["style"] == "background", "the background style")
check(exit_message(lambda: thumbnail.thumbnail_config(manifest, "zz_2020_background")) is not None,
      "a thumbnail for an unknown background id is refused")


# ---- the background group docs ---------------------------------------------------------

MANIFEST = {"catalog": {"version": "9.9.9", "repository": "https://github.com/o/r",
                        "public_base": "https://data.example/b", "human_base": "https://example/b"}}
members = [(f"{d}_background", {"id": f"{d}_background", "title": f"{d} background",
                                 "license": "CC-BY-4.0",
                                 "ftw:config": {"config": {"year": int(d[-4:])}}})
           for d in ("at_2018", "at_2019")]
counts = catalogize.background_source_counts(members)
at = next((c for c in counts if c["source"] == "at"), None)
check([c["source"] for c in counts] == ["at"], f"only sources with published collections: {counts}")
check(at is not None and at["collections"] == 2 and at["chips"] == sum(at["classes"].values()) > 0
      and at["excluded"].get("review", 0) > 0, f"at counts: {at}")
readme = catalogize._background_readme(members, manifest={**manifest, **MANIFEST})
check("| `at` | 2 |" in readme and "https://github.com/o/r/blob/main/datasets/background/at/exclude.csv" in readme,
      "the README counts and links the records")
check("## Datasets without background chips" in readme and "`cz_2019`" in readme,
      "the README lists the datasets left out")
check("a sea band 2 km wide" in readme, "the README gives the band from regions.yaml")
group_doc = catalogize._background_group_catalog(members, manifest=MANIFEST)
check(group_doc["id"] == "background" and group_doc["version"] == "9.9.9"
      and [lk["href"] for lk in group_doc["links"] if lk["rel"] == "child"]
      == ["./at_2018_background/collection.json", "./at_2019_background/collection.json"],
      f"group catalog: {group_doc}")
agents = catalogize._background_agents(members, manifest={**manifest, **MANIFEST})
check("WHERE background" in agents and "`at_2018_background` (2018)" in agents, "the agent guide")
check(catalogize._background_line(0, manifest) == "", "no pointer without background collections")
check("3 background collections are in" in catalogize._background_line(3, manifest)
      and "1 background collection is in" in catalogize._background_line(1, manifest), "the root pointer")
with tempfile.TemporaryDirectory() as tmp_name:
    empty = Path(tmp_name)
    catalogize._check_group(some_id, {"source_via": "https://data.source.coop/ftw/harmonized-field-data/"
                                                    "at/collection.json"}, empty)
    (empty / "at" / some_id).mkdir(parents=True)
    (empty / "at" / some_id / "collection.json").write_text("{}")
    check(exit_message(lambda: catalogize._check_group(some_id, {}, empty)) is not None,
          "a background collection published outside the background group is refused")

if errors:
    for e in errors:
        print(f"FAIL  {e}")
    raise SystemExit(1)
print(f"background collections: ok ({len(recipes)} recipes)")
