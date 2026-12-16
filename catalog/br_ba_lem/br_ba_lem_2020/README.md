# West Bahia, Brazil — 2020

Benchmark chips for Brazil (west Bahia, LEM) cut from the 2020 edition of the harmonized field boundary collection br_ba_lem.

<!-- browse:start -->
![West Bahia, Brazil — 2020 thumbnail](https://data.source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020/thumbnail.webp)

Open this collection in the [data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020/collection.json), read the [agent guide](https://source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020/AGENTS.md), or query [items.parquet](https://data.source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020/items.parquet) directly.
<!-- browse:end -->

## What is in this collection

This collection holds 1,171 chips and 1,854 field polygons from the source (`br_ba_lem_2020_fields.parquet`), 1,656 of which pass the class filter (`br_ba_lem_2020_fields_filtered.parquet`) and make the masks. Each chip is a square STAC item carrying the label masks rasterized from the field boundaries that fall inside it.

How much of a chip is mapped field, as a distribution over the chips (`field_coverage_pct`):

| percentile | field coverage |
| --- | --- |
| 5th | 1.1% |
| 25th | 18.0% |
| 50th | 47.3% |
| 75th | 82.2% |
| 95th | 92.9% |

Every chip carries these label rasters as STAC assets: `instance_mask`, `semantic_2class_mask`, `semantic_3class_mask`, `decode_boundary_mask`, `decode_distance_mask`.

About the masks and the files beside them:

- The labels are presence-only: they mark fields that exist, not where fields are absent. In the semantic masks, value 3 (`unknown`) marks every pixel that is not a labelled field or boundary line: it may or may not be a field. Boundary lines are 2 in the 3-class mask and 0 in the 2-class mask, wherever they fall. Leave 3 out of losses and metrics rather than reading it as background. The instance mask marks the same pixels 4294967295 (0 stays "not a field"), the DECODE boundary marks them 3 and the DECODE distance NaN.
- The DECODE boundary is the one-pixel inner ring of each field, so it is 2.5 m wide. `decode_distance_max_px` counts 2.5 m mask pixels.
- `field_boundaries` (`<chip>_fields.parquet`): the chip's field outlines as GeoParquet, clipped to the chip and in the mask CRS, with the fields file's columns except its bbox columns.
- `instance_labels` (`<chip>_instance_labels.json`): maps each instance mask value (`instance_value`) to its field's id (`field_id`), and to its crop (`crop_value`) when the masks were built with a crop column. With a crop column every chip has one. Without, only chips whose field ids could not be the mask values (repeated or unusable ids, or a field in separate pieces) have one, and their values are numbered from 1.
- Fields narrower than about two mask pixels (5 m) can have no pixels of their own in the masks, because their boundary lines cover them. They are still in `<chip>_fields.parquet` with their ids, but not in `<chip>_instance_labels.json`.

1,171 chips have Sentinel-2 quarterly cloudless mosaics selected for them, one for each quarter (Q1-Q4) of a single year.

## Styles

Ready-made map styles ship with the collection:

- **Field coverage** (the default view): chips shaded light to dark by the share of their area covered by fields.
- **Field outlines**: every field in one colour, for reading the boundaries themselves.

## Provenance

- [Mendeley Data](https://data.mendeley.com/datasets/vz6d7tw87f/1#file-5ac1542b-12ef-4dce-8258-113b5c5d87c9): producer, licensor
- [Fields of the World](https://fieldsofthe.world): processor
- Field polygon license: [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html)
- Source data: [Field boundaries for the west of Bahia state, Brazil](https://source.coop/ftw/harmonized-field-data/br_ba_lem) (harmonized field boundaries; STAC [collection.json](https://data.source.coop/ftw/harmonized-field-data/br_ba_lem/collection.json))
- Chips are 2 km (2,000 m) on a side
- Masks rasterized at 2.5 m per pixel on each chip's own UTM zone grid
- Field boundary lines are burned into every pixel they touch (one to two pixels wide)

## Suggested uses

- Training and evaluating field boundary delineation models against the chip label masks.
- Comparing model performance across regions by filtering chips on `id`, which carries the grid cell each chip was cut from.

## Limitations

- Masks are derived from field outlines mapped for a given year, such as fields digitised over imagery. They hold only the fields that were mapped: a field that was missed, or that changed after it was mapped, is not reflected.
- Quarterly mosaics are cloudless composites, but where every scene of a quarter was cloudy they have no data (-32768) rather than the chip being dropped; check `ftw:q1_nodata_pct` to `ftw:q4_nodata_pct` on the chip item (or `ftw:nodata_pct` on each quarter's child item).
- The labels say where fields are, not where they are not, so unlabelled area in any chip, not only at the edge of the source dataset, may or may not be field.

## Access

`items.parquet` mirrors every chip item, so the whole collection can be queried without walking the catalog:

```sql
INSTALL spatial; LOAD spatial;
SELECT * FROM read_parquet('items.parquet') LIMIT 5;
```

See [AGENTS.md](https://source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020/AGENTS.md) for the schema, field notes and more queries.

## Field embeddings

`br_ba_lem_2020_field_embeddings.parquet` has one row per field in `br_ba_lem_2020_fields.parquet`, keyed by `id`. For each product it holds the mean (`<product>_mean`) and standard deviation (`<product>_std`, population std) of every embedding dimension over the field's 10 m pixels, as 64-value float lists, and the pixels used (`<product>_pixels`):

- `aef_*`: [AlphaEarth Foundations Satellite Embedding, annual v1](https://source.coop/tge-labs/aef). 64 dimensions; each pixel's vector has unit length. CC-BY-4.0.
- `olmoearth_*`: [OlmoEarth v1.3 embeddings, first 64 of 128 dimensions](https://source.coop/olmoearth/olmoearth-v1-3-embeddings). First 64 of 128 dimensions, which form a complete embedding on their own. Vectors are not normalised. Ai2 asks that 64- and 128-dimension vectors are not compared with each other. [OlmoEarth Artifact License](https://data.source.coop/olmoearth/olmoearth-v1-3-embeddings/LICENSE.txt): cite Ai2, and its use restrictions (Section 2) apply to anything derived from these columns.

A field takes the pixels whose centre is inside it; a field too small to hold one uses every pixel it touches (`pixel_rule = 'touched'`). The values are already dequantised. Fields with no pixels a product covers have no value for it.

```sql
INSTALL spatial; LOAD spatial;
SELECT f.*, e.aef_mean, e.olmoearth_mean FROM read_parquet('br_ba_lem_2020_fields.parquet') f
JOIN read_parquet('br_ba_lem_2020_field_embeddings.parquet') e USING (id) LIMIT 5;
```
