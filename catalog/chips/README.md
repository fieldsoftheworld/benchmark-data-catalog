# All chips: every benchmark chip across the collections

Every chip of every Fields of the World benchmark collection in one table, one row per collection and chip, with one column per split scheme: split_hash_v1 and split_admin2_v1 give a location the same split in every collection, so collections can be pooled without a location on both sides. The tiles map every chip location by its admin2 split. Each row has its collection's license; background chips (grid cells where no register of the source has a field) have background = true. The landcover_* columns give each chip's land cover from Impact Observatory and Esri's 10m Annual Land Use Land Cover V2 (CC-BY-4.0, credit Impact Observatory): context for error analysis, not labels. The subset_*_rank columns rank chips for nested training subsets: a rank is 0-based within the chip's split_admin2_v1 split, a subset of n chips of a split is the rows of that split with rank < n (the 10k subset is part of the 30k one), 11% of every subset are background chips, and a location (id) has a chip in a subset before any location has a second year. The *_open_* ranks cover public-domain and attribution chips only and are null for the other licenses; the *_all_* ranks cover every chip. The balanced ranks take equal numbers of chips per country, climate zone or crops bin until one runs out; chips with a null country, climate zone or crops share are not a group of their own: within each round they come after the chips that have one. subset_diversity_open_rank takes equal numbers of chips per AlphaEarth embedding cluster (aef_cluster, k-means on the chip embeddings in chips_aef.parquet), to spread a subset over the embedding space; chips without a cluster are ranked like the null keys above.

[Browse in the data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/chips/collection.json) · [map in a PMTiles viewer](https://pmtiles.io/#url=https://data.source.coop/ftw/benchmark-data/chips/chips.pmtiles) · [agent guide](https://source.coop/ftw/benchmark-data/chips/AGENTS.md) · [`chips.parquet`](https://data.source.coop/ftw/benchmark-data/chips/chips.parquet) · [`chips.pmtiles`](https://data.source.coop/ftw/benchmark-data/chips/chips.pmtiles) · [MapLibre style](https://data.source.coop/ftw/benchmark-data/chips/styles/split-admin2.json) · [catalog](https://source.coop/ftw/benchmark-data)

![Chip locations of every collection, coloured by their admin2 split: train green, validation orange, test purple](https://data.source.coop/ftw/benchmark-data/chips/thumbnail.webp)

**3,411,720 chips**, measured from the table's row count.

## Splits across collections

Collections don't have their own splits, except the five `wri_trazo_ml` years, which keep the split their source defines (`ftw:split` on their items, `split` in their chips file). This table gives every chip of every collection one column per split scheme; model code picks the column:

- `split_legacy`: the split each collection published before this table existed, chosen per collection, so a location in several collections (other years of a country, or overlapping regions) can be test in one and train in another. Frozen: every rebuild of the table carries it over from the previous one, and chips added since have none.
- `split_predefined`: the source's own split, for collections whose source defines one.
- `split_hash_v1`: one split per location in every collection, from a stable hash of the chip's 3x3 block of grid cells (80 / 10 / 10 overall). Use it to train and test across collections without a location on both sides.
- `split_admin2_v1`: whole admin2 areas (`unit_admin2_v1`), balanced to 80 / 10 / 10 within each country, so every country with three areas or more without presence-only chips has all three splits, and no area is on both sides. An area with any chip from a presence-only collection is train, since presence-only labels can't be scored; countries whose chips are all presence-only (India and most of Africa) are train only. Frozen once published.

Read one collection's rows with
`SELECT * FROM 'https://data.source.coop/ftw/benchmark-data/chips/chips.parquet' WHERE dataset = 'at_2024'`, or the openly licensed chips with `... WHERE license_category IN ('public-domain', 'attribution', 'share-alike')`.
Rows are sorted by group, dataset and id, so a filter on `dataset` reads few row groups.

## Map

`chips.pmtiles` maps one polygon per location from zoom 7 (layer `chips`), with its `split_admin2_v1`, `split_hash_v1`, whether any of its collections is presence-only, and whether its collections' `split_legacy` values disagree there (`legacy_conflict`). Below zoom 7 its `overview_train`, `overview_val` and `overview_test` layers cluster each split's chip centres separately, each cluster counting its locations. The MapLibre style colours train green, validation orange and test purple; from zoom 7, chips are filled by `split_admin2_v1`, paler where a collection is presence-only, and outlined in red where their `split_legacy` values disagree.

## Columns

- `dataset`: The collection the chip is in (its id, such as at_2024).
- `group`: The group folder the collection is published under: the harmonized source collection it was cut from, or background for a background collection.
- `id`: The chip's cell id on the FTW grid: the same id is the same square of ground in every collection.
- `block`: The chip's 3x3 block of grid cells, the unit split_hash_v1 is drawn for.
- `admin0_iso3`: ISO 3166-1 alpha-3 code of the chip's country (FAO GAUL 2024).
- `admin0_name`: The chip's country (FAO GAUL 2024).
- `admin1_name`: The chip's first-level administrative unit (FAO GAUL 2024).
- `admin2_name`: The chip's second-level administrative unit (FAO GAUL 2024).
- `license`: The collection's license, an SPDX id or other.
- `license_url`: The collection's own license link (the SPDX page for a standard id).
- `license_category`: The license sorted for filtering: public-domain, attribution and share-alike allow any use, including commercial; then non-commercial, restricted, and unknown where the terms aren't judged yet.
- `presence_only`: The collection's ftw:presence_only: its labels mark fields that exist, not where fields are absent.
- `background`: The collection's ftw:background: a background chip, a grid cell where no register of the source has a field, after its class filter; its masks are all 0.
- `split_legacy`: What the collection published before this table (a seeded block3x3 or predefined split). Frozen, so chips added later are null.
- `split_predefined`: The source's own split, for collections whose source defines one.
- `split_hash_v1`: train, val or test from a stable hash of the chip's block, 80/10/10: a location has the same split in every collection and year.
- `unit_admin2_v1`: The unit split_admin2_v1 assigns: the chip's admin2 area (its admin1 when it has no admin2 name, or its block where a country has too few admin2 areas to balance).
- `split_admin2_v1`: train, val or test for whole admin2 units, balanced to 80/10/10 within each country. A unit with a presence-only chip is train.
- `landcover_year`: Year of the Impact Observatory land-cover map read for the chip: the collection's year, else the nearest year IO has (chips after 2023 use 2023). Empty where IO has no map. Context for error analysis, not a label; Impact Observatory and Esri 10m Annual Land Use Land Cover V2, CC-BY-4.0. Valid pixels are those with an IO class (not nodata); the class percentages are shares of them.
- `landcover_year_exact`: true when landcover_year is the collection's year, false when the land may have changed in between.
- `landcover_dominant`: Name of the IO land-cover class with the most valid pixels in the chip, one of the classes of the landcover_<class>_pct columns.
- `landcover_water_pct`: Percent of the chip's valid IO land-cover pixels in the class Water.
- `landcover_trees_pct`: Percent of the chip's valid IO land-cover pixels in the class Trees.
- `landcover_flooded_vegetation_pct`: Percent of the chip's valid IO land-cover pixels in the class Flooded vegetation.
- `landcover_crops_pct`: Percent of the chip's valid IO land-cover pixels in the class Crops.
- `landcover_built_area_pct`: Percent of the chip's valid IO land-cover pixels in the class Built area.
- `landcover_bare_ground_pct`: Percent of the chip's valid IO land-cover pixels in the class Bare ground.
- `landcover_snow_ice_pct`: Percent of the chip's valid IO land-cover pixels in the class Snow/ice.
- `landcover_clouds_pct`: Percent of the chip's valid IO land-cover pixels in the class Clouds.
- `landcover_rangeland_pct`: Percent of the chip's valid IO land-cover pixels in the class Rangeland.
- `landcover_nodata_pct`: Percent of the chip's counted IO land-cover pixels with no class.
- `geometry`: The chip's footprint (OGC:CRS84).
- `bbox`: The footprint's bounding box.
- `climate_zone`: Koppen-Geiger symbol of the chip's climate zone, such as Cfb or BWh. Koppen-Geiger climate zone of the chip's location from the present-day (1991-2020) 1 km map of Beck et al. 2023, CC-BY-4.0: the majority class of the land pixels in the chip's bounding box, or the nearest land pixel within 10 pixels (about 10 km). Null for a chip farther out at sea.
- `climate_zone_code`: Class number of climate_zone in the map's legend, 1 (Af) to 30 (EF). Koppen-Geiger climate zone of the chip's location from the present-day (1991-2020) 1 km map of Beck et al. 2023, CC-BY-4.0: the majority class of the land pixels in the chip's bounding box, or the nearest land pixel within 10 pixels (about 10 km). Null for a chip farther out at sea.
- `climate_zone_name`: Description of climate_zone in the map's legend, such as Temperate, no dry season, warm summer. Koppen-Geiger climate zone of the chip's location from the present-day (1991-2020) 1 km map of Beck et al. 2023, CC-BY-4.0: the majority class of the land pixels in the chip's bounding box, or the nearest land pixel within 10 pixels (about 10 km). Null for a chip farther out at sea.
- `field_count`: Number of fields in the chip. Counted over the fields the masks were burned from (after the class filter), those overlapping the chip by at least 1 m2. For presence-only collections the values are lower bounds: unlabeled fields are not counted. 0 for background chips and chips without fields.
- `field_coverage_pct`: Share of the chip's area covered by its fields, in percent, rounded to a whole number; any coverage above 0 is at least 1, so it is 0 only without fields. Counted over the fields the masks were burned from (after the class filter), those overlapping the chip by at least 1 m2. For presence-only collections the values are lower bounds: unlabeled fields are not counted. 0 for background chips and chips without fields.
- `field_area_mean_m2`: Mean area of the chip's fields, in square metres. Areas are of the whole field, not clipped to the chip, one value per field (equal-area projection). Rounded to whole m2. Counted over the fields the masks were burned from (after the class filter), those overlapping the chip by at least 1 m2. For presence-only collections only the labeled fields are included. Null for background chips and chips without fields.
- `field_area_p25_m2`: 25th percentile of the area of the chip's fields, in square metres. Areas are of the whole field, not clipped to the chip, one value per field (equal-area projection). Rounded to whole m2. Counted over the fields the masks were burned from (after the class filter), those overlapping the chip by at least 1 m2. For presence-only collections only the labeled fields are included. Null for background chips and chips without fields.
- `field_area_median_m2`: Median area of the chip's fields, in square metres. Areas are of the whole field, not clipped to the chip, one value per field (equal-area projection). Rounded to whole m2. Counted over the fields the masks were burned from (after the class filter), those overlapping the chip by at least 1 m2. For presence-only collections only the labeled fields are included. Null for background chips and chips without fields.
- `field_area_p75_m2`: 75th percentile of the area of the chip's fields, in square metres. Areas are of the whole field, not clipped to the chip, one value per field (equal-area projection). Rounded to whole m2. Counted over the fields the masks were burned from (after the class filter), those overlapping the chip by at least 1 m2. For presence-only collections only the labeled fields are included. Null for background chips and chips without fields.
- `field_area_hist_ha`: Histogram of the area of the chip's fields: 10 counts over the bin edges 0.1, 0.5, 1, 2, 5, 10, 20, 50 and 100, in hectares (below 0.1, then each interval, then 100 and above); the edges are in the file metadata (ftw:field_area_hist_edges_ha). Areas are of the whole field, not clipped to the chip, one value per field (equal-area projection). Counted over the fields the masks were burned from (after the class filter), those overlapping the chip by at least 1 m2. For presence-only collections only the labeled fields are included. All counts are 0 for background chips and chips without fields.
- `aef_cluster`: Index (0 to 9999) of the k-means cluster of the chip's AlphaEarth embedding, the stratum of subset_diversity_open_rank. The clusters are k-means (K = 10,000) on the unit-length chip means in chips_aef.parquet, trained on the open train chips; every embedded chip is assigned to its nearest centroid. A location's other years have the cluster of its embedded row. Null for the chips of locations with no openly licensed year (not embedded) and for a chip without an AlphaEarth tile. AlphaEarth Foundations Satellite Embedding dataset by Google and Google DeepMind, CC-BY-4.0.
- `continent`: UN M49 region of admin0_iso3: Africa, Americas, Asia, Europe or Oceania (Antarctica for ATA). Null without a known country.
- `subset_random_rank`: Rank for a random training subset. Null for chips that are not openly licensed. See the collection description for how ranks work.
- `subset_country_open_rank`: Rank for a training subset balanced by country (admin0_iso3). Null for chips that are not openly licensed. See the collection description for how ranks work.
- `subset_country_all_rank`: Rank for a training subset balanced by country (admin0_iso3), for chips of every license. See the collection description for how ranks work.
- `subset_climate_open_rank`: Rank for a training subset balanced by climate_zone. Null for chips that are not openly licensed. See the collection description for how ranks work.
- `subset_climate_all_rank`: Rank for a training subset balanced by climate_zone, for chips of every license. See the collection description for how ranks work.
- `subset_landcover_open_rank`: Rank for a training subset balanced by the share of crops, in four bins of landcover_crops_pct: 0-25, 25-50, 50-75 and 75-100. Null for chips that are not openly licensed. See the collection description for how ranks work.
- `subset_diversity_open_rank`: Rank for a training subset balanced by AlphaEarth embedding cluster (aef_cluster), openly licensed chips only. Null for chips that are not openly licensed. See the collection description for how ranks work.

[`chips_aef.parquet`](https://data.source.coop/ftw/benchmark-data/chips/chips_aef.parquet) holds each chip location's AlphaEarth embedding (`aef_mean`, `aef_std`), the input of `aef_cluster`: The mean and std of the 64 AlphaEarth Foundations annual embedding dimensions over each chip, one row per location and split_admin2_v1 split: the round-1 row (one (dataset, id) of the chips table) of the openly licensed locations, the chips that aef_cluster and subset_diversity_open_rank are built from. A repeat year of a location has no row of its own: use the row with the same split and id. A few chips (6 in the first build) have no AlphaEarth tile and null vectors. AlphaEarth Foundations Satellite Embedding dataset by Google and Google DeepMind, CC-BY-4.0. Its columns:

- `dataset`: The collection of the row embedded for this location: its round-1 row (the one ranked first for subset_diversity_open_rank).
- `id`: The chip's cell id on the FTW grid, as in the chips table.
- `aef_year`: Year of the AlphaEarth annual embedding read for the chip: the collection's year.
- `aef_pixels`: Number of valid 10 m AlphaEarth pixels whose centre is inside the chip. 0 for a chip without an AlphaEarth tile, whose vectors are null.
- `aef_mean`: Mean of each of the 64 AlphaEarth dimensions over the chip's pixels (float32). Not unit length: it is shorter the less the pixels agree; null without pixels. AlphaEarth Foundations Satellite Embedding dataset by Google and Google DeepMind, CC-BY-4.0.
- `aef_std`: Population standard deviation of each of the 64 AlphaEarth dimensions over the chip's pixels (float32). Null without pixels. AlphaEarth Foundations Satellite Embedding dataset by Google and Google DeepMind, CC-BY-4.0.

## License

The table mixes licenses, so the collection's license is `other`: each row has its own collection's `license` and `license_url` (the collection's own license link, the SPDX page for a standard id), and `license_category` sorts them for filtering: `public-domain`, `attribution` and `share-alike` allow any use, including commercial; then `non-commercial`, `restricted`, and `unknown` where the terms aren't judged yet. A chip is published under the terms of the collection it is in.

## Provenance

Derived from the published collections: [ftw-dataset-tools](https://github.com/fieldsoftheworld/ftw-dataset-tools) (`ftwd chips-table`, `ftwd chips-tiles`) reads every collection's `<id>_chips.parquet` and carries the frozen splits from the previously published table, run by `tools/chips_table.py` and `tools/chips_tiles.py` in the [source repository](https://github.com/fieldsoftheworld/benchmark-data-catalog). The [catalog](https://source.coop/ftw/benchmark-data) lists every collection.
