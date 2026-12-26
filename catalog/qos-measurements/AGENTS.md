# Agent guide: ARCEP quality of service measurements

Every claim in this file is quoted from ARCEP's documentation or measured from the data. Every query was run against the published files. The catalog-wide joins are in the [catalog agent guide](../AGENTS.md).

## What a row is

One test of ARCEP's newest annual campaign. `protocole` says which test (WEB, SMS, VOIX, DOWNLOAD, STREAM, UPLOAD, OTT, LATENCY in the 2026 files), and only the columns that test uses are filled; ARCEP: "Lorsqu'une mesure n'est pas concernée par un champ, la valeur est à Null". `source_file` keeps ARCEP's split by zone (Metropole, Outremer), usage (voix, data) and setting (habitations, transports). `situation` says how the test was made: INCAR, INTRAIN, OUTDOOR or INDOOR.

The geometry is the start point (`longitude_start`, `latitude_start`, WGS 84). The end point stays in `longitude_end` and `latitude_end`.

## Quirks

- Filter on `protocole` before any average: `bitrate_dl` exists only for download tests, `min_mos_couple` only for calls.
- Success flags (`download_ok`, `upload_ok`, `crspa`, `sms_success`, `loaded_in_less_5_secondes` ...) are 0 or 1; their mean is a success rate.
- `operator` names are short (`Orange`, `Free`, `Bouygues`, `SFR`, and the overseas operators). `mcc_start` and `mnc_start` are the network the phone was on when the test started, not always the operator tested, and the MNC comes both with and without its leading zero (`1` and `01` for Orange); build the MCC-MNC code with `(mcc_start || lpad(mnc_start, 2, '0'))::BIGINT`. A `0` MCC means no network was recorded.
- Dates and times are text: `date_start` is `DD/MM/YYYY`.
- The 2026 overseas voice file for transport is a copy of the one for homes upstream, so it is read once: there are no overseas in-transport voice tests.

## Recipes

Median download throughput by operator and setting, metropolitan France:

```sql
SELECT operator, situation, count(*) AS tests, round(median(bitrate_dl), 1) AS median_mbps
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/qos-measurements/qos-measurements.parquet')
WHERE protocole = 'DOWNLOAD' AND territory = 'METROPOLE'
GROUP BY ALL ORDER BY operator, situation;
```

Share of 2-minute calls with no audible disturbance (CRSPA) by operator:

```sql
SELECT operator, count(*) AS calls, round(100 * avg(crspa), 1) AS pct_crspa
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/qos-measurements/qos-measurements.parquet')
WHERE protocole = 'VOIX' AND crspa IS NOT NULL
GROUP BY ALL ORDER BY pct_crspa DESC;
```

Network at the start of each test, as an MCC-MNC code, joined to the operator names of the sites file. In metropolitan France over 99% of each operator's tests start on its own network. A NULL name is a code that neither the sites file nor ARCEP's QoS operator table lists: mostly 20816 (2,992 tests, nearly all Free's), then other French codes (MCC 208) and a few foreign networks:

```sql
WITH q AS (
  SELECT operator, (mcc_start || lpad(mnc_start, 2, '0'))::BIGINT AS network
  FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/qos-measurements/qos-measurements.parquet')
  WHERE territory = 'METROPOLE' AND mcc_start <> '0'),
s AS (
  SELECT DISTINCT code_op, nom_op
  FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/mobile-sites/mobile-sites.parquet'))
SELECT q.operator, s.nom_op AS network_name, count(*) AS tests
FROM q LEFT JOIN s ON s.code_op = q.network
GROUP BY ALL ORDER BY q.operator, tests DESC;
```
