# Agent guide: crowdsourced mobile measurements (Speedchecker)

Every claim in this file is quoted from ARCEP's documentation or measured from the data. Every query was run against the published files. The catalog-wide joins are in the [catalog agent guide](../AGENTS.md).

## What a row is

One throughput test that Speedchecker users ran, delivered to ARCEP for the quarter in `source_file`. The file uses ARCEP's QoS column names but fills only a few: the operator, the test (`protocole` DOWNLOAD or UPLOAD), the throughput and the location. Columns with no value in any row are dropped. The file has no test date.

The same quarter's Ookla file is not mirrored: ARCEP's documentation says its contents "may not be copied, redistributed, or used for commercial purposes ... without express written permission".

## Quirks

- Crowdsourced tests are not a sample design: phones, places and times are the users' own. ARCEP: "Les protocoles de mesure reconnus par l'Arcep sont décrits dans le kit du régulateur".
- `operator` names are short (`Orange`, `SFR`, `Bouygues`, `Free`).
- Coordinates are rounded in the source (two decimals, about 1 km); points stack on a grid.

## Recipes

Median throughput by operator and direction:

```sql
SELECT operator, protocole, count(*) AS tests,
       round(median(coalesce(bitrate_dl, bitrate_ul)), 1) AS median_mbps
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/crowdsourcing-measurements/crowdsourcing-measurements.parquet')
GROUP BY ALL ORDER BY operator, protocole;
```
