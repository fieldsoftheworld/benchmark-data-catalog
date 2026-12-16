# Spain, presence only — 2025

## Overview

Benchmark chips for the Spanish regions whose 2025 fields are presence only (mostly Andalucía and Castilla y León) cut from the 2025 edition of the harmonized field boundary collection es.


It contains 31,393 chips and 6,053,047 field polygons from the source (`es_po_2025_fields.parquet`), 3,842,764 of which pass the class filter, 50,608 left out because they lie under other fields, leaving 3,792,156 (`es_po_2025_fields_filtered.parquet`) that make the masks.

Field polygon license: [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html).

## Accessing the data

Browse the collection in the [Portolan data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es/es_po_2025/collection.json), or read the files below straight from [collection.json](https://data.source.coop/ftw/benchmark-data/es/es_po_2025/collection.json).

The collection ships these files alongside `collection.json`:

| file | what it is |
| --- | --- |
| `es_po_2025_fields.parquet` | Field boundary polygons |
| `es_po_2025_fields_filtered.parquet` | Field polygons the masks were drawn from |
| `es_po_2025_boundary_lines.parquet` | Field boundary lines |
| `es_po_2025_chips.parquet` | Chip definitions with field coverage |
| `es_po_2025_field_embeddings.parquet` | Per-field embedding statistics (AlphaEarth Foundations, OlmoEarth v1.3) |
| `items.parquet` | STAC items in GeoParquet format (collection mirror) |
| `chips.pmtiles` | Chips (PMTiles) |
| `fields.pmtiles` | Field boundaries (PMTiles) |
| `styles/field-coverage.json` | Field coverage |
| `styles/dominant-crop.json` | Dominant crop per chip |
| `styles/crops.json` | Crops |
| `styles/outline.json` | Field outlines |

Query them with DuckDB from inside the collection directory, so the relative paths below resolve:

```sql
INSTALL spatial; LOAD spatial;
SELECT * FROM read_parquet('items.parquet') LIMIT 5;
```

## Schema & field notes

Columns in the chips table:

- `gzd`: MGRS grid zone designator of the chip's grid cell
- `mgrs_10km`: MGRS 100 km square plus 10 km cell identifier the chip belongs to
- `id`: chip identifier; matches the STAC item id (with the year suffix stripped)
- `field_coverage_pct`: percent of the chip's area covered by mapped field polygons
- `hcat_dominant_code`: EuroCrops HCAT code of the crop covering most of the chip's fields
- `hcat_dominant_name_en`: English name for hcat_dominant_code
- `hcat_dominant_pct`: share of the chip's field area under the dominant crop
- `hcat_top`: the crops covering the chip's field area, as {code, name_en, pct} entries ordered by share (top 5)
- `admin0_iso3`: ISO 3166-1 alpha-3 code of the country: the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out); GAUL gives disputed areas its own x-prefixed codes such as xJK
- `admin0_name`: country: the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `admin1_name`: first-level administrative unit (state, province, region): the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `admin2_name`: second-level administrative unit (district, county, department): the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `geometry`: the chip footprint, a square polygon in EPSG:4326
- `bbox`: bounding box of the chip footprint

Columns in the fields table set by FTW (the rest come from the source):

- `id`: field identifier, unique in this table. Where the source repeated an id, identical rows were kept once, the parts of one field were merged into one row, and of several declarations for the same polygon one was kept (one the class filter includes, if the build has one); any other rows sharing an id became `<id>_1`, `<id>_2` and so on. An id ending in `~<n>` (`115462620~1`) came so from the source, which numbered rows it gave one id; those are separate fields here
- `source_id`: the field's id in the source dataset; differs from `id` only for rows renumbered `<id>_<n>` because the source gave several different fields one id

FTW properties on each STAC item:

- `ftw:admin0_iso3`: ISO 3166-1 alpha-3 code of the country: the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out); GAUL gives disputed areas its own x-prefixed codes such as xJK
- `ftw:admin0_name`: country: the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `ftw:admin1_name`: first-level administrative unit (state, province, region): the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `ftw:admin2_name`: second-level administrative unit (district, county, department): the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `ftw:calendar_year`: calendar year of the crop cycle the chip documents
- `ftw:field_coverage_pct`: percent of the chip's area covered by mapped field polygons
- `ftw:hcat_dominant_code`: EuroCrops HCAT code of the crop covering most of the chip's fields
- `ftw:hcat_dominant_name_en`: English name for hcat_dominant_code
- `ftw:hcat_dominant_pct`: share of the chip's field area under the dominant crop
- `ftw:hcat_top`: the crops covering the chip's field area, as {code, name_en, pct} entries ordered by share (top 5)
- `ftw:imagery_modes`: imagery the chip holds: scenes (planting/harvest), mosaics (quarterly, Q1-Q4), or both
- `ftw:imagery_year`: mosaic year used
- `ftw:mosaic_requested_year`: mosaic year the selection asked for
- `ftw:mosaic_tile`: quarterly mosaic tile the imagery came from (the primary one when several tiles were combined)
- `ftw:mosaic_year`: mosaic year used
- `ftw:nodata_pct`: share of the chip (0-100) the quarter's mosaic has no data for
- `ftw:q1_nodata_pct`: share of the chip (0-100) the Q1 mosaic has no data for, copied from the Q1 child item's `ftw:nodata_pct`; absent when the chip has no Q1 mosaic (no mosaic tile covers it, or it was never selected)
- `ftw:q2_nodata_pct`: share of the chip (0-100) the Q2 mosaic has no data for, copied from the Q2 child item's `ftw:nodata_pct`; absent when the chip has no Q2 mosaic (no mosaic tile covers it, or it was never selected)
- `ftw:q3_nodata_pct`: share of the chip (0-100) the Q3 mosaic has no data for, copied from the Q3 child item's `ftw:nodata_pct`; absent when the chip has no Q3 mosaic (no mosaic tile covers it, or it was never selected)
- `ftw:q4_nodata_pct`: share of the chip (0-100) the Q4 mosaic has no data for, copied from the Q4 child item's `ftw:nodata_pct`; absent when the chip has no Q4 mosaic (no mosaic tile covers it, or it was never selected)
- `ftw:season`: which crop-calendar window (or mosaic quarter) a child imagery item covers
- `ftw:source`: satellite mission the imagery came from
- `ftw:summer_harvest_day`: WorldCereal crop calendar: summer crops' end of season, day of year
- `ftw:summer_planting_day`: WorldCereal crop calendar: summer crops' start of season, day of year
- `ftw:winter_harvest_day`: WorldCereal crop calendar: winter crops' end of season, day of year
- `ftw:winter_planting_day`: WorldCereal crop calendar: winter crops' start of season, day of year (usually in the autumn before harvest)

Label rasters available as item assets: `instance_mask`, `semantic_2class_mask`, `semantic_3class_mask`, `decode_boundary_mask`, `decode_distance_mask`.

About the masks and the files beside them:

- Masks are 2.5 m per pixel, with field boundary lines burned into every pixel they touch (one to two pixels wide).
- The labels are presence-only: they mark fields that exist, not where fields are absent. In the semantic masks, value 3 (`unknown`) marks every pixel that is not a labelled field or boundary line: it may or may not be a field. Boundary lines are 2 in the 3-class mask and 0 in the 2-class mask, wherever they fall. Leave 3 out of losses and metrics rather than reading it as background. The instance mask marks the same pixels 4294967295 (0 stays "not a field"), the DECODE boundary marks them 3 and the DECODE distance NaN.
- The DECODE boundary is the one-pixel inner ring of each field, so it is 2.5 m wide. `decode_distance_max_px` counts 2.5 m mask pixels.
- `field_boundaries` (`<chip>_fields.parquet`): the chip's field outlines as GeoParquet, clipped to the chip and in the mask CRS, with the fields file's columns except its bbox columns.
- `instance_labels` (`<chip>_instance_labels.json`): maps each instance mask value (`instance_value`) to its field's id (`field_id`), and to its crop (`crop_value`) when the masks were built with a crop column. With a crop column every chip has one. Without, only chips whose field ids could not be the mask values (repeated or unusable ids, or a field in separate pieces) have one, and their values are numbered from 1.
- Fields narrower than about two mask pixels (5 m) can have no pixels of their own in the masks, because their boundary lines cover them. They are still in `<chip>_fields.parquet` with their ids, but not in `<chip>_instance_labels.json`.
- 50,608 fields were left out of the masks, boundary lines, per-chip outlines and chip statistics because at least 95% of each lies under fields drawn over it in the instance mask (duplicate or nested polygons the mask can't show). The full fields table (`fields`) still has them.

## Data quality & usage notes

- Field coverage is uneven: the median chip is 45.4% mapped field while the bottom 5% sit at or below 0.9%. Filter on `field_coverage_pct` when sparse chips would skew an evaluation.
- Masks are derived from field outlines mapped for a given year, such as fields digitised over imagery. They hold only the fields that were mapped: a field that was missed, or that changed after it was mapped, is not reflected.
- The labels say where fields are, not where they are not, so unlabelled area in any chip, not only at the edge of the source dataset, may or may not be field.
- Quarterly mosaics are cloudless composites, but where every scene of a quarter was cloudy they have no data (-32768) rather than the chip being dropped; check `ftw:q1_nodata_pct` to `ftw:q4_nodata_pct` on the chip item (or `ftw:nodata_pct` on each quarter's child item).

## Example queries

Every query below was run against this collection when this file was written; the `-- result:` lines are its first rows. Run them from the collection directory.

### Chips with the highest field coverage

```sql
SELECT id, field_coverage_pct FROM read_parquet('es_po_2025_chips.parquet') ORDER BY field_coverage_pct DESC LIMIT 5;
-- result: ftw-30STG6630 | 99.71
-- result: ftw-30STG8444 | 99.62
-- result: ftw-30SUG6686 | 99.61
-- result: ... 2 more rows
```

### Dominant crops across chips

```sql
SELECT hcat_dominant_name_en AS crop, count(*) AS chips FROM read_parquet('es_po_2025_chips.parquet') WHERE hcat_dominant_code IS NOT NULL GROUP BY 1 ORDER BY 2 DESC LIMIT 10;
-- result: OLIVE | 8492
-- result: SOFT WHEAT | 6807
-- result: BARLEY | 4428
-- result: ... 7 more rows
```

### Field polygons intersecting one chip

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS fields FROM read_parquet('es_po_2025_fields.parquet') f, (SELECT geometry FROM read_parquet('es_po_2025_chips.parquet') LIMIT 1) c WHERE ST_Intersects(f.geometry, c.geometry);
-- result: 44
```

## Field embeddings

`es_po_2025_field_embeddings.parquet` has one row per field in `es_po_2025_fields.parquet`, keyed by `id`. For each product it holds the mean (`<product>_mean`) and standard deviation (`<product>_std`, population std) of every embedding dimension over the field's 10 m pixels, as 64-value float lists, and the pixels used (`<product>_pixels`):

- `aef_*`: [AlphaEarth Foundations Satellite Embedding, annual v1](https://source.coop/tge-labs/aef). 64 dimensions; each pixel's vector has unit length. CC-BY-4.0.
- `olmoearth_*`: [OlmoEarth v1.3 embeddings, first 64 of 128 dimensions](https://source.coop/olmoearth/olmoearth-v1-3-embeddings). First 64 of 128 dimensions, which form a complete embedding on their own. Vectors are not normalised. Ai2 asks that 64- and 128-dimension vectors are not compared with each other. [OlmoEarth Artifact License](https://data.source.coop/olmoearth/olmoearth-v1-3-embeddings/LICENSE.txt): cite Ai2, and its use restrictions (Section 2) apply to anything derived from these columns.

A field takes the pixels whose centre is inside it; a field too small to hold one uses every pixel it touches (`pixel_rule = 'touched'`). The values are already dequantised. Fields with no pixels a product covers have no value for it.

```sql
INSTALL spatial; LOAD spatial;
SELECT f.*, e.aef_mean, e.olmoearth_mean FROM read_parquet('es_po_2025_fields.parquet') f
JOIN read_parquet('es_po_2025_field_embeddings.parquet') e USING (id) LIMIT 5;
```

## Related collections

The field boundaries here come from [Spain Declared Crops (Cultivos Declarados SIGPAC)](https://data.source.coop/ftw/harmonized-field-data/es/collection.json); consult it for the original attributes, licensing terms and update cadence.
