# Lithuania — 2024, background chips

## Overview

Background chips of Lithuania — 2024: grid cells of the region (and a 2 km sea band) where no register of the source has a field, after its class filter, in any year, with the 2024 quarterly mosaics and all-zero label masks.

This collection holds 310 background chips of the source dataset `lt_2024`: grid cells in which no field of the source remains after its class filter, so every label mask is all background (0). They are hard negatives for field boundary models: land without fields, coast and open water.

License (the source dataset's): [Non-commercial use only (National Paying Agency, Lithuania)](https://www.geoportal.lt/metadata-catalog/catalog/search/resource/details.page?uuid=%7B7AF3F5B2-DC58-4EC5-916C-813E994B2DCF%7D).

## Accessing the data

Browse the collection in the [Portolan data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/background/lt_2024_background/collection.json), or read the files below straight from [collection.json](https://data.source.coop/ftw/benchmark-data/background/lt_2024_background/collection.json).

The collection ships these files alongside `collection.json`:

| file | what it is |
| --- | --- |
| `lt_2024_background_chips.parquet` | Chip definitions |
| `items.parquet` | STAC items in GeoParquet format (collection mirror) |
| `chips.pmtiles` | Chips (PMTiles) |
| `styles/background.json` | Chips by where they lie |

Query them with DuckDB from inside the collection directory, so the relative paths below resolve:

```sql
INSTALL spatial; LOAD spatial;
SELECT * FROM read_parquet('items.parquet') LIMIT 5;
```

## Schema & field notes

Columns in the chips table:

- `id`: chip identifier; matches the STAC item id (with the year suffix stripped)
- `background`: true for a background chip: a grid cell with no field after the class filter, so its masks are all background
- `source_dataset`: for a background chip, the dataset whose region and year it was selected for
- `background_class`: for a background chip, where it lies: land (at least 99% inside admin units, lakes inside one included), coastal (partly inside) or ocean (outside every unit)
- `field_coverage_pct`: percent of the chip's area covered by mapped field polygons
- `hcat_dominant_code`: empty for background chips, which have no field
- `hcat_dominant_name_en`: empty for background chips, which have no field
- `hcat_dominant_pct`: empty for background chips, which have no field
- `hcat_top`: empty for background chips, which have no field
- `admin0_iso3`: ISO 3166-1 alpha-3 code of the country: the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out); GAUL gives disputed areas its own x-prefixed codes such as xJK
- `admin0_name`: country: the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `admin1_name`: first-level administrative unit (state, province, region): the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `admin2_name`: second-level administrative unit (district, county, department): the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `admin_nearest_km`: for a chip that touches no GAUL unit (at sea), the distance in km from its centre to the unit its admin names come from, the nearest one; empty for every other chip
- `geometry`: the chip footprint, a square polygon in EPSG:4326
- `bbox`: bounding box of the chip footprint

FTW properties on each STAC item:

- `ftw:admin0_iso3`: ISO 3166-1 alpha-3 code of the country: the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out); GAUL gives disputed areas its own x-prefixed codes such as xJK
- `ftw:admin0_name`: country: the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `ftw:admin1_name`: first-level administrative unit (state, province, region): the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `ftw:admin2_name`: second-level administrative unit (district, county, department): the unit containing the chip's centre, or the one it overlaps most when its centre is in none (FAO GAUL 2024). Empty when GAUL has no name for the unit (as in regions without districts) or when the chip touches no unit (offshore, or on islands and coastline GAUL leaves out)
- `ftw:admin_nearest_km`: for a chip that touches no GAUL unit (at sea), the distance in km from its centre to the unit its admin names come from, the nearest one; empty for every other chip
- `ftw:background`: true for a background chip: a grid cell with no field after the class filter, so its masks are all background
- `ftw:background_class`: for a background chip, where it lies: land (at least 99% inside admin units, lakes inside one included), coastal (partly inside) or ocean (outside every unit)
- `ftw:calendar_year`: calendar year of the crop cycle the chip documents
- `ftw:field_coverage_pct`: percent of the chip's area covered by mapped field polygons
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
- `ftw:source_dataset`: for a background chip, the dataset whose region and year it was selected for
- `ftw:summer_harvest_day`: WorldCereal crop calendar: summer crops' end of season, day of year
- `ftw:summer_planting_day`: WorldCereal crop calendar: summer crops' start of season, day of year
- `ftw:winter_harvest_day`: WorldCereal crop calendar: winter crops' end of season, day of year
- `ftw:winter_planting_day`: WorldCereal crop calendar: winter crops' start of season, day of year (usually in the autumn before harvest)

Label rasters available as item assets, all of them 0: `instance_mask`, `semantic_2class_mask`, `semantic_3class_mask`, `decode_boundary_mask`, `decode_distance_mask`.

## Data quality & usage notes

- No field means none in the source as declared, after its class filter: land the filter leaves out (such as pasture or forest in some sources) is background here, as it is in the field chips' masks, and a field the source missed can be in a chip.
- Every mask is all 0. Score a model on these chips by the pixels it calls field (false positives); there is nothing to recall.
- Quarterly mosaics are cloudless composites, but where every scene of a quarter was cloudy they have no data (-32768) rather than the chip being dropped; check `ftw:q1_nodata_pct` to `ftw:q4_nodata_pct` on the chip item (or `ftw:nodata_pct` on each quarter's child item).

## Example queries

Every query below was run against this collection when this file was written; the `-- result:` lines are its first rows. Run them from the collection directory.

### Chips by where they lie

```sql
SELECT background_class, count(*) AS chips FROM read_parquet('lt_2024_background_chips.parquet') GROUP BY 1 ORDER BY 2 DESC;
-- result: land | 269
-- result: coastal | 28
-- result: ocean | 13
```

### Chips per admin unit

```sql
SELECT admin1_name, admin2_name, count(*) AS chips FROM read_parquet('lt_2024_background_chips.parquet') GROUP BY ALL ORDER BY 3 DESC LIMIT 5;
-- result: Alytaus apskr. | Varėnos R. Sav. | 57
-- result: Vilniaus apskr. | Švenčionių R. Sav. | 23
-- result: Klaipėdos apskr. | Neringos Sav. | 21
-- result: ... 2 more rows
```

### Offshore chips named after the nearest admin unit

```sql
SELECT id, admin2_name, admin_nearest_km FROM read_parquet('lt_2024_background_chips.parquet') WHERE admin_nearest_km IS NOT NULL ORDER BY admin_nearest_km DESC LIMIT 5;
-- result: ftw-34UEH0206 | Palangos M. Sav. | 1.863
-- result: ftw-34UEG0850 | Neringos Sav. | 1.706
-- result: ftw-34UEG0636 | Neringos Sav. | 1.668
-- result: ... 2 more rows
```

## Related collections

The field collection of the same source and year is [lt_2024](https://source.coop/ftw/benchmark-data/lt/lt_2024).

These chips have no field in [Lithuania crop fields](https://data.source.coop/ftw/harmonized-field-data/lt/collection.json); its fields are in the field collection `lt_2024`.
