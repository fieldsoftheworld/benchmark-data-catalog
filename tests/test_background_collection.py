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
import shutil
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
recipe = bc.background_recipe(FIELD, "aa", "aa_2022", {"land": 3, "ocean": 1})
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
check("of the region (and a 2 km sea band) where no register of the source has a field"
      in recipe["metadata"]["description"],
      f"a source with sea chips names the band: {recipe['metadata']['description']}")
po_field = {**FIELD, "stages": {**FIELD["stages"], "chips": {**FIELD["stages"]["chips"], "countries": ["AAA"]}, "masks": {**FIELD["stages"]["masks"], "presence_only": True}}}
check(bc.background_recipe(po_field, "aa", "aa_2022")["stages"]["masks"]["presence_only"] is False,
      "a presence-only source's reviewed background chips are background, not unknown")
check("countries" not in bc.background_recipe(po_field, "aa", "aa_2022")["stages"]["chips"],
      "a background recipe keeps every selected chip")
landlocked = bc.background_recipe(FIELD, "aa", "aa_2022", {"land": 4})
check("sea" not in landlocked["metadata"]["description"],
      f"a source with land chips alone doesn't: {landlocked['metadata']['description']}")
check(FIELD["stages"]["chips"]["min_coverage"] == 0.01, "the field recipe is left as it was")
try:
    bc.background_recipe(FIELD, "aa", "aa_2023")
    errors.append("a recipe naming another dataset is refused")
except bc.BackgroundCollectionError:
    pass
text = bc.recipe_text(FIELD, "aa", "aa_2022", {"land": 3, "ocean": 1})
check(text.startswith("# Background chips of aa_2022") and yaml.safe_load(text) == recipe,
      "recipe text: header, then the recipe")


# ---- write, drift, finalize and verify on a stand-in repository -----------------------

SELECTION = "id,source_dataset,year,background_class\n"
SELECTED = SELECTION + "ftw-33TUN0000,aa_2022,2022,land\nftw-33TUN0002,aa_2022,2022,ocean\n"
MASK_TYPES = ["instance", "semantic_2_class", "semantic_3_class", "decode_boundary", "decode_distance"]


def stand_in(tmp: Path) -> Path:
    datasets = tmp / "datasets"
    (datasets / "background" / "aa").mkdir(parents=True)
    for year in (2021, 2022):
        field = {**FIELD, "name": f"aa_{year}", "year": year}
        (datasets / f"aa_{year}.yaml").write_text(yaml.safe_dump(field))
    (datasets / "background" / "aa" / "selection.csv").write_text(SELECTED)
    return datasets


def write_mask(path: Path, value: int = 0) -> None:
    data = np.full((1, 4, 4), value, dtype=np.uint8)
    with rasterio.open(path, "w", driver="GTiff", width=4, height=4, count=1, dtype="uint8",
                       crs="EPSG:32633", transform=from_origin(0, 4, 1, 1)) as dst:
        dst.write(data)


def write_ids(path: Path, ids: list[str]) -> None:
    import duckdb

    values = ", ".join(f"('{i}')" for i in ids) or "(NULL)"
    duckdb.sql(f"COPY (SELECT * FROM (VALUES {values}) t(id) WHERE id IS NOT NULL) "
               f"TO '{path}' (FORMAT parquet)")


def stage(staging: Path, dataset_id: str, chip_ids: list[str], listed: list[str] | None = None,
          *, collection_extra: dict | None = None) -> Path:
    """A staged background collection: the chip dirs of ``chip_ids`` and a chips file and
    items mirror listing ``listed`` (default: the same chips)."""
    staged = staging / dataset_id
    staged.mkdir(parents=True)
    listed = chip_ids if listed is None else listed
    collection = {"id": dataset_id, "ftw:background": True, "ftw:mask_types": MASK_TYPES,
                  "assets": {"chips": {"href": f"./{dataset_id}_chips.parquet"},
                             "items": {"href": "./items.parquet"},
                             "style-background": {"href": "./styles/background.json"}},
                  **(collection_extra or {})}
    (staged / "collection.json").write_text(json.dumps(collection))
    write_ids(staged / f"{dataset_id}_chips.parquet", listed)
    write_ids(staged / "items.parquet", [f"{i}_2022" for i in listed] + [f"{i}_2022_q1_s2" for i in listed])
    for name in (f"{dataset_id}_fields.parquet", f"{dataset_id}_grid.parquet"):
        (staged / name).write_bytes(b"x")
    (staged / "styles").mkdir()
    (staged / "styles" / "background.json").write_text("{}")
    (staged / "README.md").write_text("# readme")
    (staged / "chips.geojsonseq").write_text("")  # tippecanoe scratch: never uploaded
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
    written, deleted, total = bc.write_recipes("aa", datasets=datasets)
    check([p.name for p in written] == ["aa_2022_background.yaml"]
          and [p.name for p in deleted] == ["aa_2021_background.yaml"] and total == 1,
          f"write: one recipe per dataset with chips, the other deleted: {written}, {deleted}")
    check(bc.recipe_drift(["aa"], datasets=datasets) == [], "no drift after writing")
    check(bc.write_recipes("aa", datasets=datasets) == ([], [], 1), "a rerun changes nothing")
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
    (record_dir / "selection.csv").write_text(SELECTED)

    check(bc.selected_ids("aa_2022_background", datasets=datasets) == {"ftw-33TUN0000", "ftw-33TUN0002"},
          "selected ids of the collection")
    try:
        bc.selected_ids("bb_2022_background", datasets=datasets)
        errors.append("a collection without a recipe is refused")
    except bc.BackgroundCollectionError:
        pass

    # A build from before the review: a rejected chip's directory, but the chips file and
    # items already rebuilt from the final selection.
    staging = tmp / "staging"
    ds = "aa_2022_background"
    staged = stage(staging, ds, ["ftw-33TUN0000", "ftw-33TUN0002", "ftw-33TUN0404"],
                   ["ftw-33TUN0000", "ftw-33TUN0002"])
    problems = bc.verify(ds, staging=staging, datasets=datasets)
    check(sorted(problems) == sorted([
        f"{ds}: chip ftw-33TUN0404 is in the chip directories but not selected",
        f"{ds}: {ds}_fields.parquet is not a collection asset",
        f"{ds}: {ds}_grid.parquet is not a collection asset",
    ]), f"verify before finalize: {problems}")
    dry = bc.finalize(ds, staging=staging, datasets=datasets, dry_run=True)
    check(dry.chips_removed == ["ftw-33TUN0404"] and (staged / "chips/33TUN/ftw-33TUN0404_2022").is_dir(),
          "a dry run deletes nothing")
    done = bc.finalize(ds, staging=staging, datasets=datasets)
    check(done.chips_removed == ["ftw-33TUN0404"]
          and done.files_removed == [f"{ds}_fields.parquet", f"{ds}_grid.parquet"],
          f"finalize: {done}")
    check(not (staged / "chips/33TUN/ftw-33TUN0404_2022").exists()
          and (staged / "chips/33TUN/ftw-33TUN0000_2022").is_dir()
          and (staged / "items.parquet").is_file() and (staged / f"{ds}_chips.parquet").is_file()
          and (staged / "styles/background.json").is_file() and (staged / "README.md").is_file(),
          "finalize keeps the selected chips, the listed files, the styles and the docs")
    check(bc.verify(ds, staging=staging, datasets=datasets) == [], "verify after finalize")

    chip = staged / "chips/33TUN/ftw-33TUN0002_2022"
    write_mask(chip / f"{chip.name}_semantic_2_class.tif", 1)
    (chip / f"{chip.name}_decode_distance.tif").unlink()
    (chip / f"{chip.name}_fields.parquet").write_bytes(b"x")
    shutil.rmtree(staged / "chips/33TUN/ftw-33TUN0000_2022")
    (staged / "chips/33TUN/ftw-33TUN0002_2021").mkdir()
    (staged / "thumbs").mkdir()
    (staged / "thumbs" / "x.webp").write_bytes(b"x")
    problems = bc.verify(ds, staging=staging, datasets=datasets)
    check(sorted(problems) == sorted([
        f"{ds}: selected chip ftw-33TUN0000 is not in the chip directories",
        f"{ds}: ftw-33TUN0002_2021 is not a chip of 2022",
        f"{ds}: ftw-33TUN0002_2022: no decode_distance mask",
        f"{ds}: ftw-33TUN0002_2022_semantic_2_class.tif: not all 0",
        f"{ds}: ftw-33TUN0002_2022: has a field outline file",
        f"{ds}: thumbs/x.webp is not a collection asset",
    ]), f"verify finds a missing chip, another year, a missing mask, field pixels, an outline "
        f"file and an unlisted file: {problems}")
    check(bc.verify("aa_2021_background", staging=staging, datasets=datasets)
          == [f"aa_2021_background: {staging}/aa_2021_background/collection.json is not built"],
          "verify of an unbuilt collection")
    try:
        bc.finalize("aa_2021_background", staging=staging, datasets=datasets)
        errors.append("finalize of an unbuilt collection is refused")
    except bc.BackgroundCollectionError:
        pass

    # The chips file still lists a chip the selection dropped: finalize must not delete it.
    other = tmp / "staging2"
    stale = stage(other, ds, ["ftw-33TUN0000", "ftw-33TUN0002", "ftw-33TUN0404"],
                  collection_extra={"assets": {"chips": {"href": f"./{ds}_chips.parquet"},
                                               "items": {"href": "./items.parquet"},
                                               "fields": {"href": f"./{ds}_fields.parquet"}}})
    try:
        bc.finalize(ds, staging=other, datasets=datasets)
        errors.append("finalize refuses to delete a chip the chips file still lists")
    except bc.BackgroundCollectionError as err:
        check("ftw-33TUN0404" in str(err) and (stale / "chips/33TUN/ftw-33TUN0404_2022").is_dir(),
              f"names the chip and keeps it: {err}")
    problems = bc.verify(ds, staging=other, datasets=datasets)
    check(f"{ds}: chip ftw-33TUN0404 is in {ds}_chips.parquet but not selected" in problems
          and f"{ds}: chip ftw-33TUN0404 is in items.parquet but not selected" in problems
          and any("lists the field assets ['fields']" in p for p in problems),
          f"verify compares the chips file and items, and flags field assets: {problems}")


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
readme = catalogize._background_readme(members, manifest={**manifest, **MANIFEST},
                                       table=Path("/nonexistent/chips.parquet"))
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

# regenerate_root: background collections get the group and a pointer, not table rows;
# an emptied background group loses its files.
with tempfile.TemporaryDirectory() as tmp_name:
    cat = Path(tmp_name) / "catalog"
    bg_dir = cat / "background" / some_id
    bg_dir.mkdir(parents=True)
    (bg_dir / "collection.json").write_text(json.dumps(
        {"id": some_id, "title": f"{some_id} title", "license": "CC0-1.0",
         "ftw:config": {"config": {"year": 2020}}, "links": []}))
    (cat / "catalog.json").write_text(json.dumps({"type": "Catalog", "id": "benchmark-data",
                                                   "links": []}))
    for name in ("README.md", "AGENTS.md", "llms.txt"):
        (cat / name).write_text("# T\n\n<!-- collections:start -->\n<!-- collections:end -->\n")
    root_manifest = {**manifest, "catalog": {**manifest["catalog"], "version": "9.9.9"}}
    catalogize.regenerate_root(root_manifest, catalog=cat, staging=Path(tmp_name) / "staging",
                               fetch_title=lambda _url: None)
    readme = (cat / "README.md").read_text()
    check("1 background collection is in the [background group]" in readme
          and f"{some_id} title" not in readme, f"root README: pointer, no row: {readme}")
    check("1 background collection is in" in (cat / "llms.txt").read_text(), "root llms.txt pointer")
    group = json.loads((cat / "background" / "catalog.json").read_text())
    check(group["title"] == catalogize.BACKGROUND_TITLE
          and (cat / "background" / "README.md").is_file(), "write_group writes the background group")
    root_doc = json.loads((cat / "catalog.json").read_text())
    check("./background/catalog.json" in [lk["href"] for lk in root_doc["links"]],
          "the root links the background group")
    shutil.rmtree(bg_dir)
    catalogize.regenerate_root(root_manifest, catalog=cat, staging=Path(tmp_name) / "staging",
                               fetch_title=lambda _url: None)
    check(not (cat / "background" / "README.md").exists()
          and not (cat / "background" / "catalog.json").exists(),
          "an emptied background group loses its files")
    check("background group" not in (cat / "README.md").read_text(), "and the root its pointer")

# background.py's collection commands: exit codes.
import contextlib  # noqa: E402
import io  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()) as out:
    code = background.main(["finalize", "at", "--dry-run"])
check(code == 1 and "is not built" in out.getvalue(),
      f"finalize of an unbuilt collection exits 1: {code} {out.getvalue()[-200:]}")
with contextlib.redirect_stdout(io.StringIO()) as out:
    code = background.main(["verify", "be_wal"])
check(code == 1 and "be_wal_2022_background: 1 problem(s)" in out.getvalue(),
      f"failed verify exits 1: {code} {out.getvalue()[-200:]}")
with contextlib.redirect_stdout(io.StringIO()) as out:
    code = background.main(["recipes", "be_wal"])
check(code == 0 and "be_wal: 1 recipes, 0 written, 0 deleted" in out.getvalue(),
      f"recipes on committed recipes changes nothing: {out.getvalue()}")

# verify: a README written before finalize still counts the chips it deleted.
with tempfile.TemporaryDirectory() as tmp_name:
    tmp = Path(tmp_name)
    datasets = stand_in(tmp)
    bc.write_recipes("aa", datasets=datasets)
    staging = tmp / "staging"
    ds = "aa_2022_background"
    staged = stage(staging, ds, ["ftw-33TUN0000", "ftw-33TUN0002"])
    for chip_dir in bc.chip_dirs(staged).values():
        (chip_dir / f"{chip_dir.name}_q1_s2.json").write_text("{}")  # a selected mosaic
    for p in (f"{ds}_fields.parquet", f"{ds}_grid.parquet", "chips.geojsonseq"):
        (staged / p).unlink()
    (staged / "README.md").write_text("3 chips have Sentinel-2 quarterly cloudless mosaics.")
    problems = bc.verify(ds, staging=staging, datasets=datasets)
    check(problems == [f"{ds}: README.md counts 3 chips with quarterly mosaics, staging has 2 "
                       f"(rerun tools/build.py {ds} --only docs after finalize)"], f"stale docs: {problems}")
    (staged / "README.md").write_text("2 chips have Sentinel-2 quarterly cloudless mosaics.")
    check(bc.verify(ds, staging=staging, datasets=datasets) == [], "current docs pass")
    (staged / "README.md").unlink()
    check(bc.verify(ds, staging=staging, datasets=datasets) == [f"{ds}: no README.md (run the docs stage)"],
          "missing docs")

    # thumbnail: a grid of chip previews, the classes in turn
    from PIL import Image
    previews = []
    for i, cls in enumerate(["land"] * 5 + ["ocean"] * 2):
        path = tmp / f"p{i}.webp"
        Image.new("RGB", (40, 40), (40 + i * 25, 60, 30)).save(path, "WEBP")
        previews.append((cls, f"c{i}", path))
    picked = thumbnail.pick_previews(previews, 6)
    check([p.name for p in picked] == ["p0.webp", "p5.webp", "p1.webp", "p6.webp", "p2.webp", "p3.webp"],
          f"previews taken by class in turn: {[p.name for p in picked]}")
    check(thumbnail.pick_previews(previews[:2], 6) == [previews[0][2], previews[1][2]], "fewer than six")
    # a cloudy (white) and an empty (black) preview go after the clear ones of their class
    Image.new("RGB", (40, 40), (255, 255, 255)).save(previews[0][2], "WEBP")
    Image.new("RGB", (40, 40), (0, 0, 0)).save(previews[1][2], "WEBP")
    check(thumbnail.obscured_share(previews[0][2]) == 1.0 and thumbnail.obscured_share(previews[2][2]) == 0.0,
          "white and black previews are obscured, a green one isn't")
    picked = thumbnail.pick_previews(previews, 6)
    check([p.name for p in picked] == ["p2.webp", "p5.webp", "p3.webp", "p6.webp", "p4.webp", "p0.webp"],
          f"the clear ones first in each class: {[p.name for p in picked]}")
    grid = thumbnail.preview_grid(picked, 900)
    check(grid.size == (900, 600), f"a 3:2 grid: {grid.size}")
    sizes = {n: thumbnail.preview_grid(picked[:n], 600).size for n in range(1, 7)}
    check(set(sizes.values()) == {(600, 400)}, f"every thumbnail is 3:2, as test_thumbnails requires: {sizes}")
    two = thumbnail.preview_grid(picked[:2], 600)
    check(two.getpixel((300 - 150, 200)) != (255, 255, 255) and two.getpixel((10, 10)) == (255, 255, 255),
          "two previews side by side, centred, with white margins rather than blank cells")
    cat = tmp / "catalog"
    (cat / "background" / ds).mkdir(parents=True)
    (cat / "background" / ds / "collection.json").write_text(json.dumps({"id": ds, "title": "T"}))
    check(thumbnail.render_background(ds, size=300, staging=staging, catalog=cat) is None,
          "no Q3 previews: no thumbnail, and the caller carries on")
    for n, chip_dir in enumerate(bc.chip_dirs(staged).values()):
        Image.new("RGB", (40, 40), (0, n * 90, 0)).save(chip_dir / f"{chip_dir.name}_q3_image_s2.webp", "WEBP")
    # a chip directory the selection dropped is on disk but not in the chips file
    stray = staged / "chips" / "33TUN" / "ftw-33TUN0404_2022"
    stray.mkdir()
    Image.new("RGB", (40, 40)).save(stray / f"{stray.name}_q3_image_s2.webp", "WEBP")
    check([p.parent.name for p in thumbnail.pick_previews(thumbnail._chip_previews(staged), 6)]
          == sorted(["ftw-33TUN0000_2022", "ftw-33TUN0002_2022"],
                    key=lambda n: __import__("hashlib").sha256(n[:-5].encode()).hexdigest()),
          "only the collection's own chips are shown")
    out = thumbnail.render_background(ds, size=300, staging=staging, catalog=cat)
    coll = json.loads((cat / "background" / ds / "collection.json").read_text())
    check(out is not None and out.is_file() and Image.open(out).size == (300, 200)
          and coll["assets"]["thumbnail"]["title"] == "T — chip previews (Q3)"
          and coll["assets"]["thumbnail"]["description"] == thumbnail.BACKGROUND_THUMBNAIL_DESCRIPTION,
          f"render_background writes and registers the grid: {coll.get('assets')}")
    catalogize.fill_asset_descriptions(coll)
    check(coll["assets"]["thumbnail"]["description"] == thumbnail.BACKGROUND_THUMBNAIL_DESCRIPTION,
          "catalogize keeps the grid's description")
    chips_asset = {"id": "t_2022_background", "assets": {"chips": {"table:columns": [{"name": "id"}]}}}
    catalogize.fill_asset_descriptions(chips_asset)
    check(chips_asset["assets"]["chips"]["description"] == catalogize._CHIPS_BACKGROUND + catalogize._SPLITS_ELSEWHERE,
          "a background collection's chips asset doesn't describe field coverage")
    for doc_id, cols, want in (
        ("t_2022_background", ["id", "split"], catalogize._CHIPS_BACKGROUND),
        ("t_2022", ["id"], catalogize._CHIPS_WITHOUT_SPLIT),
    ):
        other = {"id": doc_id, "assets": {"chips": {"table:columns": [{"name": c} for c in cols]}}}
        catalogize.fill_asset_descriptions(other)
        check(other["assets"]["chips"]["description"] == want, f"chips description for {doc_id} {cols}")

# the second review's share, from its committed record and exclusions
reviewed, found = catalogize.second_review()
check(set(reviewed) == {"be_vlg", "si"} and all(0 <= found[s] <= reviewed[s] for s in reviewed),
      f"second_review.yaml covers be_vlg and si, and found fewer chips than it reviewed: {reviewed} {found}")
for s, n in found.items():
    selected = len(catalogize._csv_rows(ROOT / "datasets" / "background" / s / "selection.csv"))
    check(selected + n == reviewed[s],
          f"{s}: the selection plus what the second review found is what it reviewed ({selected}+{n} vs {reviewed[s]})")
with tempfile.TemporaryDirectory() as tmp_name:
    root = Path(tmp_name)
    for name in ("zz", "yy"):
        rec = root / "datasets" / "background" / name
        rec.mkdir(parents=True)
        (rec / "exclude.csv").write_text("id,year,reason\na,,review (trial): plot\nb,,review: other\n")
    (root / "datasets" / "background" / "second_review.yaml").write_text(
        "sources:\n  zz: {reviewed: 50}\n  yy: {reviewed: 50}\n")
    line = catalogize._second_review_line(root)
    check(line.startswith("- One visual review leaves a small share of chips with a field-like plot: "
                          "a second review of every chip of `zz` and `yy` found 2 of 100 (2.0%)")
          and "The other sources were reviewed once." in line, line)
    for name in ("zz", "yy"):
        (root / "datasets" / "background" / name / "exclude.csv").write_text("id,year,reason\n")
    check(catalogize._second_review_line(root) == "",
          "nothing found yet (exclusions not committed): no line rather than 0 of N")
    (root / "datasets" / "background" / "second_review.yaml").unlink()
    check(catalogize._second_review_line(root) == "", "no record, no line")
    check(thumbnail.render_background(some_id, staging=root, catalog=root)
          is thumbnail.NOT_BUILT, "a collection not built yet is skipped, not failed")

# group README: exclusion reasons, pooled sources, eligible datasets without chips, splits
counts = [{"source": "lt", "excluded": {"review": 3, "review (trial)": 1, "no imagery": 2}},
          {"source": "es", "excluded": {"kept field in the national register (es_2025)": 1}}]
check(catalogize._reasons_cell(counts[0]["excluded"]) == "no imagery 2, review 3, second review 1",
      catalogize._reasons_cell(counts[0]["excluded"]))
notes = catalogize._reason_notes(counts)
check(all(s in notes for s in ("- no imagery: a quarter's mosaic has no data at all",
                               "- second review: a second review", "- review: the visual review",
                               "- kept field in the national register (es_2025): Spain's 2025")),
      f"every reason the records have is explained: {notes}")
check("`lt` pools the datasets of `ec_lt`, `lt`" in catalogize._pooled_note([{"source": "lt"}]),
      catalogize._pooled_note([{"source": "lt"}]))
check("`es` pools the datasets of `es_cat`, `es_cm`, `es_ib`, `es_vc`."
      in catalogize._pooled_note([{"source": "es"}]), catalogize._pooled_note([{"source": "es"}]))
kinds = {(r.get("reason") or "").split(":", 1)[0].strip()
         for f in (ROOT / "datasets" / "background").glob("*/exclude.csv")
         for r in catalogize._csv_rows(f)}
check(kinds <= set(catalogize._REASON_NOTES), f"every reason in the records is explained: {kinds - set(catalogize._REASON_NOTES)}")
check(catalogize._pooled_note([{"source": "at"}]) == "", "a source of one collection needs no note")
with tempfile.TemporaryDirectory() as tmp_name:
    root = Path(tmp_name)
    rec = root / "datasets" / "background" / "zz"
    rec.mkdir(parents=True)
    (rec / "selection.csv").write_text("id,source_dataset\na,zz_2020\n")
    regions_doc = {"sources": {"zz": {"datasets": ["zz_2020", "zz_2021"]},
                               "yy": {"datasets": ["yy_2020"]}}}
    check(catalogize._eligible_without_chips(regions_doc, root) == ["zz_2021"],
          "a selected source's dataset without chips is listed; an unselected source isn't")
    text = catalogize._background_not_eligible(regions_doc, root)
    check("eligible, but none of their region's cells was selected" in text and "`zz_2021`" in text, text)
with tempfile.TemporaryDirectory() as tmp_name:
    import duckdb
    table = Path(tmp_name) / "chips.parquet"
    duckdb.sql(f"""COPY (
        SELECT id, admin0_iso3, NULL::VARCHAR AS admin1_name, NULL::VARCHAR AS admin2_name,
               split_admin2_v1, background FROM (VALUES
        ('a', 'FIN', 'val', true), ('b', 'FIN', 'val', false), ('c', 'FIN', 'train', true),
        ('d', 'SWE', 'test', false), ('e', 'SWE', 'train', true),
        ('f', 'SWE', 'test', false), ('f', 'SWE', 'test', true),
        ('g', NULL, 'train', true)) t(id, admin0_iso3, split_admin2_v1, background))
        TO '{table}' (FORMAT parquet)""")
    text = catalogize._country_splits(table)
    check("| FIN | 2 | 50% | 50% | 0% | 50% | — |" in text
          and "| SWE | 2 | 50% | 0% | 50% | — | 50% |" in text and "| — | 1 | 100% |" in text,
          f"per-country splits (a location with a background and a field row counts as background; "
          f"no country shows —): {text}")
    duckdb.sql(f"COPY (SELECT 'a' AS id, 'X' AS admin0_iso3, 'val' AS split_admin2_v1) TO '{table}' (FORMAT parquet)")
    check(catalogize._country_splits(table) == "", "a table without the background column: no table")
    check(catalogize._country_splits(Path(tmp_name) / "none.parquet") == "", "no table staged: no table")

# llms.txt, square READMEs and the agent guide's field collection link
check(catalogize._subcatalog_readme(f"background/{some_id}", "T", "33TUN", 2, manifest=manifest)
      .count("quarterly mosaics") == 1, "a background square README says quarterly mosaics")
check("clipped scenes" in catalogize._subcatalog_readme("at/at_2022", "T", "33TUN", 2, manifest=manifest),
      "a field square README is unchanged")
field = some_id.removesuffix("_background")
check(f"[{field}](" in catalogize._field_collection_line(some_id, manifest, catalogize.CATALOG),
      "the agent guide links the field collection")
dropped_line = catalogize._field_collection_line("bg_2024_background", manifest, catalogize.CATALOG)
check("no field collection" in dropped_line and "](" not in dropped_line,
      f"a dropped field collection isn't linked: {dropped_line}")
with tempfile.TemporaryDirectory() as tmp_name:
    cat = Path(tmp_name)
    (cat / "background" / some_id).mkdir(parents=True)
    (cat / "background" / some_id / "collection.json").write_text(
        json.dumps({"id": some_id, "title": "T", "license": "CC0-1.0", "description": "D."}))
    llms = catalogize.write_llms(some_id, catalog=cat).read_text()
    check("\nLicense: [CC0-1.0]" in llms and "Field polygon" not in llms, f"background llms.txt: {llms}")

if errors:
    for e in errors:
        print(f"FAIL  {e}")
    raise SystemExit(1)
print(f"background collections: ok ({len(recipes)} recipes)")
