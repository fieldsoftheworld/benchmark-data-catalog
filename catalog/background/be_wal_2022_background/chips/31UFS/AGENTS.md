# Belgium, Wallonia — 2022, background chips — MGRS square 31UFS

## Overview

This is a sub-catalog of chips in MGRS 100 km square 31UFS. See the [collection agent guide](https://source.coop/ftw/benchmark-data/background/be_wal_2022_background/AGENTS.md) for the full collection.

## Accessing the data

Query this square's items out of the collection's `items.parquet`, filtered on the square prefix of the item id:

```sql
SELECT * FROM read_parquet('https://data.source.coop/ftw/benchmark-data/background/be_wal_2022_background/items.parquet') WHERE id LIKE 'ftw-31UFS%';
```

## Schema & field notes

Every column and property is documented in the [collection agent guide](https://source.coop/ftw/benchmark-data/background/be_wal_2022_background/AGENTS.md); nothing here is specific to this square.

## Data quality & usage notes

Every data quality note in the [collection agent guide](https://source.coop/ftw/benchmark-data/background/be_wal_2022_background/AGENTS.md) applies equally to this square.

## Example queries

See the [collection agent guide](https://source.coop/ftw/benchmark-data/background/be_wal_2022_background/AGENTS.md) for worked examples against the full collection; the query above scopes any of them to this square.

## Related collections

See the [collection agent guide](https://source.coop/ftw/benchmark-data/background/be_wal_2022_background/AGENTS.md) for related collections and the source field boundary data.
