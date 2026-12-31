#!/usr/bin/env python3
"""catalogize: staging metadata to catalog, with published links.

Builds a temp staging tree and a temp catalog tree by hand — chip item JSON
with two imagery child items alongside one chip and none alongside the other,
a stale pre-imagery items.parquet, a chips parquet with a ``split`` column and
a fields parquet — and runs ``catalogize.catalogize()`` and
``catalogize.regenerate_root()`` against them. No network, no AWS, no real
ftwd run.

Two things the fixture is shaped to prove. First, PTL-LNK-002: the sub-catalog
must list every Feature under its own directory, so the chip with children
gains a ``rel: item`` link per child and the chip without children gains none.
Second, ``items.parquet`` is *rebuilt* from the item JSON on disk rather than
patched: the fixture's mirror is the pre-imagery snapshot ftwd's ``stac``
stage writes (one row, stale assets), and the rebuilt file must carry every
chip and child item instead.

The ``geometry`` column matters too. rustac writes a GeoParquet ``geo`` key of
its own, and DuckDB reads the column as ``GEOMETRY('OGC:CRS84')`` from it;
this gate proves that with DuckDB — ``typeof(geometry)`` must start with
``GEOMETRY`` after the rebuild, not fall back to ``BLOB``.

``catalogize._load_recipe()`` is not parameterized: it always reads the real
``datasets/<id>.yaml`` in this repository. So the dataset ids used here are
real ones (``be_wal_2022``, ``hr_2024``) whose recipes already exist and carry the facts
this gate exercises (``be_wal_2022``: license CC-BY-4.0, a ``source_via``; ``hr_2024``:
license "other" with a ``license_url``). Only ``staging/`` and ``catalog/``
are temporary.

Run: python3 tests/test_catalogize.py
"""
import io
import json
import struct
import shutil
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
import rustac

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import catalogize  # noqa: E402
from common import public_url  # noqa: E402

errors: list[str] = []
# A filter file every checkout has, for the path-placement checks.
REAL_FILTER = sorted(p.relative_to(catalogize.ROOT).as_posix()
                     for p in (catalogize.ROOT / "datasets" / "filters").glob("*.yaml"))[0]


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def write_json(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2) + "\n")


def wkb_point(x: float, y: float) -> bytes:
    """A minimal little-endian WKB Point, the same encoding rustac writes."""
    return struct.pack("<BIdd", 1, 1, x, y)


def collect_hrefs(obj) -> list[str]:
    """Every string found under an ``href`` key, anywhere in ``obj``."""
    hrefs: list[str] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key == "href" and isinstance(value, str):
                hrefs.append(value)
            else:
                hrefs.extend(collect_hrefs(value))
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            hrefs.extend(collect_hrefs(item))
    return hrefs


# links: a list<struct<href, rel, type>> — no `title`, matching real rustac output.
LINK_TYPE = pa.struct([("href", pa.string()), ("rel", pa.string()), ("type", pa.string())])
LINKS_TYPE = pa.list_(LINK_TYPE)

# assets: a struct-of-structs with a FIXED set of keys shared by every row
# (real rustac output: instance_mask, semantic_2class_mask, ...), each
# nullable for a row that doesn't have that asset. `file:size` mirrors a real
# field name that would false-positive a naive `"file:" in json.dumps(...)`
# scan for local paths, which is why the no-local-path check below only
# scans href values.
ASSET_TYPE = pa.struct([("href", pa.string()), ("type", pa.string()), ("file:size", pa.int64())])
ASSETS_TYPE = pa.struct([("instance", ASSET_TYPE), ("stale_only", ASSET_TYPE)])

GEOMETRY_FIELD = pa.field(
    "geometry", pa.binary(), metadata={"ARROW:extension:name": "geoarrow.wkb"}
)

# bbox: a struct-of-floats column, the shape ftwd actually writes alongside
# `geometry`. Its presence is what tells rewrite_items_parquet to add a
# GeoParquet 1.1 `covering` entry.
BBOX_TYPE = pa.struct(
    [("xmin", pa.float64()), ("ymin", pa.float64()), ("xmax", pa.float64()), ("ymax", pa.float64())]
)


def build_items_parquet(path: Path) -> None:
    """The stale, pre-imagery mirror ftwd's ``stac`` stage leaves behind.

    One row for the first chip only — no second chip, no child items — with
    absolute build-machine link hrefs, a ``stale_only`` asset key that exists
    nowhere in the item JSON on disk, and no ``geo`` key. Every one of those
    is a marker: none of them may survive a rebuild that reads the item JSON
    instead of patching this file.
    """
    build_root = "/private/tmp/ftwd-build-xyz/out"
    rows = [
        {
            "id": "ftw-32UNA7238_2023",
            "links": [
                {"href": f"{build_root}/collection.json", "rel": "root", "type": "application/json"},
                {"href": f"{build_root}/collection.json", "rel": "collection", "type": "application/json"},
                {"href": f"{build_root}/chips/32UNA/catalog.json", "rel": "parent", "type": "application/json"},
                {
                    "href": f"{build_root}/chips/32UNA/ftw-32UNA7238_2023/ftw-32UNA7238_2023.json",
                    "rel": "self",
                    "type": "application/geo+json",
                },
            ],
            "assets": {
                "instance": {"href": "./ftw-32UNA7238_2023_instance.tif", "type": "image/tiff", "file:size": 1024},
                "stale_only": {"href": "./ftw-32UNA7238_2023_stale.tif", "type": "image/tiff", "file:size": 2048},
            },
            "geometry": wkb_point(6.13, 49.61),
            "bbox": {"xmin": 6.12, "ymin": 49.60, "xmax": 6.14, "ymax": 49.62},
        },
    ]
    table = pa.table(
        {
            "id": pa.array([r["id"] for r in rows], type=pa.string()),
            "links": pa.array([r["links"] for r in rows], type=LINKS_TYPE),
            "assets": pa.array([r["assets"] for r in rows], type=ASSETS_TYPE),
            "geometry": pa.array([r["geometry"] for r in rows], type=GEOMETRY_FIELD.type),
            "bbox": pa.array([r["bbox"] for r in rows], type=BBOX_TYPE),
        }
    )
    schema = table.schema.set(table.schema.get_field_index("geometry"), GEOMETRY_FIELD)
    table = table.cast(schema)
    # Real rustac output carries other schema metadata (e.g.
    # stac:geoparquet_version) but no `geo` key — rewrite_items_parquet must
    # add one without dropping what was already there.
    table = table.replace_schema_metadata({b"stac:geoparquet_version": b"1.0.0"})
    pq.write_table(table, str(path))


def build_chips_parquet(path: Path) -> None:
    ids = ["ftw-32UNA7238_2023", "c2", "c3", "c4"]
    splits = ["train", "train", "val", "test"]
    coverage = [0.9, 0.8, 0.7, 0.6]
    table = pa.table({"id": ids, "split": splits, "field_coverage_pct": coverage})
    pq.write_table(table, str(path))


def build_fields_parquet(path: Path) -> None:
    table = pa.table({"id": list(range(10))})
    pq.write_table(table, str(path))


def build_staging_be_wal_2022(staging: Path) -> None:
    root = staging / "be_wal_2022"
    write_json(
        root / "collection.json",
        {
            "type": "Collection",
            "id": "be_wal_2022",
            "title": "Luxembourg",
            "description": "Benchmark chips for Luxembourg. See the recipe for details.",
            "license": "CC-BY-4.0",
            "links": [
                {"rel": "root", "href": "./collection.json", "type": "application/json"},
                {"rel": "child", "href": "./chips/32UNA/catalog.json", "type": "application/json"},
                {"rel": "describedby", "href": "./README.md", "type": "text/markdown"},
                {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown"},
                # deliberately no `via` link: enrich_collection must add one
                # from the recipe's source_via.
            ],
            "providers": [{"name": "Fields of the World", "roles": ["processor"], "url": "https://fieldsofthe.world"}],
            "assets": {
                "fields": {"href": "./be_wal_2022_fields.parquet", "type": "application/vnd.apache.parquet", "title": "Fields"},
                "boundary_lines": {
                    "href": "./be_wal_2022_boundary_lines.parquet",
                    "type": "application/vnd.apache.parquet",
                    "title": "Boundary lines",
                },
                "chips": {"href": "./be_wal_2022_chips.parquet", "type": "application/vnd.apache.parquet", "title": "Chips"},
                "items": {"href": "./items.parquet", "type": "application/vnd.apache.parquet", "title": "Items"},
                "chips_tiles": {"href": "./chips.pmtiles", "type": "application/vnd.pmtiles", "title": "Chip tiles"},
                "style-default": {"href": "./styles/default.json", "roles": ["style", "default"]},
            },
        },
    )
    (root / "README.md").parent.mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text("# Luxembourg\n\nSome facts about Luxembourg.\n")
    (root / "AGENTS.md").write_text("# Agent guide: Luxembourg\n")
    write_json(root / "styles" / "default.json", {"version": 8, "sources": {}, "layers": []})
    write_json(
        root / "chips" / "32UNA" / "catalog.json",
        {
            "type": "Catalog",
            "id": "32UNA",
            "links": [
                {"rel": "root", "href": "../../collection.json", "type": "application/json"},
                # ftwd lists the chip items and only those; the season child
                # items alongside them go unlisted (PTL-LNK-002).
                {
                    "rel": "item",
                    "href": "./ftw-32UNA7238_2023/ftw-32UNA7238_2023.json",
                    "type": "application/geo+json",
                },
                {
                    "rel": "item",
                    "href": "./ftw-32UNA7240_2023/ftw-32UNA7240_2023.json",
                    "type": "application/geo+json",
                },
            ],
        },
    )
    # The first chip: two imagery child items alongside it. The second chip
    # (below) has none — the two cases enrich_subcatalogs has to tell apart.
    write_json(
        root / "chips" / "32UNA" / "ftw-32UNA7238_2023" / "ftw-32UNA7238_2023.json",
        {
            "type": "Feature",
            "id": "ftw-32UNA7238_2023",
            "geometry": {"type": "Point", "coordinates": [6.13, 49.61]},
            "bbox": [6.12, 49.60, 6.14, 49.62],
            "properties": {"datetime": "2023-06-01T00:00:00Z"},
            "links": [
                {"rel": "root", "href": "../../../collection.json", "type": "application/json"},
                {"rel": "collection", "href": "../../../collection.json", "type": "application/json"},
                {"rel": "parent", "href": "../catalog.json", "type": "application/json"},
                {
                    "rel": "ftw:planting",
                    "href": "./ftw-32UNA7238_2023_planting_s2.json",
                    "type": "application/json",
                },
            ],
            "assets": {
                "instance": {"href": "./ftw-32UNA7238_2023_instance.tif"},
                "planting_image": {"href": "./ftw-32UNA7238_2023_planting_image_s2.tif"},
            },
        },
    )
    for season in ("planting", "harvest"):
        write_json(
            root / "chips" / "32UNA" / "ftw-32UNA7238_2023" / f"ftw-32UNA7238_2023_{season}_s2.json",
            {
                "type": "Feature",
                "id": f"ftw-32UNA7238_2023_{season}_s2",
                "geometry": {"type": "Point", "coordinates": [6.13, 49.61]},
                "bbox": [6.12, 49.60, 6.14, 49.62],
                "properties": {"ftw:season": season, "datetime": "2023-06-01T00:00:00Z"},
                "links": [
                    {"rel": "root", "href": "../../../collection.json", "type": "application/json"},
                    {"rel": "collection", "href": "../../../collection.json", "type": "application/json"},
                    {"rel": "parent", "href": "../catalog.json", "type": "application/json"},
                    {
                        "rel": "ftw:parent_chip",
                        "href": "./ftw-32UNA7238_2023.json",
                        "type": "application/json",
                    },
                    # An absolute href on a link must survive untouched.
                    {
                        "rel": "via",
                        "href": "https://earth-search.aws.element84.com/v1/collections/x/items/y",
                        "type": "application/json",
                    },
                ],
                "assets": {
                    # A relative href resolves against the CHIP's directory,
                    # not a directory named after this child's own id.
                    "image": {"href": f"./ftw-32UNA7238_2023_{season}_image_s2.tif"},
                    # An absolute scene href must survive untouched.
                    "visual": {"href": "https://e84-earth-search-sentinel-data.s3.example/TCI.tif"},
                },
            },
        )
    write_json(
        root / "chips" / "32UNA" / "ftw-32UNA7240_2023" / "ftw-32UNA7240_2023.json",
        {
            "type": "Feature",
            "id": "ftw-32UNA7240_2023",
            "geometry": {"type": "Point", "coordinates": [6.15, 49.63]},
            "bbox": [6.14, 49.62, 6.16, 49.64],
            "properties": {"datetime": "2023-06-01T00:00:00Z"},
            "links": [
                {"rel": "root", "href": "../../../collection.json", "type": "application/json"},
                {"rel": "collection", "href": "../../../collection.json", "type": "application/json"},
                {"rel": "parent", "href": "../catalog.json", "type": "application/json"},
                {
                    "rel": "self",
                    "href": "/private/tmp/ftwd-build-xyz/out/chips/32UNA/"
                    "ftw-32UNA7240_2023/ftw-32UNA7240_2023.json",
                    "type": "application/geo+json",
                },
            ],
            "assets": {"instance": {"href": "./ftw-32UNA7240_2023_instance.tif"}},
        },
    )
    # A non-STAC JSON file under chips/: rewrite_staging_items must skip it
    # rather than crash on it or inject a bogus "links" key into it, and the
    # mirror rebuild must not try to make an item out of it.
    write_json(root / "chips" / "32UNA" / "scratch.json", ["not", "a", "stac", "doc"])
    # A JSON file inside an item directory that is not a Feature: neither a
    # child item link nor a mirror row may come out of it.
    write_json(
        root / "chips" / "32UNA" / "ftw-32UNA7238_2023" / "notes.json",
        {"type": "NotAFeature", "id": "notes"},
    )

    build_items_parquet(root / "items.parquet")
    build_chips_parquet(root / "be_wal_2022_chips.parquet")
    build_fields_parquet(root / "be_wal_2022_fields.parquet")


def build_catalog_root(catalog: Path) -> None:
    write_json(
        catalog / "catalog.json",
        {
            "type": "Catalog",
            "id": "benchmark-data",
            "title": "Fields of the World Benchmark Data",
            "stac_extensions": ["https://schemas.portolan-sdi.org/portolan/v0.1.1/schema.json"],
            "links": [
                {"rel": "root", "href": "./catalog.json", "type": "application/json"},
                {"rel": "describedby", "href": "./README.md", "type": "text/markdown"},
                {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown"},
                {"rel": "llms", "href": "./llms.txt", "type": "text/plain"},
                {"rel": "vcs", "href": "https://example.invalid/repo"},
                # a stray self link: regenerate_root must strip it.
                {"rel": "self", "href": "https://example.invalid/catalog.json"},
            ],
        },
    )
    (catalog / "README.md").write_text(
        "# Fields of the World Benchmark Data\n\n"
        "## Collections\n\n<!-- collections:start -->\n<!-- collections:end -->\n\nMore prose.\n"
    )
    (catalog / "AGENTS.md").write_text(
        "# Agent guide\n\n## Collections\n\n<!-- collections:start -->\n<!-- collections:end -->\n"
    )
    (catalog / "llms.txt").write_text(
        "# Fields of the World Benchmark Data\n\n"
        "## Collections\n\n<!-- collections:start -->\n<!-- collections:end -->\n"
    )


MANIFEST = {
    "catalog": {
        "id": "benchmark-data",
        "title": "Fields of the World Benchmark Data",
        "version": "2.0.0-test",
        # The base every link for a *person* is built from. Never hard-coded
        # in the tools: pages live on source.coop, bytes on data.source.coop.
        "human_base": "https://source.coop/ftw/benchmark-data",
    },
    "host": {"name": "Source Cooperative", "url": "https://source.coop", "roles": ["host"]},
    "datasets": {
        "be_wal_2022": {},
    },
}


# --- _is_chip_item_link: a chip item's file is named after its directory ---

check(
    catalogize._is_chip_item_link({"href": "./ftw-32UNA7238_2023/ftw-32UNA7238_2023.json"}),
    "./<chip>/<chip>.json is a chip item link",
)
check(
    not catalogize._is_chip_item_link({"href": "./ftw-32UNA7238_2023/ftw-32UNA7238_2023_planting_s2.json"}),
    "a child item's link, whose file is not named after its directory, is not a chip item link",
)


# --- rewrite_root_links: depth and self-removal ----------------------------

doc = {
    "links": [
        {"rel": "root", "href": "./collection.json"},
        {"rel": "self", "href": "/abs/collection.json"},
        {"rel": "child", "href": "./chips/32UNA/catalog.json"},
    ]
}
catalogize.rewrite_root_links(doc, depth=3)
check(
    any(l["href"] == "../../../catalog.json" and l["type"] == "application/json" for l in doc["links"] if l["rel"] == "root"),
    "root link rewritten to the correct depth with type application/json",
)
check(not any(l["rel"] == "self" for l in doc["links"]), "self link removed")
check(any(l["rel"] == "child" for l in doc["links"]), "other links are untouched")

# A root link carrying a stray `title` (ftwd emits the root link as a
# self-reference titled with the collection's own title) must lose it: a
# naive {**link, ...} merge would carry it onto every document in the tree.
doc = {"links": [{"rel": "root", "href": "./collection.json", "title": "Luxembourg"}]}
catalogize.rewrite_root_links(doc, depth=1)
check(
    doc["links"][0] == {"rel": "root", "href": "../catalog.json", "type": "application/json"},
    f"a stray title on the root link is dropped, got {doc['links'][0]}",
)


# --- _ensure_version: sets the version extension only when it sets version -

doc = {}
catalogize._ensure_version(doc, {"catalog": {"version": "2.0.0-test"}})
check(doc["version"] == "2.0.0-test", "_ensure_version sets version from the manifest")
check(
    doc.get("stac_extensions") == [catalogize.VERSION_EXTENSION_URI],
    f"_ensure_version declares the version extension when it sets version, got {doc.get('stac_extensions')}",
)

# Idempotent: a doc that already has a version (and the extension) is untouched.
doc = {"version": "1.0.0", "stac_extensions": [catalogize.VERSION_EXTENSION_URI]}
catalogize._ensure_version(doc, {"catalog": {"version": "2.0.0-test"}})
check(doc["version"] == "1.0.0", "_ensure_version leaves an existing version alone")
check(
    doc["stac_extensions"] == [catalogize.VERSION_EXTENSION_URI],
    "_ensure_version does not duplicate the extension when version was already set",
)

# _add_stac_extension itself is idempotent.
doc = {"stac_extensions": [catalogize.VERSION_EXTENSION_URI]}
catalogize._add_stac_extension(doc, catalogize.VERSION_EXTENSION_URI)
check(
    doc["stac_extensions"] == [catalogize.VERSION_EXTENSION_URI],
    "_add_stac_extension does not add a duplicate entry",
)


# --- licence links: the dataset's own, not the embeddings' scoped one ------
_olmo = {"rel": "license", "href": "https://allenai.org/olmoearth-license", "title": "OlmoEarth Artifact License",
         "ftw:applies_to": ["olmoearth_mean"]}
_own = {"rel": "license", "href": "https://example.org/terms", "title": "Non-commercial use only"}
check(
    catalogize._license_cell({"license": "other", "links": [_olmo, _own]})
    == "[Non-commercial use only](https://example.org/terms)",
    "the License cell skips a licence link scoped with ftw:applies_to",
)
check(
    catalogize._license_cell({"license": "other", "links": [{"rel": "license", "href": "https://example.org/t"}]})
    == "[License terms](https://example.org/t)",
    "an untitled licence link is called 'License terms'",
)
_doc = {"license": "other", "links": [dict(_olmo)]}
catalogize._ensure_license_link(_doc, {"metadata": {"license_url": "https://example.org/terms"}})
check(
    [l["href"] for l in _doc["links"] if l["rel"] == "license"]
    == ["https://allenai.org/olmoearth-license", "https://example.org/terms"],
    f"the recipe's license_url is added next to a scoped licence link: {_doc['links']}",
)
check(
    _doc["links"][-1]["title"] == "License terms",
    f"a licence link ftwd doesn't name is titled 'License terms': {_doc['links'][-1]}",
)
# Builds from ftwd 76a7ede to 08522e6 wrote the OlmoEarth link without ftw:applies_to.
_olmo_unscoped = {k: v for k, v in _olmo.items() if k != "ftw:applies_to"}
check(
    catalogize._license_cell({"license": "other", "links": [_olmo_unscoped, _own]})
    == "[Non-commercial use only](https://example.org/terms)",
    "the License cell skips an OlmoEarth licence link without ftw:applies_to",
)
_doc = {"license": "other", "links": [dict(_olmo_unscoped)]}
catalogize._ensure_license_link(_doc, {"metadata": {"license_url": "https://example.org/terms"}})
check(
    [l["href"] for l in _doc["links"] if l["rel"] == "license"]
    == ["https://allenai.org/olmoearth-license", "https://example.org/terms"],
    f"an unscoped OlmoEarth link doesn't stand in for the dataset's own: {_doc['links']}",
)
# ftwd names the terms of the "other" licences it knows (chips_table.LICENSE_NAMES).
for _url, _title in (
    ("https://etalab.gouv.fr/licence-ouverte-open-licence", "Open Licence 2.0 (Licence Ouverte 2.0)"),
    ("https://www.sg.ch/bauen/geoinformation/datenbezug/agb.html",
     "Restricted use (Nutzungsbedingungen für Geodaten des Kantons St.Gallen)"),
):
    _doc = {"license": "other", "links": []}
    catalogize._ensure_license_link(_doc, {"metadata": {"license_url": _url}})
    check(
        _doc["links"] == [{"rel": "license", "href": _url, "type": "text/html", "title": _title}],
        f"a new licence link is titled as ftwd names its terms: {_doc['links']}",
    )
_doc = {"license": "CC-BY-4.0", "links": []}
catalogize._ensure_license_link(_doc, {"metadata": {"license_url": "https://example.org/terms"}})
check(_doc["links"] == [], "an SPDX-licensed collection gets no licence link")

# --- _ensure_llms_link: idempotent, next to the parent link -----------------

doc = {"links": []}
catalogize._ensure_llms_link(doc)
catalogize._ensure_llms_link(doc)
check(
    [l for l in doc["links"] if l["rel"] == "llms"]
    == [{"rel": "llms", "href": "./llms.txt", "type": "text/plain", "title": "llms.txt"}],
    f"a llms link is added exactly once, even after two calls, got {doc['links']}",
)


# --- _geoparquet_metadata: a covering entry only when has_bbox is True ------

geo_no_bbox = json.loads(catalogize._geoparquet_metadata(None)[b"geo"])
check(
    "covering" not in geo_no_bbox["columns"]["geometry"],
    "no covering key in geo metadata when has_bbox is False",
)
geo_with_bbox = json.loads(catalogize._geoparquet_metadata(None, has_bbox=True)[b"geo"])
check(
    geo_with_bbox["columns"]["geometry"].get("covering")
    == {
        "bbox": {
            "xmin": ["bbox", "xmin"],
            "ymin": ["bbox", "ymin"],
            "xmax": ["bbox", "xmax"],
            "ymax": ["bbox", "ymax"],
        }
    },
    f"a bbox covering entry is added when has_bbox is True, got {geo_with_bbox}",
)


# --- _rewrite_via_link: PTL-PRO-001, both branches -------------------------

doc = {
    "links": [
        {
            "rel": "via",
            "href": "https://data.source.coop/ftw/harmonized-field-data/be_wal/collection.json",
            "type": "application/json",
            "title": "Wallonia field boundaries",
        }
    ]
}
catalogize._rewrite_via_link(doc)
check(
    doc["links"][0]
    == {
        "rel": "via",
        "href": "https://source.coop/ftw/harmonized-field-data/be_wal",
        "type": "text/html",
        "title": "Wallonia field boundaries",
    },
    f"a data.source.coop via href is rewritten to the human page, its title kept, got {doc['links'][0]}",
)

doc = {"links": [{"rel": "via", "href": "https://data.source.coop/ftw/harmonized-field-data/be_wal/collection.json"}]}
catalogize._rewrite_via_link(doc)
check(
    doc["links"][0]["title"] == catalogize.VIA_TITLE,
    f"a via link without a title gets the default one, got {doc['links'][0]}",
)

# _ensure_via: the recipe's source_title names the link; without one, the default.
for recipe, want in (
    ({"source_via": "https://data.source.coop/ftw/harmonized-field-data/be_wal/collection.json",
      "source_title": "Wallonia field boundaries"}, "Wallonia field boundaries"),
    ({"source_via": "https://data.source.coop/ftw/harmonized-field-data/be_wal/collection.json"},
     catalogize.VIA_TITLE),
):
    doc = {"links": []}
    catalogize._ensure_via(doc, recipe)
    check(doc["links"][0]["title"] == want, f"_ensure_via titles the link {want!r}, got {doc['links']}")

doc = {"links": [{"rel": "via", "href": "https://example.com/some/other/page", "type": "application/json"}]}
catalogize._rewrite_via_link(doc)
check(
    doc["links"][0] == {"rel": "via", "href": "https://example.com/some/other/page", "type": "text/html"},
    f"a non-matching via href only gets its type changed, got {doc['links'][0]}",
)

# idempotent: rewriting the already-rewritten human page a second time is a no-op
before_via = dict(doc["links"][0])
catalogize._rewrite_via_link(doc)
check(doc["links"][0] == before_via, "_rewrite_via_link is idempotent on a non-matching href")


# --- _ensure_pmtiles_links: idempotent by (rel, href) -----------------------

doc = {
    "assets": {
        "chips_tiles": {"href": "./chips.pmtiles", "type": "application/vnd.pmtiles", "title": "Chip tiles"},
        "fields": {"href": "./x.parquet", "type": "application/vnd.apache.parquet"},
    },
    "links": [],
}
catalogize._ensure_pmtiles_links(doc)
catalogize._ensure_pmtiles_links(doc)
check(
    [l for l in doc["links"] if l["rel"] == "pmtiles"]
    == [
        {
            "rel": "pmtiles",
            "href": "./chips.pmtiles",
            "type": "application/vnd.pmtiles",
            "title": "Chip tiles",
            "pmtiles:layers": ["chips"],
        }
    ],
    "a pmtiles link (with pmtiles:layers derived from the asset key) is added exactly once, even after two calls",
)
check(
    catalogize.WEB_MAP_LINKS_URI in doc["stac_extensions"]
    and doc["stac_extensions"].count(catalogize.WEB_MAP_LINKS_URI) == 1,
    "the web-map-links extension is declared exactly once when a pmtiles link exists",
)


# --- full pipeline: catalogize("be_wal_2022", ...) ----------------------------------

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staging = tmp / "staging"
    catalog = tmp / "catalog"
    build_staging_be_wal_2022(staging)
    build_catalog_root(catalog)

    now1 = datetime(2026, 1, 1, tzinfo=UTC)
    written1 = catalogize.catalogize("be_wal_2022", manifest=MANIFEST, staging=staging, catalog=catalog, now=now1)

    # --- files copied, and only those ---
    be_wal_2022_dir = catalog / "be_wal" / "be_wal_2022"
    all_files = {p.relative_to(be_wal_2022_dir) for p in be_wal_2022_dir.rglob("*") if p.is_file()}
    expected = {
        Path("collection.json"),
        Path("README.md"),
        Path("AGENTS.md"),
        Path("llms.txt"),
        Path("styles/default.json"),
        Path("chips/32UNA/catalog.json"),
        Path("chips/32UNA/README.md"),
        Path("chips/32UNA/AGENTS.md"),
    }
    check(all_files == expected, f"exactly the committed files are written, got {sorted(all_files)}")
    check(not (be_wal_2022_dir / "chips" / "32UNA" / "ftw-32UNA7238_2023").exists(), "item directories are never copied")
    group_files = {catalog / "be_wal" / name for name in ("catalog.json", "README.md", "AGENTS.md")}
    check(
        set(written1) == {be_wal_2022_dir / p for p in expected} | group_files,
        f"catalogize() returns exactly the files it wrote, got {sorted(written1)}",
    )

    collection = json.loads((be_wal_2022_dir / "collection.json").read_text())

    # --- the items asset declares the rebuilt mirror: 2 chips + 2 child items ---
    items_table = collection["assets"]["items"]
    check(items_table.get("table:row_count") == 4,
          f"items table:row_count is the rebuilt mirror's, got {items_table.get('table:row_count')}")
    check("ftw:season" in {c["name"] for c in items_table.get("table:columns") or []},
          "items table:columns lists the child items' ftw:season")

    # --- root link at depth 2 (catalog/<source>/<id>/), no self ---
    root_links = [l for l in collection["links"] if l["rel"] == "root"]
    check(len(root_links) == 1 and root_links[0]["href"] == "../../catalog.json", "collection root link at depth 2")
    check(not any(l["rel"] == "self" for l in collection["links"]), "collection has no self link")

    # --- host provider appended once ---
    host_providers = [p for p in collection["providers"] if "host" in p.get("roles", [])]
    check(len(host_providers) == 1 and host_providers[0]["name"] == "Source Cooperative", "host provider appended")

    # --- version and updated stamped ---
    check(collection.get("version") == "2.0.0-test", "version set from the manifest")
    check(collection.get("updated") == "2026-01-01T00:00:00Z", "updated stamped from `now`")

    # --- via link ensured from the real be_wal_2022 recipe's source_via, then
    # rewritten to a browsable page (PTL-PRO-001): be_wal_2022's source_via matches
    # the data.source.coop/<org>/<repo>/<id>/collection.json shape ---
    recipe_be_wal_2022 = catalogize._load_recipe("be_wal_2022")
    via_links = [l for l in collection["links"] if l["rel"] == "via"]
    check(
        len(via_links) == 1 and via_links[0]["href"] == "https://source.coop/ftw/harmonized-field-data/be_wal",
        f"via link rewritten to the source.coop page, got {via_links}",
    )
    check(via_links[0]["type"] == "text/html", "via link type is text/html")
    check(
        via_links[0]["title"] == (recipe_be_wal_2022.get("source_title") or catalogize.VIA_TITLE),
        f"via link titled from the recipe's source_title, or the default, got {via_links[0]}",
    )

    # --- parent link to the root catalog (PTL-LNK-001) ---
    parent_links = [l for l in collection["links"] if l["rel"] == "parent"]
    check(
        len(parent_links) == 1 and parent_links[0]["href"] == "../catalog.json",
        f"collection has exactly one parent link to the root catalog, got {parent_links}",
    )

    # --- llms link to the collection's own llms.txt ---
    llms_links = [l for l in collection["links"] if l["rel"] == "llms"]
    check(
        llms_links == [{"rel": "llms", "href": "./llms.txt", "type": "text/plain", "title": "llms.txt"}],
        f"collection has exactly one llms link to its own llms.txt, got {llms_links}",
    )

    # --- pmtiles asset gets a matching rel: pmtiles link (PTL-VIZ-003) ---
    pmtiles_links = [l for l in collection["links"] if l["rel"] == "pmtiles"]
    check(
        pmtiles_links
        == [
            {
                "rel": "pmtiles",
                "href": "./chips.pmtiles",
                "type": "application/vnd.pmtiles",
                "title": "Chip tiles",
                "pmtiles:layers": ["chips"],
            }
        ],
        f"chips_tiles asset gets a matching pmtiles link, got {pmtiles_links}",
    )
    check(
        catalogize.WEB_MAP_LINKS_URI in collection.get("stac_extensions", []),
        "web-map-links extension declared when a pmtiles link exists",
    )

    # --- sub-catalog rewritten to depth 4, in both staging and catalog ---
    sub_catalog = json.loads((be_wal_2022_dir / "chips" / "32UNA" / "catalog.json").read_text())
    sub_root = [l for l in sub_catalog["links"] if l["rel"] == "root"][0]
    check(sub_root["href"] == "../../../../catalog.json", "sub-catalog root link at depth 4")
    staged_sub_catalog = json.loads((staging / "be_wal_2022" / "chips" / "32UNA" / "catalog.json").read_text())
    check(staged_sub_catalog == sub_catalog, "staging sub-catalog matches the copied catalog one (git-owned wins)")

    # --- rel: item links get a title (PTL-TTL-003), and every Feature under
    # the square's directories is listed: the two chips first, then the child
    # items of the chip that has them, sorted (PTL-LNK-002). The second chip
    # has no children and contributes none. `notes.json` is not a Feature and
    # must not be listed at all. ---
    item_links = [l for l in sub_catalog["links"] if l["rel"] == "item"]
    check(
        item_links == [
            {
                "rel": "item",
                "href": "./ftw-32UNA7238_2023/ftw-32UNA7238_2023.json",
                "type": "application/geo+json",
                "title": "ftw-32UNA7238_2023",
            },
            {
                "rel": "item",
                "href": "./ftw-32UNA7240_2023/ftw-32UNA7240_2023.json",
                "type": "application/geo+json",
                "title": "ftw-32UNA7240_2023",
            },
            {
                "rel": "item",
                "href": "./ftw-32UNA7238_2023/ftw-32UNA7238_2023_harvest_s2.json",
                "type": "application/geo+json",
                "title": "ftw-32UNA7238_2023_harvest_s2",
            },
            {
                "rel": "item",
                "href": "./ftw-32UNA7238_2023/ftw-32UNA7238_2023_planting_s2.json",
                "type": "application/geo+json",
                "title": "ftw-32UNA7238_2023_planting_s2",
            },
        ],
        f"chip item links first with title = the item id, then the child items sorted, got {item_links}",
    )

    # --- describedby/agents links to the square's own docs (PTL-FIL-001/002) ---
    sub_describedby = [l for l in sub_catalog["links"] if l["rel"] == "describedby"]
    sub_agents = [l for l in sub_catalog["links"] if l["rel"] == "agents"]
    check(
        len(sub_describedby) == 1 and sub_describedby[0]["href"] == "./README.md",
        f"sub-catalog has one describedby link to its own README, got {sub_describedby}",
    )
    check(
        len(sub_agents) == 1 and sub_agents[0]["href"] == "./AGENTS.md",
        f"sub-catalog has one agents link to its own AGENTS.md, got {sub_agents}",
    )

    # --- the square's own README.md and AGENTS.md (PTL-FIL-001/002/003) ---
    square_readme = (be_wal_2022_dir / "chips" / "32UNA" / "README.md").read_text()
    check(
        square_readme.startswith("# Luxembourg — MGRS square 32UNA"),
        f"square README titled with the collection title and square, got {square_readme[:60]!r}",
    )
    # The count is chips, not items: the two child items listed above must
    # not inflate it.
    check("2 chips" in square_readme, "square README states the chip count for this square (2 chips, not 4 items)")
    check(
        "[collection README](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022/README.md)" in square_readme,
        f"square README links back to the collection README by its published URL, got {square_readme}",
    )

    square_agents = (be_wal_2022_dir / "chips" / "32UNA" / "AGENTS.md").read_text()
    for heading in (
        "## Overview",
        "## Accessing the data",
        "## Schema & field notes",
        "## Data quality & usage notes",
        "## Example queries",
        "## Related collections",
    ):
        check(heading in square_agents, f"square AGENTS.md has the {heading!r} heading")
    check(
        "[collection agent guide](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022/AGENTS.md)" in square_agents,
        f"square AGENTS.md links the collection agent guide by its published URL, got {square_agents}",
    )
    check(
        "WHERE id LIKE 'ftw-32UNA%'" in square_agents,
        "square AGENTS.md gives a DuckDB query filtered on this square",
    )
    check(
        public_url("be_wal/be_wal_2022/items.parquet") in square_agents,
        "square AGENTS.md query reads the collection's items.parquet by its public URL, so it "
        "runs for a reader who found this file on the web",
    )
    check(
        "../.." not in square_agents and "../.." not in square_readme,
        "no relative link survives in a square's docs",
    )

    # --- staging item JSON rewritten to depth 5, no self ---
    item_doc = json.loads(
        (staging / "be_wal_2022" / "chips" / "32UNA" / "ftw-32UNA7238_2023" / "ftw-32UNA7238_2023.json").read_text()
    )
    item_root = [l for l in item_doc["links"] if l["rel"] == "root"][0]
    check(item_root["href"] == "../../../../../catalog.json", "staging item root link at depth 5")
    check(not any(l["rel"] == "self" for l in item_doc["links"]), "staging item has no self link")

    # --- non-STAC JSON under chips/ is skipped, not rewritten or crashed on ---
    scratch = json.loads((staging / "be_wal_2022" / "chips" / "32UNA" / "scratch.json").read_text())
    check(scratch == ["not", "a", "stac", "doc"], "a non-STAC JSON array under chips/ is left untouched")

    readme = (be_wal_2022_dir / "README.md").read_text()

    agents_text1 = (be_wal_2022_dir / "AGENTS.md").read_text()

    # --- llms.txt written with public URLs ---
    llms = (be_wal_2022_dir / "llms.txt").read_text()
    check(public_url("be_wal/be_wal_2022/collection.json") in llms, "llms.txt links the collection")
    check(public_url("be_wal/be_wal_2022/items.parquet") in llms, "llms.txt links items.parquet")
    check(public_url("be_wal/be_wal_2022/be_wal_2022_chips.parquet") in llms, "llms.txt links the chips parquet")
    check(public_url("be_wal/be_wal_2022/chips.pmtiles") in llms, "llms.txt links the pmtiles")
    check(
        f"Field polygon license: [CC-BY-4.0]({catalogize.SPDX_BASE}CC-BY-4.0.html)" in llms
        and "\nLicense:" not in llms,
        f"llms.txt names the SPDX license as the field polygons' (ftwd's wording): {llms}",
    )

    # --- items.parquet: rebuilt from disk, public URLs, no local paths, GeoParquet typing ---
    items_path = staging / "be_wal_2022" / "items.parquet"
    table = pq.read_table(items_path)
    # 2 chip items + 2 child items. The stale mirror had 1 row and knew
    # nothing of the children, so anything but 4 means it was patched rather
    # than rebuilt.
    check(table.num_rows == 4, f"items.parquet is rebuilt from the item JSON: 4 rows, got {table.num_rows}")
    check(
        sorted(table.column("id").to_pylist())
        == [
            "ftw-32UNA7238_2023",
            "ftw-32UNA7238_2023_harvest_s2",
            "ftw-32UNA7238_2023_planting_s2",
            "ftw-32UNA7240_2023",
        ],
        f"every chip and child item is a row, got {sorted(table.column('id').to_pylist())}",
    )

    # The `geo` key lives in the Parquet file's own key/value metadata, not in
    # `table.schema.metadata` — a file carrying an `ARROW:schema` key (rustac's
    # do) has its schema rebuilt from that, and `geo` never surfaces there.
    file_meta = pq.ParquetFile(items_path).metadata.metadata or {}
    geo_meta = json.loads(file_meta.get(b"geo") or b"{}")
    check(geo_meta.get("primary_column") == "geometry", f"geo metadata names the geometry column, got {geo_meta}")
    check(
        geo_meta.get("columns", {}).get("geometry", {}).get("encoding") == "WKB",
        "geo metadata declares WKB encoding",
    )
    # A `bbox` struct column is written alongside `geometry`, so the geo
    # metadata must carry a GeoParquet 1.1 covering entry pointing at it,
    # letting a reader prune row groups without decoding geometry.
    check(
        geo_meta.get("columns", {}).get("geometry", {}).get("covering")
        == {
            "bbox": {
                "xmin": ["bbox", "xmin"],
                "ymin": ["bbox", "ymin"],
                "xmax": ["bbox", "xmax"],
                "ymax": ["bbox", "ymax"],
            }
        },
        f"geo metadata declares a bbox covering entry, got {geo_meta}",
    )

    # The rebuild writes to a temp file and os.replace()s it into place; no
    # leftover .tmp file should remain once it's done.
    check(
        not (staging / "be_wal_2022" / "items.parquet.tmp").exists(),
        "no leftover items.parquet.tmp after the rebuild",
    )

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    geom_type = con.execute(
        "SELECT typeof(geometry) FROM read_parquet(?) LIMIT 1", [str(items_path)]
    ).fetchone()[0]
    check(geom_type.startswith("GEOMETRY"), f"DuckDB reads geometry as a GEOMETRY type, got {geom_type!r}")
    xmin = con.execute(
        "SELECT ST_XMin(geometry) FROM read_parquet(?) LIMIT 1", [str(items_path)]
    ).fetchone()[0]
    check(isinstance(xmin, float), f"ST_XMin(geometry) returns a number, got {xmin!r}")

    # The no-local-path check scans href VALUES only: a struct field literally
    # named `file:size` would false-positive a naive "file:" substring search
    # over the whole dumped structure.
    href_values = collect_hrefs(table.column("links").to_pylist()) + collect_hrefs(
        table.column("assets").to_pylist()
    )
    check(all("/private/" not in h for h in href_values), "no /private/ path survives in any href")
    check(all("/Users/" not in h for h in href_values), "no /Users/ path survives in any href")
    check(all("/tmp/" not in h for h in href_values), "no /tmp/ path survives in any href")
    check(all("file:" not in h for h in href_values), "no file: URL survives in any href")
    check(
        all("_stale.tif" not in h for h in href_values),
        "the stale mirror's asset href does not survive the rebuild",
    )

    rows = {r["id"]: r for r in [dict(id=i, links=l, assets=a) for i, l, a in zip(
        table.column("id").to_pylist(), table.column("links").to_pylist(), table.column("assets").to_pylist()
    )]}
    matched_links = {l["rel"]: l["href"] for l in rows["ftw-32UNA7238_2023"]["links"]}
    check(
        matched_links.get("root") == public_url("catalog.json"),
        "matched item's root link is the public root catalog URL",
    )
    check(
        matched_links.get("collection") == public_url("be_wal/be_wal_2022/collection.json"),
        "matched item's collection link is the public collection URL",
    )
    check(
        matched_links.get("parent") == public_url("be_wal/be_wal_2022/chips/32UNA/catalog.json"),
        "matched item's parent link is the public sub-catalog URL",
    )
    check("self" not in matched_links, "self link dropped from items.parquet")
    matched_assets = dict(rows["ftw-32UNA7238_2023"]["assets"])
    check(
        matched_assets["instance"]["href"]
        == public_url("be_wal/be_wal_2022/chips/32UNA/ftw-32UNA7238_2023/ftw-32UNA7238_2023_instance.tif"),
        "asset href rewritten to public_url('<id>/chips/<square>/<item>/<file>')",
    )

    # --- a child item's own row: its relative asset href resolves against
    # its CHIP's directory, not one named after its own id, and an absolute
    # scene href is left exactly as it was ---
    child_assets = dict(rows["ftw-32UNA7238_2023_planting_s2"]["assets"])
    check(
        child_assets["image"]["href"]
        == public_url("be_wal/be_wal_2022/chips/32UNA/ftw-32UNA7238_2023/ftw-32UNA7238_2023_planting_image_s2.tif"),
        f"a child item's image asset is a public URL under its chip's directory, "
        f"got {child_assets['image']['href']!r}",
    )
    check(
        child_assets["visual"]["href"] == "https://e84-earth-search-sentinel-data.s3.example/TCI.tif",
        f"a child item's absolute scene href is untouched, got {child_assets['visual']['href']!r}",
    )
    child_links = {l["rel"]: l["href"] for l in rows["ftw-32UNA7238_2023_planting_s2"]["links"]}
    check(
        child_links.get("parent") == public_url("be_wal/be_wal_2022/chips/32UNA/catalog.json"),
        f"a child item's parent link is its square's public sub-catalog URL, got {child_links}",
    )
    check(
        child_links.get("via") == "https://earth-search.aws.element84.com/v1/collections/x/items/y",
        "a child item's absolute via link is untouched",
    )

    # --- second run: idempotent apart from `updated` ---
    now2 = datetime(2026, 1, 2, tzinfo=UTC)
    catalogize.catalogize("be_wal_2022", manifest=MANIFEST, staging=staging, catalog=catalog, now=now2)

    collection2 = json.loads((be_wal_2022_dir / "collection.json").read_text())
    check(collection2.get("updated") == "2026-01-02T00:00:00Z", "updated advances on rerun")
    collection_sans_updated = {k: v for k, v in collection.items() if k != "updated"}
    collection2_sans_updated = {k: v for k, v in collection2.items() if k != "updated"}
    check(collection_sans_updated == collection2_sans_updated, "collection.json is otherwise identical on rerun")

    host_providers2 = [p for p in collection2["providers"] if "host" in p.get("roles", [])]
    check(len(host_providers2) == 1, "host provider still appears exactly once after a second run")

    readme2 = (be_wal_2022_dir / "README.md").read_text()
    check(readme2 == readme, "README.md is byte-identical on rerun")

    check((be_wal_2022_dir / "AGENTS.md").read_text() == agents_text1, "AGENTS.md stable on rerun")
    check((be_wal_2022_dir / "llms.txt").read_text() == llms, "llms.txt stable on rerun")

    for rel in ("chips/32UNA/catalog.json",):
        check(
            (catalog / "be_wal" / "be_wal_2022" / rel).read_text() == (staging / "be_wal_2022" / rel).read_text(),
            f"{rel} stays git-owned-wins consistent after a second run",
        )

    # --- sub-catalog README.md/AGENTS.md are regenerated byte-identically on
    # rerun, not appended to (_subcatalog_readme/_subcatalog_agents write_text
    # the whole file every time; a regression to append-mode would double up
    # the headings and prose checked above) ---
    square_readme2 = (be_wal_2022_dir / "chips" / "32UNA" / "README.md").read_text()
    check(
        square_readme2 == square_readme,
        "sub-catalog README.md is regenerated byte-identically on rerun, not appended to",
    )
    square_agents2 = (be_wal_2022_dir / "chips" / "32UNA" / "AGENTS.md").read_text()
    check(
        square_agents2 == square_agents,
        "sub-catalog AGENTS.md is regenerated byte-identically on rerun, not appended to",
    )

    # --- --root: regenerate child links and the marker tables ------------
    root_manifest = dict(MANIFEST)
    root_now = datetime(2026, 1, 3, tzinfo=UTC)
    written_root = catalogize.regenerate_root(
        root_manifest, catalog=catalog, staging=staging, now=root_now, fetch_title=lambda _url: None
    )
    group_files = [catalog / "be_wal" / name for name in ("catalog.json", "README.md", "AGENTS.md")]
    chips_files = [catalog / "chips" / name for name in ("collection.json", "README.md", "AGENTS.md")]
    check(written_root[:6] == group_files + chips_files and len(written_root) == 10,
          f"regenerate_root reports the group's 3 files, the all-chips collection's 3 and the "
          f"root's 4, got {written_root}")

    root_doc = json.loads((catalog / "catalog.json").read_text())
    child_links = [l for l in root_doc["links"] if l["rel"] == "child"]
    check(
        [(l["href"], l["type"]) for l in child_links]
        == [("./chips/collection.json", "application/json"), ("./be_wal/catalog.json", "application/json")],
        f"root catalog links the all-chips collection, then be_wal_2022's source group, got {child_links}",
    )
    chips_doc = json.loads((catalog / "chips" / "collection.json").read_text())
    check(child_links[0]["title"] == chips_doc["title"],
          "the root's child link carries the all-chips collection's title")
    check({l["rel"]: l["href"] for l in chips_doc["links"] if l["rel"] in ("root", "parent")}
          == {"root": "../catalog.json", "parent": "../catalog.json"},
          f"the all-chips collection links the root as root and parent: {chips_doc['links']}")
    check(chips_doc["updated"] == "2026-01-03T00:00:00Z", "the all-chips collection is stamped from `now`")
    check(root_doc["description"] == catalogize.ROOT_DESCRIPTION
          and "all-chips collection" in root_doc["description"],
          f"the root description is the tool's and points at the all-chips collection: {root_doc['description']}")
    group_doc = json.loads((catalog / "be_wal" / "catalog.json").read_text())
    check(
        group_doc["type"] == "Catalog" and group_doc["id"] == "be_wal"
        and [l for l in group_doc["links"] if l["rel"] == "child"]
        == [{"rel": "child", "href": "./be_wal_2022/collection.json", "type": "application/json", "title": "Luxembourg"}]
        and {l["rel"]: l["href"] for l in group_doc["links"] if l["rel"] in ("root", "parent")}
        == {"root": "../catalog.json", "parent": "../catalog.json"},
        f"the group catalog links the root and lists its collection, got {group_doc}",
    )
    check(
        child_links[1]["title"] == group_doc["title"],
        "the root's child link carries the group's title",
    )
    check(
        set(root_doc["stac_extensions"]) == {catalogize.PORTOLAN_SCHEMA_URI, catalogize.VERSION_EXTENSION_URI}
        and len(root_doc["stac_extensions"]) == 2,
        f"root catalog stac_extensions carries the Portolan and version URIs with no duplicates, "
        f"got {root_doc['stac_extensions']}",
    )
    check(root_doc["version"] == "2.0.0-test", "root catalog version set from the manifest")
    check(root_doc.get("updated") == "2026-01-03T00:00:00Z", "root catalog updated stamped from `now`")
    fixed_rels = {l["rel"] for l in root_doc["links"] if l["rel"] != "child"}
    check(fixed_rels == {"root", "describedby", "agents", "llms", "vcs"}, "fixed root links are kept as they were")

    root_readme = (catalog / "README.md").read_text()
    check(
        "| [Luxembourg](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022) |" in root_readme,
        f"root README collections table links be_wal_2022's human page, got {root_readme}",
    )
    check("| Thumbnail | Collection |" in root_readme, "root README table leads with Thumbnail")
    check("More prose." in root_readme, "root README prose outside the markers survives")

    root_agents = (catalog / "AGENTS.md").read_text()
    check(
        "| [Luxembourg](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022) |" in root_agents,
        "root AGENTS.md collections table lists be_wal_2022",
    )
    check(
        "Thumbnail" not in root_agents and "![" not in root_agents,
        "root AGENTS.md carries the same facts without the thumbnail image",
    )

    root_llms = (catalog / "llms.txt").read_text()
    check(
        f"[Luxembourg]({public_url('be_wal/be_wal_2022/collection.json')})" in root_llms,
        "root llms.txt collection list links be_wal_2022's collection.json by public URL",
    )

    # --- regenerate_root is idempotent too (same `now`, so `updated` doesn't move) ---
    before = [(catalog / rel).read_text() for rel in
              ("catalog.json", "chips/collection.json", "chips/README.md", "chips/AGENTS.md")]
    catalogize.regenerate_root(root_manifest, catalog=catalog, staging=staging, now=root_now)
    after = [(catalog / rel).read_text() for rel in
             ("catalog.json", "chips/collection.json", "chips/README.md", "chips/AGENTS.md")]
    check(before == after, "regenerate_root is idempotent, the all-chips collection too")

    # --- a thumbnail asset added directly to the catalog copy survives a rerun ---
    # tools/thumbnail.py (a concurrent task) adds a role: thumbnail asset
    # straight to the published collection.json; staging's copy never has
    # one. copy_committed must carry it forward rather than clobber it.
    thumb_collection = json.loads((be_wal_2022_dir / "collection.json").read_text())
    thumb_collection["assets"]["thumbnail"] = {
        "href": "./thumbnail.webp",
        "type": "image/webp",
        "roles": ["thumbnail"],
        "title": "Thumbnail",
    }
    (be_wal_2022_dir / "collection.json").write_text(json.dumps(thumb_collection, indent=2) + "\n")

    now3 = datetime(2026, 1, 4, tzinfo=UTC)
    catalogize.catalogize("be_wal_2022", manifest=MANIFEST, staging=staging, catalog=catalog, now=now3)

    collection3 = json.loads((be_wal_2022_dir / "collection.json").read_text())
    check(
        collection3.get("assets", {}).get("thumbnail")
        == {
            "href": "./thumbnail.webp",
            "type": "image/webp",
            "roles": ["thumbnail"],
            "title": "Thumbnail",
            # fill_asset_descriptions (PORTO-CORE-088) fills the one field this
            # fixture's hand-added asset was missing; everything else survives.
            "description": "Preview image of the collection rendered with its default map style.",
        },
        f"a thumbnail asset added to the catalog copy survives catalogize() rerunning, "
        f"got {collection3.get('assets', {}).get('thumbnail')}",
    )
    check(
        not (staging / "be_wal_2022" / "collection.json").read_text().count('"thumbnail"'),
        "the staging copy is never given a thumbnail asset (only the catalog copy is)",
    )


# --- regenerate_root: a warning names a dataset whose chips parquet is gone

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staging = tmp / "staging"
    catalog = tmp / "catalog"
    build_catalog_root(catalog)

    # "be_wal_2022" has a real staged chips parquet; "hr_2024" is built (a collection.json
    # exists) but its staging tree has been pruned, the state _collection_row
    # falls back to "—" for.
    write_json(catalog / "be_wal" / "be_wal_2022" / "collection.json", {"type": "Collection", "id": "be_wal_2022", "title": "Luxembourg"})
    write_json(catalog / "hr" / "hr_2024" / "collection.json", {"type": "Collection", "id": "hr_2024", "title": "Slovenia"})
    (staging / "be_wal_2022").mkdir(parents=True, exist_ok=True)
    build_chips_parquet(staging / "be_wal_2022" / "be_wal_2022_chips.parquet")

    two_manifest = {"catalog": {"version": "2.0.0-test"}, "host": MANIFEST["host"]}
    out = io.StringIO()
    with redirect_stdout(out):
        catalogize.regenerate_root(two_manifest, catalog=catalog, staging=staging, now=datetime(2026, 1, 1, tzinfo=UTC))
    printed = out.getvalue()
    check(
        "warning" in printed and "hr_2024" in printed and str(staging) in printed,
        f"a warning names the dataset (hr_2024) and where its build was looked for, got {printed!r}",
    )
    dataset_warnings = [l for l in printed.splitlines()
                        if l.startswith("warning") and not l.startswith("warning  chips:")]
    check(len(dataset_warnings) == 1, f"exactly one dataset warning is printed, for hr_2024 only (be_wal_2022's parquet exists): {printed!r}")
    check(printed.count("warning  chips:") == 2 and "chips.pmtiles was never measured" in printed,
          f"the all-chips collection warns once per unmeasured data file: {printed!r}")

    root_readme = (catalog / "README.md").read_text()
    check(
        "| — | [Slovenia](" in root_readme and "| — | — | — |" in root_readme,
        f"hr_2024's row falls back to '—' for thumbnail, chips, imagery and license, got {root_readme}",
    )

    # Once counted, a dataset keeps its numbers on a machine without its build.
    counted = catalogize.read_json(tmp / catalogize.COUNTS_NAME)
    check(set(counted) == {"be_wal_2022"} and counted["be_wal_2022"]["chips"], f"the measured counts are kept: {counted}")
    shutil.rmtree(staging / "be_wal_2022")
    with redirect_stdout(io.StringIO()):
        catalogize.regenerate_root(two_manifest, catalog=catalog, staging=staging, now=datetime(2026, 1, 1, tzinfo=UTC))
    check((catalog / "README.md").read_text() == root_readme, "the root README is the same without the local build")

    # A partial build must not replace the numbers of the published dataset.
    row = lambda now, known, **kw: (  # noqa: E731
        catalogize._collection_row("be_wal_2022", {}, staging=staging, catalog=catalog, manifest=two_manifest,
                                   counts=known, **kw), known["be_wal_2022"])[1]
    full = {"chips": 9, "imagery": 9, "imagery_mode": "stored", "crops": 9, "fields": 90}
    _real = catalogize._measure
    try:
        for now, kw, expect, why in [
            ({**full, "chips": 8, "imagery": 8}, {}, 8, "a finished rebuild is counted"),
            ({**full, "chips": 8, "imagery": 0}, {}, 9, "a rebuild without its images yet isn't"),
            ({**full, "chips": 8, "imagery": 8}, {"keep_counts": ("be_wal_2022",)}, 9, "nor a failed one"),
        ]:
            catalogize._measure = lambda *_, now=now: now
            check(row(now, {"be_wal_2022": dict(full)}, **kw)["chips"] == expect, why)
    finally:
        catalogize._measure = _real


# --- catalogize(): a missing items.parquet or collection.json exits with a
# clear message naming the file and tools/build.py <id>, instead of an
# opaque traceback from pq.read_table/read_text on a file that isn't there.

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staging = tmp / "staging"
    catalog = tmp / "catalog"
    build_catalog_root(catalog)
    # A real recipe (be_wal_2022) but a staging tree that never reached the stac stage:
    # no items.parquet, no collection.json.
    (staging / "be_wal_2022").mkdir(parents=True)

    try:
        catalogize.catalogize("be_wal_2022", manifest=MANIFEST, staging=staging, catalog=catalog)
        check(False, "catalogize() should exit when items.parquet is missing")
    except SystemExit as exc:
        message = str(exc)
        check(
            "items.parquet" in message and "tools/build.py be_wal_2022" in message,
            f"the exit message names the missing file and the fix, got {message!r}",
        )
        # A stac-only build has no style assets, so catalogizing it drops every style.
        check("--through stac" in message and "--only docs" in message,
              f"the hint names the docs build too, got {message!r}")


# --- catalogize.py main(): an unknown dataset id exits with a clear message,
# not a traceback from _load_recipe's own read_text() ------------------------

out = io.StringIO()
try:
    with redirect_stdout(out):
        catalogize.main(["no-such-dataset-xyz"])
    check(False, "main() should exit for an unknown dataset id")
except SystemExit as exc:
    message = str(exc)
    check(
        "no-such-dataset-xyz" in message and "datasets.yaml" in message,
        f"main() names the bad id and points at datasets.yaml, got {message!r}",
    )


# --- enrich_collection: license 'other' gets a license link from the recipe

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staging = tmp / "staging"
    catalog = tmp / "catalog"
    hr_2024_dir = catalog / "hr" / "hr_2024"
    write_json(
        hr_2024_dir / "collection.json",
        {
            "type": "Collection",
            "id": "hr_2024",
            "title": "Slovenia",
            "description": "Benchmark chips for Slovenia.",
            "license": "other",
            "links": [{"rel": "root", "href": "./collection.json", "type": "application/json"}],
            "providers": [],
            "ftw:config": {"config": {
                "class_filter": {"source": f"/home/ubuntu/benchmark-data-catalog/{REAL_FILTER}"},
                "stages": {"masks": {"label_extent": str(catalogize.ROOT / "datasets/hr_2024.yaml"),
                                     "class_filter": "filters/f.yaml"}},
                "output_dir": "staging/hr_2024",
                "fields_file": "https://data.source.coop/x/y.parquet",
                "elsewhere": "/tmp/scratch/extent.parquet",
            }},
        },
    )
    hr_2024_manifest = {
        "catalog": MANIFEST["catalog"],
        "host": MANIFEST["host"],
        "datasets": {"hr_2024": {}},
    }
    recipe_hr_2024 = catalogize._load_recipe("hr_2024")
    written = catalogize.enrich_collection(
        "hr_2024", catalog=catalog, staging=staging, manifest=hr_2024_manifest, recipe=recipe_hr_2024, now=datetime(2026, 1, 1)
    )
    check(len(written) == 1, "enrich_collection writes only collection.json here")
    hr_2024_collection = json.loads((hr_2024_dir / "collection.json").read_text())
    license_links = [l for l in hr_2024_collection["links"] if l["rel"] == "license"]
    check(
        len(license_links) == 1 and license_links[0]["href"] == recipe_hr_2024["metadata"]["license_url"],
        "a license link is added from the recipe's license_url when license is 'other'",
    )
    hr_2024_llms = catalogize.write_llms("hr_2024", catalog=catalog).read_text()
    check(
        f"Field polygon license: [{license_links[0].get('title') or 'License terms'}]({license_links[0]['href']})"
        in hr_2024_llms,
        f"llms.txt names an 'other' license by its link: {hr_2024_llms}",
    )

    cfg = hr_2024_collection["ftw:config"]["config"]
    check(cfg["class_filter"]["source"] == REAL_FILTER,
          f"another builder's absolute filter path is repository-relative: {cfg['class_filter']}")
    check(cfg["stages"]["masks"]["label_extent"] == "datasets/hr_2024.yaml",
          f"this checkout's absolute path is repository-relative: {cfg['stages']['masks']}")
    check(cfg["elsewhere"] == "extent.parquet", f"a path outside any checkout keeps its name only: {cfg}")
    check(cfg["stages"]["masks"]["class_filter"] == "filters/f.yaml"
          and cfg["output_dir"] == "staging/hr_2024"
          and cfg["fields_file"] == "https://data.source.coop/x/y.parquet",
          "relative paths and URLs are left alone")
    check("/home/" not in json.dumps(hr_2024_collection), "no builder home directory is published")

    # a checkout under another folder name (a git worktree) still finds the repository part
    # only a file this checkout has counts as placed; anything else is unresolved
    for other, expected in [
        (f"/home/me/wt-extents/{REAL_FILTER}", REAL_FILTER),
        (f"/home/me/work/wt/{REAL_FILTER}", REAL_FILTER),
        (f"/home/ubuntu/benchmark-data-catalog/{REAL_FILTER}", REAL_FILTER),
        ("/home/me/.cache/ftwd/datasets/x.parquet", None),
        ("/mnt/data/work/raw/x.gpkg", None),
        ("/home/me/wt/datasets/../other/f.yaml", None),
        ("/home/ubuntu/benchmark-data-catalog/../other/datasets/f.yaml", None),
        ("/datasets/", None),
        ("/datasets/filters/missing.yaml", None),
    ]:
        got = catalogize._repo_relative(other, catalogize.ROOT)
        check(got == expected, f"{other} -> {got!r}, expected {expected!r}")

    # idempotent: running again does not duplicate the license link
    catalogize.enrich_collection(
        "hr_2024", catalog=catalog, staging=staging, manifest=hr_2024_manifest, recipe=recipe_hr_2024, now=datetime(2026, 1, 1)
    )
    hr_2024_collection2 = json.loads((hr_2024_dir / "collection.json").read_text())
    check(
        len([l for l in hr_2024_collection2["links"] if l["rel"] == "license"]) == 1,
        "license link is added only once",
    )


# --- copy_committed: staging's own thumbnail asset wins over a stale one
# already sitting in the catalog copy. _copy_collection_preserving_thumbnail
# only carries a catalog-side thumbnail *forward* when staging's fresh copy
# has none of its own (see the earlier "thumbnail added directly to the
# catalog copy survives a rerun" case) -- once staging's build produces its
# own thumbnail asset, that fresh one must replace the stale catalog one, not
# be shadowed by it.

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staging = tmp / "staging"
    catalog = tmp / "catalog"

    write_json(
        staging / "be_wal_2022" / "collection.json",
        {
            "type": "Collection",
            "id": "be_wal_2022",
            "assets": {
                "thumbnail": {
                    "href": "./thumbnail-new.webp",
                    "type": "image/webp",
                    "roles": ["thumbnail"],
                    "title": "New thumbnail",
                },
            },
        },
    )
    write_json(
        catalog / "be_wal" / "be_wal_2022" / "collection.json",
        {
            "type": "Collection",
            "id": "be_wal_2022",
            "assets": {
                "thumbnail": {
                    "href": "./thumbnail-old.webp",
                    "type": "image/webp",
                    "roles": ["thumbnail"],
                    "title": "Stale thumbnail",
                },
            },
        },
    )

    catalogize.copy_committed("be_wal_2022", staging=staging, catalog=catalog)
    thumb_result = json.loads((catalog / "be_wal" / "be_wal_2022" / "collection.json").read_text())
    check(
        thumb_result["assets"]["thumbnail"]["href"] == "./thumbnail-new.webp",
        f"staging's own thumbnail asset wins over a stale catalog one, "
        f"got {thumb_result['assets'].get('thumbnail')}",
    )


# --- copy_committed: the catalog's styles mirror the collection's style assets.
# ftwd's docs stage never deletes a style file an older ftwd wrote, so a staged
# styles/split.json from a v1 build lingers next to the current styles with no
# asset pointing at it. It must not be copied, and the catalog copy of it (and of
# any other style the collection no longer has) is deleted, so publish.py never
# syncs it.

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staging = tmp / "staging"
    catalog = tmp / "catalog"
    staged = staging / "be_wal_2022"
    published = catalog / "be_wal" / "be_wal_2022"
    style_doc = {"version": 8, "sources": {}, "layers": []}

    def style_asset(name: str) -> dict:
        return {"href": f"./styles/{name}.json", "roles": ["style"]}

    write_json(
        staged / "collection.json",
        {
            "type": "Collection",
            "id": "be_wal_2022",
            "assets": {
                "style-outline": {**style_asset("outline"), "roles": ["style", "default"]},
                "style-field-coverage": style_asset("field-coverage"),
                "chips": {"href": "./be_wal_2022_chips.parquet"},
            },
        },
    )
    for name in ("outline", "field-coverage", "split"):
        write_json(staged / "styles" / f"{name}.json", style_doc)
    for name in ("outline", "split", "dominant-crop"):
        write_json(published / "styles" / f"{name}.json", {"stale": True})
    write_json(published / "collection.json", {"type": "Collection", "id": "be_wal_2022", "assets": {}})

    out = io.StringIO()
    with redirect_stdout(out):
        written = catalogize.copy_committed("be_wal_2022", staging=staging, catalog=catalog)
    styles_now = sorted(p.name for p in (published / "styles").glob("*"))
    check(styles_now == ["field-coverage.json", "outline.json"],
          f"the catalog's styles are exactly the collection's style assets, got {styles_now}")
    check(json.loads((published / "styles" / "outline.json").read_text()) == style_doc,
          "a referenced style is overwritten with staging's copy")
    check(published / "styles" / "split.json" not in written,
          f"the stale staged split.json is not reported as written: {written}")
    check((staged / "styles" / "split.json").is_file(), "staging is left alone")
    check("split.json" in out.getvalue() and "dominant-crop.json" in out.getvalue(),
          f"the removals and the skipped staged style are named: {out.getvalue()!r}")
    skipped_note = [line for line in out.getvalue().splitlines() if "skipped unreferenced staged style" in line]
    check(len(skipped_note) == 1 and skipped_note[0].endswith(": split.json"),
          f"one note names the unreferenced staged style: {out.getvalue()!r}")

    # A collection with no style assets at all (built --through stac) leaves no styles.
    write_json(staged / "collection.json", {"type": "Collection", "id": "be_wal_2022", "assets": {}})
    with redirect_stdout(io.StringIO()):
        catalogize.copy_committed("be_wal_2022", staging=staging, catalog=catalog)
    check(not list((published / "styles").glob("*.json")),
          "a collection with no style assets publishes no styles")


# --- copy_committed: the catalog's chip sub-catalogs are the ones the staged collection links.
# A rebuild that drops every chip of a 100 km square (lacuna_2021's 30QWD) left the
# square's catalog copy behind, unlinked, and publish.py syncs catalog/ as it is. A
# stale staged sub-catalog (an earlier build's, or one a backfill fetched back) is not
# copied either.

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staging = tmp / "staging"
    catalog = tmp / "catalog"
    staged = staging / "be_wal_2022"
    published = catalog / "be_wal" / "be_wal_2022"

    def child(square: str) -> dict:
        return {"rel": "child", "href": f"./chips/{square}/catalog.json"}

    collection = {"type": "Collection", "id": "be_wal_2022", "assets": {},
                  "links": [{"rel": "root", "href": "../../catalog.json"}, child("31UFR")]}
    write_json(staged / "collection.json", collection)
    for square in ("31UFR", "30QWD"):  # 30QWD: a stale staged file the collection doesn't link
        write_json(staged / "chips" / square / "catalog.json", {"type": "Catalog", "id": square})
    for square in ("31UFR", "30QWD", "31UGR"):
        write_json(published / "chips" / square / "catalog.json", {"type": "Catalog", "id": square})
        (published / "chips" / square / "README.md").write_text("x")
        (published / "chips" / square / "AGENTS.md").write_text("x")
    (published / "chips" / "31UGR" / "notes.txt").write_text("not catalogize's")

    out = io.StringIO()
    with redirect_stdout(out):
        written = catalogize.copy_committed("be_wal_2022", staging=staging, catalog=catalog)
    squares = sorted(p.name for p in (published / "chips").iterdir())
    check(squares == ["31UFR", "31UGR"], f"the unlinked square's directory is gone, got {squares}")
    check(published / "chips" / "30QWD" / "catalog.json" not in written,
          f"the stale staged sub-catalog is not copied: {written}")
    check(sorted(p.name for p in (published / "chips" / "31UFR").iterdir()) == ["AGENTS.md", "README.md", "catalog.json"],
          "a linked square keeps its sub-catalog and docs")
    check(sorted(p.name for p in (published / "chips" / "31UGR").iterdir()) == ["notes.txt"],
          "only catalogize's own files are removed from an unlinked square")
    check("removed " + str(published / "chips" / "30QWD") in out.getvalue() and "kept the directory" in out.getvalue(),
          f"the removals are named: {out.getvalue()!r}")

    # Nothing left to remove: no further output, and a collection without chip links removes nothing.
    out = io.StringIO()
    with redirect_stdout(out):
        catalogize.copy_committed("be_wal_2022", staging=staging, catalog=catalog)
    check("31UGR" not in out.getvalue(), f"a kept directory isn't reported again: {out.getvalue()!r}")
    write_json(staged / "collection.json", {**collection, "links": collection["links"][:1]})
    with redirect_stdout(io.StringIO()):
        catalogize.copy_committed("be_wal_2022", staging=staging, catalog=catalog)
    check((published / "chips" / "31UFR" / "catalog.json").is_file(),
          "a staged collection without chip links leaves the catalog's sub-catalogs alone")


# --- a failed mirror write leaves no temp file and keeps the original ---------
with tempfile.TemporaryDirectory() as tmp:
    staging = Path(tmp) / "staging"
    build_staging_be_wal_2022(staging)
    before = (staging / "be_wal_2022" / "items.parquet").read_bytes()
    real_write = catalogize.rustac.write_sync

    def _boom(*_a, **_k):
        raise OSError("disk full")

    catalogize.rustac.write_sync = _boom
    try:
        raised = False
        try:
            catalogize.rewrite_items_parquet("be_wal_2022", staging=staging, catalog=Path(tmp) / "catalog")
        except OSError:
            raised = True
    finally:
        catalogize.rustac.write_sync = real_write
    check(raised, "a failing mirror write propagates the error")
    check(not (staging / "be_wal_2022" / "items.parquet.tmp").exists(), "no stray items.parquet.tmp after a failed write")
    check((staging / "be_wal_2022" / "items.parquet").read_bytes() == before, "the original mirror is untouched after a failed write")


# --- rewrite_items_parquet: an empty item tree exits with a clear message -----
with tempfile.TemporaryDirectory() as tmp:
    staging = Path(tmp) / "staging"
    (staging / "be_wal_2022" / "chips").mkdir(parents=True)
    try:
        catalogize.rewrite_items_parquet("be_wal_2022", staging=staging, catalog=Path(tmp) / "catalog")
        check(False, "rewrite_items_parquet should exit when there is no item JSON to rebuild from")
    except SystemExit as exc:
        check(
            "no item JSON" in str(exc) and "tools/build.py be_wal_2022" in str(exc),
            f"the exit message names the empty tree and the fix, got {str(exc)!r}",
        )

# --- sibling links in the mirror are absolute too -----------------------------
_links = catalogize._rewrite_item_links(
    "be_wal/be_wal_2022", "31UFR",
    [{"rel": "ftw:parent_chip", "href": "./ftw-1.json"}, {"rel": "via", "href": "https://x/y"}],
    item_dir="ftw-1",
)
check(_links[0]["href"] == catalogize.public_url("be_wal/be_wal_2022/chips/31UFR/ftw-1/ftw-1.json"), "a ./ sibling link becomes a public URL in the mirror")
check(_links[1]["href"] == "https://x/y", "an absolute via link is untouched")

# --- collection asset sizes follow the staged files ----------------------------
with tempfile.TemporaryDirectory() as tmp:
    sd = Path(tmp) / "staging" / "be_wal_2022"; sd.mkdir(parents=True)
    (sd / "items.parquet").write_bytes(b"x" * 1234)
    doc = {"assets": {"items": {"href": "./items.parquet", "file:size": 1}, "remote": {"href": "https://x/y", "file:size": 7}, "missing": {"href": "./nope.parquet", "file:size": 9}}}
    n = catalogize._refresh_asset_sizes(doc, sd)
    check(n == 1 and doc["assets"]["items"]["file:size"] == 1234, "file:size is re-read from the staged file")
    check(doc["assets"]["remote"]["file:size"] == 7 and doc["assets"]["missing"]["file:size"] == 9, "remote and missing assets keep their size")

# --- the items asset's table metadata follows the rebuilt mirror ---------------
#
# ftwd measures items.parquet before the imagery pass (chips only, no imagery
# properties); the rebuilt mirror has a row per child item and their ftw:*
# columns. Its declared row count and columns are re-measured, entries ftwd wrote
# keep their description, and the imagery columns get ftwd's own description even
# when AGENTS.md was written before the mirror had them.


def _mirror_item(item_id: str, properties: dict) -> dict:
    return {
        "type": "Feature", "stac_version": "1.1.0", "id": item_id,
        "geometry": {"type": "Point", "coordinates": [6.13, 49.61]}, "bbox": [6.12, 49.60, 6.14, 49.62],
        "properties": {"datetime": "2024-06-01T00:00:00Z", **properties}, "links": [], "assets": {},
    }


with tempfile.TemporaryDirectory() as tmp:
    sd = Path(tmp) / "staging" / "si_2024"
    sd.mkdir(parents=True)
    catalogize.rustac.write_sync(str(sd / "items.parquet"), [
        _mirror_item("ftw-1", {"ftw:split": "train"}),
        _mirror_item("ftw-1_q1", {"ftw:season": "q1", "ftw:nodata_pct": 0.5, "ftw:mosaic_tile": "t"}),
        _mirror_item("ftw-1_planting_s2", {"ftw:season": "planting", "eo:cloud_cover": 3.2}),
    ], format="parquet")
    doc = {"assets": {"items": {"href": "./items.parquet", "table:row_count": 1, "table:columns": [
        {"name": "id", "type": "varchar", "description": "kept as ftwd wrote it"},
        {"name": "gone", "type": "varchar"},
    ]}}}
    check(catalogize._refresh_items_table(doc, sd), "a stale items table is reported as changed")
    items_asset = doc["assets"]["items"]
    con = duckdb.connect()
    described = con.execute("DESCRIBE SELECT * FROM read_parquet(?)", [str(sd / "items.parquet")]).fetchall()
    columns = {c["name"]: c for c in items_asset["table:columns"]}
    check(items_asset["table:row_count"] == 3, f"row count is the rebuilt mirror's, got {items_asset['table:row_count']}")
    check([c["name"] for c in items_asset["table:columns"]] == [row[0] for row in described],
          f"columns are the rebuilt mirror's, in order: {list(columns)}")
    check(columns["id"].get("description") == "kept as ftwd wrote it", "an existing column keeps its description")
    check(columns["geometry"]["type"] == "geometry" and columns["ftw:nodata_pct"]["type"] == "double"
          and columns["bbox"]["type"] == "struct", f"ftwd's type convention: {items_asset['table:columns']}")
    check(not catalogize._refresh_items_table(doc, sd), "a second refresh changes nothing")

    agents_dir = Path(tmp) / "catalog"
    agents_dir.mkdir()
    (agents_dir / "AGENTS.md").write_text(
        "FTW properties on each STAC item:\n\n- `ftw:split`: the split as AGENTS.md has it\n"
    )
    out = io.StringIO()
    with redirect_stdout(out):
        catalogize.fill_table_column_descriptions(doc, group="si", dataset_dir=agents_dir)
    check(out.getvalue() == "", f"every rebuilt mirror column has a description: {out.getvalue()!r}")
    columns = {c["name"]: c for c in doc["assets"]["items"]["table:columns"]}
    check(columns["ftw:split"].get("description") == "the split as AGENTS.md has it", "AGENTS.md comes first")
    check(columns["ftw:season"].get("description") == catalogize._ftwd_item_property_notes()["ftw:season"],
          f"an imagery column missing from AGENTS.md gets ftwd's note: {columns['ftw:season']}")

    untouched = {"assets": {"items": {"href": "./items.parquet", "table:row_count": 1}}}
    check(not catalogize._refresh_items_table(untouched, Path(tmp) / "nowhere")
          and untouched["assets"]["items"] == {"href": "./items.parquet", "table:row_count": 1},
          "without a staged mirror (a CI checkout) the declared table is kept")

# --- rebuild_items (catalogize.py <id> --items-only): the mirror, before docs ----
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    build_staging_be_wal_2022(tmp / "staging")
    build_catalog_root(tmp / "catalog")
    path = catalogize.rebuild_items("be_wal_2022", staging=tmp / "staging", catalog=tmp / "catalog")
    check(pq.read_metadata(path).num_rows == 4, "rebuild_items rebuilds the mirror with the child items")
    check(not (tmp / "catalog" / "be_wal").exists(), "rebuild_items writes nothing to catalog/")
try:
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        catalogize.main(["be_wal_2022", "--items-only", "--root"])
    check(False, "--items-only with --root should be refused")
except SystemExit as exc:
    check(exc.code == 2, f"--items-only with --root is a usage error, got {exc.code!r}")

# --- the root table's columns: thumbnail, imagery, and the two license forms --
#
# Every cell is a link or a measured number, and the same facts (minus the
# image) go into catalog/AGENTS.md and catalog/llms.txt. The fixture pairs a
# collection with everything (a rendered thumbnail, a chips table, an items
# mirror carrying season child items, an SPDX license, a via link) against one
# with none of it and an 'other' license, which is the pair the row builder has
# to tell apart.

def build_mirror_ids(path: Path, ids: list[str]) -> None:
    """A minimal items mirror: only the `id` column _imagery_count reads."""
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table({"id": ids}), str(path))


def build_counted_chips_parquet(path: Path, *, train: int, val: int, test: int) -> None:
    """A chips table whose totals are big enough to prove thousands separators."""
    splits = ["train"] * train + ["val"] * val + ["test"] * test
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(
        pa.table({"id": [f"c{i}" for i in range(len(splits))], "split": splits}), str(path)
    )


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    staging = tmp / "staging"
    catalog = tmp / "catalog"

    write_json(
        catalog / "be_wal" / "be_wal_2022" / "collection.json",
        {
            "type": "Collection",
            "id": "be_wal_2022",
            "title": "Luxembourg",
            "license": "CC-BY-4.0",
            "links": [
                {
                    "rel": "via",
                    "href": "https://source.coop/ftw/harmonized-field-data/be_wal",
                    "type": "text/html",
                }
            ],
        },
    )
    (catalog / "be_wal" / "be_wal_2022" / "thumbnail.webp").write_bytes(b"RIFF-not-really-a-webp")
    build_counted_chips_parquet(staging / "be_wal_2022" / "be_wal_2022_chips.parquet", train=1200, val=20, test=14)
    # Two chips, one of which has both season child items: one chip with imagery.
    build_mirror_ids(
        staging / "be_wal_2022" / "items.parquet",
        [
            "ftw-32UNA7238_2023",
            "ftw-32UNA7238_2023_planting_s2",
            "ftw-32UNA7238_2023_harvest_s2",
            "ftw-32UNA7240_2023",
        ],
    )

    write_json(
        catalog / "hr" / "hr_2024" / "collection.json",
        {
            "type": "Collection",
            "id": "hr_2024",
            "title": "Slovenia",
            "license": "other",
            "links": [
                {"rel": "license", "href": "https://example.invalid/terms", "title": "Ministry terms"}
            ],
        },
    )

    be_wal_2022_row = catalogize._collection_row(
        "be_wal_2022",
        json.loads((catalog / "be_wal" / "be_wal_2022" / "collection.json").read_text()),
        staging=staging,
        catalog=catalog,
        manifest=MANIFEST,
    )
    hr_2024_row = catalogize._collection_row(
        "hr_2024",
        json.loads((catalog / "hr" / "hr_2024" / "collection.json").read_text()),
        staging=staging,
        catalog=catalog,
        manifest=MANIFEST,
    )

    check(
        be_wal_2022_row["thumbnail"]
        == f'<img src="{public_url("be_wal/be_wal_2022/thumbnail.webp")}" alt="Luxembourg" '
        f'width="{catalogize.THUMBNAIL_WIDTH_PX}">',
        f"a rendered thumbnail becomes a width-constrained <img> in the row — markdown image "
        f"syntax carries no size and renders at native resolution, got {be_wal_2022_row['thumbnail']!r}",
    )
    check(
        hr_2024_row["thumbnail"] == "—",
        f"a collection with no thumbnail.webp gets '—', got {hr_2024_row['thumbnail']!r}",
    )
    check(
        be_wal_2022_row["collection"] == "[Luxembourg](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022)",
        f"the Collection cell links the human page from the manifest, got {be_wal_2022_row['collection']!r}",
    )
    check(be_wal_2022_row["chips"] == "1,234", f"chips carry thousands separators, got {be_wal_2022_row['chips']!r}")
    check("splits" not in be_wal_2022_row, "the root tables carry no per-collection splits (the all-chips table does)")
    # A dataset built with the splits stage off has no split column: its chips are counted.
    write_json(catalog / "at" / "at_2024" / "collection.json",
               {"type": "Collection", "id": "at_2024", "title": "Austria", "license": "CC-BY-4.0"})
    unsplit = staging / "at_2024" / "at_2024_chips.parquet"
    unsplit.parent.mkdir(parents=True)
    pq.write_table(pa.table({"id": ["c1", "c2", "c3"]}), str(unsplit))
    at_2024_row = catalogize._collection_row(
        "at_2024",
        json.loads((catalog / "at" / "at_2024" / "collection.json").read_text()),
        staging=staging,
        catalog=catalog,
        manifest=MANIFEST,
    )
    check(
        (at_2024_row["chips"], at_2024_row["n_chips"]) == ("3", 3),
        f"chips without a split column are counted: {at_2024_row}",
    )
    check(
        be_wal_2022_row["imagery"] == "1",
        f"imagery counts the chips with season scenes, not the season items, got {be_wal_2022_row['imagery']!r}",
    )
    check(
        hr_2024_row["imagery"] == "—",
        f"a collection with no items mirror shows '—' for imagery, got {hr_2024_row['imagery']!r}",
    )
    check(
        be_wal_2022_row["license"] == "[CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html)",
        f"an SPDX license id links its spdx.org page, got {be_wal_2022_row['license']!r}",
    )
    check(
        hr_2024_row["license"] == "[Ministry terms](https://example.invalid/terms)",
        f"an 'other' license shows its license link's title, got {hr_2024_row['license']!r}",
    )
    check(
        be_wal_2022_row["source"] == "[harmonized/be_wal](https://source.coop/ftw/harmonized-field-data/be_wal)",
        f"the Source cell links the harmonized human page from the via link, got {be_wal_2022_row['source']!r}",
    )
    check(hr_2024_row["source"] == "—", f"no via link means no source cell, got {hr_2024_row['source']!r}")
    check(
        be_wal_2022_row["browse"] == f"[browse]({catalogize.browser_url('be_wal/be_wal_2022/collection.json')})",
        f"the Browse cell links the data browser, got {be_wal_2022_row['browse']!r}",
    )

    table = catalogize._collections_table([be_wal_2022_row, hr_2024_row])
    header = table.splitlines()[0]
    check(
        header == "| Thumbnail | Collection | Chips | Imagery | Field polygon license | Source | Browse |",
        f"the README table's header names every column, got {header!r}",
    )
    check(table.count("\n") == 4, f"header, separator and one row per collection, got {table!r}")

    agents_table = catalogize._collections_table([be_wal_2022_row, hr_2024_row], thumbnails=False)
    check(
        agents_table.splitlines()[0].startswith("| Collection |") and "![" not in agents_table,
        f"the AGENTS.md table drops the image column and keeps the rest, got {agents_table!r}",
    )
    check(
        all(cell in agents_table for cell in (be_wal_2022_row["chips"], be_wal_2022_row["imagery"], be_wal_2022_row["source"])),
        "the AGENTS.md table carries the same facts as the README one",
    )

    listed = catalogize._collections_list([be_wal_2022_row, hr_2024_row])
    check(
        f"[Luxembourg]({public_url('be_wal/be_wal_2022/collection.json')}): 1,234 chips, 1 with imagery" in listed,
        f"llms.txt lists each collection by public URL with its chip count, got {listed!r}",
    )
    check("1 with imagery" in listed, f"llms.txt carries the imagery count, got {listed!r}")
    check(f"field polygon license {be_wal_2022_row['license']}," in listed,
          f"llms.txt names the license as the field polygons', got {listed!r}")
    check("![" not in listed, "llms.txt carries no image")


# --- enrich_readme: source line, Browse block, absolute links, idempotence ----
#
# ftwd writes these two files for a tree on a build machine. Everything here is
# what publication needs on top: a source line naming a page a person can read,
# a Browse block under the description, and no relative link anywhere — a
# relative link resolves against the wrong base on source.coop and 404s.

FTWD_README = """# Luxembourg

Benchmark chips for Luxembourg cut from the harmonized field boundary collection.

## Provenance

- Field polygon license: [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html)
- Derived from [Source field boundary collection](https://data.source.coop/ftw/harmonized-field-data/be_wal/collection.json)
- Masks rasterized at 10 m per pixel

## Access

See [AGENTS.md](AGENTS.md) for the schema, and [the styles](styles/default.json).
"""

FTWD_AGENTS = """# Luxembourg

## Overview

Benchmark chips for Luxembourg.

## Accessing the data

Query `items.parquet` with DuckDB; see the [collection README](README.md).
"""


def build_collection_docs(catalog: Path, *, thumbnail: bool = False) -> Path:
    be_wal_2022_dir = catalog / "be_wal" / "be_wal_2022"
    write_json(be_wal_2022_dir / "collection.json", {"type": "Collection", "id": "be_wal_2022", "title": "Luxembourg"})
    (be_wal_2022_dir / "README.md").write_text(FTWD_README)
    (be_wal_2022_dir / "AGENTS.md").write_text(FTWD_AGENTS)
    if thumbnail:
        (be_wal_2022_dir / "thumbnail.webp").write_bytes(b"RIFF-not-really-a-webp")
    return be_wal_2022_dir


recipe_be_wal_2022 = catalogize._load_recipe("be_wal_2022")
SOURCE_STAC = recipe_be_wal_2022["source_via"]
SOURCE_PAGE = "https://source.coop/ftw/harmonized-field-data/be_wal"

with tempfile.TemporaryDirectory() as tmp:
    catalog = Path(tmp) / "catalog"
    be_wal_2022_dir = build_collection_docs(catalog)

    fetched: list[str] = []

    def offline_fetch(url: str, **_kwargs) -> None:
        """The offline case: the harmonized collection.json cannot be read."""
        fetched.append(url)
        return None

    written = catalogize.enrich_readme(
        "be_wal_2022", catalog=catalog, manifest=MANIFEST, recipe=recipe_be_wal_2022, fetch_title=offline_fetch
    )
    check(
        written == [be_wal_2022_dir / "README.md", be_wal_2022_dir / "AGENTS.md"],
        f"enrich_readme reports both documents it rewrote, got {written}",
    )
    check(
        fetched == [SOURCE_STAC],
        f"the source title is read from the harmonized collection.json exactly once, got {fetched}",
    )

    readme = (be_wal_2022_dir / "README.md").read_text()
    check("Derived from" not in readme, "ftwd's 'Derived from' line is replaced, not kept alongside")
    check(
        f"- Source data: [Harmonized field boundaries for Luxembourg]({SOURCE_PAGE}) "
        f"(harmonized field boundaries; STAC [collection.json]({SOURCE_STAC}))" in readme,
        f"offline, the source line falls back to a derived title and still links both, got {readme}",
    )

    # --- the Browse block: once, under the description, above the first
    # section, with no image when no thumbnail has been rendered ---
    check(
        readme.count(catalogize._BROWSE_START) == 1 and readme.count(catalogize._BROWSE_END) == 1,
        "the Browse block is inserted exactly once",
    )
    check(
        readme.index("Benchmark chips for Luxembourg")
        < readme.index(catalogize._BROWSE_START)
        < readme.index("## Provenance"),
        "the Browse block sits between the description paragraph and the first section",
    )
    check(
        f"Open this collection in the [data browser]({catalogize.browser_url('be_wal/be_wal_2022/collection.json')}), "
        f"read the [agent guide](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022/AGENTS.md), or query "
        f"[items.parquet]({public_url('be_wal/be_wal_2022/items.parquet')}) directly." in readme,
        f"the Browse paragraph offers the browser, the agent guide and the mirror, got {readme}",
    )
    check("![" not in readme, "no thumbnail image when no thumbnail.webp has been rendered")

    # --- every relative link is absolute: markdown to the human page, data
    # files to the bucket ---
    check(
        "[AGENTS.md](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022/AGENTS.md)" in readme,
        f"a relative markdown link becomes a source.coop page URL, got {readme}",
    )
    check(
        f"[the styles]({public_url('be_wal/be_wal_2022/styles/default.json')})" in readme,
        f"a relative non-markdown link becomes a data.source.coop URL, got {readme}",
    )
    check(
        "](AGENTS.md)" not in readme and "](styles/" not in readme,
        "no relative link survives in the README",
    )
    check(
        "[CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html)" in readme,
        "an already-absolute link is left exactly as it was",
    )

    agents = (be_wal_2022_dir / "AGENTS.md").read_text()
    check(
        catalogize.browser_url("be_wal/be_wal_2022/collection.json") in agents,
        f"AGENTS.md gains a data browser pointer, got {agents}",
    )
    check(
        agents.index("## Accessing the data")
        < agents.index("Browse the collection")
        < agents.index("Query `items.parquet`"),
        f"the pointer is the first paragraph under '## Accessing the data', got {agents}",
    )
    check(
        "[collection README](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022/README.md)" in agents,
        f"AGENTS.md's relative links are absolute too, got {agents}",
    )

    # --- rerunning in place changes nothing (markers, and an absolute link
    # stays absolute) ---
    catalogize.enrich_readme(
        "be_wal_2022", catalog=catalog, manifest=MANIFEST, recipe=recipe_be_wal_2022, fetch_title=offline_fetch
    )
    check((be_wal_2022_dir / "README.md").read_text() == readme, "enrich_readme is idempotent on the README")
    check((be_wal_2022_dir / "AGENTS.md").read_text() == agents, "enrich_readme is idempotent on AGENTS.md")


# --- enrich_readme with a reachable source and a rendered thumbnail ----------

with tempfile.TemporaryDirectory() as tmp:
    catalog = Path(tmp) / "catalog"
    be_wal_2022_dir = build_collection_docs(catalog, thumbnail=True)

    catalogize.enrich_readme(
        "be_wal_2022",
        catalog=catalog,
        manifest=MANIFEST,
        recipe=recipe_be_wal_2022,
        fetch_title=lambda url, **_kwargs: "Luxembourg field boundaries",
    )
    readme = (be_wal_2022_dir / "README.md").read_text()
    check(
        f"- Source data: [Luxembourg field boundaries]({SOURCE_PAGE})" in readme,
        f"the source collection's own title is used when it can be read, got {readme}",
    )
    check(
        readme.count(f"![Luxembourg thumbnail]({public_url('be_wal/be_wal_2022/thumbnail.webp')})") == 1,
        f"the thumbnail image appears once in the Browse block, got {readme}",
    )
    check(
        readme.index("![Luxembourg thumbnail") < readme.index("Open this collection"),
        "the image comes before the Browse paragraph",
    )


# --- source groups: the title is fetched once and kept; a moved recipe is refused --
with tempfile.TemporaryDirectory() as tmp:
    catalog = Path(tmp) / "catalog"
    via = "https://data.source.coop/ftw/harmonized-field-data/be_wal/collection.json"
    write_json(catalog / "be_wal" / "be_wal_2022" / "collection.json", {
        "type": "Collection", "id": "be_wal_2022", "title": "Luxembourg", "license": "CC-BY-4.0",
        "ftw:config": {"config": {"year": 2022, "source_via": via}},
    })
    fetched: list[str] = []
    group_manifest = {"catalog": {"version": "2.0.0-test", "human_base": "https://source.coop/ftw/benchmark-data"},
                      "host": MANIFEST["host"]}

    def fetch_once(url: str) -> str:
        fetched.append(url)
        return "Wallonia field boundaries"

    catalogize.write_group("be_wal", catalog=catalog, manifest=group_manifest, fetch_title=fetch_once)
    catalogize.write_group("be_wal", catalog=catalog, manifest=group_manifest, fetch_title=fetch_once)
    group = json.loads((catalog / "be_wal" / "catalog.json").read_text())
    check(fetched == [via] and group["title"] == "Wallonia field boundaries",
          f"the source title is fetched once, from source_via, and kept: {fetched}, {group['title']}")
    group_via = [l for l in group["links"] if l["rel"] == "via"]
    check(len(group_via) == 1 and group_via[0]["title"] == catalogize.VIA_TITLE,
          f"a group whose collections' via links have no title gets the default: {group_via}")
    member = catalog / "be_wal" / "be_wal_2022" / "collection.json"
    member_doc = json.loads(member.read_text())
    member_doc["links"] = [{"rel": "via", "href": "https://source.coop/ftw/harmonized-field-data/be_wal",
                            "type": "text/html", "title": "Wallonia field boundaries"}]
    write_json(member, member_doc)
    catalogize.write_group("be_wal", catalog=catalog, manifest=group_manifest, fetch_title=fetch_once)
    group_via = [l for l in json.loads((catalog / "be_wal" / "catalog.json").read_text())["links"]
                 if l["rel"] == "via"]
    check(group_via[0]["title"] == "Wallonia field boundaries",
          f"the group's via link takes its collections' via title: {group_via}")
    readme = (catalog / "be_wal" / "README.md").read_text()
    check("](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022)" in readme
          and "](https://source.coop/ftw/harmonized-field-data/be_wal)" in readme
          and "](./" not in readme and "](../" not in readme,
          f"the group README links the collection and the source with absolute URLs: {readme}")
    check("| Collection | Year | Field polygon license | Browse |" in readme,
          f"the group README's table names the field polygons' license: {readme}")
    agents = (catalog / "be_wal" / "AGENTS.md").read_text()
    check(public_url("be_wal/be_wal_2022/items.parquet") in agents
          and all(h in agents for h in ("## Overview", "## Accessing the data", "## Schema & field notes",
                                         "## Data quality & usage notes", "## Example queries",
                                         "## Related collections")),
          f"the group agent guide has the standard sections and the mirror's URL: {agents}")
    check(catalogize.write_group("nothing", catalog=catalog, manifest=group_manifest) == [],
          "a group with no collection writes nothing")

    # A group whose last collection is removed: regenerating the root deletes its files.
    write_json(catalog / "catalog.json", {"type": "Catalog", "id": "root", "links": []})
    for name in ("README.md", "AGENTS.md", "llms.txt"):
        (catalog / name).write_text(f"{catalogize._MARK_START}\n{catalogize._MARK_END}\n")
    write_json(catalog / "gone" / "catalog.json", {"type": "Catalog", "id": "gone", "links": []})
    (catalog / "gone" / "README.md").write_text("x")
    (catalog / "gone" / "AGENTS.md").write_text("x")
    out = io.StringIO()
    with redirect_stdout(out):
        catalogize.regenerate_root(group_manifest, catalog=catalog, staging=Path(tmp) / "staging",
                                   fetch_title=lambda _u: None)
    check(not any((catalog / "gone" / n).exists() for n in ("catalog.json", "README.md", "AGENTS.md"))
          and "gone: no collection left" in out.getvalue(),
          f"an emptied group's files are deleted, and it says so: {out.getvalue()!r}")
    root_children = [l["href"] for l in json.loads((catalog / "catalog.json").read_text())["links"]
                     if l["rel"] == "child"]
    check(root_children == ["./chips/collection.json", "./be_wal/catalog.json"],
          f"the root no longer links it: {root_children}")

    # A recipe whose source_via names another group than catalog/ has it under.
    write_json(catalog / "lv" / "be_wal_2022" / "collection.json", {})
    (catalog / "be_wal" / "be_wal_2022" / "collection.json").unlink()
    try:
        catalogize._check_group("be_wal_2022", {"source_via": via}, catalog)
        check(False, "a collection published under another group than its recipe names is refused")
    except SystemExit as exc:
        check("catalog/lv/" in str(exc) and "be_wal" in str(exc), f"the refusal names both groups: {exc}")


# The chips description names the split only when the chips file has one.
with_split = {"assets": {"chips": {"table:columns": [{"name": "id"}, {"name": "split"}]}}}
without_split = {"assets": {"chips": {"table:columns": [{"name": "id"}]}}}
catalogize.fill_asset_descriptions(with_split)
catalogize.fill_asset_descriptions(without_split)
check("benchmark split it is assigned to" in with_split["assets"]["chips"]["description"],
      f"a chips file with split says so: {with_split}")
check("all-chips collection" in without_split["assets"]["chips"]["description"]
      and "assigned" not in without_split["assets"]["chips"]["description"],
      f"a chips file without split points at the all-chips collection: {without_split}")

# A styles/<name>.json asset href counts as a style the collection has, relative or
# absolute (an absolute one must not get its file deleted); other hrefs do not.
with tempfile.TemporaryDirectory() as tmp:
    write_json(Path(tmp) / "collection.json", {"type": "Collection", "assets": {
        "a": {"href": "./styles/nested/x.json"}, "b": {"href": "./styles.json"},
        "c": {"href": "styles/outline.json"}, "d": {"href": "./styles/crops.json"}, "e": {},
        "f": {"href": "https://data.source.coop/ftw/benchmark-data/be_wal/be_wal_2022/styles/field-coverage.json"},
        "g": {"href": "./be_wal_2022_chips.parquet"}, "h": {"href": "./styles/sprite.png"},
        "i": {"href": "./styles/dominant-crop.json?v=2#top"}}})
    found = catalogize._referenced_styles(Path(tmp))
    check(found == {Path("styles/outline.json"), Path("styles/crops.json"), Path("styles/field-coverage.json"),
                    Path("styles/dominant-crop.json")},
          f"only styles/<name>.json hrefs count, absolute ones too: {found}")

# A partial update (tools/add_chips.py): staging holds only the added chip c, the chips
# parquet lists a (kept) and c, and the published items.parquet has a and b (dropped),
# each with an imagery child item. items.parquet is a's published rows plus c's staged
# JSON, in _item_documents' order; b goes, children and all.
def feature(item_id: str, square: str, *, parent_url: bool) -> dict:
    parent = (public_url(f"be_wal/be_wal_2022/chips/{square}/catalog.json") if parent_url
              else "../catalog.json")
    return {"type": "Feature", "stac_version": "1.1.0", "id": item_id,
            "geometry": {"type": "Point", "coordinates": [5.0, 50.0]}, "bbox": [5.0, 50.0, 5.0, 50.0],
            "properties": {"datetime": "2022-06-01T00:00:00Z"},
            "links": [{"rel": "parent", "href": parent, "type": "application/json"}],
            "assets": {"mask": {"href": f"./{item_id}_mask.tif", "type": "image/tiff"}}}


with tempfile.TemporaryDirectory() as tmp:
    staging, catalog = Path(tmp) / "staging", Path(tmp) / "catalog"
    staged = staging / "be_wal_2022"
    write_json(catalog / "be_wal" / "be_wal_2022" / "collection.json", {})
    chips = ["ftw-31UFS0002", "ftw-31UFS0004", "ftw-31UGS0002"]  # a, b, c
    staged.mkdir(parents=True)
    pq.write_table(pa.table({"id": [chips[0], chips[2]]}), str(staged / "be_wal_2022_chips.parquet"))
    published = [feature(f"{c}_2022{suffix}", c[4:9], parent_url=True)
                 for c in chips[:2] for suffix in ("", "_q1_s2")]
    carry = Path(tmp) / "published_items.parquet"
    rustac.write_sync(str(carry), published, format="parquet")
    c_dir = staged / "chips" / "31UGS" / f"{chips[2]}_2022"
    for suffix in ("", "_q1_s2"):
        write_json(c_dir / f"{chips[2]}_2022{suffix}.json", feature(f"{chips[2]}_2022{suffix}", "31UGS",
                                                                     parent_url=False))
    write_json(staged / "items.parquet.json", {})  # not under chips/: ignored
    out = catalogize.rewrite_items_parquet("be_wal_2022", staging=staging, catalog=catalog, carry=carry)
    rows = duckdb.sql(f"SELECT id, links FROM read_parquet('{out}')").fetchall()
    check([r[0] for r in rows] == ["ftw-31UFS0002_2022", "ftw-31UFS0002_2022_q1_s2",
                                   "ftw-31UGS0002_2022", "ftw-31UGS0002_2022_q1_s2"],
          f"carried rows of the kept chip, then the staged chip, the dropped one gone: {[r[0] for r in rows]}")
    staged_parent = [link["href"] for link in rows[2][1] if link["rel"] == "parent"]
    check(staged_parent == [public_url("be_wal/be_wal_2022/chips/31UGS/catalog.json")],
          f"the staged item's links are made public as in a full rebuild: {staged_parent}")
    check(catalogize._chip_dir_name("ftw-31UFS0002_2022_q1_s2", {"ftw-31UFS0002"}) == "ftw-31UFS0002_2022",
          "a child item's chip directory is the longest prefix naming a listed chip")
    check(catalogize._chip_dir_name("ftw-31UFS0004_2022", {"ftw-31UFS0002"}) is None,
          "an item of a chip the chips parquet does not list has no directory")

    # catalogize refuses to rebuild items.parquet without the carry while an update is open.
    real_work = catalogize.ADD_CHIPS_WORK
    catalogize.ADD_CHIPS_WORK = Path(tmp) / "work"
    try:
        (Path(tmp) / "work" / "be_wal_2022" / "published").mkdir(parents=True)
        (Path(tmp) / "work" / "be_wal_2022" / "published" / "items.parquet").write_bytes(b"")
        catalogize._check_partial_update("be_wal_2022", None, staging)  # another staging: no refusal
        try:
            catalogize._check_partial_update("be_wal_2022", None)
            check(False, "a rebuild without --carry-items during a partial update is refused")
        except SystemExit as exc:
            check("--carry-items" in str(exc), f"the refusal names --carry-items: {exc}")
        catalogize._check_partial_update("be_wal_2022", carry)  # with the carry it goes ahead
    finally:
        catalogize.ADD_CHIPS_WORK = real_work

# A chip with no staged directory keeps the imagery child links its sub-catalog lists;
# a staged chip's are recomputed from staging.
with tempfile.TemporaryDirectory() as tmp:
    square_dir = Path(tmp) / "31UFS"
    kept, added = "ftw-31UFS0002_2022", "ftw-31UFS0004_2022"
    write_json(square_dir / added / f"{added}.json", {"type": "Feature", "id": added})
    write_json(square_dir / added / f"{added}_q2_s2.json", {"type": "Feature", "id": f"{added}_q2_s2"})
    doc = {"links": [
        {"rel": "root", "href": "../../../../catalog.json"},
        {"rel": "item", "href": f"./{kept}/{kept}.json"},
        {"rel": "item", "href": f"./{added}/{added}.json"},
        {"rel": "item", "href": f"./{kept}/{kept}_q1_s2.json", "title": f"{kept}_q1_s2"},
        {"rel": "item", "href": f"./{added}/{added}_stale_s2.json"},
        {"rel": "parent", "href": "../../collection.json"},
    ]}
    chip_links = catalogize._add_child_item_links(doc, square_dir)
    hrefs = [link["href"] for link in doc["links"]]
    check(len(chip_links) == 2, f"two chips: {chip_links}")
    check(hrefs == ["../../../../catalog.json", f"./{kept}/{kept}.json", f"./{added}/{added}.json",
                    f"./{kept}/{kept}_q1_s2.json", f"./{added}/{added}_q2_s2.json", "../../collection.json"],
          f"the unstaged chip keeps its child link, the staged one's come from staging: {hrefs}")

if errors:
    print("\n".join(f"error  {e}" for e in errors))
    raise SystemExit(1)
print("OK: catalogize copies staging metadata into the catalog with published links")
