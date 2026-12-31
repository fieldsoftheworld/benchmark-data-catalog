#!/usr/bin/env python3
"""The manifest, the recipes, and the published tree agree.

datasets.yaml names what this catalog publishes. datasets/<id>.yaml is the ftwd
recipe for each. catalog/<source>/<id>/ is what was published. A dataset in one place
but not the others is a mistake: a recipe nobody builds, a collection nobody
maintains, or a child link to nothing.

Also checks that every official recipe carries the fields a publishable
collection needs (a license, a title, a source href, the full set of label
mask types) so a build cannot start from an incomplete recipe. Dependency-free
apart from PyYAML.

Run: python3 tests/test_manifest.py
"""
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("skip   PyYAML is not installed (uv sync to run this gate)")
    raise SystemExit(0) from None

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from common import (  # noqa: E402
    ALL_CHIPS,
    BACKGROUND_GROUP,
    CATALOG,
    PORTOLAN_SCHEMA_RE,
    PUBLIC_BASE,
    STAGING,
    background_recipes,
    is_background,
    load_manifest,
    published_collections,
    source_group,
)
from new_dataset import (  # noqa: E402
    DERIVED,
    HARMONIZED,
    LABEL_EXTENT_SOURCES,
    admin_extent_area,
    label_extent_ref,
)

MANIFEST = load_manifest()
RECIPES = ROOT / "datasets"
errors: list[str] = []

# The label masks every official recipe asks ftwd for. `skip_existing` on the
# masks stage means adding a type here is a cheap backfill: a rerun writes only
# the rasters that are missing.
REQUIRED_MASK_TYPES = (
    "instance",
    "semantic_2_class",
    "semantic_3_class",
    "decode_boundary",
    "decode_distance",
)


def err(msg: str) -> None:
    errors.append(msg)


def label_extent_problems(dataset_id: str, recipe: dict) -> list[str]:
    """What is wrong with a recipe's label extent settings (none for an ordinary recipe).

    A collection labelled only inside its sample areas reads the extent
    tools/label_extent.py builds, keeps border chips (outside the extent is unknown
    anyway) and builds every mask type; ftwd refuses
    label_extent together with presence_only.
    """
    stages = recipe.get("stages") or {}
    masks = stages.get("masks") or {}
    source = str(recipe.get("source_via") or "")
    harmonized_id = source.removeprefix(f"{HARMONIZED}/").split("/")[0] if source.startswith(HARMONIZED) else ""
    extent = masks.get("label_extent")
    where = f"datasets/{dataset_id}.yaml"
    problems = []
    if harmonized_id in LABEL_EXTENT_SOURCES and extent != label_extent_ref(dataset_id):
        problems.append(f"{where}: {harmonized_id} is labelled only inside its sample areas, so "
                        f"stages.masks.label_extent must be {label_extent_ref(dataset_id)!r}, got {extent!r}")
    if not extent:
        return problems
    if harmonized_id not in LABEL_EXTENT_SOURCES:
        problems.append(f"{where}: label_extent set, but tools/label_extent.py has no builder "
                        f"for {harmonized_id or source!r}")
    if masks.get("presence_only"):
        problems.append(f"{where}: label_extent and presence_only are alternatives")
    if (stages.get("chips") or {}).get("drop_border_chips") is not False:
        problems.append(f"{where}: a label-extent dataset keeps border chips (drop_border_chips: false)")
    if sorted(masks.get("mask_types") or []) != sorted(REQUIRED_MASK_TYPES):
        problems.append(f"{where}: a label-extent dataset builds {list(REQUIRED_MASK_TYPES)}, "
                        f"got {masks.get('mask_types')}")
    return problems


def admin_extent_problems(dataset_id: str, recipe: dict) -> list[str]:
    """A recipe names exactly the GAUL units ``ADMIN_EXTENTS`` gives its dataset."""
    masks = (recipe.get("stages") or {}).get("masks") or {}
    area = None if masks.get("presence_only") else admin_extent_area(dataset_id)
    expected = area and ({"region": [*area[0]], "exclude": [*area[1]]} if area[1] else [*area[0]])
    got = masks.get("admin_extent")
    if got == expected:
        return []
    return [f"datasets/{dataset_id}.yaml: stages.masks.admin_extent must be {expected!r}, got {got!r}"]


for _did, _masks, _expect in [
    ("nl_2024", {"admin_extent": ["NLD"]}, 0),
    ("nl_2024", {}, 1),
    ("fi_2024", {"admin_extent": ["FIN"]}, 1),
    ("es_po_2025", {"presence_only": True}, 0),
    ("xx_2020", {"admin_extent": ["NLD"]}, 1),
]:
    if len(admin_extent_problems(_did, {"stages": {"masks": _masks}})) != _expect:
        err(f"admin_extent_problems self-test: {_did} {_masks} should give {_expect} problem(s)")

# Self-test on fixtures, so the label extent rules are exercised even before any
# label-extent recipe is committed.
_good = {
    "source_via": f"{HARMONIZED}/glocab/collection.json",
    "stages": {"chips": {"drop_border_chips": False},
               "masks": {"label_extent": label_extent_ref("glocab_2020"), "presence_only": False,
                         "mask_types": list(REQUIRED_MASK_TYPES)}},
}
_cases = {
    "a correct recipe": (_good, []),
    "a missing extent": ({**_good, "stages": {**_good["stages"], "masks": {
        **_good["stages"]["masks"], "label_extent": None}}}, ["must be"]),
    "border chips dropped": ({**_good, "stages": {**_good["stages"], "chips": {
        "drop_border_chips": True}}}, ["keeps border chips"]),
    "the wrong mask types": ({**_good, "stages": {**_good["stages"], "masks": {
        **_good["stages"]["masks"], "mask_types": ["semantic_3_class"]}}}, ["builds"]),
    "presence_only too": ({**_good, "stages": {**_good["stages"], "masks": {
        **_good["stages"]["masks"], "presence_only": True}}}, ["alternatives"]),
    "an extent on another collection": ({**_good, "source_via": f"{HARMONIZED}/nl/collection.json"},
                                        ["no builder"]),
    "an ordinary recipe": ({"source_via": f"{HARMONIZED}/nl/collection.json",
                            "stages": {"masks": {"presence_only": False}}}, []),
}
for _name, (_recipe, _expect) in _cases.items():
    _found = label_extent_problems("glocab_2020", _recipe)
    if len(_found) != len(_expect) or not all(e in f for e, f in zip(_expect, _found)):
        err(f"label_extent_problems self-test, {_name}: expected {_expect}, got {_found}")


def check_built_collection(dataset_id: str) -> None:
    """A built collection's version, extensions and style assets agree with the manifest.

    Every check here needs the collection to actually exist on disk (it is
    built by catalogize.py, not hand-written), so this only runs for ids in
    `built`. The style checks degrade gracefully: a collection built before
    any style exists yet skips the thumbnail check with a note instead of
    failing on something tools/thumbnail.py (a later plan step) hasn't
    written.
    """
    collection_path = PUBLISHED[dataset_id]
    collection = json.loads(collection_path.read_text())
    where = collection_path.relative_to(CATALOG.parent)

    catalog_version = (MANIFEST.get("catalog") or {}).get("version")
    if collection.get("version") != catalog_version:
        err(
            f"{where}: version {collection.get('version')!r} != "
            f"datasets.yaml catalog.version {catalog_version!r}"
        )

    extensions = collection.get("stac_extensions") or []
    if not any(isinstance(e, str) and PORTOLAN_SCHEMA_RE.fullmatch(e) for e in extensions):
        err(f"{where}: stac_extensions is missing a Portolan schema URI")

    assets = collection.get("assets") or {}
    styles = {key: asset for key, asset in assets.items() if key.startswith("style-")}
    if not styles:
        print(f"note: {dataset_id} has no style-* assets yet, skipping the thumbnail style check")
        return

    defaults = [key for key, asset in styles.items() if "default" in (asset.get("roles") or [])]
    if len(defaults) != 1:
        err(
            f"{where}: expected exactly one style-* asset with role "
            f"'default', found {len(defaults)} among {sorted(styles)}"
        )

    spec = (MANIFEST.get("background") if is_background(dataset_id)
            else (MANIFEST.get("datasets") or {}).get(dataset_id)) or {}
    thumb_style = (spec.get("thumbnail") or {}).get("style")
    if thumb_style and f"style-{thumb_style}" not in assets:
        err(
            f"{where}: datasets.yaml thumbnail.style {thumb_style!r} "
            f"has no matching style-{thumb_style} asset"
        )


declared = set(MANIFEST.get("datasets") or {})
recipes = {p.stem for p in RECIPES.glob("*.yaml")}
PUBLISHED = published_collections(CATALOG)
built = set(PUBLISHED)
# Background collections (#62) follow their committed recipes, not datasets.yaml: a published
# one needs a recipe, and sits in the background group.
BACKGROUND_RECIPES = background_recipes()
for dataset_id in sorted(d for d in built if is_background(d)):
    if dataset_id not in BACKGROUND_RECIPES:
        err(f"{PUBLISHED[dataset_id].parent.relative_to(CATALOG.parent)}/ is published but has no "
            "background recipe (tools/background.py recipes)")
    if PUBLISHED[dataset_id].parent.parent.name != BACKGROUND_GROUP:
        err(f"{dataset_id} is a background collection outside catalog/{BACKGROUND_GROUP}/")
if not (MANIFEST.get("background") or {}).get("thumbnail", {}).get("style"):
    err("datasets.yaml: background.thumbnail needs style")

for missing in sorted(declared - recipes):
    err(f"{missing} is in datasets.yaml but datasets/{missing}.yaml does not exist")
for extra in sorted(recipes - declared):
    err(f"datasets/{extra}.yaml exists but {extra} is not in datasets.yaml")
for missing in sorted(declared - built):
    print(f"note: {missing} is declared but not built yet (next plan: tools/build.py {missing})")
for extra in sorted(d for d in built - declared if not is_background(d)):
    err(f"{PUBLISHED[extra].parent.relative_to(CATALOG.parent)}/ is published but not in datasets.yaml")

# The root links one catalog per source group, plus the all-chips collection; each group
# links the collections under it.
root = json.loads((CATALOG / "catalog.json").read_text())
children = {link["href"] for link in root["links"] if link["rel"] == "child"}
if f"./{ALL_CHIPS}/collection.json" not in children:
    err(f"catalog.json has no child link to the all-chips collection ./{ALL_CHIPS}/collection.json")
groups = {Path(href).parent.name for href in children if href.endswith("/catalog.json")}
published_groups = {path.parent.parent.name for path in PUBLISHED.values()}
if groups != published_groups:
    err(f"catalog.json children {sorted(groups)} != source groups {sorted(published_groups)}")
linked = set()
for group in sorted(groups & published_groups):
    group_doc = json.loads((CATALOG / group / "catalog.json").read_text())
    linked |= {Path(l["href"]).parent.name for l in group_doc["links"] if l["rel"] == "child"}
if linked != built:
    err(f"the group catalogs link {sorted(linked)} != built collections {sorted(built)}")
for dataset_id, path in sorted(PUBLISHED.items()):
    recipe_path = RECIPES / f"{dataset_id}.yaml"
    if not recipe_path.is_file():
        continue
    group = source_group((yaml.safe_load(recipe_path.read_text()) or {}).get("source_via"))
    if group and group != path.parent.parent.name:
        err(f"{path.relative_to(CATALOG.parent)} is under {path.parent.parent.name}/ but "
            f"datasets/{dataset_id}.yaml's source_via names {group}")

for dataset_id in sorted(built):
    check_built_collection(dataset_id)

# The all-chips table holds the splits; a per-chip split is only the source's own. Every
# recipe, listed in datasets.yaml or not.
for dataset_id in sorted(recipes):
    splits = ((yaml.safe_load((RECIPES / f"{dataset_id}.yaml").read_text()) or {})
              .get("stages") or {}).get("splits")
    if splits is not None and (splits or {}).get("split_type") != "predefined":
        err(f"datasets/{dataset_id}.yaml: stages.splits is only for split_type: predefined "
            f"(the all-chips table holds every other split), got {splits!r}")

# v2 masks: 2.5 m pixels with one-pixel boundary lines (no boundary_width_m), in every recipe.
for dataset_id in sorted(recipes):
    masks_cfg = ((yaml.safe_load((RECIPES / f"{dataset_id}.yaml").read_text()) or {})
                 .get("stages") or {}).get("masks") or {}
    got = (masks_cfg.get("resolution"), masks_cfg.get("boundary_width_m"))
    if got != (2.5, None):
        err(f"datasets/{dataset_id}.yaml: stages.masks needs resolution: 2.5 and no "
            f"boundary_width_m (one-pixel lines), got {got}")

for dataset_id in sorted(declared & recipes):
    recipe = yaml.safe_load((RECIPES / f"{dataset_id}.yaml").read_text()) or {}
    if recipe.get("name") != dataset_id:
        err(f"datasets/{dataset_id}.yaml: name must be '{dataset_id}', got {recipe.get('name')!r}")
    fields_file = str(recipe.get("fields_file") or "")
    if dataset_id in DERIVED:
        # Built by a script in tools/ from harmonized sources (see tools/new_dataset.py).
        derived = DERIVED[dataset_id]
        if fields_file != f"work/{dataset_id}.parquet" or not (ROOT / derived["script"]).exists():
            err(f"datasets/{dataset_id}.yaml: a derived input must be work/{dataset_id}.parquet "
                f"built by {derived['script']}")
        class_filter = ((recipe.get("stages") or {}).get("masks") or {}).get("class_filter")
        if class_filter != f"filters/{derived['filter']}":
            err(f"datasets/{dataset_id}.yaml: class_filter must be filters/{derived['filter']}")
    elif not fields_file.startswith("https://data.source.coop/ftw/harmonized-field-data/"):
        err(f"datasets/{dataset_id}.yaml: fields_file must be a harmonized-field-data URL")
    expected_out = f"{STAGING.relative_to(ROOT)}/{dataset_id}"
    out = str(recipe.get("output_dir") or "")
    if out != expected_out:
        err(f"datasets/{dataset_id}.yaml: output_dir must be {expected_out!r}, got {out!r}")
    meta = recipe.get("metadata") or {}
    for key in ("title", "license"):
        if not meta.get(key):
            err(f"datasets/{dataset_id}.yaml: metadata.{key} is required for an official dataset")
    if meta.get("license") == "other" and not meta.get("license_url"):
        err(f"datasets/{dataset_id}.yaml: metadata.license 'other' requires metadata.license_url")
    catalog_version = (MANIFEST.get("catalog") or {}).get("version")
    if meta.get("version") != catalog_version:
        err(
            f"datasets/{dataset_id}.yaml: metadata.version {meta.get('version')!r} != "
            f"datasets.yaml catalog.version {catalog_version!r}"
        )
    if "TODO(attest)" in json.dumps(recipe):
        err(f"datasets/{dataset_id}.yaml: unattested value remains (TODO(attest))")
    # Every official collection publishes the same label set, so a model
    # trained on one country finds the same assets on the next. The DECODE
    # pair is part of it: their rasters become item assets like the rest.
    # Presence-only and label-extent collections too: since ftwd 5dcdeb0 every mask
    # type marks unknown pixels, so they publish the same set.
    masks = (recipe.get("stages") or {}).get("masks") or {}
    for problem in [*label_extent_problems(dataset_id, recipe), *admin_extent_problems(dataset_id, recipe)]:
        err(problem)
    mask_types = masks.get("mask_types") or []
    required_types = REQUIRED_MASK_TYPES
    for required in required_types:
        if required not in mask_types:
            err(
                f"datasets/{dataset_id}.yaml: stages.masks.mask_types is missing {required!r} "
                f"(got {mask_types})"
            )
    spec = MANIFEST["datasets"][dataset_id] or {}
    thumb = spec.get("thumbnail") or {}
    if not thumb.get("style"):
        err(f"datasets.yaml: {dataset_id}.thumbnail needs style")
    if not isinstance(thumb.get("zoom"), int):
        err(f"datasets.yaml: {dataset_id}.thumbnail.zoom must be an int, got {thumb.get('zoom')!r}")
    if not isinstance(thumb.get("rank"), int):
        err(f"datasets.yaml: {dataset_id}.thumbnail.rank must be an int, got {thumb.get('rank')!r}")

host = MANIFEST.get("host") or {}
if host.get("name") != "Source Cooperative" or "host" not in (host.get("roles") or []):
    err("datasets.yaml: host must be Source Cooperative with role host")

catalog_meta = MANIFEST.get("catalog") or {}
for key in ("id", "title", "version", "public_base", "human_base", "repository"):
    if not catalog_meta.get(key):
        err(f"datasets.yaml: catalog.{key} is required")
# datasets.yaml's public_base duplicates catalog.publish.yaml's; nothing else
# checks that they agree, and common.public_url (which items.parquet and
# llms.txt hrefs are built from) uses the publish config's value alone. An
# editor who updates one without the other would silently diverge the two.
if catalog_meta.get("public_base") and catalog_meta["public_base"] != PUBLIC_BASE:
    err(
        f"datasets.yaml: catalog.public_base {catalog_meta['public_base']!r} != "
        f"catalog.publish.yaml public_base {PUBLIC_BASE!r}"
    )

processor = MANIFEST.get("processor") or {}
if not processor.get("name") or not processor.get("url"):
    err("datasets.yaml: processor needs name and url")
if "processor" not in (processor.get("roles") or []):
    err("datasets.yaml: processor must have role processor")

for e in errors:
    print(f"error  {e}")
if errors:
    raise SystemExit(1)
print(f"ok     manifest agrees with {len(recipes)} recipe(s) and {len(built)} built collection(s)")
