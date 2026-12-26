# Agent guide: theoretical 4G data coverage

Every claim in this file is quoted from ARCEP's documentation or measured from the data. Every query was run against the published files. The catalog-wide joins are in the [catalog agent guide](../AGENTS.md).

## What a row is

One coverage multipolygon, as ARCEP ships it in its GeoPackage: one row per commercial operator and network (`operateur_commercial`, `operateur_infra`) and coverage level, and in metropolitan France per department too. The collection has one item per territory; each item's GeoParquet holds every operator's map for that territory. ARCEP: "Les cartes de couverture théorique sont le produit de simulations numériques permettant d'estimer les zones du territoire où un accès au réseau devrait être possible". They are simulations by the operators, not measurements; the measurements are in `qos-measurements`.

`niveau` is TBC (très bonne couverture), BC (bonne couverture) or CL (couverture limitée) in metropolitan France and overseas.

## CRS

Each item is in its territory's CRS, as ARCEP documents it: EPSG:2154 (Lambert-93) in metropolitan France, 5490 in Guadeloupe, Martinique, Saint-Barthélemy and Saint-Martin, 2972 in Guyane, 2975 in La Réunion, 4471 in Mayotte (`proj:code` on each item). Areas in square metres come straight from `ST_Area`. To test WGS 84 points, transform the points to the item's CRS (see the catalog guide), not the polygons. The geometries are large: a metropolitan feature is one department's coverage with thousands of polygon parts.

## Recipes

```sql
INSTALL spatial; LOAD spatial;
-- Features and polygon parts per operator and level, metropolitan France
SELECT operateur_commercial, operateur_infra, niveau, count(*) AS features,
       sum(ST_NumGeometries(geometry)) AS polygons
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-4g-data/metropole/metropole.parquet')
GROUP BY ALL ORDER BY 1, 2, 3;
```

```sql
INSTALL spatial; LOAD spatial;
-- Covered area per operator and level in one department (48), km², in Lambert-93
SELECT operateur_commercial, operateur_infra, niveau, round(sum(ST_Area(geometry)) / 1e6) AS km2
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-4g-data/metropole/metropole.parquet')
WHERE dept = '48'
GROUP BY ALL ORDER BY 1, 2, 3;
```

Read `items.parquet` for the list of territories and their files:

```sql
SELECT id, "proj:code", "table:row_count"
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-4g-data/items.parquet')
ORDER BY id;
```

## Quirks

- Features of different operators overlap. A union across operators answers "covered by at least one operator", not a coverage share.
- `operateur_nom` is added by this mirror from ARCEP's operator table in documentation_couverture.md.
- Code 64704 (Zeop Mobile, La Réunion) is not in ARCEP's coverage operator table; its name comes from `nom_op` in ARCEP's overseas sites file, which gives the same code.
- Code 34003 (UTS, Saint-Martin) is as the maps give it; ARCEP's coverage operator table lists UTS as 34012, its QoS table as 34003.
- `date` is the quarter end the map describes, as text.
- Metropolitan 4G maps have levels only since 2025 T1. ARCEP's documentation says the overseas 4G maps have none ("Pour le périmètre France d'outremer : les couvertures 4G ne sont pas définies par niveau de qualité"), but the overseas maps mirrored here have TBC, BC and CL rows for every operator.
