# Ireland — 2024

Benchmark chips for Ireland cut from the 2024 edition of the harmonized field boundary collection ie.

<!-- browse:start -->
![Ireland — 2024 thumbnail](https://data.source.coop/ftw/benchmark-data/ie/ie_2024/thumbnail.webp)

Open this collection in the [data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ie/ie_2024/collection.json), read the [agent guide](https://source.coop/ftw/benchmark-data/ie/ie_2024/AGENTS.md), or query [items.parquet](https://data.source.coop/ftw/benchmark-data/ie/ie_2024/items.parquet) directly.
<!-- browse:end -->

## What is in this collection

This collection holds 17,434 chips and 1,119,949 field polygons from the source (`ie_2024_fields.parquet`), 1,076,016 of which pass the class filter, 213 left out because they lie under other fields, leaving 1,075,803 (`ie_2024_fields_filtered.parquet`) that make the masks. Each chip is a square STAC item carrying the label masks rasterized from the field boundaries that fall inside it.

How much of a chip is mapped field, as a distribution over the chips (`field_coverage_pct`):

| percentile | field coverage |
| --- | --- |
| 5th | 18.7% |
| 25th | 56.7% |
| 50th | 74.4% |
| 75th | 84.3% |
| 95th | 92.9% |

Every chip carries these label rasters as STAC assets: `instance_mask`, `semantic_2class_mask`, `semantic_3class_mask`, `decode_boundary_mask`, `decode_distance_mask`.

About the masks and the files beside them:

- The DECODE boundary is the one-pixel inner ring of each field, so it is 2.5 m wide. `decode_distance_max_px` counts 2.5 m mask pixels.
- `field_boundaries` (`<chip>_fields.parquet`): the chip's field outlines as GeoParquet, clipped to the chip and in the mask CRS, with the fields file's columns except its bbox columns.
- `instance_labels` (`<chip>_instance_labels.json`): maps each instance mask value (`instance_value`) to its field's id (`field_id`), and to its crop (`crop_value`) when the masks were built with a crop column. With a crop column every chip has one. Without, only chips whose field ids could not be the mask values (repeated or unusable ids, or a field in separate pieces) have one, and their values are numbered from 1.
- Fields narrower than about two mask pixels (5 m) can have no pixels of their own in the masks, because their boundary lines cover them. They are still in `<chip>_fields.parquet` with their ids, but not in `<chip>_instance_labels.json`.
- 213 fields were left out of the masks, boundary lines, per-chip outlines and chip statistics because at least 95% of each lies under fields drawn over it in the instance mask (duplicate or nested polygons the mask can't show). The full fields table (`fields`) still has them.

17,434 chips have Sentinel-2 quarterly cloudless mosaics selected for them, one for each quarter (Q1-Q4) of a single year.

## Crops

Crops are harmonized to the EuroCrops HCAT taxonomy. These classes cover most of the area of the fields that make the masks. Each share is of that whole area; together these classes cover 99.0% of it:

| crop | HCAT code | share |
| --- | --- | --- |
| HCAT 3302000000 | 3302000000 | 91.2% |
| HCAT 3301010402 | 3301010402 | 2.9% |
| HCAT 3301090100 | 3301090100 | 1.5% |
| HCAT 3301010401 | 3301010401 | 0.9% |
| HCAT 3301010101 | 3301010101 | 0.8% |
| HCAT 3301010600 | 3301010600 | 0.5% |
| HCAT 3301010502 | 3301010502 | 0.5% |
| HCAT 3301020100 | 3301020100 | 0.4% |
| HCAT 3301060401 | 3301060401 | 0.3% |
| HCAT 3301290400 | 3301290400 | 0.2% |

## Styles

Ready-made map styles ship with the collection:

- **Field coverage** (the default view): chips shaded light to dark by the share of their area covered by fields.
- **Dominant crop per chip**: chips coloured by the crop covering most of their field area.
- **Crops**: fields coloured by their harmonized crop (EuroCrops HCAT).
- **Field outlines**: every field in one colour, for reading the boundaries themselves.

## Provenance

- [Department of Agriculture, Food and the Marine](https://www.gov.ie/en/organisation/department-of-agriculture-food-and-the-marine/): producer, licensor
- [Fields of the World](https://fieldsofthe.world): processor
- Field polygon license: [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html)
- Source data: [Ireland INSPIRE Geospatial aid application (GSAA) dataset](https://source.coop/ftw/harmonized-field-data/ie) (harmonized field boundaries; STAC [collection.json](https://data.source.coop/ftw/harmonized-field-data/ie/collection.json))
- Chips are 2 km (2,000 m) on a side
- Masks rasterized at 2.5 m per pixel on each chip's own UTM zone grid
- Field boundary lines are burned into every pixel they touch (one to two pixels wide)

## Suggested uses

- Training and evaluating field boundary delineation models against the chip label masks.
- Comparing model performance across regions by filtering chips on `id`, which carries the grid cell each chip was cut from.
- Sampling field polygons for crop-type work, using the harmonized HCAT codes.

## Limitations

- Masks are derived from field boundaries declared for a given year; parcels that changed shape, were subdivided or merged after that declaration are not reflected.
- Quarterly mosaics are cloudless composites, but where every scene of a quarter was cloudy they have no data (-32768) rather than the chip being dropped; check `ftw:q1_nodata_pct` to `ftw:q4_nodata_pct` on the chip item (or `ftw:nodata_pct` on each quarter's child item).
- Chips on the border of the source dataset may be only partly covered by field boundaries, and empty area there means unmapped, not fieldless.

## Access

`items.parquet` mirrors every chip item, so the whole collection can be queried without walking the catalog:

```sql
INSTALL spatial; LOAD spatial;
SELECT * FROM read_parquet('items.parquet') LIMIT 5;
```

See [AGENTS.md](https://source.coop/ftw/benchmark-data/ie/ie_2024/AGENTS.md) for the schema, field notes and more queries.

## Field embeddings

`ie_2024_field_embeddings.parquet` has one row per field in `ie_2024_fields.parquet`, keyed by `id`. For each product it holds the mean (`<product>_mean`) and standard deviation (`<product>_std`, population std) of every embedding dimension over the field's 10 m pixels, as 64-value float lists, and the pixels used (`<product>_pixels`):

- `aef_*`: [AlphaEarth Foundations Satellite Embedding, annual v1](https://source.coop/tge-labs/aef). 64 dimensions; each pixel's vector has unit length. CC-BY-4.0.
- `olmoearth_*`: [OlmoEarth v1.3 embeddings, first 64 of 128 dimensions](https://source.coop/olmoearth/olmoearth-v1-3-embeddings). First 64 of 128 dimensions, which form a complete embedding on their own. Vectors are not normalised. Ai2 asks that 64- and 128-dimension vectors are not compared with each other. [OlmoEarth Artifact License](https://data.source.coop/olmoearth/olmoearth-v1-3-embeddings/LICENSE.txt): cite Ai2, and its use restrictions (Section 2) apply to anything derived from these columns.

A field takes the pixels whose centre is inside it; a field too small to hold one uses every pixel it touches (`pixel_rule = 'touched'`). The values are already dequantised. Fields with no pixels a product covers have no value for it.

```sql
INSTALL spatial; LOAD spatial;
SELECT f.*, e.aef_mean, e.olmoearth_mean FROM read_parquet('ie_2024_fields.parquet') f
JOIN read_parquet('ie_2024_field_embeddings.parquet') e USING (id) LIMIT 5;
```
