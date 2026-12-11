# Germany, Lower Saxony/Bremen/Hamburg — 2025, background chips — MGRS square 32UND

## Overview

This is a sub-catalog of chips in MGRS 100 km square 32UND. See the [collection agent guide](https://source.coop/ftw/benchmark-data/background/de_nds_2025_background/AGENTS.md) for the full collection.

## Accessing the data

Query this square's items out of the collection's `items.parquet`, filtered on the square prefix of the item id:

```sql
SELECT * FROM read_parquet('https://data.source.coop/ftw/benchmark-data/background/de_nds_2025_background/items.parquet') WHERE id LIKE 'ftw-32UND%';
```

## Schema & field notes

Every column and property is documented in the [collection agent guide](https://source.coop/ftw/benchmark-data/background/de_nds_2025_background/AGENTS.md); nothing here is specific to this square.

## Data quality & usage notes

Every data quality note in the [collection agent guide](https://source.coop/ftw/benchmark-data/background/de_nds_2025_background/AGENTS.md) applies equally to this square.

## Example queries

See the [collection agent guide](https://source.coop/ftw/benchmark-data/background/de_nds_2025_background/AGENTS.md) for worked examples against the full collection; the query above scopes any of them to this square.

## Related collections

See the [collection agent guide](https://source.coop/ftw/benchmark-data/background/de_nds_2025_background/AGENTS.md) for related collections and the source field boundary data.
