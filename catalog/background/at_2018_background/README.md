# Austria — 2018, background chips

Background chips of Austria — 2018: grid cells of the region where no register of the source has a field, after its class filter, in any year, with the 2018 quarterly mosaics and all-zero label masks.

<!-- browse:start -->
![Austria — 2018, background chips thumbnail](https://data.source.coop/ftw/benchmark-data/background/at_2018_background/thumbnail.webp)

Open this collection in the [data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/background/at_2018_background/collection.json), read the [agent guide](https://source.coop/ftw/benchmark-data/background/at_2018_background/AGENTS.md), or query [items.parquet](https://data.source.coop/ftw/benchmark-data/background/at_2018_background/items.parquet) directly.
<!-- browse:end -->

## What is in this collection

This collection holds 505 background chips of the source dataset `at_2018`: grid cells in which no field of the source remains after its class filter, so every label mask is all background (0). They are hard negatives for field boundary models: land without fields.

Where the chips lie (`background_class`):

| where | chips |
| --- | --- |
| land (at least 99% inside admin units; a lake inside one counts as land) | 505 |

Every chip has these label rasters as STAC assets, all of them 0: `instance_mask`, `semantic_2class_mask`, `semantic_3class_mask`, `decode_boundary_mask`, `decode_distance_mask`.

505 chips have Sentinel-2 quarterly cloudless mosaics selected for them, one for each quarter (Q1-Q4) of a single year.

## Styles

Ready-made map styles ship with the collection:

- **Chips by where they lie** (the default view): background chips coloured by where they lie: land, coastal or ocean.

## Provenance

- [Agrarmarkt Austria](https://geometadatensuche.inspire.gv.at/metadatensuche/inspire/api/records/9db8a0c3-e92a-4df4-9d55-8210e326a7ed): producer, licensor
- [Joint Research Centre, European Commission](https://data.jrc.ec.europa.eu/dataset/b9fb9e67-78a9-4327-9d59-39a928d812d3): producer, licensor
- [Fields of the World](https://fieldsofthe.world): processor
- License (the source dataset's): [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html)
- Source data: [Field boundaries for Austria](https://source.coop/ftw/harmonized-field-data/at) (harmonized field boundaries; STAC [collection.json](https://data.source.coop/ftw/harmonized-field-data/at/collection.json))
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

See [AGENTS.md](https://source.coop/ftw/benchmark-data/background/at_2018_background/AGENTS.md) for the schema, field notes and more queries.
