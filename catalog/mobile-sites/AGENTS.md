# Agent guide: mobile network sites

Every claim in this file is quoted from ARCEP's documentation or measured from the data. Every query was run against the published files. The catalog-wide joins are in the [catalog agent guide](../AGENTS.md).

## What a row is

One site of one operator: ARCEP's "sites 2G/3G/4G/5G ouverts commercialement en France, dont la puissance isotrope rayonnée équivalente (PIRE) est supérieure à 5W", as the operators report them each quarter. A shared site (mutualisé) is one row per operator, each with its own `id_station_anfr`. The metropolitan and overseas files are merged; `source_file` names each row's file. The overseas file lacks six metropolitan-only columns (`id_site_partage`, `mes_4g_trim`, `site_ZB`, `site_DCC`, `site_strategique`, `site_capa_240mbps`), which are NULL on its rows.

## CRS

The geometry is ARCEP's `latitude` and `longitude` (WGS 84, OGC:CRS84). `x` and `y` are kept as ARCEP gives them, in a different projection in each territory; `xy_epsg` names it (2154 metropolitan France, 5490, 2972, 2975, 4471, 32620 overseas).

## Recipes

5G sites by operator, the question in the portolan-data issue:

```sql
SELECT nom_op, count(*) AS sites_5g
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/mobile-sites/mobile-sites.parquet')
WHERE site_5g = 1
GROUP BY nom_op
ORDER BY sites_5g DESC;
```

5G sites per band, metropolitan operators:

```sql
SELECT nom_op,
       sum(site_5g_700_m_hz) AS b700, sum(site_5g_2100_m_hz) AS b2100,
       sum(site_5g_3500_m_hz) AS b3500
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/mobile-sites/mobile-sites.parquet')
WHERE site_5g = 1 AND source_file LIKE '%Metropole%'
GROUP BY nom_op ORDER BY nom_op;
```

ARCEP's count table, the national totals at the newest date:

```sql
SELECT nom_operateur, nb_sites5G_total
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/mobile-sites/sites-5g-counts.parquet')
WHERE NIVGEO = 'FRNAT'
  AND date = (SELECT max(date) FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/mobile-sites/sites-5g-counts.parquet'))
ORDER BY nb_sites5G_total DESC;
```

Join sites to coverage on the operator code: `code_op` = `operateur` in the `coverage-*` collections.

## Quirks

- `nom_op` is `Orange` here and `Orange France` in the coverage maps; join on `code_op`.
- The flags (`site_2g` ... `site_5g_3500_m_hz`) are integers 0 or 1, as ARCEP writes them.
- `date_ouverturecommerciale_5g` is text: an ISO timestamp (`2025-02-10T00:00:00Z`) in the metropolitan rows, `YYYY-MM-DD` in the overseas rows. `left(date_ouverturecommerciale_5g, 10)::DATE` reads both.
- The count table's band columns changed in 2026 T1 (ARCEP: "Jusqu'au 2025 T4, les colonnes nb_sites5G_* étaient les suivantes"); the file now has `nb_sites5G_freq_700_MHz`, `nb_sites5G_freq_2100_MHz` and `nb_sites5G_freq_3500_MHz`.
