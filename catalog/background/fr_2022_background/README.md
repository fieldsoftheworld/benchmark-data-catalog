# France — 2022, background chips

Background chips of France — 2022: grid cells of the region (and a 2 km sea band) where no register of the source has a field, after its class filter, in any year, with the 2022 quarterly mosaics and all-zero label masks.

<!-- browse:start -->
![France — 2022, background chips thumbnail](https://data.source.coop/ftw/benchmark-data/background/fr_2022_background/thumbnail.webp)

Open this collection in the [data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/background/fr_2022_background/collection.json), read the [agent guide](https://source.coop/ftw/benchmark-data/background/fr_2022_background/AGENTS.md), or query [items.parquet](https://data.source.coop/ftw/benchmark-data/background/fr_2022_background/items.parquet) directly.
<!-- browse:end -->

## What is in this collection

This collection holds 1,170 background chips of the source dataset `fr_2022`: grid cells in which no field of the source remains after its class filter, so every label mask is all background (0). They are hard negatives for field boundary models: land without fields, coast and open water.

Where the chips lie (`background_class`):

| where | chips |
| --- | --- |
| land (at least 99% inside admin units; a lake inside one counts as land) | 916 |
| coastal (partly inside admin units) | 148 |
| ocean (outside every admin unit: sea, or a lake no unit covers) | 106 |

Every chip has these label rasters as STAC assets, all of them 0: `instance_mask`, `semantic_2class_mask`, `semantic_3class_mask`, `decode_boundary_mask`, `decode_distance_mask`.

106 chips don't touch any admin unit (they lie at sea) and take the admin names of the nearest one; `admin_nearest_km` gives the distance.

1,170 chips have Sentinel-2 quarterly cloudless mosaics selected for them, one for each quarter (Q1-Q4) of a single year.

## Styles

Ready-made map styles ship with the collection:

- **Chips by where they lie** (the default view): background chips coloured by where they lie: land, coastal or ocean.

## Provenance

- [Institut National de l'Information Géographique et Forestière](https://www.data.gouv.fr/en/datasets/registre-parcellaire-graphique-rpg-contours-des-parcelles-et-ilots-culturaux-et-leur-groupe-de-cultures-majoritaire/): producer, licensor
- [Joint Research Centre, European Commission](https://data.jrc.ec.europa.eu/dataset/b9fb9e67-78a9-4327-9d59-39a928d812d3): producer, licensor
- [Fields of the World](https://fieldsofthe.world): processor
- License (the source dataset's): [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence)
- Source data: [Registre Parcellaire Graphique; Crop Fields France](https://source.coop/ftw/harmonized-field-data/fr) (harmonized field boundaries; STAC [collection.json](https://data.source.coop/ftw/harmonized-field-data/fr/collection.json))
- Chips are 2 km (2,000 m) on a side
- Masks are 2.5 m per pixel on each chip's own UTM zone grid

## Suggested uses

- Hard negatives when training field boundary models, next to the field chips: a model should find no field anywhere in these chips.
- Measuring false positives: the share of a background chip's pixels a model calls field.

## Limitations

- No field means none in the source as declared, after its class filter: land the filter leaves out (such as pasture or forest in some sources) is background here, as it is in the field chips' masks, and a field the source missed can be in a chip.
- Quarterly mosaics are cloudless composites, but where every scene of a quarter was cloudy they have no data (-32768) rather than the chip being dropped; check `ftw:q1_nodata_pct` to `ftw:q4_nodata_pct` on the chip item (or `ftw:nodata_pct` on each quarter's child item).

## Access

`items.parquet` mirrors every chip item, so the whole collection can be queried without walking the catalog:

```sql
INSTALL spatial; LOAD spatial;
SELECT * FROM read_parquet('items.parquet') LIMIT 5;
```

See [AGENTS.md](https://source.coop/ftw/benchmark-data/background/fr_2022_background/AGENTS.md) for the schema, field notes and more queries.
