# Agent guide: targeted coverage scheme: points to cover

Every claim in this file is quoted from ARCEP's documentation or measured from the data. Every query was run against the published files. The catalog-wide joins are in the [catalog agent guide](../AGENTS.md).

## What a row is

One point of interest (POI) that a decree (arrêté) requires one or more operators to cover under the New Deal mobile targeted coverage scheme (dispositif de couverture ciblée). Points with the same `id_dossier` form one zone to cover; `nb_sites_dossier` is the number of sites planned for it. The columns `20801`, `20810`, `20815` and `20820` flag the designated operators (Orange, SFR, Free Mobile, Bouygues Telecom).

Geometry from ARCEP's `x_lambert_93` and `y_lambert_93` (EPSG:2154). `origine_coordonnees` says where the coordinates come from (the decree, or ARCEP at the commune's chief town or another settlement); ARCEP: "Les coordonnées des 300 premiers points d'intérêts ne figurent pas dans les arrêtés et ont été recalculés à titre indicatif".

## Quirks

- Quote the operator columns: `"20801"`.
- `NA` in the source is NULL here.
- `date_publication_arrete` is text, `DD/MM/YYYY`.

## Recipes

Points per decree year and how many name each operator:

```sql
SELECT left(num_arrete, 4) AS year, count(*) AS points,
       sum("20801") AS orange, sum("20810") AS sfr, sum("20815") AS free, sum("20820") AS bouygues
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/targeted-coverage-zones/targeted-coverage-zones.parquet')
GROUP BY ALL ORDER BY year;
```

Points with their zone's sites in service (join on `id_dossier`):

```sql
SELECT z.id_dossier, any_value(z.nom_dossier) AS zone, count(DISTINCT z.id_point) AS points,
       count(DISTINCT s.numero_site) FILTER (WHERE s.sites_mes = 1) AS sites_in_service
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/targeted-coverage-zones/targeted-coverage-zones.parquet') z
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/targeted-coverage-sites/targeted-coverage-sites.parquet') s USING (id_dossier)
GROUP BY ALL ORDER BY points DESC LIMIT 10;
```
