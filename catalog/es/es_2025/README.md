# Spain, wall to wall — 2025

Benchmark chips for the Spanish regions mapped wall to wall in 2025, cut from the 2025 edition of the harmonized field boundary collection es, with País Vasco's gaps filled from its regional edition es_pv. es_po_2025 holds the regions whose fields are presence only; Galicia and Cantabria are in neither.

<!-- browse:start -->
![Spain, wall to wall — 2025 thumbnail](https://data.source.coop/ftw/benchmark-data/es/es_2025/thumbnail.webp)

Open this collection in the [data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es/es_2025/collection.json), read the [agent guide](https://source.coop/ftw/benchmark-data/es/es_2025/AGENTS.md), or query [items.parquet](https://data.source.coop/ftw/benchmark-data/es/es_2025/items.parquet) directly.
<!-- browse:end -->

## What is in this collection

This collection holds 55,270 chips and 10,432,382 field polygons from the source (`es_2025_fields.parquet`), 6,648,736 of which pass the class filter, 35,629 left out because they lie under other fields, leaving 6,613,107 (`es_2025_fields_filtered.parquet`) that make the masks. Each chip is a square STAC item carrying the label masks rasterized from the field boundaries that fall inside it.

How much of a chip is mapped field, as a distribution over the chips (`field_coverage_pct`):

| percentile | field coverage |
| --- | --- |
| 5th | 0.5% |
| 25th | 6.9% |
| 50th | 23.7% |
| 75th | 49.5% |
| 95th | 79.1% |

Every chip carries these label rasters as STAC assets: `instance_mask`, `semantic_2class_mask`, `semantic_3class_mask`, `decode_boundary_mask`, `decode_distance_mask`.

About the masks and the files beside them:

- The DECODE boundary is the one-pixel inner ring of each field, so it is 2.5 m wide. `decode_distance_max_px` counts 2.5 m mask pixels.
- `field_boundaries` (`<chip>_fields.parquet`): the chip's field outlines as GeoParquet, clipped to the chip and in the mask CRS, with the fields file's columns except its bbox columns.
- `instance_labels` (`<chip>_instance_labels.json`): maps each instance mask value (`instance_value`) to its field's id (`field_id`), and to its crop (`crop_value`) when the masks were built with a crop column. With a crop column every chip has one. Without, only chips whose field ids could not be the mask values (repeated or unusable ids, or a field in separate pieces) have one, and their values are numbered from 1.
- Fields narrower than about two mask pixels (5 m) can have no pixels of their own in the masks, because their boundary lines cover them. They are still in `<chip>_fields.parquet` with their ids, but not in `<chip>_instance_labels.json`.
- 35,629 fields were left out of the masks, boundary lines, per-chip outlines and chip statistics because at least 95% of each lies under fields drawn over it in the instance mask (duplicate or nested polygons the mask can't show). The full fields table (`fields`) still has them.

55,270 chips have Sentinel-2 quarterly cloudless mosaics selected for them, one for each quarter (Q1-Q4) of a single year.

## Crops

Crops are harmonized to the EuroCrops HCAT taxonomy. These classes cover most of the area of the fields that make the masks. Each share is of that whole area; together these classes cover 80.4% of it:

| crop | HCAT code | share |
| --- | --- | --- |
| BARLEY | 3301010400 | 22.6% |
| SOFT WHEAT | 3301010100 | 12.3% |
| OLIVE | 3303050000 | 11.7% |
| VINEYARD | 3303060000 | 9.4% |
| OAT | 3301010500 | 6.6% |
| ALMOND | 3303030100 | 6.5% |
| PERMANENT PASTURES OF 5 OR MORE YEARS | 3302000000 | 3.7% |
| TRITICALE | 3301010800 | 2.8% |
| SUNFLOWER | 3301060500 | 2.8% |
| Corn | 3301010600 | 2.0% |

## Styles

Ready-made map styles ship with the collection:

- **Field coverage** (the default view): chips shaded light to dark by the share of their area covered by fields.
- **Dominant crop per chip**: chips coloured by the crop covering most of their field area.
- **Crops**: fields coloured by their harmonized crop (EuroCrops HCAT).
- **Field outlines**: every field in one colour, for reading the boundaries themselves.

## Provenance

- [Fondo Español de Garantía Agraria (FEGA)](https://www.fega.gob.es): producer, licensor
- [Joint Research Centre, European Commission](https://data.jrc.ec.europa.eu/dataset/b9fb9e67-78a9-4327-9d59-39a928d812d3): producer, licensor
- [Gobierno Vasco](https://www.euskadi.eus/web01-tramite/es/contenidos/tramite_servicio/datos_geograficos_sigpac/es_def/index.shtml): producer, licensor
- [Fields of the World](https://fieldsofthe.world): processor
- Field polygon license: [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html)
- Source data: [Spain Declared Crops (Cultivos Declarados SIGPAC)](https://source.coop/ftw/harmonized-field-data/es) (harmonized field boundaries; STAC [collection.json](https://data.source.coop/ftw/harmonized-field-data/es/collection.json))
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

See [AGENTS.md](https://source.coop/ftw/benchmark-data/es/es_2025/AGENTS.md) for the schema, field notes and more queries.

## Field embeddings

`es_2025_field_embeddings.parquet` has one row per field in `es_2025_fields.parquet`, keyed by `id`. For each product it holds the mean (`<product>_mean`) and standard deviation (`<product>_std`, population std) of every embedding dimension over the field's 10 m pixels, as 64-value float lists, and the pixels used (`<product>_pixels`):

- `aef_*`: [AlphaEarth Foundations Satellite Embedding, annual v1](https://source.coop/tge-labs/aef). 64 dimensions; each pixel's vector has unit length. CC-BY-4.0.
- `olmoearth_*`: [OlmoEarth v1.3 embeddings, first 64 of 128 dimensions](https://source.coop/olmoearth/olmoearth-v1-3-embeddings). First 64 of 128 dimensions, which form a complete embedding on their own. Vectors are not normalised. Ai2 asks that 64- and 128-dimension vectors are not compared with each other. [OlmoEarth Artifact License](https://data.source.coop/olmoearth/olmoearth-v1-3-embeddings/LICENSE.txt): cite Ai2, and its use restrictions (Section 2) apply to anything derived from these columns.

A field takes the pixels whose centre is inside it; a field too small to hold one uses every pixel it touches (`pixel_rule = 'touched'`). The values are already dequantised. Fields with no pixels a product covers have no value for it.

```sql
INSTALL spatial; LOAD spatial;
SELECT f.*, e.aef_mean, e.olmoearth_mean FROM read_parquet('es_2025_fields.parquet') f
JOIN read_parquet('es_2025_field_embeddings.parquet') e USING (id) LIMIT 5;
```
