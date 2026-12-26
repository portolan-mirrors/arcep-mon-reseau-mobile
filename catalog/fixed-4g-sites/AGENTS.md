# Agent guide: fixed 4G extension scheme: sites

Every claim in this file is quoted from ARCEP's documentation or measured from the data. Every query was run against the published files. The catalog-wide joins are in the [catalog agent guide](../AGENTS.md).

## What a row is

One site of the fixed 4G extension scheme (dispositif d'extension de la 4G fixe): a zone where Orange (`20801`) or SFR (`20810`) must offer fixed 4G home internet. Each point is the zone centroid (ARCEP: "Coordonnée x du barycentre de la zone à couvrir"). The status columns are those of the targeted coverage sites.

Geometry from `x_lambert_93` and `y_lambert_93` (EPSG:2154); rows with no coordinates keep a NULL geometry.

## Quirks

- `date_publication_arrete` is text as ARCEP writes it, for example `28-déc-19`.
- The source's trailing separator adds an empty unnamed column; it is dropped.

## Recipes

Sites in service per operator and decree:

```sql
SELECT num_arrete, sum("20801") FILTER (WHERE sites_mes = 1) AS orange_in_service,
       sum("20810") FILTER (WHERE sites_mes = 1) AS sfr_in_service, count(*) AS sites
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/fixed-4g-sites/fixed-4g-sites.parquet')
GROUP BY ALL ORDER BY num_arrete;
```
