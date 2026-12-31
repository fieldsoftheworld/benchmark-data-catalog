#!/usr/bin/env python3
"""Bring a published dataset to the chips the pinned ftwd selects, without rebuilding it.

A new ftwd can select other chips from the same fields (ftwd PR 176 changed the border
step). This adds the chips it selects that the dataset does not publish and drops the ones
it no longer selects, building only the added chips and keeping every other chip's files
as published. It works in ``staging/<id>/``, which must hold the published top-level
files (what a published dataset's staging keeps once its chip directories are pruned),
and keeps its own files in ``work/add_chips/<id>/``:

    uv run python tools/add_chips.py be_wal_2022 de_sh_2023     # every step, resumable
    uv run python tools/add_chips.py be_wal_2022 --through diff # the chip sets only
    uv run python tools/add_chips.py be_wal_2022 --report       # the bucket plan again

The steps, each recorded in ``work/add_chips/<id>/state.json`` so a rerun resumes:

1. ``snapshot``: check that the staged chips parquet and ``items.parquet`` are the
   bucket's and that ``catalog/<source>/<id>/`` is published, then save both files and
   the staged ``collection.json`` to ``published/``;
2. ``chips``: ftwd's chips stage (and splits, when the recipe has them), as a build runs it (crop stats, admin names, label
   extent, field embeddings kept when current), into the staged chips parquet;
3. ``diff``: ``added.txt``, ``dropped.txt`` and ``dropped.csv`` (for
   ``chips_table.py --drop-chips``), and the kept chips' published geometry put back in
   the chips parquet; with neither added nor dropped chips, the published chips parquet
   is put back and the dataset is done;
4. ``build``: ftwd ``--from masks --through download_images --chip-ids added.txt``:
   masks, field outlines, items and all imagery of the added chips only. Image selection
   drops an added chip no mosaic covers (ftwd PR 179); the lists are redone from the chips
   parquet, and those chips listed in ``no_imagery.txt``;
5. ``merge``: the staged sub-catalogs of the squares that gain or lose chips, the
   collection's square links and imagery item assets, ``items.parquet`` (the
   published rows less the dropped chips, plus the added chips' items), and the
   temporal extent recomputed from the fields and the merged items;
6. ``docs``: ftwd's docs stage over the merged collection (tiles, styles, README, AGENTS),
   twice as a build runs it: the second run documents the tiles and styles the first
   registered;
7. ``catalogize``: ``catalogize.py <id> --carry-items published/items.parquet``;
8. ``report``: ``report.json`` and ``bucket_plan.tsv``, the keys the upload adds and
   overwrites and the keys ``prune_bucket.py --partial`` deletes once it is live.

Nothing is uploaded or deleted. Then, with the maintainer's say-so, as after a build:
``catalogize.py --root``, the gates listed in ``report.json``, ``upload_data.py --only
<id>``, ``publish.py``, ``add_chips.py <id> --check-live`` (the gates over the published
item JSON),
``chips_table.py --staged <id> --drop-chips work/add_chips/dropped.csv`` (every
dataset's ``dropped.csv`` concatenated), and ``prune_bucket.py <id> --partial``.
``--redo-docs`` regenerates the docs and catalogizes again, keeping the PMTiles as they are;
once the update is cleaned up it carries the staged items.parquet, which must be the
bucket's.

Once the update is published, delete ``work/add_chips/<id>/`` and ``staging/<id>/chips/``
together, as after any publish: while the work folder holds ``published/items.parquet``,
``catalogize.py <id>`` refuses to run without ``--carry-items``, and with the added chips
alone left in ``staging/<id>/chips/`` a plain ``catalogize.py <id>`` would rebuild
``items.parquet`` from them alone.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

import pyarrow as pa
import pyarrow.parquet as pq
from pystac.utils import datetime_to_str

sys.path.insert(0, str(Path(__file__).resolve().parent))

from catalogize import ADD_CHIPS_WORK, catalogize, rebuild_items  # noqa: E402
from common import (  # noqa: E402
    CATALOG,
    ROOT,
    STAGING,
    dataset_relpath,
    is_background,
    load_manifest,
    read_json,
    write_json,
)
from ftw_dataset_tools.api.masks import get_mgrs_square  # noqa: E402

STEPS = ("snapshot", "chips", "diff", "build", "merge", "docs", "catalogize", "report")
#: The staged files a published dataset's staging must hold (besides its fields).
SNAPSHOT = ("{id}_chips.parquet", "items.parquet", "collection.json")


class AddChipsError(Exception):
    """A dataset cannot be updated in place; the message says why."""


# --- the chip sets ----------------------------------------------------------------


def label_extents(path: Path) -> set[str]:
    """The label extents a chips parquet was built with, by sha256; empty when it has none."""
    if "label_extent_sha256" not in pq.read_schema(path).names:
        return set()
    column = pq.read_table(path, columns=["label_extent_sha256"]).column(0)
    return {str(v) for v in column.unique().to_pylist() if v is not None}


def chip_ids(path: Path) -> list[str]:
    """The ``id`` column of a chips parquet, in file order."""
    return [str(v) for v in pq.read_table(path, columns=["id"]).column("id").to_pylist()]


def chip_sets(published: list[str], new: list[str]) -> tuple[list[str], list[str]]:
    """``(added, dropped)``: the new file's ids not published, the published ids not in it."""
    old, now = set(published), set(new)
    return sorted(now - old), sorted(old - now)


def write_lists(work: Path, dataset_id: str, added: list[str], dropped: list[str]) -> None:
    """``added.txt``, ``dropped.txt`` (one id per line) and ``dropped.csv`` (dataset, id)."""
    (work / "added.txt").write_text("".join(f"{c}\n" for c in added))
    (work / "dropped.txt").write_text("".join(f"{c}\n" for c in dropped))
    with (work / "dropped.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["dataset", "id"])
        writer.writerows([dataset_id, c] for c in dropped)


def chip_dir_name(chip: str, year: int | None) -> str:
    """The chip's directory and item id, as ftwd names them (``<id>_<year>``)."""
    return f"{chip}_{year}" if year is not None else chip


# --- the staged sub-catalogs and collection ---------------------------------------


def _item_link(name: str) -> dict:
    return {
        "rel": "item",
        "href": f"./{name}/{name}.json",
        "type": "application/geo+json",
        "title": name,
    }


def _link_dir(link: dict) -> str:
    return PurePosixPath(link.get("href", "")).parent.name


def square_catalog(base: dict, names: list[str]) -> dict:
    """``base`` (a published or freshly built sub-catalog) listing exactly the chips ``names``.

    Chip links follow ``names`` (the chips parquet's order, as ftwd lists them); a kept
    chip's imagery child links stay, after the chip links, and catalogize recomputes the
    added chips' ones from staging. Every other link keeps its place.
    """
    links = base.get("links") or []
    items = [i for i, link in enumerate(links) if link.get("rel") == "item"]
    if not items:
        before, after = [link for link in links if link.get("rel") == "root"], [
            link for link in links if link.get("rel") != "root"
        ]
    else:
        before, after = links[: items[0]], [l for l in links[items[0]:] if l.get("rel") != "item"]
    keep = set(names)
    children = [
        link
        for link in links
        if link.get("rel") == "item"
        and PurePosixPath(link.get("href", "")).stem != _link_dir(link)
        and _link_dir(link) in keep
    ]
    return {**base, "links": before + [_item_link(n) for n in names] + children + after}


def squares_of(chips: list[str], year: int | None) -> dict[str, list[str]]:
    """``{square: chip directory names}`` of the chips parquet ids ``chips``, in their order."""
    out: dict[str, list[str]] = {}
    for chip in chips:
        out.setdefault(get_mgrs_square(chip), []).append(chip_dir_name(chip, year))
    return out


def collection_with_squares(doc: dict, squares: list[str]) -> dict:
    """``doc`` with one ``child`` link per square, in place of its square links."""
    links = doc.get("links") or []
    is_square = [link.get("rel") == "child" and _is_square_href(link.get("href", "")) for link in links]
    first = is_square.index(True) if any(is_square) else len(links)
    kept = [link for link, square in zip(links, is_square, strict=True) if not square]
    new = [
        {
            "rel": "child",
            "href": f"./chips/{square}/catalog.json",
            "type": "application/json",
            "title": square,
        }
        for square in squares
    ]
    at = sum(1 for flag in is_square[:first] if not flag)
    return {**doc, "links": kept[:at] + new + kept[at:]}


def _is_square_href(href: str) -> bool:
    """Whether a collection link points at a ``chips/<square>/catalog.json`` sub-catalog."""
    parts = PurePosixPath(href).parts
    return len(parts) == 3 and parts[0] == "chips" and parts[2] == "catalog.json"


def merged_item_assets(new: dict, published: dict) -> dict:
    """The collection's ``item_assets``: the new build's, plus any only the published one has.

    The build declares the imagery its own chips hold; the kept chips may hold more.
    """
    assets = dict(new.get("item_assets") or {})
    for key, value in (published.get("item_assets") or {}).items():
        assets.setdefault(key, value)
    return assets


def fields_extent(fields: Path, year: int | None) -> tuple[datetime, datetime]:
    """The extent ftwd's stac stage starts from: the fields' dates, else the build's year."""
    from ftw_dataset_tools.api import stac

    column = stac.detect_datetime_column(fields)
    if column and year is not None and stac.get_year_from_datetime_column(fields, column) is None:
        column = None
    if column:
        return stac.get_temporal_extent_from_data(fields, column)
    if year is None:
        raise AddChipsError(f"{fields}: no dates and no recipe year to date the collection by")
    return stac.get_temporal_extent_from_year(year)


def items_interval(items: Path, chip_items: set[str], base: tuple[datetime, datetime]) -> list[list[str]]:
    """The collection's temporal extent as ftwd sets it: ``base`` widened to every chip item.

    ``chip_items`` are the chip item ids (not their imagery child items); each spans its
    ``start_datetime``-``end_datetime``, else its ``datetime``. Recomputed from the merged
    ``items.parquet``, so chips the update drops no longer widen it.
    """
    import duckdb

    cols = {r[0] for r in duckdb.sql(f"DESCRIBE SELECT * FROM read_parquet('{items}')").fetchall()}

    def col(name: str) -> str:
        return f'"{name}"' if name in cols else "NULL"

    rows = duckdb.sql(
        f"SELECT id, coalesce({col('start_datetime')}, {col('datetime')}), "
        f"coalesce({col('end_datetime')}, {col('datetime')}) FROM read_parquet('{items}')").fetchall()
    windows = [base] + [(_utc(a), _utc(b)) for i, a, b in rows if i in chip_items and a and b]
    start = min(w[0] for w in windows)
    end = max(w[1] for w in windows)
    return [[datetime_to_str(start.astimezone(UTC)), datetime_to_str(end.astimezone(UTC))]]


def _utc(value) -> datetime:
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return value if value.tzinfo else value.replace(tzinfo=UTC)


def keep_published_geometry(new: Path, published: Path) -> int:
    """Put the published ``geometry`` and ``bbox`` back on the chips both files hold.

    A kept chip keeps its published item, masks and imagery, so its row keeps the
    published footprint too; only the added chips have the new grid's. Returns the rows
    whose geometry was replaced.
    """
    table = pq.read_table(new)
    published_names = set(pq.read_schema(published).names)
    names = [c for c in ("geometry", "bbox") if c in table.schema.names and c in published_names]
    old = pq.read_table(published, columns=["id", *names])
    at = {str(chip): i for i, chip in enumerate(old.column("id").to_pylist())}
    ids = [str(v) for v in table.column("id").to_pylist()]
    for name in names:
        values = table.column(name).to_pylist()
        before = old.column(name).to_pylist()
        merged = [before[at[chip]] if chip in at else value for chip, value in zip(ids, values, strict=True)]
        index = table.schema.get_field_index(name)
        table = table.set_column(index, table.schema.field(name), pa.array(merged, type=table.schema.field(name).type))
    tmp = new.with_name(new.name + ".tmp")
    pq.write_table(table, tmp, compression="zstd")  # as ftwd writes it
    tmp.replace(new)
    return sum(chip in at for chip in ids)


# --- the steps ---------------------------------------------------------------------


class Update:
    """One dataset's partial update: its paths, state and steps."""

    def __init__(self, dataset_id: str, *, staging: Path = STAGING, catalog: Path = CATALOG,
                 work: Path = ADD_CHIPS_WORK) -> None:
        if is_background(dataset_id):  # its chips are the frozen selection, not a field build's
            raise AddChipsError(f"{dataset_id}: a background collection; rebuild it from its selection")
        self.id = dataset_id
        self.staged = staging / dataset_id
        self.catalog = catalog
        self.published_dir = catalog / dataset_relpath(dataset_id, catalog=catalog)
        self.work = work / dataset_id
        self.saved = self.work / "published"
        self.state_path = self.work / "state.json"
        self.state = read_json(self.state_path) if self.state_path.is_file() else {"done": []}

    @property
    def chips_parquet(self) -> Path:
        return self.staged / f"{self.id}_chips.parquet"

    @property
    def year(self) -> int | None:
        return self.recipe().get("year")

    def done(self, step: str) -> bool:
        return step in self.state["done"]

    def mark(self, step: str, **facts) -> None:
        self.state["done"] = [s for s in (*STEPS, "live", "redo_docs") if s in {*self.state["done"], step}]
        self.state.update(facts)
        self.work.mkdir(parents=True, exist_ok=True)
        write_json(self.state_path, self.state)

    def lines(self, name: str) -> list[str]:
        return [line for line in (self.work / name).read_text().splitlines() if line]

    # 1
    def snapshot(self, remote: dict | None) -> None:
        missing = [n.format(id=self.id) for n in SNAPSHOT if not (self.staged / n.format(id=self.id)).is_file()]
        if missing:
            raise AddChipsError(f"staging/{self.id}/ has no {', '.join(missing)}; stage the published files first")
        if (self.staged / "chips").exists():
            raise AddChipsError(f"staging/{self.id}/chips/ exists: an earlier build's chip directories, "
                                "not the published dataset's top-level files")
        if remote is not None:
            problems = published_problems(self.id, self.staged, remote)
            if problems:
                raise AddChipsError(f"{self.id}: {'; '.join(problems)}")
        self.saved.mkdir(parents=True, exist_ok=True)
        for name in SNAPSHOT:
            shutil.copy2(self.staged / name.format(id=self.id), self.saved / name.format(id=self.id))
        self.mark("snapshot", verified=remote is not None)

    def recipe(self) -> dict:
        import yaml

        return yaml.safe_load((ROOT / "datasets" / f"{self.id}.yaml").read_text())

    # 2
    def chips(self, run) -> None:
        stages = self.recipe().get("stages") or {}
        if float((stages.get("scale") or {}).get("percent", 100)) < 100:
            raise AddChipsError(f"{self.id}: stages.scale keeps part of the chips; rebuild it instead")
        # Through splits: a recipe with stages.splits (wri_trazo_ml, predefined) gets its
        # split column back, as a build writes it; without one the stage is skipped.
        run(self.id, "--from", "chips", "--through", "splits")
        self.mark("chips")

    # 3
    def diff(self) -> None:
        if label_extents(self.saved / f"{self.id}_chips.parquet") != label_extents(self.chips_parquet):
            raise AddChipsError(f"{self.id}: its label extent changed, so the masks of the chips it keeps "
                                "change too; rebuild it instead")
        was = bool(json.loads((self.saved / "collection.json").read_text()).get("ftw:presence_only"))
        now = bool((self.recipe()["stages"].get("masks") or {}).get("presence_only"))
        if was != now:
            raise AddChipsError(f"{self.id}: presence_only changed from {was} to {now}, so the masks of the "
                                "chips it keeps change too; rebuild it instead")
        published = chip_ids(self.saved / f"{self.id}_chips.parquet")
        added, dropped = chip_sets(published, chip_ids(self.chips_parquet))
        write_lists(self.work, self.id, added, dropped)
        kept = 0
        if not added and not dropped:
            shutil.copy2(self.saved / f"{self.id}_chips.parquet", self.chips_parquet)
        else:
            kept = keep_published_geometry(self.chips_parquet, self.saved / f"{self.id}_chips.parquet")
        self.mark("diff", published=len(published), added=len(added), dropped=len(dropped),
                  unchanged=not added and not dropped, kept_geometry=kept)

    # 4
    def build(self, run) -> None:
        if self.state["added"]:
            run(self.id, "--from", "masks", "--through", "download_images",
                "--chip-ids", str(self.work / "added.txt"))
        self.mark("build", **self.recount())

    def recount(self) -> dict:
        """Redo the chip sets from the chips parquet as the build left it.

        Image selection drops a chip that no mosaic covers from the chips parquet (ftwd
        PR 179), so the lists and counts follow what the dataset now holds; the added
        chips it dropped are listed in ``no_imagery.txt``.
        """
        listed = self.work / "no_imagery.txt"
        before = set(self.lines("added.txt")) | (set(self.lines("no_imagery.txt")) if listed.is_file() else set())
        added, dropped = chip_sets(chip_ids(self.saved / f"{self.id}_chips.parquet"), chip_ids(self.chips_parquet))
        gone = sorted(before - set(added))
        listed.write_text("".join(f"{c}\n" for c in gone))  # first, so a rerun still knows them
        write_lists(self.work, self.id, added, dropped)
        facts = {"added": len(added), "dropped": len(dropped), "dropped_no_imagery": len(gone)}
        if not added and not dropped:
            # Every added chip lacked imagery: the dataset stays as published.
            shutil.copy2(self.saved / f"{self.id}_chips.parquet", self.chips_parquet)
            facts["unchanged"] = True
        return facts

    # 5
    def merge(self) -> None:
        by_square = squares_of(chip_ids(self.chips_parquet), self.year)
        extra = self.lines("no_imagery.txt") if (self.work / "no_imagery.txt").is_file() else []
        touched = {get_mgrs_square(c) for c in self.lines("added.txt") + self.lines("dropped.txt") + extra}
        for square in sorted(touched):
            self.write_square(square, by_square.get(square, []))
        self.write_collection(sorted(by_square))
        rebuild_items(self.id, staging=self.staged.parent, catalog=self.catalog,
                      carry=self.saved / "items.parquet")
        self.write_extent()
        self.mark("merge", squares=len(by_square), touched_squares=sorted(touched))

    def write_square(self, square: str, names: list[str]) -> None:
        staged = self.staged / "chips" / square / "catalog.json"
        if not names:
            staged.unlink(missing_ok=True)
            return
        committed = self.published_dir / "chips" / square / "catalog.json"
        base = read_json(committed if committed.is_file() else staged)
        staged.parent.mkdir(parents=True, exist_ok=True)
        write_json(staged, square_catalog(base, names))

    def write_collection(self, squares: list[str]) -> None:
        path = self.staged / "collection.json"
        published = read_json(self.saved / "collection.json")
        doc = collection_with_squares(read_json(path), squares)
        doc["item_assets"] = merged_item_assets(doc, published)
        chips = (doc.get("assets") or {}).get("chips")
        if chips is not None and "table:row_count" in chips:
            # catalogize re-reads the file's size, not its rows, and the build may drop chips.
            chips["table:row_count"] = pq.ParquetFile(self.chips_parquet).metadata.num_rows
        write_json(path, doc)

    def write_extent(self) -> None:
        """The collection's temporal extent, from the fields and the merged items.parquet."""
        path = self.staged / "collection.json"
        doc = read_json(path)
        names = {chip_dir_name(c, self.year) for c in chip_ids(self.chips_parquet)}
        base = fields_extent(self.staged / f"{self.id}_fields.parquet", self.year)
        doc.setdefault("extent", {}).setdefault("temporal", {})["interval"] = items_interval(
            self.staged / "items.parquet", names, base)
        write_json(path, doc)

    # 6
    def docs(self, run) -> None:
        # Twice, as a build runs it (metadata pass, then imagery pass): the first run
        # registers the tiles and styles on the collection, and only the second documents them.
        run(self.id, "--only", "docs")
        run(self.id, "--only", "docs")
        self.write_collection(sorted(squares_of(chip_ids(self.chips_parquet), self.year)))
        self.write_extent()
        self.mark("docs")

    def redo_docs(self, run, remote: dict | None) -> None:
        """Regenerate the docs and catalogize again, also after the work folder is cleaned up.

        The carry is the saved published items.parquet while the update is open; once it
        is published and cleaned up, the staged items.parquet, which must be the bucket's
        (the merged one). The PMTiles are put back as they were, so the docs change only
        the documents. One docs run: the staged collection already registers the tiles and
        styles.
        """
        carry = self.saved / "items.parquet"
        if carry.is_file() and not self.done("docs"):
            raise AddChipsError(f"{self.id}: the update is open and not past its docs step; run it first")
        if not carry.is_file():
            if remote is None:
                raise AddChipsError(f"{self.id}: --redo-docs on a cleaned-up update needs the bucket listing")
            problems = [p for p in published_problems(self.id, self.staged, remote, catalog=False)]
            if problems:
                raise AddChipsError(f"{self.id}: {'; '.join(problems)}")
            carry = self.work / "carry_items.parquet"
            self.work.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.staged / "items.parquet", carry)
        kept = {}
        for path in (self.staged / "chips.pmtiles", self.staged / "fields.pmtiles"):
            keep = path.with_name(path.name + ".keep")
            if path.is_file() and not keep.is_file():  # a .keep left by a killed run is the original
                os.replace(path, keep)
            if keep.is_file():
                kept[path] = keep
        try:
            run(self.id, "--only", "docs")
        finally:
            for path, keep in kept.items():
                os.replace(keep, path)
        if self.saved.is_dir():
            self.write_collection(sorted(squares_of(chip_ids(self.chips_parquet), self.year)))
        self.write_extent()
        catalogize(self.id, manifest=load_manifest(), staging=self.staged.parent, catalog=self.catalog,
                   carry=carry)
        if carry.name == "carry_items.parquet":
            carry.unlink()
        self.state["done"] = [s for s in self.state["done"] if s != "report"]
        self.mark("redo_docs")

    # 7
    def catalogize(self) -> None:
        catalogize(self.id, manifest=load_manifest(), staging=self.staged.parent, catalog=self.catalog,
                   carry=self.saved / "items.parquet")
        self.mark("catalogize")

    # 8
    def report(self, remote: dict | None, config: dict | None) -> dict:
        report = {
            "dataset": self.id,
            **{k: self.state.get(k) for k in ("published", "added", "dropped", "dropped_no_imagery", "unchanged",
                                             "squares", "touched_squares")},
            "kept_rows_changed": kept_rows_changed(self.saved / f"{self.id}_chips.parquet",
                                                   self.chips_parquet),
            "gates": {
                "now": [
                    f"CI_LIGHT=1 BDC_SCOPE_DATASETS={self.id} uv run python tests/test_stac_valid.py",
                    *(f"CI_LIGHT=1 BDC_STAGING_DIR=/nonexistent BDC_SCOPE_DATASETS={self.id} "
                      f"uv run python tests/{gate}" for gate in ("test_links.py", "test_conformance.py")),
                ],
                "after_upload": f"uv run python tools/add_chips.py {self.id} --check-live",
            },
        }
        if remote is not None and config is not None and not self.state.get("unchanged"):
            plan = bucket_plan(self, remote, config)
            with (self.work / "bucket_plan.tsv").open("w") as f:
                f.write("action\tkey\tbytes\n")
                f.writelines(f"{a}\t{k}\t{b}\n" for a, k, b in plan)
            report["bucket"] = plan_summary(plan)
        write_json(self.work / "report.json", report)
        self.mark("report")
        return report


def published_problems(dataset_id: str, staged: Path, remote: dict, *, catalog: bool = True) -> list[str]:
    """Why ``staged``'s top-level files (and, with ``catalog``, ``catalog/``) are not what the bucket publishes."""
    from prune_bucket import catalog_unpublished
    from publish import Upload, collect_uploads, is_unchanged, load_config, split_s3_uri

    config = load_config()
    _, prefix = split_s3_uri(config["write_prefix"])
    rel = dataset_relpath(dataset_id)
    under = f"{prefix}/{rel}/"
    problems = []
    for name in (f"{dataset_id}_chips.parquet", "items.parquet"):
        if not is_unchanged(Upload(staged / name, under + name, ""), remote):
            problems.append(f"staging/{dataset_id}/{name} is not the bucket's")
    unpublished = catalog and catalog_unpublished(CATALOG / rel, under, remote,
                                                  collect_uploads(config, ROOT, only={dataset_id}), rel)
    if unpublished:
        problems.append(unpublished)
    return problems


def kept_rows_changed(published: Path, new: Path) -> dict[str, int]:
    """Per column, how many chips both files hold differ in it (geometry compared as WKB).

    A full rebuild would publish the new values on those chips' items too; the update
    keeps their published items, so anything here is a difference to look at.
    """
    import duckdb

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    old_cols = {r[0]: r[1] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{published}')").fetchall()}
    new_cols = {r[0]: r[1] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{new}')").fetchall()}
    changed = {}
    for col in sorted(set(old_cols) & set(new_cols) - {"id"}):
        expr = (lambda t: f"ST_AsWKB({t}.\"{col}\")") if old_cols[col].startswith("GEOMETRY") else (
            lambda t: f"{t}.\"{col}\"")
        (n,) = con.execute(
            f"SELECT count(*) FROM read_parquet('{published}') o JOIN read_parquet('{new}') n USING (id) "
            f"WHERE {expr('o')} IS DISTINCT FROM {expr('n')}").fetchone()
        if n:
            changed[col] = n
    for col in sorted(set(old_cols) ^ set(new_cols)):
        changed[col] = -1  # in one file only
    return changed


def bucket_plan(update: Update, remote: dict, config: dict) -> list[tuple[str, str, int]]:
    """``(action, key, bytes)``: add, overwrite or delete, for every key the update touches."""
    from publish import collect_uploads, is_unchanged, split_s3_uri
    from upload_data import collect_data_uploads

    _, prefix = split_s3_uri(config["write_prefix"])
    under = f"{prefix}/{dataset_relpath(update.id)}/"
    plan = []
    uploads = collect_data_uploads(config, ROOT, only={update.id}) + [
        u for u in collect_uploads(config, ROOT, only={update.id}) if u.key.startswith(under)]
    for upload in uploads:
        if upload.key not in remote:
            plan.append(("add", upload.key, upload.local.stat().st_size))
        elif not is_unchanged(upload, remote):
            plan.append(("overwrite", upload.key, upload.local.stat().st_size))
    plan += [("delete", key, remote[key][0]) for key in sorted(dropped_keys(update, remote, under))]
    return plan


def dropped_keys(update: Update, remote: dict, under: str) -> set[str]:
    """The bucket keys of the dropped chips and of the squares left with no chip."""
    dirs = {f"chips/{get_mgrs_square(c)}/{chip_dir_name(c, update.year)}/" for c in update.lines("dropped.txt")}
    linked = {PurePosixPath(p).parent.name for p in update.published_dir.glob("chips/*/catalog.json")}
    keys = set()
    for key in remote:
        if not key.startswith(under):
            continue
        rel = key[len(under):]
        parts = PurePosixPath(rel).parts
        if any(rel.startswith(d) for d in dirs if len(parts) == 4):
            keys.add(key)
        elif len(parts) == 3 and parts[0] == "chips" and parts[1] not in linked:
            keys.add(key)
    return keys


def plan_summary(plan: list[tuple[str, str, int]]) -> dict:
    """Counts and bytes per action, and the top-level (non-chip) keys by name."""
    out: dict = {}
    for action, key, size in plan:
        entry = out.setdefault(action, {"keys": 0, "bytes": 0, "top_level": []})
        entry["keys"] += 1
        entry["bytes"] += size
        if "/chips/" not in key:
            entry["top_level"].append(key.rsplit("/", 1)[-1])
    return out


#: The gates for one dataset, and how each runs (see check_live and the README).
GATES = ("test_links.py", "test_stac_valid.py", "test_conformance.py")


def gate_env(dataset_id: str, staging: Path | None) -> dict[str, str]:
    """The environment a gate runs one dataset in, its item JSON overlaid from ``staging``.

    ``staging`` None is CI mode (no overlay), which a partial update's staging needs for
    the links and conformance gates (only the added chips' item JSON are there); after
    the upload it is the item JSON fetched back from the bucket, so every published item
    is validated. ``CI_LIGHT`` skips data hrefs, which the fetch doesn't download.
    """
    import os

    env = {**os.environ, "BDC_SCOPE_DATASETS": dataset_id, "CI_LIGHT": "1"}
    env["BDC_STAGING_DIR"] = str(staging) if staging is not None else "/nonexistent"
    return env


def check_live(update: "Update") -> dict[str, bool]:
    """After the upload: fetch the dataset's published item JSON and run the gates over it.

    Only the item JSON is fetched (the gates read nothing else), and not that of the
    dropped chips, which stay in the bucket, unlinked, until ``prune_bucket.py --partial``.
    """
    from concurrent.futures import ThreadPoolExecutor

    from backfill import FETCH_WORKERS, _client, _download, _listing

    live = update.work / "live"
    shutil.rmtree(live, ignore_errors=True)
    gone = {chip_dir_name(c, update.year) for c in update.lines("dropped.txt")}
    if (update.work / "no_imagery.txt").is_file():
        gone |= {chip_dir_name(c, update.year) for c in update.lines("no_imagery.txt")}
    client = _client()
    todo = [(remote, live / update.id / rel) for rel, remote in _listing(client, dataset_relpath(update.id)).items()
            if is_live_item(rel, gone)]
    with ThreadPoolExecutor(FETCH_WORKERS) as pool:
        list(pool.map(lambda pair: _download(client, *pair), todo))
    results = {}
    for gate in GATES:
        cmd = [sys.executable, str(ROOT / "tests" / gate)]
        print("$", " ".join(cmd), flush=True)
        results[gate] = subprocess.run(cmd, cwd=ROOT, env=gate_env(update.id, live)).returncode == 0
    shutil.rmtree(live)
    update.mark("live", live_gates=results)
    return results


def is_live_item(rel: str, gone: set[str]) -> bool:
    """Whether a dataset-relative key is the item JSON of a chip the update keeps."""
    parts = PurePosixPath(rel).parts
    return len(parts) == 4 and parts[0] == "chips" and rel.endswith(".json") and parts[2] not in gone


def run_build(dataset_id: str, *args: str) -> None:
    """``tools/build.py <id> <args>`` with this interpreter (its pin check applies)."""
    cmd = [sys.executable, str(ROOT / "tools" / "build.py"), dataset_id, *args]
    print("$", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


def _remote(dataset_ids: list[str], verify: bool) -> tuple[dict | None, dict | None]:
    if not verify:
        return None, None
    from publish import load_config, remote_index, split_s3_uri

    config = load_config()
    bucket, prefix = split_s3_uri(config["write_prefix"])
    return remote_index(bucket, prefix, config, only=set(dataset_ids)), config


def update_one(dataset_id: str, *, through: str, remote: dict | None, config: dict | None,
               report_only: bool, live: bool = False, redo_docs: bool = False) -> dict:
    update = Update(dataset_id)
    if live:
        return {"live_gates": check_live(update)}
    if redo_docs:
        update.redo_docs(run_build, remote)
        return update.state
    if report_only:
        if not update.done("diff"):
            raise AddChipsError(f"{dataset_id}: no chip sets yet; run through the diff step first")
        return update.report(remote, config)
    for step in STEPS[: STEPS.index(through) + 1]:
        if update.done(step) or (update.state.get("unchanged") and step not in ("report",)):
            continue
        print(f"{dataset_id}: {step}", flush=True)
        if step == "snapshot":
            update.snapshot(remote)
        elif step in ("chips", "build", "docs"):
            getattr(update, step)(run_build)
        elif step == "report":
            update.report(remote, config)
        else:
            getattr(update, step)()
    return update.state


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dataset_ids", nargs="+")
    parser.add_argument("--through", choices=STEPS, default=STEPS[-1], help="stop after this step")
    parser.add_argument("--report", action="store_true", help="only rewrite the report and bucket plan")
    parser.add_argument("--check-live", action="store_true",
                        help="after the upload: fetch the published item JSON and run the gates over it")
    parser.add_argument("--redo-docs", action="store_true",
                        help="regenerate the docs and catalogize again (also after the update is cleaned up)")
    parser.add_argument("--no-verify", action="store_true",
                        help="don't list the bucket: no published-file check, no bucket plan")
    args = parser.parse_args(argv)
    if sum((args.report, args.check_live, args.redo_docs)) > 1:
        parser.error("--report, --check-live and --redo-docs are separate runs; give one")
    remote, config = _remote(args.dataset_ids, not (args.no_verify or args.check_live))
    status = 0
    for dataset_id in args.dataset_ids:
        try:
            state = update_one(dataset_id, through=args.through, remote=remote, config=config,
                               report_only=args.report, live=args.check_live, redo_docs=args.redo_docs)
        except (AddChipsError, subprocess.CalledProcessError) as err:
            print(f"{dataset_id}: {err}", file=sys.stderr)
            status = 1
            continue
        print(json.dumps({"dataset": dataset_id, **{k: v for k, v in state.items() if k != "done"}}))
        if args.check_live and not all(state["live_gates"].values()):
            print(f"{dataset_id}: a gate failed over the published items", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    raise SystemExit(main())
