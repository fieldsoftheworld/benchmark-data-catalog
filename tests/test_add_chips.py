#!/usr/bin/env python3
"""add_chips: a published dataset brought to a new chip selection without a rebuild.

The ftwd steps (chips, build, docs) are not run: the merge works on hand-built staging,
sub-catalogs and items, with the ``Update`` paths pointed at temp folders. The dataset
id is a real one (``be_wal_2022``) because ``Update.year`` reads its recipe.

Run: python3 tests/test_add_chips.py
"""
import json
import shutil
from datetime import UTC, datetime
import sys
import tempfile
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import add_chips  # noqa: E402

errors: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def write_json(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2) + "\n")


def write_chips(path: Path, ids: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table({"id": ids}), str(path))


def hrefs(doc: dict, rel: str | None = None) -> list[str]:
    return [link["href"] for link in doc["links"] if rel is None or link["rel"] == rel]


# --- the chip sets ----------------------------------------------------------------
added, dropped = add_chips.chip_sets(["a", "b", "c"], ["c", "d", "a"])
check((added, dropped) == (["d"], ["b"]), f"added d, dropped b: {added}, {dropped}")

with tempfile.TemporaryDirectory() as tmp:
    add_chips.write_lists(Path(tmp), "be_wal_2022", ["d"], ["b", "e"])
    check((Path(tmp) / "added.txt").read_text() == "d\n", "added.txt lists one id per line")
    check((Path(tmp) / "dropped.csv").read_text().splitlines() == ["dataset,id", "be_wal_2022,b", "be_wal_2022,e"],
          "dropped.csv is what chips_table.py --drop-chips reads")

# --- a square's sub-catalog -------------------------------------------------------
KEPT, GONE, NEW = "ftw-31UFS0002_2022", "ftw-31UFS0004_2022", "ftw-31UFS0006_2022"
published_square = {"type": "Catalog", "id": "31UFS", "links": [
    {"rel": "root", "href": "../../../../catalog.json"},
    {"rel": "item", "href": f"./{KEPT}/{KEPT}.json", "title": KEPT},
    {"rel": "item", "href": f"./{GONE}/{GONE}.json", "title": GONE},
    {"rel": "item", "href": f"./{KEPT}/{KEPT}_q1_s2.json", "title": f"{KEPT}_q1_s2"},
    {"rel": "item", "href": f"./{GONE}/{GONE}_q1_s2.json", "title": f"{GONE}_q1_s2"},
    {"rel": "parent", "href": "../../collection.json"},
    {"rel": "describedby", "href": "./README.md"},
], "title": "31UFS"}
doc = add_chips.square_catalog(published_square, [KEPT, NEW])
check(hrefs(doc) == ["../../../../catalog.json", f"./{KEPT}/{KEPT}.json", f"./{NEW}/{NEW}.json",
                     f"./{KEPT}/{KEPT}_q1_s2.json", "../../collection.json", "./README.md"],
      f"the dropped chip and its child go, the added one follows the chips order: {hrefs(doc)}")
check(doc["title"] == "31UFS" and doc["id"] == "31UFS", "everything but the links is kept")

fresh = {"type": "Catalog", "id": "31UGS", "links": [{"rel": "root", "href": "../../collection.json"},
                                                    {"rel": "parent", "href": "../../collection.json"}]}
doc = add_chips.square_catalog(fresh, [NEW])
check(hrefs(doc) == ["../../collection.json", f"./{NEW}/{NEW}.json", "../../collection.json"],
      f"a sub-catalog with no item links gets them after its root link: {hrefs(doc)}")

check(add_chips.squares_of(["ftw-31UFS0002", "ftw-31UGS0002", "ftw-31UFS0004"], 2022)
      == {"31UFS": ["ftw-31UFS0002_2022", "ftw-31UFS0004_2022"], "31UGS": ["ftw-31UGS0002_2022"]},
      "chips grouped by square, in the order given")

# --- the collection ---------------------------------------------------------------
collection = {"links": [
    {"rel": "root", "href": "./collection.json"}, {"rel": "via", "href": "https://x"},
    {"rel": "child", "href": "./chips/31UFS/catalog.json"},
    {"rel": "child", "href": "./chips/31UGR/catalog.json"},
    {"rel": "describedby", "href": "./README.md"}]}
doc = add_chips.collection_with_squares(collection, ["31UFS", "31UGS"])
check(hrefs(doc) == ["./collection.json", "https://x", "./chips/31UFS/catalog.json",
                     "./chips/31UGS/catalog.json", "./README.md"],
      f"the square links are the new squares, where the old ones were: {hrefs(doc)}")
check(add_chips.merged_item_assets({"item_assets": {"q1_image": 1}}, {"item_assets": {"q1_image": 2, "q1_visual": 3}})
      == {"q1_image": 1, "q1_visual": 3}, "the build's item assets, plus the ones only published")


def interval(a: str, b: str) -> dict:
    return {"extent": {"temporal": {"interval": [[a, b]]}}}


# The published geometry goes back onto the chips both files hold; added chips keep theirs.
with tempfile.TemporaryDirectory() as tmp:
    new, old = Path(tmp) / "new.parquet", Path(tmp) / "old.parquet"
    box = pa.struct([("xmin", pa.float64()), ("ymin", pa.float64()), ("xmax", pa.float64()), ("ymax", pa.float64())])
    pq.write_table(pa.table({"id": ["a", "b"], "geometry": [b"old-a", b"old-gone"],
                             "bbox": pa.array([{"xmin": 0, "ymin": 0, "xmax": 1, "ymax": 1}] * 2, box)}), old)
    table = pa.table({"id": ["a", "c"], "field_coverage_pct": [5.0, 6.0], "geometry": [b"new-a", b"new-c"],
                      "bbox": pa.array([{"xmin": 0.1, "ymin": 0, "xmax": 1, "ymax": 1}] * 2, box)})
    pq.write_table(table.replace_schema_metadata({b"geo": b"{}"}), new)
    check(add_chips.keep_published_geometry(new, old) == 1, "one chip kept")
    out = pq.read_table(new)
    check(out.column("geometry").to_pylist() == [b"old-a", b"new-c"]
          and out.column("bbox").to_pylist()[0]["xmin"] == 0 and out.column("bbox").to_pylist()[1]["xmin"] == 0.1,
          f"the kept chip gets the published geometry and bbox, the added one keeps its own: {out.to_pylist()}")
    check(out.column("field_coverage_pct").to_pylist() == [5.0, 6.0] and out.schema.metadata == {b"geo": b"{}"},
          "every other column and the file's metadata stay")
    check(pq.ParquetFile(new).metadata.row_group(0).column(0).compression == "ZSTD", "written with ZSTD, as ftwd")
    check(add_chips.keep_published_geometry(new, old) == 1 and pq.read_table(new).equals(out),
          "a rerun changes nothing")
    pq.write_table(pa.table({"id": ["a"], "geometry": [b"old-a"]}), old)  # an older file without bbox
    check(add_chips.keep_published_geometry(new, old) == 1, "a published file without bbox puts back the geometry")

# The gates: CI mode (no overlay) before the upload, the fetched items after.
env = add_chips.gate_env("be_wal_2022", None)
check((env["BDC_SCOPE_DATASETS"], env["BDC_STAGING_DIR"], env["CI_LIGHT"]) == ("be_wal_2022", "/nonexistent", "1"),
      f"before the upload the gates run in CI mode: {env['BDC_STAGING_DIR']}")
check(add_chips.gate_env("be_wal_2022", Path("/w/live"))["BDC_STAGING_DIR"] == "/w/live",
      "after the upload they read the fetched item JSON")
real_live = add_chips.check_live
add_chips.check_live = lambda update: {"test_links.py": True, "test_conformance.py": False}
try:
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        status = add_chips.main(["be_wal_2022", "--check-live"])
    check(status == 1, "--check-live exits 1 when a gate fails over the published items")
finally:
    add_chips.check_live = real_live

# The temporal extent: the fields' extent widened by every chip item (not the child items),
# so a dropped chip no longer widens it.
with tempfile.TemporaryDirectory() as tmp:
    items = Path(tmp) / "items.parquet"
    pq.write_table(pa.table({
        "id": ["k_2022", "k_2022_q1_s2", "gone_2022"],
        "start_datetime": ["2022-03-01T00:00:00Z", "2020-01-01T00:00:00Z", "2021-06-01T00:00:00Z"],
        "end_datetime": ["2023-02-28T00:00:00Z", "2020-02-01T00:00:00Z", "2021-07-01T00:00:00Z"]}), items)
    base = (datetime(2022, 1, 1, tzinfo=UTC), datetime(2022, 12, 31, 23, 59, 59, tzinfo=UTC))
    got = add_chips.items_interval(items, {"k_2022"}, base)
    check(got == [["2022-01-01T00:00:00Z", "2023-02-28T00:00:00Z"]],
          f"the extent spans the fields' year and the kept chip, not the dropped one or a child: {got}")
    fields = Path(tmp) / "fields.parquet"
    pq.write_table(pa.table({"id": [1]}), fields)
    check(add_chips.fields_extent(fields, 2022) == base, "fields without dates take the recipe year")

# --- the steps on a hand-built staging --------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staging, catalog, work = tmp / "staging", tmp / "catalog", tmp / "work"
    staged = staging / "be_wal_2022"
    published_dir = catalog / "be_wal" / "be_wal_2022"
    write_json(published_dir / "collection.json", {})
    write_json(published_dir / "chips" / "31UFS" / "catalog.json", published_square)
    write_json(published_dir / "chips" / "31UGR" / "catalog.json", {"links": [
        {"rel": "item", "href": "./ftw-31UGR0002_2022/ftw-31UGR0002_2022.json"}]})
    published_ids = ["ftw-31UFS0002", "ftw-31UFS0004", "ftw-31UGR0002"]
    write_chips(staged / "be_wal_2022_chips.parquet", published_ids)
    (staged / "items.parquet").write_bytes(b"published items")
    write_json(staged / "collection.json", {"links": collection["links"],
                                            "item_assets": {"q2_image": {}}, **interval("2022-01-01", "2022-12-31")})

    update = add_chips.Update("be_wal_2022", staging=staging, catalog=catalog, work=work)
    update.snapshot(None)
    check((work / "be_wal_2022" / "published" / "items.parquet").read_bytes() == b"published items",
          "snapshot saves the published items.parquet")
    check(add_chips.Update("be_wal_2022", staging=staging, catalog=catalog, work=work).done("snapshot"),
          "a new run sees the snapshot as done (resumable)")

    # The new selection: 0002 kept, 0004 dropped, 31UGR emptied, 0006 and 31UGS0002 added.
    new_ids = ["ftw-31UFS0002", "ftw-31UFS0006", "ftw-31UGS0002"]
    write_chips(staged / "be_wal_2022_chips.parquet", new_ids)
    bordered = pq.read_table(staged / "be_wal_2022_chips.parquet")
    pq.write_table(bordered.append_column("label_extent_sha256", pa.array(["ab"] * 3)),
                   staged / "be_wal_2022_chips.parquet")
    try:
        update.diff()
        errors.append("a new label extent changes the kept chips' masks, but diff accepts it")
    except add_chips.AddChipsError as err:
        check("rebuild it" in str(err), f"a changed label extent asks for a rebuild: {err}")
    pq.write_table(bordered, staged / "be_wal_2022_chips.parquet")
    saved = json.loads((update.saved / "collection.json").read_text())
    write_json(update.saved / "collection.json", {**saved, "ftw:presence_only": True})
    try:
        update.diff()
        errors.append("a changed presence_only changes the kept chips' masks, but diff accepts it")
    except add_chips.AddChipsError as err:
        check("presence_only changed" in str(err), f"a changed presence_only asks for a rebuild: {err}")
    write_json(update.saved / "collection.json", saved)
    update.diff()
    check((update.state["added"], update.state["dropped"]) == (2, 2), f"two added, two dropped: {update.state}")

    # What the build leaves: a fresh sub-catalog for the new square and a collection of
    # the added chips alone.
    write_json(staged / "chips" / "31UGS" / "catalog.json", fresh)
    write_json(staged / "chips" / "31UFS" / "catalog.json", {"links": [{"rel": "item", "href": "x"}]})
    write_json(staged / "collection.json", {"links": [
        {"rel": "root", "href": "./collection.json"},
        {"rel": "child", "href": "./chips/31UFS/catalog.json"},
        {"rel": "child", "href": "./chips/31UGS/catalog.json"}],
        "item_assets": {"q1_image": {}}, **interval("2022-02-01", "2023-01-31")})
    write_json(staged / "chips" / "31UGR" / "catalog.json", {"stale": True})

    calls = []
    pq.write_table(pa.table({"id": [1]}), staged / "be_wal_2022_fields.parquet")

    def fake_rebuild(*a, **kw):
        calls.append(kw)
        pq.write_table(pa.table({
            "id": [f"{KEPT}", f"{KEPT}_q1_s2", "ftw-31UFS0004_2022"],
            "start_datetime": ["2022-03-01T00:00:00Z", "2019-01-01T00:00:00Z", "2021-01-01T00:00:00Z"],
            "end_datetime": ["2023-01-31T00:00:00Z", "2019-02-01T00:00:00Z", "2021-02-01T00:00:00Z"]}),
            staged / "items.parquet")

    real = add_chips.rebuild_items
    add_chips.rebuild_items = fake_rebuild
    try:
        update.merge()
    finally:
        add_chips.rebuild_items = real
    check(calls and calls[0]["carry"] == work / "be_wal_2022" / "published" / "items.parquet",
          f"items.parquet is rebuilt with the published rows carried: {calls}")
    ufs = json.loads((staged / "chips" / "31UFS" / "catalog.json").read_text())
    check(hrefs(ufs, "item") == [f"./{KEPT}/{KEPT}.json", f"./{NEW}/{NEW}.json", f"./{KEPT}/{KEPT}_q1_s2.json"],
          f"a touched square is the published one with the new chip set: {hrefs(ufs, 'item')}")
    ugs = json.loads((staged / "chips" / "31UGS" / "catalog.json").read_text())
    check(hrefs(ugs, "item") == ["./ftw-31UGS0002_2022/ftw-31UGS0002_2022.json"],
          f"a new square comes from the build: {hrefs(ugs, 'item')}")
    check(not (staged / "chips" / "31UGR" / "catalog.json").exists(), "an emptied square's staged copy goes")
    coll = json.loads((staged / "collection.json").read_text())
    check(hrefs(coll, "child") == ["./chips/31UFS/catalog.json", "./chips/31UGS/catalog.json"],
          f"the collection links the squares that have chips: {hrefs(coll, 'child')}")
    check(set(coll["item_assets"]) == {"q1_image", "q2_image"}, f"item assets merged: {coll['item_assets']}")
    check(coll["extent"]["temporal"]["interval"] == [["2022-01-01T00:00:00Z", "2023-01-31T00:00:00Z"]],
          f"the extent comes from the merged items, without the dropped chip: {coll['extent']}")

    # The bucket plan's deletions: the dropped chips' files and the emptied square's files.
    under = "benchmark-data/be_wal/be_wal_2022/"
    write_json(published_dir / "chips" / "31UGR" / "catalog.json", {})
    (published_dir / "chips" / "31UGR" / "catalog.json").unlink()
    (published_dir / "chips" / "31UGR").rmdir()
    remote = {under + k: (1, "e") for k in (
        "items.parquet", f"chips/31UFS/{KEPT}/{KEPT}.json", f"chips/31UFS/{GONE}/{GONE}.json",
        f"chips/31UFS/{GONE}/{GONE}_mask.tif", "chips/31UFS/catalog.json",
        "chips/31UGR/ftw-31UGR0002_2022/ftw-31UGR0002_2022.json", "chips/31UGR/catalog.json",
        "chips/31UGR/README.md")}
    keys = sorted(k[len(under):] for k in add_chips.dropped_keys(update, remote, under))
    check(keys == ["chips/31UFS/ftw-31UFS0004_2022/ftw-31UFS0004_2022.json",
                   "chips/31UFS/ftw-31UFS0004_2022/ftw-31UFS0004_2022_mask.tif",
                   "chips/31UGR/README.md", "chips/31UGR/catalog.json",
                   "chips/31UGR/ftw-31UGR0002_2022/ftw-31UGR0002_2022.json"],
          f"the dropped chips' files and the emptied square's sub-catalog files: {keys}")

    summary = add_chips.plan_summary([("add", under + "chips/x/y/z.tif", 5), ("overwrite", under + "items.parquet", 7)])
    check(summary["add"] == {"keys": 1, "bytes": 5, "top_level": []}
          and summary["overwrite"]["top_level"] == ["items.parquet"], f"plan summary: {summary}")

# A selection that changes nothing puts the published chips parquet back and stops there.
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staged = tmp / "staging" / "be_wal_2022"
    write_json(tmp / "catalog" / "be_wal" / "be_wal_2022" / "collection.json", {})
    write_chips(staged / "be_wal_2022_chips.parquet", ["ftw-31UFS0002"])
    (staged / "items.parquet").write_bytes(b"i")
    write_json(staged / "collection.json", {})
    update = add_chips.Update("be_wal_2022", staging=tmp / "staging", catalog=tmp / "catalog", work=tmp / "work")
    update.snapshot(None)
    original = (staged / "be_wal_2022_chips.parquet").read_bytes()
    pq.write_table(pa.table({"id": ["ftw-31UFS0002"], "extra": [1]}), str(staged / "be_wal_2022_chips.parquet"))
    update.diff()
    check(update.state["unchanged"] and (staged / "be_wal_2022_chips.parquet").read_bytes() == original,
          "an unchanged chip set restores the published chips parquet")

    # A staging with chip directories is not a published dataset's.
    (staged / "chips").mkdir()
    fresh_update = add_chips.Update("be_wal_2022", staging=tmp / "staging", catalog=tmp / "catalog",
                                    work=tmp / "work2")
    try:
        fresh_update.snapshot(None)
        check(False, "a staging with chips/ is refused")
    except add_chips.AddChipsError as err:
        check("chips/ exists" in str(err), f"the refusal says why: {err}")

# The build drops an added chip no mosaic covers: the lists follow the chips parquet.
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staged = tmp / "staging" / "be_wal_2022"
    write_json(tmp / "catalog" / "be_wal" / "be_wal_2022" / "collection.json", {})
    write_chips(staged / "be_wal_2022_chips.parquet", ["ftw-31UFS0002", "ftw-31UFS0004"])
    (staged / "items.parquet").write_bytes(b"i")
    write_json(staged / "collection.json", {"assets": {"chips": {"table:row_count": 3}}})
    update = add_chips.Update("be_wal_2022", staging=tmp / "staging", catalog=tmp / "catalog", work=tmp / "work")
    update.snapshot(None)
    write_chips(staged / "be_wal_2022_chips.parquet", ["ftw-31UFS0002", "ftw-31UFS0006", "ftw-31UFS0008"])
    update.diff()
    try:
        update.redo_docs(lambda *a: None, None)
        check(False, "--redo-docs before the docs step of an open update is refused")
    except add_chips.AddChipsError as err:
        check("not past its docs step" in str(err), f"the refusal says why: {err}")
    calls = []
    write_chips(staged / "be_wal_2022_chips.parquet", ["ftw-31UFS0002", "ftw-31UFS0006"])  # 0008 dropped
    update.build(lambda *args: calls.append(args))
    check(calls and "--chip-ids" in calls[0], f"the build gets the added chips: {calls}")
    check((update.state["added"], update.state["dropped"], update.state["dropped_no_imagery"]) == (1, 1, 1),
          f"counts follow the chips parquet after the build: {update.state}")
    check(update.lines("added.txt") == ["ftw-31UFS0006"] and update.lines("no_imagery.txt") == ["ftw-31UFS0008"],
          "added.txt loses the chip no mosaic covers, which goes to no_imagery.txt")
    check(update.lines("dropped.txt") == ["ftw-31UFS0004"], "dropped.txt has only published chips")
    update.recount()
    check(update.lines("no_imagery.txt") == ["ftw-31UFS0008"], "a rerun of the recount keeps no_imagery.txt")

    # The collection's chips row count follows the chips parquet.
    update.write_collection([])
    check(json.loads((staged / "collection.json").read_text())["assets"]["chips"]["table:row_count"] == 2,
          "the chips asset's row count is the parquet's")

    # docs runs the stage twice.
    runs = []
    real_extent = add_chips.Update.write_extent
    add_chips.Update.write_extent = lambda self: None
    try:
        update.docs(lambda *args: runs.append(args))
    finally:
        add_chips.Update.write_extent = real_extent
    check(runs == [("be_wal_2022", "--only", "docs")] * 2, f"docs runs twice: {runs}")

    # --redo-docs keeps the PMTiles as they were and catalogizes with the saved carry.
    (staged / "chips.pmtiles").write_bytes(b"old tiles")
    (staged / "fields.pmtiles").write_bytes(b"new by a killed run")
    (staged / "fields.pmtiles.keep").write_bytes(b"old fields")
    seen = {}

    def fake_docs(*args):
        (staged / "chips.pmtiles").write_bytes(b"new tiles")  # in place: must not reach the kept copy
        seen["docs"] = args

    real_cat = add_chips.catalogize
    add_chips.catalogize = lambda *a, **kw: seen.setdefault("carry", kw["carry"])
    add_chips.Update.write_extent = lambda self: None
    try:
        update.redo_docs(fake_docs, None)
    finally:
        add_chips.catalogize = real_cat
        add_chips.Update.write_extent = real_extent
    check(seen.get("docs") == ("be_wal_2022", "--only", "docs"), f"one docs run: {seen}")
    check((staged / "chips.pmtiles").read_bytes() == b"old tiles", "the PMTiles are put back")
    check((staged / "fields.pmtiles").read_bytes() == b"old fields" and not (staged / "fields.pmtiles.keep").exists(),
          "a .keep left by a killed run is the original and is put back")

    # A docs run that fails still puts the tiles back.
    def failing_docs(*args):
        (staged / "chips.pmtiles").write_bytes(b"half")
        raise RuntimeError("tippecanoe died")

    try:
        update.redo_docs(failing_docs, None)
    except RuntimeError:
        pass
    check((staged / "chips.pmtiles").read_bytes() == b"old tiles", "a failed docs run puts the tiles back")
    check(seen.get("carry") == tmp / "work" / "be_wal_2022" / "published" / "items.parquet",
          f"the open update's carry is the saved published items.parquet: {seen}")

    # A cleaned-up update needs the bucket listing to check its staged items.parquet.
    shutil.rmtree(tmp / "work" / "be_wal_2022")
    cleaned = add_chips.Update("be_wal_2022", staging=tmp / "staging", catalog=tmp / "catalog", work=tmp / "work")
    try:
        cleaned.redo_docs(fake_docs, None)
        check(False, "a cleaned-up --redo-docs without the listing is refused")
    except add_chips.AddChipsError as err:
        check("bucket listing" in str(err), f"the refusal says why: {err}")

# Every added chip lacked imagery and none was dropped: the dataset stays as published.
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staged = tmp / "staging" / "be_wal_2022"
    write_json(tmp / "catalog" / "be_wal" / "be_wal_2022" / "collection.json", {})
    write_chips(staged / "be_wal_2022_chips.parquet", ["ftw-31UFS0002"])
    (staged / "items.parquet").write_bytes(b"i")
    write_json(staged / "collection.json", {})
    update = add_chips.Update("be_wal_2022", staging=tmp / "staging", catalog=tmp / "catalog", work=tmp / "work")
    update.snapshot(None)
    original = (staged / "be_wal_2022_chips.parquet").read_bytes()
    write_chips(staged / "be_wal_2022_chips.parquet", ["ftw-31UFS0002", "ftw-31UFS0006"])
    update.diff()
    pq.write_table(pa.table({"id": ["ftw-31UFS0002"], "x": [1]}), str(staged / "be_wal_2022_chips.parquet"))
    update.build(lambda *args: None)
    check(update.state.get("unchanged") is True and (staged / "be_wal_2022_chips.parquet").read_bytes() == original,
          f"nothing left to add: the published chips parquet is put back: {update.state}")

# The live check reads the kept chips' item JSON only.
check(add_chips.is_live_item("chips/31UFS/ftw-31UFS0002_2022/ftw-31UFS0002_2022_q1_s2.json", set()),
      "a kept chip's child item JSON is fetched")
check(not add_chips.is_live_item("chips/31UFS/ftw-31UFS0004_2022/ftw-31UFS0004_2022.json", {"ftw-31UFS0004_2022"}),
      "a dropped chip's item JSON is left out")
check(not add_chips.is_live_item("chips/31UFS/ftw-31UFS0002_2022/ftw-31UFS0002_2022_mask.tif", set())
      and not add_chips.is_live_item("chips/31UFS/catalog.json", set()), "only item JSON")

if errors:
    print("\n".join(f"error  {e}" for e in errors))
    raise SystemExit(1)
print("OK: add_chips merges a new chip selection into a published dataset")
