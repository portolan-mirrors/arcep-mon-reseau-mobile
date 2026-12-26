# Agent guide: theoretical 5G data coverage

Every claim in this file is quoted from ARCEP's documentation or measured from the data. Every query was run against the published files. The catalog-wide joins are in the [catalog agent guide](../AGENTS.md).

## What a row is

One coverage multipolygon, as ARCEP ships it in its GeoPackage: one row per commercial operator and network (`operateur_commercial`, `operateur_infra`), and in metropolitan France per department too. One item per territory holds every operator's map for it. These are the operators' simulations, not measurements; for measurements use `qos-measurements`.

These maps have no coverage level: `niveau` is NULL on every row.

## CRS

Each item is in its territory's projected CRS (`proj:code`; the list and the point-in-polygon pattern are in the catalog guide), so `ST_Area` gives square metres. A metropolitan feature is one department's coverage with thousands of polygon parts: filter on `dept` before any geometry work.

## Recipes

```sql
INSTALL spatial; LOAD spatial; SET enable_progress_bar = false;
-- Features and polygon parts per operator, metropolitan France
SELECT operateur_commercial, operateur_infra, niveau, count(*) AS features,
       sum(ST_NumGeometries(geometry)) AS polygons
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-5g-data/metropole/metropole.parquet')
GROUP BY ALL ORDER BY 1, 2, 3;
```

```sql
INSTALL spatial; LOAD spatial; SET enable_progress_bar = false;
-- Covered area per operator in one department (48), km², in Lambert-93
SELECT operateur_commercial, operateur_infra, niveau, round(sum(ST_Area(geometry)) / 1e6) AS km2
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-5g-data/metropole/metropole.parquet')
WHERE dept = '48'
GROUP BY ALL ORDER BY 1, 2, 3;
```

Read `items.parquet` for the list of territories and their files:

```sql
SELECT id, "proj:code", "table:row_count"
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-5g-data/items.parquet')
ORDER BY id;
```

## Quirks

- Features of different operators overlap. A union across operators answers "covered by at least one operator", not a coverage share.
- `operateur_nom` is added by this mirror from ARCEP's operator table in documentation_couverture.md.
- Code 64740 is as the Zeop 5G map gives it, in `operateur` and in `operateur_infra` (where other maps give a short code); every other Zeop map gives 64704. The name Zeop Mobile follows the map's `operateur_commercial` ZEOP. The row is Zeop's own coverage, not roaming, although `operateur_commercial = operateur_infra` is false for it.
- `date` is the quarter end the map describes, as text.
- ARCEP's documentation says the 5G maps are not published ("Les cartes 5G ne sont actuellement pas mises à disposition"), but ARCEP's store holds them. ARCEP refreshes each territory on its own schedule, so the items can differ in vintage; each item's `date` column gives its quarter, and territories with no item have no 5G map.
