#!/usr/bin/env python3
"""The prune contract: delete only what the current build no longer publishes.

tools/prune_bucket.py compares a dataset's bucket listing with the keys the
staged data and the published catalog would write, and deletes the rest. This
gate builds a real staging and catalog tree and checks that kept files, the
catalog's own files and a sibling dataset with a shared name prefix are never
stale, and that the script refuses a dataset with no staging.

No network, no AWS, no credentials.

Run: python3 tests/test_prune_bucket.py
"""

import io
import json
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import catalogize  # noqa: E402
import prune_bucket  # noqa: E402
from publish import md5  # noqa: E402
from upload_data import collect_data_uploads  # noqa: E402

errors: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def touch(path: Path, text: str = "x") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def as_published(remote: dict, catalog_dir: Path, key: str, staged_dir: Path | None = None,
                 every: bool = False) -> dict:
    """``remote`` with every file of ``catalog_dir`` listed as published (``key`` is its collection.json).

    With ``staged_dir``, its top-level data files are listed as uploaded too (catalog/ wins);
    with ``every``, its chip files as well.
    """
    out = dict(remote)
    base = key.rsplit("/", 1)[0]
    walk = staged_dir.rglob("*") if every and staged_dir else staged_dir.iterdir() if staged_dir else []
    staged = [p for p in walk if p.is_file() and not (catalog_dir / p.relative_to(staged_dir)).exists()]
    for local in [*(p for p in catalog_dir.rglob("*") if p.is_file()), *staged]:
        rel = local.relative_to(staged_dir).as_posix() if local in staged else local.relative_to(catalog_dir).as_posix()
        out[f"{base}/{rel}"] = (
            local.stat().st_size, f'"{md5(local)}"')
    return out


def write_chips(path: Path, ids: list[str]) -> None:
    """A chips parquet with just the ``id`` column the prune guard reads."""
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table({"id": ids}), path)


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    config = {
        "write_prefix": "s3://ftw/benchmark-data",
        "publish_dir": "catalog",
        "data_dir": "staging",
    }
    touch(root / "staging/d1/chips/A/c1/c1_semantic_2_class.tif")
    touch(root / "staging/d1/chips/A/c1/c1.json")
    write_chips(root / "staging/d1/d1_chips.parquet", ["c1"])
    (root / "staging/d1/collection.json").write_text(json.dumps(
        {"type": "Collection", "assets": {"chips": {"href": "./d1_chips.parquet"}}}))
    touch(root / "catalog/g/d1/collection.json")
    touch(root / "catalog/g/d1/chips/A/catalog.json")
    touch(root / "catalog/g/d10/collection.json")

    keep = {
        "benchmark-data/g/d1/chips/A/c1/c1_semantic_2_class.tif",
        "benchmark-data/g/d1/chips/A/c1/c1.json",
        "benchmark-data/g/d1/collection.json",
        "benchmark-data/g/d1/chips/A/catalog.json",
    }
    drop = {
        "benchmark-data/g/d1/chips/B/c9/c9_semantic_2_class.tif",
        "benchmark-data/g/d1/chips/B/catalog.json",
    }
    others = {"benchmark-data/g/d10/collection.json", "benchmark-data/d1/collection.json"}
    remote = dict.fromkeys(keep | drop | others, (1, "e"))
    remote = as_published(remote, root / "catalog/g/d1", "benchmark-data/g/d1/collection.json", root / "staging/d1")
    stale = set(prune_bucket.stale_keys("d1", config, remote, root))
    check(stale == drop, f"only the dropped chip's files are stale, got {sorted(stale)}")

    try:
        touch(root / "catalog/g/d2/collection.json")
        prune_bucket.stale_keys("d2", config, remote, root)
        check(False, "a dataset without staging is refused")
    except SystemExit as err:
        check("no staging" in str(err), f"the refusal says why, got {err}")

# A style the collection no longer references (v1's split.json, still staged because
# ftwd never deletes it) is neither committed, uploaded nor kept in the bucket.
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    config = {
        "write_prefix": "s3://ftw/benchmark-data",
        "publish_dir": "catalog",
        "data_dir": "staging",
    }
    staged = root / "staging/d3"
    published = root / "catalog/g/d3"
    staged.mkdir(parents=True)
    (staged / "collection.json").write_text(json.dumps(
        {"type": "Collection", "id": "d3", "assets": {"style-outline": {"href": "./styles/outline.json"}}}))
    for name in ("outline", "split"):
        touch(staged / "styles" / f"{name}.json", "{}")
        touch(published / "styles" / f"{name}.json", "{}")
    (published / "collection.json").write_text("{}")

    with redirect_stdout(io.StringIO()):
        catalogize.copy_committed("d3", staging=root / "staging", catalog=root / "catalog")
    styles = sorted(p.name for p in (published / "styles").iterdir())
    check(styles == ["outline.json"], f"catalogize leaves only the referenced style, got {styles}")

    uploads = {u.key for u in collect_data_uploads(config, root, only={"d3"})}
    check(not any("/styles/" in key for key in uploads), f"upload_data uploads no styles, got {sorted(uploads)}")

    remote = dict.fromkeys(
        ["benchmark-data/g/d3/collection.json", "benchmark-data/g/d3/styles/outline.json",
         "benchmark-data/g/d3/styles/split.json"], (1, "e"))
    remote = as_published(remote, published, "benchmark-data/g/d3/collection.json", staged)
    stale = prune_bucket.stale_keys("d3", config, remote, root)
    check(stale == ["benchmark-data/g/d3/styles/split.json"],
          f"the bucket's split.json is stale and outline.json is kept, got {stale}")

# A staging that holds only part of the build is refused, not pruned against: the
# published files it lacks would all look stale. Dataset d: chip c1 in square A
# (directory c1_2023, an imagery child item beside it), chip c2 in square B.
CONFIG = {"write_prefix": "s3://ftw/benchmark-data", "publish_dir": "catalog", "data_dir": "staging"}
TOP = ["d_chips.parquet", "d_fields.parquet", "items.parquet", "fields.pmtiles", "styles/outline.json"]
COLLECTION = {"type": "Collection", "id": "d", "assets": {
    "chips": {"href": "./d_chips.parquet"}, "fields": {"href": "./d_fields.parquet"},
    "items": {"href": "./items.parquet"}, "fields_tiles": {"href": "./fields.pmtiles"},
    "style-outline": {"href": "./styles/outline.json", "roles": ["style", "default"]}}}
STYLE = json.dumps({"version": 8, "sources": {"data": {"type": "vector", "url": "pmtiles://../fields.pmtiles"}}})


def chip_files(square: str, chip: str) -> dict[str, str]:
    """A full chip: its item (with a mask), an imagery child item and the image."""
    at = f"chips/{square}/{chip}/{chip}"
    return {
        f"{at}.json": json.dumps({"type": "Feature", "assets": {"mask": {"href": f"./{chip}_mask.tif"}}}),
        f"{at}_mask.tif": "x",
        f"{at}_q1_s2.json": json.dumps({"type": "Feature", "assets": {"image": {"href": f"./{chip}_q1_image.tif"}}}),
        f"{at}_q1_image.tif": "x",
    }


CHIPS = {**chip_files("A", "c1_2023"), **chip_files("B", "c2_2023")}
PUBLISHED = [*TOP, *CHIPS, "collection.json", "chips/A/catalog.json", "chips/B/catalog.json"]


def prune_case(staged: dict[str, str], published=PUBLISHED, collection=COLLECTION, ids=("c1", "c2"),
               catalog: dict[str, str] | None = None, chips_table: pa.Table | None = None,
               publish_catalog: bool = True, after_publish=None, uploaded: bool = True,
               partial: bool = False, chips_uploaded: bool = True,
               all_chips: tuple = (("d", "c1"), ("d", "c3"), ("x", "c2"))):
    """``stale_keys`` (dataset-relative) for dataset d with these staged files, or the refusal.

    ``catalog`` adds or replaces files in ``catalog/g/d/``; ``chips_table`` replaces the
    staged chips parquet built from ``ids``.
    """
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "staging/d").mkdir(parents=True)
        # Places d under group g even when catalog/ has no collection.json for it.
        touch(root / "datasets/d.yaml", "source_via: https://data.source.coop/o/r/g/collection.json\n")
        for name, text in staged.items():
            if name == "d_chips.parquet" and chips_table is not None:
                pq.write_table(chips_table, root / "staging/d" / name)
            elif name == "d_chips.parquet":
                write_chips(root / "staging/d" / name, list(ids))
            else:
                touch(root / "staging/d" / name, text)
        if collection is not None:
            text = collection if isinstance(collection, str) else json.dumps(collection)
            (root / "staging/d/collection.json").write_text(text)
        files = dict.fromkeys(("collection.json", "styles/outline.json", "chips/A/catalog.json",
                               "chips/B/catalog.json"), "{}")
        for name, text in {**files, **(catalog or {})}.items():
            if text is not None:
                touch(root / "catalog/g/d" / name, text)
        remote = dict.fromkeys((f"benchmark-data/g/d/{k}" for k in published), (1, "e"))
        if "collection.json" in published and publish_catalog and (root / "catalog/g/d/collection.json").is_file():
            remote = as_published(remote, root / "catalog/g/d", "benchmark-data/g/d/collection.json",
                                  root / "staging/d" if uploaded else None, every=partial and chips_uploaded)
        if after_publish:  # a local edit to catalog/ after it was published
            after_publish(root / "catalog/g/d")
        try:
            table = root / "all_chips.parquet"
            pq.write_table(pa.table({"dataset": [d for d, _ in all_chips], "id": [c for _, c in all_chips]}), table)
            return [k.removeprefix("benchmark-data/g/d/")
                    for k in prune_bucket.stale_keys("d", CONFIG, remote, root, partial=partial,
                                                     chips_table=str(table))]
        except SystemExit as err:
            return str(err)


def refused(got, *needles: str) -> bool:
    return isinstance(got, str) and "not a full build" in got and all(n in got for n in needles)


FULL = {**{name: "x" for name in TOP}, "styles/outline.json": STYLE, **CHIPS}
STALE_STYLE = ["styles/split.json"]

# A full build: only the stale style, a v1 per-chip file nothing references any more,
# and a chip the rebuild dropped (in no parquet, not staged) go.
dropped = list(chip_files("C", "c9_2023"))
got = prune_case(FULL, published=[*PUBLISHED, *STALE_STYLE, "chips/A/c1_2023/c1_2023_overlay.webp", *dropped])
check(got == sorted(["chips/A/c1_2023/c1_2023_overlay.webp", *dropped, *STALE_STYLE]),
      f"a full staging prunes the stale style, an unreferenced chip file and a dropped chip, got {got}")

# The staged collection.json: missing, unparsable, or not a Collection with assets.
for name, collection, needle in (
    ("no staged collection.json", None, "no staged collection.json"),
    ("a parse error", "{not json", "not JSON"),
    ("an empty object", {}, "not a STAC Collection"),
    ("a list", [], "not a STAC Collection"),
    ("a Feature", {"type": "Feature", "assets": COLLECTION["assets"]}, "not a STAC Collection"),
    ("a list of assets", {"type": "Collection", "assets": []}, "has no assets"),
    ("no assets", {"type": "Collection", "assets": {}}, "has no assets"),
    ("an asset that is not an object", {"type": "Collection", "assets": {**COLLECTION["assets"], "x": "./x"}},
     "not an object"),
):
    got = prune_case(FULL, collection=collection)
    check(refused(got, needle), f"a staged collection.json that is {name} is refused, got {got}")

# Collection assets: a bare relative href and an absolute one, neither staged.
for href, needle in (("chips.pmtiles", "(chips.pmtiles) is not staged"),
                     ("https://data.source.coop/ftw/benchmark-data/g/d/chips.pmtiles", "absolute href")):
    collection = {**COLLECTION, "assets": {**COLLECTION["assets"], "chips_tiles": {"href": href}}}
    got = prune_case(FULL, collection=collection, published=[*PUBLISHED, "chips.pmtiles"])
    check(refused(got, needle), f"collection asset href {href!r} with no staged file is refused, got {got}")

# A staged style that draws from PMTiles staging lacks (a collection that lists no tiles).
collection = {**COLLECTION, "assets": {k: v for k, v in COLLECTION["assets"].items() if k != "fields_tiles"}}
got = prune_case({k: v for k, v in FULL.items() if k != "fields.pmtiles"}, collection=collection)
check(refused(got, "draws ../fields.pmtiles"), f"a style drawing unstaged PMTiles is refused, got {got}")

# What backfill.fetch leaves: item JSON and the parquets, no rasters or PMTiles.
backfill_shaped = {k: v for k, v in FULL.items() if not k.endswith((".tif", ".pmtiles"))}
got = prune_case(backfill_shaped)
check(refused(got, "fields.pmtiles", "chip A/c1_2023"), f"a backfill staging is refused, got {got}")

# A rebuild before its imagery pass: everything but the imagery, which the bucket has.
pre_imagery = {k: v for k, v in FULL.items() if "_q1_" not in k}
got = prune_case(pre_imagery)
check(refused(got, "chip A/c1_2023", "chip B/c2_2023"), f"a pre-imagery staging is refused when the bucket has imagery, got {got}")
got = prune_case(pre_imagery, published=[k for k in PUBLISHED if "_q1_" not in k])
check(got == [], f"a staging without imagery is complete when nothing published has imagery, got {got}")

# Chips the chips parquet still lists but staging lacks: all of chips/, or one square.
got = prune_case({k: v for k, v in FULL.items() if not k.startswith("chips/")})
check(refused(got, "id c1 has no staged directory", "id c2 has no staged directory"),
      f"a staging with no chips/ is refused, got {got}")
got = prune_case({k: v for k, v in FULL.items() if not k.startswith("chips/B/")})
check(refused(got, "id c2 has no staged directory") and "id c1" not in got,
      f"a staging missing one square is refused, got {got}")
# ... and with no chips parquet, kept chips cannot be told from dropped ones.
collection = {**COLLECTION, "assets": {k: v for k, v in COLLECTION["assets"].items() if k != "chips"}}
got = prune_case({k: v for k, v in FULL.items() if not k.startswith("chips/B/")}, collection=collection)
check(refused(got, "no staged chips parquet"), f"stale chip files with no chips parquet are refused, got {got}")

# The chips parquet and the staged chip directories must be one build.
for name, ids, needle in (
    ("another dataset's", ["z1", "z2"], "chip directory c1_2023 is not in the chips parquet"),
    ("an empty", [], "lists no chips"),
    ("a lowercase-id", ["C1", "C2"], "is not in the chips parquet"),
    ("a square-prefixed-id", ["A/c1", "B/c2"], "has no staged directory"),
    ("an other-year", ["c1_2019", "c2_2019"], "has no staged directory"),
):
    got = prune_case(FULL, ids=ids)
    check(refused(got, needle), f"{name} chips parquet is refused, got {got}")
got = prune_case(FULL, ids=["c1_2023", "c2_2023"])
check(got == [], f"parquet ids that carry the year match their directories, got {got}")
got = prune_case(pre_imagery, ids=["c1"])
check(refused(got, "chip directory c2_2023 is not in the chips parquet"),
      f"a pre-imagery staging with a parquet missing a staged chip is refused, got {got}")
got = prune_case(FULL, chips_table=pa.table({"chip_id": ["c1", "c2"]}))
check(refused(got, "has no id column"), f"a chips parquet without an id column is refused, got {got}")
got = prune_case({k: v for k, v in FULL.items() if k != "chips/B/c2_2023/c2_2023.json"})
check(refused(got, "chip B/c2_2023 is staged without its item JSON"),
      f"a staged chip directory without its item is refused, got {got}")

# What catalog/ still references is kept, even before catalogize or publish has run.
got = prune_case(FULL, published=[*PUBLISHED, "d_field_embeddings.parquet", "chips.pmtiles", *dropped],
                 catalog={"collection.json": json.dumps({"assets": {"e": {"href": "./d_field_embeddings.parquet"}}}),
                          "styles/outline.json": json.dumps({"sources": {"d": {"url": "pmtiles://../chips.pmtiles"}}}),
                          "chips/C/catalog.json": json.dumps({"links": [
                              {"rel": "item", "href": "./c9_2023/c9_2023.json"}]})})
check(got == [], f"a catalog asset, a catalog style's PMTiles and a linked chip are kept, got {got}")

# A collection asset is checked in staging, then in catalog/ (the thumbnail lives there).
with_thumb = {**COLLECTION, "assets": {**COLLECTION["assets"], "thumbnail": {"href": "./thumbnail.webp"}}}
got = prune_case(FULL, collection=with_thumb, catalog={"thumbnail.webp": "x"})
check(got == [], f"a collection asset only catalog/ holds is present, got {got}")
got = prune_case(FULL, collection=with_thumb)
check(refused(got, "(./thumbnail.webp) is not staged"), f"an asset in neither is refused, got {got}")

# An absolute href is refused even when a file of that name is staged.
absolute = {**COLLECTION, "assets": {**COLLECTION["assets"], "chips_tiles": {
    "href": "https://data.source.coop/ftw/benchmark-data/g/d/fields.pmtiles"}}}
got = prune_case(FULL, collection=absolute)
check(refused(got, "absolute href"), f"an absolute asset href is refused although its file is staged, got {got}")

# Styles are picked by role or by key, and must be style documents.
no_tiles = {k: v for k, v in COLLECTION["assets"].items() if k not in ("fields_tiles", "style-outline")}
for label, asset in (("by role", ("map", {"href": "./styles/outline.json", "roles": ["style"]})),
                     ("by key", ("style-outline", {"href": "./styles/outline.json"}))):
    collection = {**COLLECTION, "assets": {**no_tiles, asset[0]: asset[1]}}
    got = prune_case({k: v for k, v in FULL.items() if k != "fields.pmtiles"}, collection=collection)
    check(refused(got, "draws ../fields.pmtiles"), f"a style picked {label} is checked, got {got}")
got = prune_case({**FULL, "styles/outline.json": "not json"})
check(refused(got, "not a style document"), f"a style that is not JSON is refused, got {got}")

# A kept chip with an unreadable staged JSON is not staged whole.
got = prune_case({**FULL, "chips/A/c1_2023/c1_2023_q1_s2.json": "{bad"},
                 published=[*PUBLISHED, "chips/A/c1_2023/c1_2023_overlay.webp"])
check(refused(got, "chip A/c1_2023 is not staged whole"), f"an unreadable staged chip JSON is refused, got {got}")

# The local catalog must be the published one: prune keeps what it references.
got = prune_case(FULL, catalog={"collection.json": None})
check(isinstance(got, str) and "catalog/g/d/collection.json does not exist" in got,
      f"a dataset with no catalog/ copy is refused, got {got}")
got = prune_case(FULL, published=[k for k in PUBLISHED if k != "collection.json"])
check(isinstance(got, str) and "the bucket has no collection.json" in got, f"an unpublished catalog is refused, got {got}")
got = prune_case(FULL, publish_catalog=False)
check(isinstance(got, str) and "differs from the bucket's copy" in got, f"a catalog/ behind the bucket is refused, got {got}")
got = prune_case(FULL, collection=None, catalog={"collection.json": None})
check(isinstance(got, str) and "publishes no collection.json" in got,
      f"a build that publishes no collection.json is refused, got {got}")


# Malformed input is refused, never crashes and never deletes.
bad_href = {**COLLECTION, "assets": {**COLLECTION["assets"], "items": {"href": 5}}}
list_href = {**COLLECTION, "assets": {**COLLECTION["assets"], "items": {"href": ["./items.parquet"]}}}
for name, kwargs in (
    ("an int href", {"collection": bad_href}),
    ("a list href", {"collection": list_href}),
    ("a catalog href that is a list", {"catalog": {"collection.json": json.dumps(list_href)}}),
    ("a style url that is an int", {"staged": {**FULL, "styles/outline.json": json.dumps({"sources": {"a": {"url": 3}}})}}),
    ("style sources that are a list", {"staged": {**FULL, "styles/outline.json": json.dumps({"sources": [1]})}}),
    ("a catalog style url that is an int", {"catalog": {"styles/outline.json": json.dumps({"sources": {"a": {"url": 3}}})}}),
    ("a corrupt chips parquet", {"chips_table": None, "staged": {**FULL, "d_chips.parquet": "x"}, "raw_parquet": True}),
    ("a struct id column", {"chips_table": pa.table({"id": pa.array([{"a": 1}], pa.struct([("a", pa.int64())]))})}),
):
    staged = kwargs.pop("staged", FULL)
    if kwargs.pop("raw_parquet", False):
        staged = {k: v for k, v in staged.items() if k != "d_chips.parquet"}
        staged["d_chips.parquet.raw"] = "not a parquet"
        kwargs["collection"] = {**COLLECTION, "assets": {**COLLECTION["assets"], "chips": {"href": "./d_chips.parquet.raw"}}}
    got = prune_case(staged, **kwargs)
    check(isinstance(got, str) and "refusing to prune" in got, f"{name} is refused, got {got}")

# Sub-catalog links that are not objects, or have no href string, are skipped: they link nothing.
got = prune_case(FULL, catalog={"chips/A/catalog.json": json.dumps({"links": ["x", {"rel": "item", "href": None}]})})
check(got == [], f"malformed sub-catalog links are skipped without a crash, got {got}")

got = prune_case(FULL, collection=bad_href)
check(refused(got, "collection asset items has no href string"), f"an int href is named, got {got}")

# A style only catalog/ holds is read from there; its PMTiles are looked for in staging.
got = prune_case({k: v for k, v in FULL.items() if k != "styles/outline.json"}, catalog={"styles/outline.json": STYLE})
check(got == [], f"a style asset only catalog/ holds is checked from there, got {got}")

# An absolute path is never on disk for the dataset, whatever is at that path.
for href in ("/etc/hosts", __file__):
    collection = {**COLLECTION, "assets": {**COLLECTION["assets"], "x": {"href": href}}}
    got = prune_case(FULL, collection=collection)
    check(refused(got, "absolute href"), f"collection asset href {href} is refused, got {got}")
check(not prune_bucket._on_disk(__file__, Path("/"), None), "_on_disk never counts an absolute path")

# A chip directory maps to its parquet id with or without a numeric year suffix only.
check(prune_bucket._chip_id("c1_2023", {"c1"}) == "c1", "c1_2023 is chip c1")
check(prune_bucket._chip_id("c1", {"c1"}) == "c1", "c1 is chip c1")
check(prune_bucket._chip_id("c1_ab", {"c1"}) is None, "c1_ab is not chip c1")

# Staged chip JSON whose assets are not an object is not a whole chip.
got = prune_case({**FULL, "chips/A/c1_2023/c1_2023_q1_s2.json": json.dumps({"assets": ["./x.tif"]})},
                 published=[*PUBLISHED, "chips/A/c1_2023/c1_2023_overlay.webp"])
check(refused(got, "chip A/c1_2023 is not staged whole"), f"chip JSON with list assets is refused, got {got}")

# Every catalog/ file must be in the bucket unchanged, and what catalog/ links is kept.
LINKED = {
    "collection.json": json.dumps({"links": [
        {"rel": "child", "href": "./chips/A/catalog.json"}, {"rel": "child", "href": "./chips/B/catalog.json"},
        {"rel": "describedby", "href": "./README.md"}, {"rel": "llms", "href": "./llms.txt"}]}),
    "README.md": "# d", "llms.txt": "d",
    "chips/A/catalog.json": json.dumps({"links": [{"rel": "describedby", "href": "./README.md"},
                                                  {"rel": "item", "href": "./c1_2023/c1_2023.json"}]}),
    "chips/A/README.md": "# A",
    "chips/B/catalog.json": json.dumps({"links": [{"rel": "item", "href": "./c2_2023/c2_2023.json"}]}),
}


def unlink(*names):
    return lambda catalog: [(catalog / name).unlink() for name in names]


def rewrite(name: str, text: str):
    return lambda catalog: (catalog / name).write_text(text)


got = prune_case(FULL, catalog=LINKED)
check(got == [], f"a published catalog with links prunes nothing, got {got}")
got = prune_case(FULL, catalog=LINKED, after_publish=unlink("README.md", "llms.txt", "chips/A/README.md"))
check(got == [], f"files catalog/ links but lacks locally are kept, got {got}")
got = prune_case(FULL, catalog=LINKED, after_publish=unlink("chips/B/catalog.json"))
check(isinstance(got, str) and "chips/B/catalog.json is linked and published but missing locally" in got,
      f"a linked, published sub-catalog missing locally is refused, got {got}")
got = prune_case(FULL, catalog=LINKED, after_publish=rewrite("chips/B/catalog.json", json.dumps({"links": []})))
check(isinstance(got, str) and "chips/B/catalog.json differs from the bucket's copy" in got,
      f"a sub-catalog edited after publish is refused, got {got}")
got = prune_case(FULL, catalog=LINKED, after_publish=rewrite("chips/A/README.md", "# B"))
check(isinstance(got, str) and "chips/A/README.md differs from the bucket's copy" in got,
      f"a same-size edit is caught by its MD5, got {got}")
got = prune_case(FULL, catalog=LINKED, after_publish=rewrite("AGENTS.md", "new"))
check(isinstance(got, str) and "AGENTS.md differs from the bucket's copy" in got,
      f"a catalog/ file the bucket lacks is refused, got {got}")
collection = LINKED["collection.json"]
got = prune_case(FULL, catalog=LINKED, after_publish=rewrite("collection.json", collection.replace("A", "Z", 1)))
check(isinstance(got, str) and "collection.json differs" in got, f"a same-size collection.json edit is refused, got {got}")

# The staged top-level data must be uploaded first: until then the bucket's chips parquet,
# items and tiles still list the chips prune would delete.
got = prune_case(FULL, published=[*PUBLISHED, *dropped], uploaded=False)
check(isinstance(got, str) and "run tools/upload_data.py --only d first" in got,
      f"a dropped chip is not pruned before upload_data has run, got {got}")
got = prune_case(FULL, published=[*PUBLISHED, *dropped])
check(got == sorted(dropped), f"after upload_data the dropped chip is pruned, got {got}")

# An item link resolves against its sub-catalog's folder: ../C/c9_2023/c9_2023.json from
# square A links chip c9 of square C, so its files are kept.
got = prune_case(FULL, published=[*PUBLISHED, *dropped], catalog={"chips/A/catalog.json": json.dumps(
    {"links": [{"rel": "item", "href": "../C/c9_2023/c9_2023.json"}]})})
check(got == [], f"an item linked from another square's sub-catalog is kept, got {got}")

# An item link prune cannot resolve to a chip is refused, not skipped: skipping it would
# let prune delete the chip it links (here the dropped c9, linked from square A).
for href in ("https://data.source.coop/ftw/benchmark-data/g/d/chips/C/c9_2023/c9_2023.json",
             "/ftw/benchmark-data/g/d/chips/C/c9_2023/c9_2023.json",
             "../C/c9%5F2023/c9_2023.json",
             "../C/c9_2023/c9_2023.json?v=1",
             "./c9_2023.json"):
    got = prune_case(FULL, published=[*PUBLISHED, *dropped], catalog={"chips/A/catalog.json": json.dumps(
        {"links": [{"rel": "item", "href": href}]})})
    check(isinstance(got, str) and "prune cannot resolve to a chip" in got and href in got,
          f"item link {href!r} is refused, got {got}")

# --partial: a partial update (tools/add_chips.py) staged only the added chip c3 (square C);
# c1 is kept (catalog/ links it, staging has no directory for it) and c2, with square B,
# is dropped.
def links(*chips: str) -> str:
    return json.dumps({"links": [{"rel": "item", "href": f"./{c}/{c}.json"} for c in chips]})


ADDED = chip_files("C", "c3_2023")
PARTIAL = {**{name: "x" for name in TOP}, "styles/outline.json": STYLE, **ADDED}
PARTIAL_CATALOG = {"chips/A/catalog.json": links("c1_2023"), "chips/B/catalog.json": None,
                   "chips/C/catalog.json": links("c3_2023")}
c2_files = sorted(chip_files("B", "c2_2023"))
got = prune_case(PARTIAL, ids=("c1", "c3"), catalog=PARTIAL_CATALOG, partial=True)
check(got == sorted([*c2_files, "chips/B/catalog.json"]),
      f"--partial prunes the dropped chip and its emptied square only, got {got}")
got = prune_case(PARTIAL, ids=("c1", "c3"), catalog=PARTIAL_CATALOG, partial=True,
                 all_chips=(("d", "c1"), ("d", "c2"), ("d", "c3")))
check(isinstance(got, str) and "chips table still lists 1 chip(s)" in got and "c2" in got,
      f"--partial refuses while the published chips table lists the dropped chip, got {got}")
got = prune_case(PARTIAL, ids=("c1", "c3"), catalog=PARTIAL_CATALOG, partial=True,
                 all_chips=(("d", "c2_2023"),))
check(isinstance(got, str) and "chips table still lists" in got,
      f"a table id that is the directory name (a dataset without a year) is caught too, got {got}")
got = prune_case(PARTIAL, ids=("c1", "c3"), catalog=PARTIAL_CATALOG)
check(refused(got, "chips parquet id c1 has no staged directory"),
      f"without --partial the same staging is refused, got {got}")
got = prune_case(PARTIAL, ids=("c1", "c3"), catalog=PARTIAL_CATALOG, partial=True, chips_uploaded=False)
check(isinstance(got, str) and "chips/C/c3_2023/" in got and "upload_data.py --only d" in got,
      f"--partial refuses until the added chips' files are live, got {got}")
got = prune_case(PARTIAL, ids=("c1", "c3"), catalog={**PARTIAL_CATALOG, "chips/A/catalog.json": "{}"},
                 partial=True)
check(refused(got, "chip A/c1_2023 is in the chips parquet"),
      f"--partial refuses to delete a listed chip catalog/ does not link, got {got}")
got = prune_case({**PARTIAL, **chip_files("D", "c7_2023")}, ids=("c1", "c3"), catalog=PARTIAL_CATALOG,
                 partial=True)
check(refused(got, "chip directory c7_2023 is not in the chips parquet"),
      f"--partial refuses a staged chip the chips parquet does not list, got {got}")

# --- main(): datasets are listed in parallel, each result is printed as it is ready ---
import argparse  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402


def run_main(argv, stale_for, *, refuse=None):
    """Run prune_bucket.main with a fake bucket; returns (exit code or message, stdout, deleted keys)."""
    deleted, active = [], {"now": 0, "max": 0}
    lock = threading.Lock()

    class Client:
        def delete_object(self, Bucket, Key):
            deleted.append(Key)

    def fake_remote(bucket, prefix, config, only=None, **kw):
        with lock:
            active["now"] += 1
            active["max"] = max(active["max"], active["now"])
        time.sleep(0.1)
        with lock:
            active["now"] -= 1
        return {f"{prefix}/{next(iter(only))}/x": (1, "0" * 32)}

    def fake_stale(dataset_id, config, remote, **kw):
        if dataset_id == refuse:
            raise SystemExit(f"{dataset_id}: staging is not a full build; refusing to prune")
        return stale_for.get(dataset_id, [])

    saved = (prune_bucket.load_config, prune_bucket.aws_session, prune_bucket.s3_client,
             prune_bucket.remote_index, prune_bucket.stale_keys, sys.argv)
    prune_bucket.load_config = lambda: {"write_prefix": "s3://b/p"}
    prune_bucket.aws_session = lambda config: None
    prune_bucket.s3_client = lambda session, endpoint=None, **kw: Client()
    prune_bucket.remote_index = fake_remote
    prune_bucket.stale_keys = fake_stale
    sys.argv = ["prune_bucket.py", *argv]
    out = io.StringIO()
    try:
        with redirect_stdout(out):
            code = prune_bucket.main()
    except SystemExit as exc:
        code = str(exc.code)
    finally:
        (prune_bucket.load_config, prune_bucket.aws_session, prune_bucket.s3_client,
         prune_bucket.remote_index, prune_bucket.stale_keys, sys.argv) = saved
    return code, out.getvalue(), sorted(deleted), active["max"]


_stale = {"a": ["p/a/old1", "p/a/old2"], "c": ["p/c/old"]}
code, out, deleted, peak = run_main(["a", "b", "c"], _stale)
check(code == 0 and deleted == [], f"a dry run deletes nothing, got {code} {deleted}")
check(peak >= 2, f"datasets are listed in parallel by default, peak {peak}")
check(all(f"/3] {d}:" in out for d in "abc") and "[3/3]" in out,
      f"each dataset prints a progress line as it finishes, got {out!r}")
check("a: 1 object(s) in the bucket, 2 stale" in out and "dry run" in out, f"counts are reported, got {out!r}")

code, out, deleted, peak = run_main(["a", "b", "c", "--confirm"], _stale)
check(deleted == ["p/a/old1", "p/a/old2", "p/c/old"] and code == 0,
      f"--confirm deletes each dataset's stale keys, got {deleted}")

code, out, deleted, peak = run_main(["a", "b", "c", "--parallel", "1"], _stale)
check(peak == 1, f"--parallel 1 lists one dataset at a time, peak {peak}")

code, out, deleted, peak = run_main(["a", "a", "--confirm"], _stale)
check(deleted == ["p/a/old1", "p/a/old2"], f"a dataset named twice is pruned once, got {deleted}")

code, out, deleted, peak = run_main(["a", "b", "--confirm", "--parallel", "1"], _stale, refuse="b")
check("refusing to prune" in str(code) and deleted == ["p/a/old1", "p/a/old2"],
      f"a refusal stops the run with its message; earlier datasets stay pruned, got {code} {deleted}")
code, out, deleted, peak = run_main(["a", "b", "--confirm", "--parallel", "2"], {"a": ["p/a/old1"]}, refuse="b")
check("refusing to prune" in str(code), f"a refusal under --parallel stops the run too, got {code}")

try:
    sys.argv = ["prune_bucket.py", "a", "--parallel", "0"]
    with redirect_stderr(io.StringIO()):
        prune_bucket.main()
    check(False, "--parallel 0 is refused")
except SystemExit as exc:
    check(exc.code == 2, "--parallel 0 is a usage error")

if errors:
    print("\n".join(f"error  {e}" for e in errors))
    raise SystemExit(1)
print("OK: prune contract holds")
