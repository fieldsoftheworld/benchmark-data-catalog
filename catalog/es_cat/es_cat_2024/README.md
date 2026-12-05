# Spain, Catalonia — 2024

Benchmark chips for Catalonia, Spain cut from the 2024 edition of the harmonized field boundary collection es_cat. Its 2024 edition leaves out 89 source records whose geometry is more than twice their declared area: each holds copies of neighbouring parcels (https://github.com/fiboa/cli/pull/362). A few parcels that contain smaller ones remain, so those smaller parcels may not show in the masks.

<!-- browse:start -->
![Spain, Catalonia — 2024 thumbnail](https://data.source.coop/ftw/benchmark-data/es_cat/es_cat_2024/thumbnail.webp)

Open this collection in the [data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es_cat/es_cat_2024/collection.json), read the [agent guide](https://source.coop/ftw/benchmark-data/es_cat/es_cat_2024/AGENTS.md), or query [items.parquet](https://data.source.coop/ftw/benchmark-data/es_cat/es_cat_2024/items.parquet) directly.
<!-- browse:end -->

## What is in this collection

This collection holds 5,814 chips and 713,767 field polygons from the source (`es_cat_2024_fields.parquet`), 631,774 of which pass the class filter, 4 left out because they lie under other fields, leaving 631,770 (`es_cat_2024_fields_filtered.parquet`) that make the masks. Each chip is a square STAC item carrying the label masks rasterized from the field boundaries that fall inside it.

How much of a chip is mapped field, as a distribution over the chips (`field_coverage_pct`):

| percentile | field coverage |
| --- | --- |
| 5th | 0.3% |
| 25th | 5.0% |
| 50th | 20.8% |
| 75th | 46.4% |
| 95th | 75.1% |

Every chip carries these label rasters as STAC assets: `instance_mask`, `semantic_2class_mask`, `semantic_3class_mask`, `decode_boundary_mask`, `decode_distance_mask`.

About the masks and the files beside them:

- The DECODE boundary is the one-pixel inner ring of each field, so it is 2.5 m wide. `decode_distance_max_px` counts 2.5 m mask pixels.
- `field_boundaries` (`<chip>_fields.parquet`): the chip's field outlines as GeoParquet, clipped to the chip and in the mask CRS, with the fields file's columns except its bbox columns.
- `instance_labels` (`<chip>_instance_labels.json`): maps each instance mask value (`instance_value`) to its field's id (`field_id`), and to its crop (`crop_value`) when the masks were built with a crop column. With a crop column every chip has one. Without, only chips whose field ids could not be the mask values (repeated or unusable ids, or a field in separate pieces) have one, and their values are numbered from 1.
- Fields narrower than about two mask pixels (5 m) can have no pixels of their own in the masks, because their boundary lines cover them. They are still in `<chip>_fields.parquet` with their ids, but not in `<chip>_instance_labels.json`.
- 4 fields were left out of the masks, boundary lines, per-chip outlines and chip statistics because at least 95% of each lies under fields drawn over it in the instance mask (duplicate or nested polygons the mask can't show). The full fields table (`fields`) still has them.

5,814 chips have Sentinel-2 quarterly cloudless mosaics selected for them, one for each quarter (Q1-Q4) of a single year.

## Crops

Crops are harmonized to the EuroCrops HCAT taxonomy. These classes cover most of the area of the fields that make the masks. Each share is of that whole area; together these classes cover 81.3% of it:

| crop | HCAT code | share |
| --- | --- | --- |
| BARLEY | 3301010400 | 24.5% |
| SOFT WHEAT | 3301010100 | 15.6% |
| OLIVE TREE | 3303050000 | 12.5% |
| VINEYARD | 3303060000 | 8.1% |
| ALMOND TREES | 3303030100 | 4.6% |
| ALFALFA | 3301090301 | 4.2% |
| OAT | 3301010500 | 4.2% |
| RICE | 3301010700 | 3.0% |
| SEED AND OATS | 3301090305 | 2.8% |
| GRASSLAND | 3302000000 | 1.9% |

## Styles

Ready-made map styles ship with the collection:

- **Field coverage** (the default view): chips shaded light to dark by the share of their area covered by fields.
- **Dominant crop per chip**: chips coloured by the crop covering most of their field area.
- **Crops**: fields coloured by their harmonized crop (EuroCrops HCAT).
- **Field outlines**: every field in one colour, for reading the boundaries themselves.

## Provenance

- [Catalonia Department of Agriculture, Livestock, Fisheries and Food](https://agricultura.gencat.cat/ca/ambits/desenvolupament-rural/sigpac/mapa-cultius/): producer, licensor
- [Fields of the World](https://fieldsofthe.world): processor
- Field polygon license: [Llicència oberta d'ús d'informació - Catalunya](https://administraciodigital.gencat.cat/ca/dades/dades-obertes/informacio-practica/llicencies/)
- Source data: [Catalonia Crop Fields (Mapa de cultius)](https://source.coop/ftw/harmonized-field-data/es_cat) (harmonized field boundaries; STAC [collection.json](https://data.source.coop/ftw/harmonized-field-data/es_cat/collection.json))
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

See [AGENTS.md](https://source.coop/ftw/benchmark-data/es_cat/es_cat_2024/AGENTS.md) for the schema, field notes and more queries.

## Field embeddings

`es_cat_2024_field_embeddings.parquet` has one row per field in `es_cat_2024_fields.parquet`, keyed by `id`. For each product it holds the mean (`<product>_mean`) and standard deviation (`<product>_std`, population std) of every embedding dimension over the field's 10 m pixels, as 64-value float lists, and the pixels used (`<product>_pixels`):

- `aef_*`: [AlphaEarth Foundations Satellite Embedding, annual v1](https://source.coop/tge-labs/aef). 64 dimensions; each pixel's vector has unit length. CC-BY-4.0.
- `olmoearth_*`: [OlmoEarth v1.3 embeddings, first 64 of 128 dimensions](https://source.coop/olmoearth/olmoearth-v1-3-embeddings). First 64 of 128 dimensions, which form a complete embedding on their own. Vectors are not normalised. Ai2 asks that 64- and 128-dimension vectors are not compared with each other. [OlmoEarth Artifact License](https://data.source.coop/olmoearth/olmoearth-v1-3-embeddings/LICENSE.txt): cite Ai2, and its use restrictions (Section 2) apply to anything derived from these columns.

A field takes the pixels whose centre is inside it; a field too small to hold one uses every pixel it touches (`pixel_rule = 'touched'`). The values are already dequantised. Fields with no pixels a product covers have no value for it.

```sql
INSTALL spatial; LOAD spatial;
SELECT f.*, e.aef_mean, e.olmoearth_mean FROM read_parquet('es_cat_2024_fields.parquet') f
JOIN read_parquet('es_cat_2024_field_embeddings.parquet') e USING (id) LIMIT 5;
```
