# Agent guide: targeted coverage scheme: sites

Every claim in this file is quoted from ARCEP's documentation or measured from the data. Every query was run against the published files. The catalog-wide joins are in the [catalog agent guide](../AGENTS.md).

## What a row is

One site planned or built to cover a targeted coverage zone (`id_dossier`). ARCEP: "Pour obtenir le nombre de site mis en service par opérateur : filtrer les données sur sites_mes=1 et comptabiliser les données de la colonne de chaque opérateur." The status columns `sites_mes`, `sites_6_mois`, `sites_6_24_mois` and `sites_attente_deploiement` are mutually exclusive. `op_leader` is the lead operator's MCC-MNC code.

Geometry from `x_lambert_93` and `y_lambert_93` (EPSG:2154). Sites with no coordinates yet keep a NULL geometry.

## Quirks

- Quote the operator columns: `"20801"`.
- A site in several departments lists each in `region`, `departement` and `insee_dep`, separated by " / ".

## Recipes

Sites in service per operator, as ARCEP says to count them:

```sql
SELECT sum("20801") AS orange, sum("20810") AS sfr, sum("20815") AS free, sum("20820") AS bouygues
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/targeted-coverage-sites/targeted-coverage-sites.parquet')
WHERE sites_mes = 1;
```
