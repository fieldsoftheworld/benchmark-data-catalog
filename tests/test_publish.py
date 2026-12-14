#!/usr/bin/env python3
"""The publish contract: only the published directory is ever uploaded.

This is the gate that turns the three-file-category model into an enforced
property. It builds a temp tree holding all three categories, asks the
publisher what it would upload, and asserts set equality — so a leak fails and
a missing file fails too.

No network, no AWS, no credentials.

Run: python3 tests/test_publish.py
"""
import argparse
import hashlib
import importlib.util
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from publish import (  # noqa: E402
    Upload,
    aws_session,
    collect_uploads,
    content_type_for,
    is_unchanged,
    load_config,
    multipart_etag,
    s3_client,
    split_s3_uri,
    upload_all,
)

errors: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def write(path: Path, text: str = "x") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


# --- what gets uploaded, and what never does ---------------------------
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)

    # Category 1: tracked and published.
    write(root / "catalog/catalog.json")
    write(root / "catalog/README.md")
    write(root / "catalog/AGENTS.md")
    write(root / "catalog/g/roads/collection.json")
    write(root / "catalog/g/roads/thumbnail.png")
    write(root / "catalog/g/roads/styles/default.json")
    write(root / "catalog/_assets/logo.svg")
    write(root / "catalog/g/roads/chips/32UNA/catalog.json")
    write(root / "catalog/g/roads/chips/32UNA/ftw-1/ftw-1.json")

    # Category 2: tracked, never published.
    write(root / "tools/publish.py")
    write(root / "tests/test_publish.py")
    write(root / "docs/conformance.md")
    write(root / "README.md")
    write(root / "AGENTS.md")
    write(root / "CLAUDE.md")
    write(root / "catalog.publish.yaml")
    write(root / ".github/workflows/ci.yml")

    # Dotfiles inside the published directory are tracked but not uploaded.
    write(root / "catalog/_assets/.gitkeep", "")
    write(root / "catalog/.portolan/state.json")

    config = {
        "write_prefix": "s3://a-bucket/a/prefix",
        "public_base": "https://data.example.org/a/prefix",
        "publish_dir": "catalog",
    }
    uploads = collect_uploads(config, root)
    keys = {u.key for u in uploads}

    expected = {
        "a/prefix/catalog.json",
        "a/prefix/README.md",
        "a/prefix/AGENTS.md",
        "a/prefix/g/roads/collection.json",
        "a/prefix/g/roads/thumbnail.png",
        "a/prefix/g/roads/styles/default.json",
        "a/prefix/_assets/logo.svg",
        "a/prefix/g/roads/chips/32UNA/catalog.json",
        "a/prefix/g/roads/chips/32UNA/ftw-1/ftw-1.json",
    }
    check(keys == expected, f"upload set wrong.\n  extra:   {keys - expected}"
                            f"\n  missing: {expected - keys}")

    # collect_uploads passes rel through to content_type_for, so an item
    # JSON gets geo+json and its square's catalog.json stays plain json.
    types = {u.key: u.content_type for u in uploads}
    check(
        types["a/prefix/g/roads/chips/32UNA/ftw-1/ftw-1.json"]
        == "application/geo+json",
        "collect_uploads gives an item JSON geo+json via rel",
    )
    check(
        types["a/prefix/g/roads/chips/32UNA/catalog.json"] == "application/json",
        "collect_uploads leaves a square's catalog.json as plain json",
    )

    # The bare-prefix case: no prefix at all.
    flat = dict(config, write_prefix="s3://a-bucket")
    check(
        {u.key for u in collect_uploads(flat, root)}
        == {k.removeprefix("a/prefix/") for k in expected},
        "keys are wrong when write_prefix names no prefix",
    )

# --- split_s3_uri ------------------------------------------------------
check(split_s3_uri("s3://b/a/c") == ("b", "a/c"), "plain uri")
check(split_s3_uri("s3://b/a/c/") == ("b", "a/c"), "trailing slash")
check(split_s3_uri("s3://b") == ("b", ""), "bare bucket")
check(split_s3_uri("s3://b/") == ("b", ""), "bare bucket, trailing slash")

# --- content types -----------------------------------------------------
check(content_type_for(Path("a/catalog.json")) == "application/json",
      "plain json")
check(
    content_type_for(Path("a/styles/default.json"))
    == "application/vnd.mapbox.style+json",
    "json under styles/ is a MapLibre style",
)
check(
    content_type_for(Path("a/roads.style.json"))
    == "application/vnd.mapbox.style+json",
    "*.style.json is a MapLibre style",
)
check(
    content_type_for(Path("a/d.parquet")) == "application/vnd.apache.parquet",
    "parquet",
)
check(content_type_for(Path("a/x.unknown")) == "application/octet-stream",
      "unknown suffix falls back")
check(
    content_type_for(Path("a/d.tif"))
    == "image/tiff; application=geotiff; profile=cloud-optimized",
    "a .tif is a cloud-optimized GeoTIFF",
)
check(
    content_type_for(Path("a/d.tiff"))
    == "image/tiff; application=geotiff; profile=cloud-optimized",
    "a .tiff is a cloud-optimized GeoTIFF",
)

# --- content_type_for: item JSON, positional on rel ---------------------
check(
    content_type_for(
        Path("x.json"), rel=Path("lu/chips/32UNA/ftw-1/ftw-1.json")
    )
    == "application/geo+json",
    "an item JSON two levels below the square is geo+json",
)
check(
    content_type_for(
        Path("c.json"),
        rel=Path("lu/chips/32UNA/ftw-1/ftw-1_s2_2023-07/ftw-1_s2_2023-07.json"),
    )
    == "application/geo+json",
    "an item JSON nested deeper below the square is geo+json too",
)
check(
    content_type_for(Path("x.json"), rel=Path("lu/chips/32UNA/catalog.json"))
    == "application/json",
    "a square's catalog.json is plain json, not an item",
)
check(
    content_type_for(Path("x.json"), rel=Path("lu/styles/split.json"))
    == "application/vnd.mapbox.style+json",
    "the styles/ rule still applies when rel is passed",
)
check(
    content_type_for(Path("a/styles/default.json"))
    == "application/vnd.mapbox.style+json",
    "the styles/ rule still applies with no rel at all",
)
check(
    content_type_for(Path("x.json"), rel=Path("lu/collection.json"))
    == "application/json",
    "no chips segment at all is plain json",
)

# --- change detection --------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    local = write(Path(tmp) / "f.json", "hello")
    digest = hashlib.md5(b"hello").hexdigest()  # noqa: S324
    upload = Upload(local, "k", "application/json")

    check(is_unchanged(upload, {"k": (5, digest)}), "identical bytes")
    check(is_unchanged(upload, {"k": (5, f'"{digest}"')}), "quoted etag")
    check(not is_unchanged(upload, {}), "absent key")
    check(not is_unchanged(upload, {"other": (5, digest)}), "key mismatch")
    check(not is_unchanged(upload, {"k": (5, "0" * 32)}), "etag differs")
    check(not is_unchanged(upload, {"k": (9, digest)}), "size differs")
    check(not is_unchanged(upload, {"k": (5, "abc-2")}), "an ETag of another form uploads")
    one_part = multipart_etag(local, 16 << 20)
    check(one_part.endswith("-1") and is_unchanged(upload, {"k": (5, one_part)}),
          "a one-part multipart ETag matches whatever its part size was")

# A multipart object of the same size is compared by its recomputed ETag, not its size:
# boto3 uploads everything over 8 MB in parts, so size alone skipped changed data files.
with tempfile.TemporaryDirectory() as tmp:
    big = Path(tmp) / "big.parquet"
    big.write_bytes(bytes(range(256)) * (20 * 4096))  # 20 MiB
    size = big.stat().st_size
    upload = Upload(big, "k", "application/vnd.apache.parquet")
    etag16 = multipart_etag(big, 16 << 20)
    etag8 = multipart_etag(big, 8 << 20)
    check(etag16.endswith("-2") and etag8.endswith("-3"), f"part counts: {etag16} {etag8}")
    check(is_unchanged(upload, {"k": (size, etag16)}), "same bytes in 16 MiB parts: skipped")
    check(is_unchanged(upload, {"k": (size, f'"{etag8}"')}), "same bytes in 8 MiB parts: skipped")

    big.write_bytes(b"\xff" + big.read_bytes()[1:])
    check(big.stat().st_size == size, "the edit keeps the size")
    check(not is_unchanged(upload, {"k": (size, etag16)}), "same size, other bytes: uploaded")
    check(not is_unchanged(upload, {"k": (size, etag8)}), "same size, other bytes (8 MiB): uploaded")
    check(not is_unchanged(upload, {"k": (size, "0" * 32 + "-5")}),
          "a part count no known part size gives: uploaded")

# --- the parallel upload pool ------------------------------------------
# A fake session stands in for boto3, so this stays offline and has no
# credentials. It records every call and fails one chosen key.
class FakeClient:
    def __init__(self, calls: list, fail_key: str | None) -> None:
        self.calls = calls
        self.fail_key = fail_key

    def upload_file(self, local, bucket, key, ExtraArgs, Config=None):
        if key == self.fail_key:
            raise RuntimeError("boom")
        self.calls.append((local, bucket, key, ExtraArgs["ContentType"]))


class FakeSession:
    def __init__(self, fail_key: str | None = None) -> None:
        self.calls: list = []
        self.clients = 0
        self.fail_key = fail_key
        self.client_kwargs: dict = {}

    def client(self, name, **kwargs):
        self.clients += 1
        self.client_kwargs = kwargs
        return FakeClient(self.calls, self.fail_key)


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    batch = [
        Upload(write(root / f"f{i}.json"), f"p/f{i}.json", "application/json")
        for i in range(50)
    ]

    session = FakeSession()
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        failed = upload_all(session, "a-bucket", batch)
    check(failed == [], "no failures")
    check(
        {c[2] for c in session.calls} == {u.key for u in batch},
        "every object is uploaded exactly once",
    )
    # Progress is batched, not one line per object.
    check(
        len(out.getvalue().splitlines()) < len(batch),
        "progress does not print one line per object",
    )
    check(
        {c[3] for c in session.calls} == {"application/json"},
        "the content type reaches upload_file",
    )
    check(
        {c[1] for c in session.calls} == {"a-bucket"},
        "the bucket reaches upload_file",
    )

    # One bad object names itself and does not stop the other uploads.
    session = FakeSession(fail_key="p/f7.json")
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        failed = upload_all(session, "a-bucket", batch)
    check(failed == ["p/f7.json"], f"the failed key is named, got {failed}")
    check(len(session.calls) == len(batch) - 1, "one failure stops nothing")
    check("p/f7.json" in err.getvalue(), "the failed key goes to stderr")

# --- the AWS session ---------------------------------------------------
# boto3 is not a dependency of this template, so this part is skipped when
# boto3 is absent. CI runs without it. A fixture AWS config keeps the check
# off the developer's own profiles.
if importlib.util.find_spec("boto3") is None:
    print("note: boto3 is not installed; skipping the aws_session checks")
else:
    with tempfile.TemporaryDirectory() as tmp:
        conf = write(
            Path(tmp) / "aws-config",
            "[default]\nregion = us-east-1\n\n"
            "[profile a-profile]\nregion = eu-west-1\n",
        )
        os.environ["AWS_CONFIG_FILE"] = str(conf)
        os.environ.pop("AWS_PROFILE", None)

        named = aws_session({"profile": "a-profile", "region": "us-west-2"})
        check(named.profile_name == "a-profile", "profile reaches the session")
        check(named.region_name == "us-west-2", "region reaches the session")

        inherited = aws_session({"profile": "a-profile"})
        check(
            inherited.region_name == "eu-west-1",
            "no region means the region of the profile",
        )

        bare = aws_session({})
        check(bare.profile_name == "default", "no profile means the default")

        empty = aws_session({"profile": "", "region": ""})
        check(empty.profile_name == "default", "an empty profile is no profile")

# --- endpoint support ------------------------------------------------------
cfg = load_config()
check(cfg.get("endpoint_url") == "https://data.source.coop", "endpoint_url is read from catalog.publish.yaml")
check(cfg.get("profile") == "source-coop", "profile is read from catalog.publish.yaml")
check(cfg.get("write_prefix") == "s3://ftw/benchmark-data", "write_prefix is read from catalog.publish.yaml")

# endpoint_url in the config is not enough on its own; it has to reach
# session.client(...). s3_client is the one place every client in this
# script is built, so cover it directly first.
with_endpoint = FakeSession()
s3_client(with_endpoint, endpoint_url="https://data.source.coop")
check(
    with_endpoint.client_kwargs.get("endpoint_url") == "https://data.source.coop",
    "s3_client passes endpoint_url to session.client when one is set",
)

without_endpoint = FakeSession()
s3_client(without_endpoint)
check(
    without_endpoint.client_kwargs.get("endpoint_url") is None,
    "s3_client passes no endpoint_url when none is configured",
)

# End to end: upload_all is the code path main() drives with the loaded
# config's endpoint_url (`upload_all(session, bucket, changed,
# config.get("endpoint_url"))`). Confirm it reaches session.client(...) from
# the actual value load_config() reads out of catalog.publish.yaml.
end_to_end_session = FakeSession()
one_upload = [Upload(Path("unused.json"), "k", "application/json")]
out, err = io.StringIO(), io.StringIO()
with redirect_stdout(out), redirect_stderr(err):
    upload_all(end_to_end_session, "a-bucket", one_upload, cfg["endpoint_url"])
check(
    end_to_end_session.client_kwargs.get("endpoint_url") == cfg["endpoint_url"],
    "upload_all passes the configured endpoint_url through to session.client",
)

# --- a collection is published only once its data is in the bucket ------------
from publish import pending_data  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    write(root / "catalog/aa/aa_2024/collection.json")
    write(root / "catalog/bb/bb_2024/collection.json")
    a = write(root / "staging/aa_2024/items.parquet", "aaaa")
    write(root / "staging/bb_2024/items.parquet", "bbbb")
    write(root / "staging/bb_2024/chips/x/c_q1_image_s2.tif", "tif")
    write(root / "staging/cc_2024/items.parquet", "not catalogued, not checked")
    cfg = {"write_prefix": "s3://bkt/pre", "public_base": "https://x", "publish_dir": "catalog",
           "data_dir": "staging"}
    a_md5 = hashlib.md5(a.read_bytes()).hexdigest()
    listing = {"pre/aa/aa_2024/items.parquet": (4, a_md5)}
    check(pending_data(cfg, listing, root) == {"bb_2024": 2}, "bb_2024's two files are pending")
    listing["pre/bb/bb_2024/items.parquet"] = (4, hashlib.md5(b"bbbb").hexdigest())
    listing["pre/bb/bb_2024/chips/x/c_q1_image_s2.tif"] = (3, hashlib.md5(b"tif").hexdigest())
    check(pending_data(cfg, listing, root) == {}, "everything uploaded: nothing pending")
    write(root / "catalog/dd/dd_2024/collection.json")  # no staging: must already be in the bucket
    check(pending_data(cfg, listing, root) == {"dd_2024": 1}, "no staging and no mirror: pending")
    listing["pre/dd/dd_2024/items.parquet"] = (1, "x")
    check(pending_data(cfg, listing, root) == {}, "staging pruned after upload: fine")

from publish import collections_to_check, split_pending  # noqa: E402


def uploaded(listing: dict, upload: Upload) -> None:
    """Put ``upload`` in the bucket listing, byte for byte."""
    data = upload.local.read_bytes()
    listing[upload.key] = (len(data), hashlib.md5(data).hexdigest())


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    cfg = {"write_prefix": "s3://bkt/pre", "public_base": "https://x", "publish_dir": "catalog",
           "data_dir": "staging"}

    def up(rel: str, body: str = "{}") -> Upload:
        return Upload(write(root / "catalog" / rel, body), f"pre/{rel}", "application/json")

    root_json = up("catalog.json")
    aa = up("aa/aa_2024/collection.json")
    bb_chip = up("bb/bb_2024/chips/x/c.json")
    asset = up("_assets/logo.json")
    uploads = [root_json, aa, bb_chip, asset]
    listing: dict = {}
    for u in uploads:
        uploaded(listing, u)
    check(collections_to_check(uploads, listing, cfg, root) == set(),
          "nothing differs from the bucket: no collections to check")
    write(root / "catalog/bb/bb_2024/chips/x/c.json", '{"new": 1}')
    write(root / "catalog/_assets/logo.json", '{"new": 1}')
    check(collections_to_check(uploads, listing, cfg, root) == {"bb_2024"},
          "the dataset folders (<source>/<id>/) that differ are checked")
    write(root / "catalog/catalog.json", '{"new": 1}')
    check(collections_to_check(uploads, listing, cfg, root) is None,
          "a changed root file checks every collection: root README tables come from staging")
    write(root / "catalog/catalog.json", "{}")
    readme = up("README.md", "# old")
    uploaded(listing, readme)
    write(root / "catalog/README.md", "# new row")
    check(collections_to_check([*uploads, readme], listing, cfg, root) is None,
          "a changed root README checks every collection too")

    # split_pending, the check main() runs: aa_2024 is rebuilding in staging while
    # bb_2024 (fully uploaded) is what this publish changes.
    write(root / "catalog/bb/bb_2024/collection.json")
    write(root / "catalog/catalog.json", "{}")
    write(root / "catalog/_assets/logo.json", "{}")
    bb_data = write(root / "staging/bb_2024/items.parquet", "bbbb")
    listing["pre/bb/bb_2024/items.parquet"] = (4, hashlib.md5(bb_data.read_bytes()).hexdigest())
    write(root / "staging/aa_2024/items.parquet", "rebuilt")
    blocking, other = split_pending(uploads, listing, cfg, root)
    check(blocking == {} and other == {"aa_2024": 1},
          f"aa_2024's rebuild does not block bb_2024's publish but is reported, got {blocking}, {other}")
    write(root / "catalog/catalog.json", '{"new": 2}')
    blocking, other = split_pending(uploads, listing, cfg, root)
    check(blocking == {"aa_2024": 1} and other == {},
          f"a root change publishes aa_2024's staged row, so it blocks, got {blocking}, {other}")
    write(root / "catalog/catalog.json", "{}")
    write(root / "catalog/aa/aa_2024/collection.json", '{"rebuilt": 1}')
    blocking, other = split_pending(uploads, listing, cfg, root)
    check(blocking == {"aa_2024": 1}, f"aa_2024's own catalog changes: it blocks, got {blocking}")

# --- --only narrows the walk, the listing and the data check ------------------
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    cfg = {"write_prefix": "s3://bkt/pre", "public_base": "https://x", "publish_dir": "catalog",
           "data_dir": "staging"}
    write(root / "catalog/catalog.json")
    write(root / "catalog/aa/aa_2024/collection.json")
    write(root / "catalog/aa/aa_2024/chips/x/catalog.json")
    write(root / "catalog/aa/catalog.json")
    write(root / "catalog/aa/README.md")
    write(root / "catalog/aa/aa_2023/collection.json")
    write(root / "catalog/bb/catalog.json")
    write(root / "catalog/bb/bb_2024/collection.json")
    write(root / "staging/bb_2024/items.parquet", "not uploaded")
    keys = {u.key for u in collect_uploads(cfg, root, only={"aa_2024"})}
    check(keys == {"pre/aa/aa_2024/collection.json", "pre/aa/aa_2024/chips/x/catalog.json",
                   "pre/aa/catalog.json", "pre/aa/README.md"},
          f"--only publishes that dataset's folder and its group's own files, no root file and "
          f"no sibling, got {sorted(keys)}")
    check(pending_data(cfg, {"pre/aa/aa_2024/items.parquet": (1, "x")}, root, only={"aa_2024"}) == {},
          "--only leaves other datasets' pending data out of the check")
    check(pending_data(cfg, {}, root, only={"bb_2024"}) == {"bb_2024": 1},
          "--only still blocks the named dataset until its data is uploaded")

# --- a new source group brings the root files; otherwise they stay out ------------
from publish import missing_data, new_groups, root_uploads  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    cfg = {"write_prefix": "s3://bkt/pre", "public_base": "https://x", "publish_dir": "catalog",
           "data_dir": "staging"}
    write(root / "catalog/catalog.json")
    write(root / "catalog/README.md")
    write(root / "catalog/aa/catalog.json")
    write(root / "catalog/aa/aa_2024/collection.json")
    check(new_groups({"aa_2024"}, {}, cfg, root) == {"aa"},
          "a group whose catalog.json the bucket lacks is new")
    check(new_groups({"aa_2024"}, {"pre/aa/catalog.json": (1, "x")}, cfg, root) == set(),
          "a group already in the bucket is not new, so the root files stay out")
    check({u.key for u in root_uploads(cfg, root)} == {"pre/catalog.json", "pre/README.md"},
          "root_uploads is exactly the files directly under publish_dir")
    from publish import collect_uploads, plan_root_files  # noqa: E402
    group_only = collect_uploads(cfg, root, only={"aa_2024"})
    planned, why = plan_root_files(group_only, {"aa_2024"}, {}, cfg, root)
    check("pre/catalog.json" in {u.key for u in planned} and why,
          "--only on a new group adds the root files")
    planned, why = plan_root_files(group_only, {"aa_2024"}, {"pre/aa/catalog.json": (1, "x")},
                                   cfg, root)
    check(planned == group_only and why is None,
          "--only on a group already in the bucket leaves the root files out")

    # --only chips: the all-chips collection's folder, and the root files when it is new
    write(root / "catalog/chips/collection.json")
    write(root / "catalog/chips/styles/split-admin2.json")
    chips_only = collect_uploads(cfg, root, only={"chips"})
    check({u.key for u in chips_only} == {"pre/chips/collection.json",
                                          "pre/chips/styles/split-admin2.json"},
          f"--only chips publishes catalog/chips/ alone: {sorted(u.key for u in chips_only)}")
    check("pre/chips/collection.json" not in {u.key for u in group_only},
          "--only a dataset leaves catalog/chips/ out")
    planned, why = plan_root_files(chips_only, {"chips"}, {}, cfg, root)
    check("pre/catalog.json" in {u.key for u in planned} and why and "chips" in why,
          "--only chips on a collection the bucket lacks adds the root files")
    planned, why = plan_root_files(chips_only, {"chips"}, {"pre/chips/collection.json": (1, "x")},
                                   cfg, root)
    check(planned == chips_only and why is None,
          "--only chips on a collection already in the bucket leaves the root files out")

# --- a collection is not published before its data is in the bucket --------------
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    cfg = {"write_prefix": "s3://bkt/pre", "public_base": "https://x", "publish_dir": "catalog",
           "data_dir": "staging"}
    collection = {"type": "Collection", "id": "aa_2024",
                  "assets": {"chips": {"href": "./aa_2024_chips.parquet"},
                             "thumbnail": {"href": "./thumbnail.webp"},
                             "license": {"href": "https://example.org/terms"}},
                  "links": [{"rel": "pmtiles", "href": "./chips.pmtiles"},
                            {"rel": "root", "href": "../../catalog.json"}]}
    coll = write(root / "catalog/aa/aa_2024/collection.json", json.dumps(collection))
    write(root / "catalog/aa/aa_2024/thumbnail.webp", "git owns it")
    up_coll = Upload(coll, "pre/aa/aa_2024/collection.json", "application/json")
    check(missing_data([up_coll], {}, cfg, root) == {"aa_2024": ["aa_2024_chips.parquet", "chips.pmtiles"]},
          f"data neither staged nor in the bucket is missing: {missing_data([up_coll], {}, cfg, root)}")
    write(root / "staging/aa_2024/aa_2024_chips.parquet", "staged")
    listing = {"pre/aa/aa_2024/chips.pmtiles": (1, "x")}
    check(missing_data([up_coll], listing, cfg, root) == {},
          "staged data, or data already in the bucket, is enough")
    check(missing_data([up_coll], {"pre/bb/aa_2024/chips.pmtiles": (1, "x")}, cfg, root)
          == {"aa_2024": ["chips.pmtiles"]},
          "data under another group's key does not count")
    uploaded(listing, up_coll)
    (root / "staging/aa_2024/aa_2024_chips.parquet").unlink()
    check(missing_data([up_coll], listing, cfg, root) == {},
          "a collection this publish leaves unchanged is not checked")

    # the all-chips collection's data (the chips table and tiles) must be in the bucket at chips/
    root_cat = write(root / "catalog/catalog.json", json.dumps({"type": "Catalog", "links": [
        {"rel": "child", "href": "./chips/collection.json"},
        {"rel": "child", "href": "./aa/catalog.json"}]}))
    up_root = Upload(root_cat, "pre/catalog.json", "application/json")
    chips_coll = write(root / "catalog/chips/collection.json", json.dumps({
        "type": "Collection", "id": "chips",
        "assets": {"chips": {"href": "./chips.parquet"}, "chips_tiles": {"href": "./chips.pmtiles"},
                   "style-split-admin2": {"href": "./styles/split-admin2.json"}},
        "links": [{"rel": "pmtiles", "href": "./chips.pmtiles"},
                  {"rel": "root", "href": "../catalog.json"}]}))
    style = write(root / "catalog/chips/styles/split-admin2.json", "{}")
    up_chips = Upload(chips_coll, "pre/chips/collection.json", "application/json")
    up_style = Upload(style, "pre/chips/styles/split-admin2.json", "application/vnd.mapbox.style+json")
    check(missing_data([up_chips], {"pre/chips/chips.parquet": (1, "x")}, cfg, root)
          == {"chips": ["chips.pmtiles"]},
          "all-chips data not in the bucket blocks the collection's publish; its style is committed")
    write(root / "staging/chips/chips.pmtiles", "staged")
    check(missing_data([up_chips], {"pre/chips/chips.parquet": (1, "x")}, cfg, root)
          == {"chips": ["chips.pmtiles"]},
          "staged all-chips data is not enough: a dataset upload never carries it")
    check(missing_data([up_chips], {"pre/chips.parquet": (1, "x"), "pre/chips.pmtiles": (1, "y")},
                       cfg, root) == {"chips": ["chips.parquet", "chips.pmtiles"]},
          "the old root files do not count for the collection")
    in_bucket = {"pre/chips/chips.parquet": (1, "x"), "pre/chips/chips.pmtiles": (1, "y")}
    check(missing_data([up_chips], in_bucket, cfg, root) == {},
          "all-chips data in the bucket is enough")
    check(missing_data([up_root], {}, cfg, root) == {"chips": ["chips.parquet", "chips.pmtiles"]},
          "a change to the root catalog, which links the collection, is checked too")
    check(missing_data([up_style], {}, cfg, root) == {"chips": ["chips.parquet", "chips.pmtiles"]},
          "a change to the collection's style alone is checked too")
    listing = {}
    uploaded(listing, up_chips)
    uploaded(listing, up_root)
    check(missing_data([up_chips, up_root], listing, cfg, root) == {},
          "an all-chips collection this publish leaves unchanged is not checked")

    # its staged data must be uploaded before its collection.json, which describes it, is
    listing = dict(in_bucket)
    check(pending_data(cfg, listing, root) == {"chips": 1},
          f"staged all-chips data that differs from the bucket is pending: {pending_data(cfg, listing, root)}")
    check(collections_to_check([up_chips], {}, cfg, root) == {"chips"}
          and collections_to_check([up_style], {}, cfg, root) == {"chips"},
          "a change under catalog/chips/ checks the all-chips collection")
    blocking, _ = split_pending([up_chips], listing, cfg, root)
    check(blocking == {"chips": 1}, f"so it blocks the collection's publish: {blocking}")
    from publish import stale_chips_sizes  # noqa: E402
    write(root / "catalog/chips/collection.json", json.dumps({"assets": {
        "chips": {"href": "./chips.parquet", "file:size": 5},
        "chips_tiles": {"href": "./chips.pmtiles", "file:size": 7}}}))
    check(stale_chips_sizes({"pre/chips/chips.parquet": (5, "x"), "pre/chips/chips.pmtiles": (7, "y")},
                            cfg, root) == [],
          "bucket sizes matching collection.json are not stale")
    stale = stale_chips_sizes({"pre/chips/chips.parquet": (6, "x"), "pre/chips/chips.pmtiles": (7, "y")},
                              cfg, root)
    check(len(stale) == 1 and stale[0].startswith("chips.parquet:"),
          f"a new table uploaded without rerunning chips_collection.py is stale: {stale}")
    check(stale_chips_sizes({}, cfg, root) == [], "a file missing from the bucket is missing_data's job")
    chips_coll.write_text(json.dumps({"assets": {}}))  # restore a neutral collection
    from publish import pending_advice  # noqa: E402
    check("only if it is the newer table" in pending_advice("chips")
          and pending_advice("aa_2024") == "upload_data.py --only aa_2024",
          "the advice for staged all-chips data warns it may be stale; a dataset's does not")
    check(pending_data(cfg, listing, root, only={"aa_2024"}) == {},
          "--only a dataset leaves the all-chips data out")
    (root / "staging/chips/chips.pmtiles").unlink()

# --- retry and transfer settings for the data proxy ----------------------------
if importlib.util.find_spec("botocore") is not None:
    from publish import MULTIPART_CHUNK_BYTES, RETRY_MAX_ATTEMPTS, _client_config, _transfer_config

    _cfg = _client_config(retry=True, pool_size=None)
    check(_cfg is not None and _cfg.retries == {"max_attempts": RETRY_MAX_ATTEMPTS, "mode": "standard"}, "S3 clients use the standard retry mode with more attempts")
    _pc = _client_config(retry=True, pool_size=32)
    check(_pc.max_pool_connections == 32 and _pc.retries["mode"] == "standard", "the listing client gets a pool for every worker and keeps the retries")
    check(_client_config(retry=False, pool_size=None) is None, "a default client gets no Config")
    _tc = _transfer_config()
    check(_tc is not None and _tc.multipart_chunksize == MULTIPART_CHUNK_BYTES, "uploads use large multipart chunks")

# --- the parallel bucket listing -----------------------------------------
# A fake S3 answers list_objects_v2 with Prefix, Delimiter and 2-key pages, so
# the walk is checked against a plain flat listing of the same keys.
import threading as _threading  # noqa: E402

import publish as _publish  # noqa: E402


class FakeLister:
    def __init__(self, keys, fail_prefix=None, page_size=2, failures=None):
        self.keys = sorted(keys)
        self.fail_prefix = fail_prefix
        self.failures = failures  # None: fail every time
        self.page_size = page_size
        self.requests = []
        self.lock = _threading.Lock()

    def get_paginator(self, name):
        assert name == "list_objects_v2"
        return self

    def paginate(self, Bucket, Prefix, Delimiter=None):
        with self.lock:
            self.requests.append((Prefix, Delimiter))
        if self.fail_prefix is not None and Prefix.startswith(self.fail_prefix):
            with self.lock:
                fail = self.failures is None or self.failures > 0
                if self.failures:
                    self.failures -= 1
            if fail:
                raise RuntimeError("520")
        contents, folders = [], []
        for key in self.keys:
            if not key.startswith(Prefix):
                continue
            rest = key[len(Prefix):]
            if Delimiter and Delimiter in rest:
                folder = Prefix + rest.split(Delimiter)[0] + Delimiter
                if folder not in folders:
                    folders.append(folder)
            else:
                contents.append({"Key": key, "Size": len(key), "ETag": f'"{key}"'})
        entries = [("c", c) for c in contents] + [("p", f) for f in folders]
        for i in range(0, max(len(entries), 1), self.page_size):
            chunk = entries[i:i + self.page_size]
            yield {
                "Contents": [c for kind, c in chunk if kind == "c"],
                "CommonPrefixes": [{"Prefix": f} for kind, f in chunk if kind == "p"],
            }


_keys = [
    "bd/catalog.json",
    "bd/README.md",
    "bd/aa/catalog.json",
    "bd/aa/aa_2024/collection.json",
    "bd/aa/aa_2024/items.parquet",
    "bd/bb/bb_2025/collection.json",
    "bd-other/unrelated.txt",
    "elsewhere/x.json",
]
for tile in ("30SVH", "31TBF"):
    for chip in range(3):
        for f in ("image_s2.tif", "mask.tif"):
            _keys.append(f"bd/aa/aa_2024/chips/{tile}/ftw-{tile}{chip}/{f}")
_keys.append("bd/bb/bb_2025/chips/32ULU/ftw-32ULU0/mask.tif")
# A top-level folder that is not a source group: never walked, never split.
_old = [f"bd/zz_2020/chips/30SVH/ftw-30SVH{c}/mask.tif" for c in range(3)] + ["bd/zz_2020/collection.json"]
_expected = {k: (len(k), f'"{k}"') for k in _keys if k.startswith("bd/")}

_listing_root = Path(tempfile.mkdtemp())
for _rel in ("aa/aa_2024", "bb/bb_2025"):
    write(_listing_root / "catalog" / _rel / "collection.json")
_cfg = {"publish_dir": "catalog"}

_saved = (_publish.aws_session, _publish.s3_client, _publish.LIST_RETRY_SECONDS)
_publish.LIST_RETRY_SECONDS = 0
try:
    _publish.aws_session = lambda config: None
    _lister = FakeLister(_keys + _old)
    _publish.s3_client = lambda session, endpoint_url=None, **kw: _lister
    _out = io.StringIO()
    with redirect_stdout(_out):
        _index = _publish.remote_index("b", "bd", _cfg, root=_listing_root)
    check(_index == _expected, "the walk finds every key under the root and the source groups, nothing else")
    _flat = [p for p, d in _lister.requests if d is None]
    check(
        sorted(_flat) == ["bd/aa/aa_2024/chips/30SVH/", "bd/aa/aa_2024/chips/31TBF/",
                          "bd/bb/bb_2025/chips/32ULU/"],
        f"folders are split down to the tile and listed flat there, got {sorted(_flat)}",
    )
    check(
        not any(p.count("/") > 5 for p, _ in _lister.requests),
        "single chip folders are not listed one by one",
    )
    check(
        not any(p.startswith("bd/zz_2020/") for p, _ in _lister.requests),
        "a top-level folder that is not a source group is never walked",
    )

    _lister = FakeLister(_keys)
    with redirect_stdout(_out):
        _only = _publish.remote_index("b", "bd", _cfg, only={"aa_2024"}, root=_listing_root)
    check(
        _only == {k: v for k, v in _expected.items()
                  if k.startswith("bd/aa/aa_2024/") or k in ("bd/catalog.json", "bd/README.md", "bd/aa/catalog.json")},
        f"only= lists those datasets' folders, their group's files and the root files, got {sorted(_only)}",
    )
    check(
        all(p.startswith("bd/aa/aa_2024/") or (p in ("bd/", "bd/aa/") and d == "/")
            for p, d in _lister.requests),
        f"only= walks nothing else, and the root and group only one level: {_lister.requests}",
    )
    _flat = sorted(p for p, d in _lister.requests if d is None)
    check(
        _flat == ["bd/aa/aa_2024/chips/30SVH/", "bd/aa/aa_2024/chips/31TBF/"],
        f"only= splits to the same tile depth, got {_flat}",
    )

    _chips_keys = ["bd/chips/collection.json", "bd/chips/chips.parquet",
                   "bd/chips/styles/split-admin2.json"]
    write(_listing_root / "catalog" / "chips" / "collection.json")
    _lister = FakeLister(_keys + _chips_keys)
    with redirect_stdout(_out):
        _all = _publish.remote_index("b", "bd", _cfg, root=_listing_root)
    check(all(k in _all for k in _chips_keys),
          f"the full listing covers the all-chips collection's folder: {sorted(_all)}")
    _lister = FakeLister(_keys + _chips_keys)
    with redirect_stdout(_out):
        _with_chips = _publish.remote_index("b", "bd", _cfg, only={"aa_2024", "chips"},
                                            root=_listing_root)
    check(all(k in _with_chips for k in _chips_keys) and "bd/aa/aa_2024/items.parquet" in _with_chips,
          "only= naming chips (upload_data --only chips) lists the all-chips folder too")
    _lister = FakeLister(_keys + _chips_keys)
    with redirect_stdout(_out):
        _without = _publish.remote_index("b", "bd", _cfg, only={"aa_2024"}, root=_listing_root)
    check(all(k in _without for k in _chips_keys),
          "only= a dataset lists the all-chips folder too: a new group's root publish checks it")
    (_listing_root / "catalog" / "chips" / "collection.json").unlink()

    _lister = FakeLister(_keys, fail_prefix="bd/aa/aa_2024/chips/31TBF/")
    _out = io.StringIO()
    with redirect_stdout(_out):
        _failed = _publish.remote_index("b", "bd", _cfg, root=_listing_root)
    check(_failed == {}, "one failed request fails the whole listing, never a partial index")
    check("could not list" in _out.getvalue(), "a failed listing says so")

    check(
        sum(p == "bd/aa/aa_2024/chips/31TBF/" for p, _ in _lister.requests) == _publish.LIST_ATTEMPTS,
        "a failing folder is tried LIST_ATTEMPTS times before the listing gives up",
    )

    _lister = FakeLister(_keys, fail_prefix="bd/aa/aa_2024/chips/31TBF/", failures=2)
    with redirect_stdout(io.StringIO()):
        _retried = _publish.remote_index("b", "bd", _cfg, root=_listing_root)
    check(_retried == _expected, "a folder that fails twice and then answers is listed in full")

    _lister = FakeLister([])
    with redirect_stdout(io.StringIO()):
        check(_publish.remote_index("b", "bd", _cfg, root=_listing_root) == {}, "an empty bucket lists as empty")
finally:
    _publish.aws_session, _publish.s3_client, _publish.LIST_RETRY_SECONDS = _saved

# --- parallel hashing, worker settings, the dry run's data check, fast listing ---
import threading  # noqa: E402

import publish as _pub  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    files = [Upload(write(root / f"f{i}.json", f"body {i}"), f"p/f{i}.json", "application/json")
             for i in range(40)]
    remote = {u.key: (u.local.stat().st_size, _pub.md5(u.local)) for u in files}
    remote["p/f3.json"] = (remote["p/f3.json"][0], "0" * 32)  # differs
    del remote["p/f9.json"]  # absent
    expect = ["p/f3.json", "p/f9.json"]

    check([u.key for u in _pub.changed_uploads(files, remote, 8)] == expect,
          "changed_uploads finds the differing and the absent file, in order")
    check([u.key for u in _pub.changed_uploads(files, remote, 1)] == expect,
          "one worker gives the same answer")
    check(_pub.changed_uploads([], remote, 8) == [], "no uploads, nothing changed")

    seen = set()
    real_etag = _pub.etag_matches

    def spy(path, size, etag):
        seen.add(threading.get_ident())
        return real_etag(path, size, etag)

    try:
        calls = []
        _pub.etag_matches = lambda *a: (calls.append(a), spy(*a))[1]
        with _pub.compared():
            _pub.changed_uploads(files, remote, 8)
            first = len(calls)
            _pub.changed_uploads(files, remote, 8)
            [_pub.is_unchanged(u, remote) for u in files]
            check(len(calls) == first == 39, f"a file is hashed once per run, got {first} then {len(calls)}")
            # A changed file under the same key is hashed again.
            files[0].local.write_text("changed body")
            check(_pub.is_unchanged(files[0], remote) is False, "an edited file is compared again")
        calls.clear()
        _pub.changed_uploads(files[:5], remote, 1)
        _pub.changed_uploads(files[:5], remote, 1)
        check(len(calls) == 10, "outside compared() nothing is remembered")
    finally:
        _pub.etag_matches = real_etag

    # Hashing runs on several threads.
    seen.clear()
    big = [Upload(write(root / f"g{i}.bin", "y" * 1000), f"g/{i}", "x") for i in range(30)]
    big_remote = {u.key: (1000, _pub.md5(u.local)) for u in big}
    _pub.etag_matches = lambda path, size, etag: (spy(path, size, etag), __import__("time").sleep(0.01))[0]
    try:
        _pub.changed_uploads(big, big_remote, 8)
    finally:
        _pub.etag_matches = real_etag
    check(len(seen) > 1, "files are hashed on more than one thread")

# worker settings
check(_pub.worker_count({}, "upload_workers", 16) == 16, "no setting: the default")
check(_pub.worker_count({"upload_workers": ""}, "upload_workers", 16) == 16, "empty setting: the default")
check(_pub.worker_count({"upload_workers": "4"}, "upload_workers", 16) == 4, "a set value is used")
for bad in ("0", "-2", "many"):
    try:
        _pub.worker_count({"hash_workers": bad}, "hash_workers", 16)
        check(False, f"hash_workers {bad!r} is refused")
    except SystemExit as exc:
        check("hash_workers" in str(exc.code), f"the refusal names the setting for {bad!r}")

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    batch = [Upload(write(root / f"w{i}"), f"p/w{i}", "x") for i in range(12)]
    peak = {"now": 0, "max": 0}
    lock = threading.Lock()

    class SlowClient:
        def upload_file(self, *a, **k):
            with lock:
                peak["now"] += 1
                peak["max"] = max(peak["max"], peak["now"])
            __import__("time").sleep(0.05)
            with lock:
                peak["now"] -= 1

    class SlowSession:
        def client(self, name, **kw):
            return SlowClient()

    with redirect_stdout(io.StringIO()):
        failed = upload_all(SlowSession(), "b", batch, None, 2)
    check(failed == [] and peak["max"] == 2, f"upload_all honours workers=2, peak {peak['max']}")

# the dry run runs the same data check as --confirm
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    cat = root / "catalog"
    write(cat / "catalog.json")
    write(cat / "aa/catalog.json")
    write(cat / "aa/aa_2024/collection.json", json.dumps(
        {"assets": {"items": {"href": "./items.parquet"}}, "links": []}))
    cfg = {"write_prefix": "s3://b/bd", "public_base": "https://x", "publish_dir": "catalog",
           "data_dir": "staging"}
    ups = collect_uploads(cfg, root)
    # The bucket has the catalog files but not the data the collection links.
    listing = {"bd/catalog.json": (1, "0" * 32)}

    def run_main(argv, index, cfg=cfg):
        real = (_pub.load_config, _pub.head_index)
        _pub.load_config = lambda: cfg
        _pub.head_index = lambda *a, **k: index
        args = argparse.Namespace(confirm="--confirm" in argv, force=False, only=None)
        out, err = io.StringIO(), io.StringIO()
        try:
            with redirect_stdout(out), redirect_stderr(err):
                code = _pub.run(args, None, root)
        finally:
            _pub.load_config, _pub.head_index = real
        return code, out.getvalue(), err.getvalue()
    code, out, err = run_main([], listing)
    check(code == 1 and "link data that is neither staged nor at its new bucket key" in err
          and "aa_2024: items.parquet" in err,
          f"a dry run reports collections whose data is not in the bucket, got {code} {err!r}")
    check("--confirm would not publish" in err and "re-run with --confirm" not in out,
          "the dry run says --confirm would refuse")

    write(root / "staging/aa_2024/items.parquet", "data")
    code, out, err = run_main([], listing)
    check(code == 1 and "data is not all uploaded yet" in err,
          f"a dry run reports staged data not uploaded yet, got {code} {err!r}")

    # Bucket not listable: a dry run still works offline, --confirm still refuses.
    code, out, err = run_main([], {})
    check(code == 0 and "data checks were skipped" in out, f"a dry run without a listing goes on, got {code}")
    code, out, err = run_main(["--confirm"], {})
    check(code == 1 and "cannot read the bucket" in err, "--confirm without an index is refused")

    # Everything in the bucket: the dry run is clean.
    full = {u.key: (u.local.stat().st_size, _pub.md5(u.local)) for u in ups}
    full["bd/aa/aa_2024/items.parquet"] = (4, _pub.md5(root / "staging/aa_2024/items.parquet"))
    full["bd/catalog.json"] = (0, "1" * 32)  # one changed file, so there is something to check
    code, out, err = run_main([], full)
    check(code == 0 and "re-run with --confirm to upload" in out, f"a clean dry run succeeds, got {code} {err!r}")

# a listing leaves timestamps unparsed
class _Core:
    def __init__(self):
        self.defaults = None

    def get_component(self, name):
        core = self

        class Factory:
            def set_parser_defaults(self, **kw):
                core.defaults = kw
        return Factory()


class _Session:
    _session = _Core()


_pub._skip_timestamps(_Session())
check(_Session._session.defaults["timestamp_parser"]("2026-01-01T00:00:00Z") == "2026-01-01T00:00:00Z",
      "listing clients keep LastModified as the raw string")
_pub._skip_timestamps(None)  # a test double without a botocore session is left alone

try:
    import boto3  # noqa: E402

    _sess = boto3.Session(aws_access_key_id="x", aws_secret_access_key="y", region_name="us-west-2")
    _pub._skip_timestamps(_sess)
    _model = _sess._session.get_service_model("s3").operation_model("ListObjectsV2")
    _body = (b'<?xml version="1.0"?><ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'
             b'<IsTruncated>false</IsTruncated><Contents><Key>a/b</Key>'
             b'<LastModified>2026-11-01T10:00:00.000Z</LastModified><ETag>&quot;abc&quot;</ETag>'
             b'<Size>7</Size></Contents></ListBucketResult>')
    _factory = _sess._session.get_component("response_parser_factory")
    _parsed = _factory.create_parser("rest-xml").parse(
        {"status_code": 200, "headers": {}, "body": _body}, _model.output_shape)
    _item = _parsed["Contents"][0]
    check((_item["Key"], _item["Size"], _item["ETag"]) == ("a/b", 7, '"abc"'),
          f"a listing page still parses key, size and ETag, got {_item}")
    check(isinstance(_item["LastModified"], str), "and LastModified stays a string")
except ImportError:
    pass

# --- HEAD instead of a listing: mocks only, no network, no credentials ---
import publish as _hp  # noqa: E402


class _HeadError(Exception):
    def __init__(self, status):
        self.response = {"ResponseMetadata": {"HTTPStatusCode": status}, "Error": {"Code": str(status)}}


class FakeHeads:
    """An S3 client that answers head_object from a dict and fails on a listing."""

    def __init__(self, objects, errors=None):
        self.objects, self.errors, self.heads = objects, dict(errors or {}), []

    def head_object(self, Bucket, Key):
        self.heads.append(Key)
        status = self.errors.get(Key)
        if status is not None:
            if isinstance(status, list):  # a run of statuses, then the object answers
                if status:
                    raise _HeadError(status.pop(0))
            else:
                raise _HeadError(status)
        if Key not in self.objects:
            raise _HeadError(404)
        size, etag = self.objects[Key]
        return {"ContentLength": size, "ETag": etag}

    def list_objects_v2(self, **kw):
        raise AssertionError("the bucket must never be listed")

    def get_paginator(self, name):
        raise AssertionError("the bucket must never be listed")


_hp_saved = (_hp.aws_session, _hp.s3_client, _hp.HEAD_RETRY_SECONDS, _hp.MULTIPART_CHUNK_BYTES)
_hp.HEAD_RETRY_SECONDS = 0
_hp.aws_session = lambda config: None
try:
    with tempfile.TemporaryDirectory() as tmp:
        hroot = Path(tmp)
        same = write(hroot / "catalog/aa/aa_2024/same.json", "same")
        other = write(hroot / "catalog/aa/aa_2024/other.json", "other")
        short = write(hroot / "catalog/aa/aa_2024/short.json", "short")
        gone = write(hroot / "catalog/aa/aa_2024/gone.json", "gone")
        multi = write(hroot / "catalog/aa/aa_2024/multi.bin", "0123456789ab")  # 12 bytes
        _hp.MULTIPART_CHUNK_BYTES = 5  # three parts of 5, 5 and 2 bytes
        multi_etag = f'"{multipart_etag(multi, 5)}"'
        ups = [Upload(p, f"bd/aa/aa_2024/{p.name}", "x") for p in (same, other, short, gone, multi)]
        objects = {
            "bd/aa/aa_2024/same.json": (4, f'"{hashlib.md5(b"same").hexdigest()}"'),
            "bd/aa/aa_2024/other.json": (5, f'"{hashlib.md5(b"OTHER").hexdigest()}"'),  # same size, other bytes
            "bd/aa/aa_2024/short.json": (99, f'"{hashlib.md5(b"short").hexdigest()}"'),  # size differs
            "bd/aa/aa_2024/multi.bin": (12, multi_etag),
        }
        client = FakeHeads(objects)
        _hp.s3_client = lambda session, endpoint_url=None, **kw: client
        cfg_h = {"write_prefix": "s3://b/bd", "publish_dir": "catalog", "head_workers": "4"}
        out = io.StringIO()
        with redirect_stdout(out):
            idx = _hp.head_index("b", cfg_h, [u.key for u in ups])
        changed_h = [u.local.name for u in _hp.changed_uploads(ups, idx)]
        check(changed_h == ["other.json", "short.json", "gone.json"],
              f"HEAD: same bytes and a multipart ETag are skipped; other bytes, a size mismatch and a 404 upload, got {changed_h}")
        check(sorted(client.heads) == sorted(u.key for u in ups) and len(client.heads) == len(ups),
              f"each key is asked about once and nothing is listed, got {client.heads}")
        check(idx.get("bd/aa/aa_2024/gone.json") is None and "bd/aa/aa_2024/gone.json" not in idx,
              "a 404 reads as an absent object")
        check(idx["bd/aa/aa_2024/same.json"][0] == 4, "a found object reads as (size, ETag)")
        check(len(client.heads) == len(ups), "answers are kept: reading the index again sends no request")

        # 403 and other errors: the bucket is unreadable, so every file is changed, never skipped.
        for status, tries in ((403, 1), (500, _hp.HEAD_ATTEMPTS)):
            client = FakeHeads(objects, {"bd/aa/aa_2024/same.json": status})
            out = io.StringIO()
            with redirect_stdout(out):
                idx = _hp.head_index("b", cfg_h, [u.key for u in ups])
            check(idx == {} and "could not read" in out.getvalue(),
                  f"HEAD {status} makes the bucket unreadable and says so, got {idx!r}")
            check(client.heads.count("bd/aa/aa_2024/same.json") == tries,
                  f"HEAD {status} is tried {tries} time(s), got {client.heads.count('bd/aa/aa_2024/same.json')}")
            check(len(_hp.changed_uploads(ups, idx)) == len(ups), f"after a {status} every file is changed")
        client = FakeHeads(objects, {"bd/aa/aa_2024/same.json": [500, 503]})
        with redirect_stdout(io.StringIO()):
            idx = _hp.head_index("b", cfg_h, [u.key for u in ups])
        check(idx != {} and "bd/aa/aa_2024/same.json" in idx, "a 5xx that clears is retried and answered")
        _hp.s3_client = lambda *a, **k: (_ for _ in ()).throw(ImportError("boto3"))
        with redirect_stdout(io.StringIO()):
            check(_hp.head_index("b", cfg_h, ["k"]) == {}, "without boto3 the index is unknown")

        # A lookup that fails later (a key not prefetched) raises, and check_data refuses on it.
        client = FakeHeads(objects, {"bd/aa/aa_2024/items.parquet": 403})
        _hp.s3_client = lambda session, endpoint_url=None, **kw: client
        write(hroot / "catalog/catalog.json")
        write(hroot / "catalog/aa/aa_2024/collection.json", json.dumps(
            {"assets": {"items": {"href": "./items.parquet"}}, "links": []}))
        cfg_c = dict(cfg_h, data_dir="staging")
        ups_c = collect_uploads(cfg_c, hroot)
        with redirect_stdout(io.StringIO()):
            idx_c = _hp.head_index("b", cfg_c, [u.key for u in ups_c])
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = _hp.check_data(ups_c, idx_c, cfg_c, None, False, hroot)
        check(code == 1 and "cannot read the bucket" in err.getvalue(),
              f"a 403 on a data check refuses the publish, got {code} {err.getvalue()!r}")
        out = io.StringIO()
        with redirect_stdout(out):
            code = _hp.check_data(ups_c, idx_c, cfg_c, None, False, hroot, dry_run=True)
        check(code == 0 and "data checks were skipped" in out.getvalue(), "a dry run says so and goes on")

        # The data checks read single keys: missing data is a 404, present data is found.
        client = FakeHeads({k: v for k, v in objects.items()})
        _hp.s3_client = lambda session, endpoint_url=None, **kw: client
        with redirect_stdout(io.StringIO()):
            idx_c = _hp.head_index("b", cfg_c, [u.key for u in ups_c])
        check(_hp.missing_data(ups_c, idx_c, cfg_c, hroot) == {"aa_2024": ["items.parquet"]},
              "missing data is found by HEAD")
        client.objects["bd/aa/aa_2024/items.parquet"] = (1, '"x"')
        with redirect_stdout(io.StringIO()):
            idx_c = _hp.head_index("b", cfg_c, [u.key for u in ups_c])
        check(_hp.missing_data(ups_c, idx_c, cfg_c, hroot) == {}, "data in the bucket is found by HEAD")

        # Stale chips sizes, read with one HEAD per asset.
        write(hroot / "catalog/chips/collection.json", json.dumps({"assets": {
            "chips": {"href": "./chips.parquet", "file:size": 10},
            "chips_tiles": {"href": "./chips.pmtiles", "file:size": 20}}}))
        client = FakeHeads({"bd/chips/chips.parquet": (11, '"x"'), "bd/chips/chips.pmtiles": (20, '"y"')})
        _hp.s3_client = lambda session, endpoint_url=None, **kw: client
        with redirect_stdout(io.StringIO()):
            idx_s = _hp.head_index("b", cfg_c, [])
        stale_h = _hp.stale_chips_sizes(idx_s, cfg_c, hroot)
        check(len(stale_h) == 1 and stale_h[0].startswith("chips.parquet: bucket has 11"),
              f"a stale chips size is found by HEAD, got {stale_h}")
        check(sorted(client.heads) == ["bd/chips/chips.parquet", "bd/chips/chips.pmtiles"],
              "only the two chips files are asked about")
        write(hroot / "catalog/chips/collection.json", json.dumps({"assets": {
            "chips": {"href": "./chips.parquet", "file:size": 11},
            "chips_aef": {"href": "./chips_aef.parquet", "file:size": 5}}}))
        client = FakeHeads({"bd/chips/chips.parquet": (11, '"x"'), "bd/chips/chips_aef.parquet": (6, '"z"')})
        _hp.s3_client = lambda session, endpoint_url=None, **kw: client
        with redirect_stdout(io.StringIO()):
            idx_s = _hp.head_index("b", cfg_c, [])
        stale_h = _hp.stale_chips_sizes(idx_s, cfg_c, hroot)
        check(len(stale_h) == 1 and stale_h[0].startswith("chips_aef.parquet: bucket has 6"),
              f"a stale AlphaEarth sidecar size is found too, got {stale_h}")

        # The worker pool size is honoured and bounded by the work.
        peak = {"now": 0, "max": 0}
        lock = threading.Lock()

        class SlowHeads(FakeHeads):
            def head_object(self, Bucket, Key):
                with lock:
                    peak["now"] += 1
                    peak["max"] = max(peak["max"], peak["now"])
                import time as _t
                _t.sleep(0.02)
                with lock:
                    peak["now"] -= 1
                return {"ContentLength": 1, "ETag": '"x"'}

        _hp.BucketHeads(SlowHeads({}), "b", 3).prefetch([f"k{i}" for i in range(12)])
        check(1 < peak["max"] <= 3, f"head_workers bounds the parallel HEADs, peak {peak['max']}")
        try:
            _hp.worker_count({"head_workers": "0"}, "head_workers", 64)
            check(False, "head_workers: 0 is refused")
        except SystemExit:
            pass
finally:
    _hp.aws_session, _hp.s3_client, _hp.HEAD_RETRY_SECONDS, _hp.MULTIPART_CHUNK_BYTES = _hp_saved


if errors:
    print("\n".join(f"error  {e}" for e in errors))
    raise SystemExit(1)
print("OK: publish contract holds")
