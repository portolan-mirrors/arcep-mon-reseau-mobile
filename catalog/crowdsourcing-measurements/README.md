# Crowdsourced mobile measurements (mesures de crowdsourcing): Speedchecker

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/crowdsourcing-measurements/collection.json) · [Source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile) · [Report a problem](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile/issues) · [Hosting page](https://source.coop/portolan-mirrors/arcep-mon-reseau-mobile)

License: [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf), as the data.gouv.fr record gives it (`fr-lo`). The licence asks re-users to "Mentionner la paternité de « l'Information » : sa source (a minima le nom du « Producteur ») et la date de sa dernière mise à jour." Attribution: **Arcep, Mon réseau mobile (2026_T3)**

[ARCEP](https://www.arcep.fr/) Mon réseau mobile, vintage 2026_T3: throughput test points that the crowdsourcing company Speedchecker delivered to ARCEP for the latest quarter, in the shared QoS format. Mirrored from [data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) as GeoParquet with PMTiles, with ARCEP's column names and values, under the [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

ARCEP: "Les mesures de crowdsourcing sont des mesures de qualité de service (QoS) des réseaux mobiles effectuées par des acteurs tiers." ([documentation_crowdsourcing.md](https://data.arcep.fr/mobile/mesures_crowdsourcing/documentation_crowdsourcing.md)). The newest quarter has two partners, Ookla and Speedchecker. Only Speedchecker is mirrored: ARCEP's documentation attaches a special warning to the Ookla data, "The contents of this Ookla, LLC report are proprietary and may not be copied, redistributed, or used for commercial purposes ... without express written permission", so this mirror does not redistribute it. The columns are those of ARCEP's QoS format; columns with no value in any row are dropped.

## Data date

Vintage **2026_T3**; the temporal extent is 2026-09-30 to 2026-09-30. ARCEP's last publication of these files is in the table below (`arcep:sources` in [collection.json](collection.json) holds the same listing). The mirror checks ARCEP's files every day; see [How this mirror stays current](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile#how-this-mirror-stays-current).

| ARCEP file | Vintage | Size | Last modified |
|---|---|---|---|
| [`2026_T3_crowd_SpeedChecker.csv`](https://data.arcep.fr/mobile/mesures_crowdsourcing/2026_T3/2026_T3_crowd_SpeedChecker.csv) | 2026_T3 | 29.7 MB | 2026-12-17 |

## Contents

One GeoParquet file of 201,563 rows (points in OGC:CRS84); 0 of them have no usable coordinates and a NULL geometry.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `bitrate_dl` | float64 | Measured downlink throughput (Mbit/s). ARCEP: "Débit mesuré en downlink (en Mbit/s)". |
| `bitrate_ul` | float64 | Measured uplink throughput (Mbit/s). ARCEP: "Débit mesuré en uplink (en Mbit/s)". |
| `latitude_start` | float64 | Latitude at the start of the measurement (WGS 84); the geometry is built from it. ARCEP: "Latitude au début de la mesure". |
| `longitude_start` | float64 | Longitude at the start of the measurement (WGS 84); the geometry is built from it. ARCEP: "Longitude au début de la mesure". |
| `mcc_start` | string | Mobile Country Code at the start of the measurement (text). ARCEP: "MCC (Mobile Country Code) au début de la mesure". |
| `mnc_start` | string | Mobile Network Code at the start of the measurement (text). ARCEP: "MNC (Mobile Network Code) au début de la mesure". |
| `operator` | string | Operator name. ARCEP: "Nom de l'opérateur". |
| `protocole` | string | Test protocol: WEB, STREAM, DOWNLOAD, UPLOAD, DLH, ULH, PING, LATENCE (the files write LATENCY), VOIX (voice call), SMS, and OTT in the 2026 files. ARCEP: "Protocole du test effectué". |
| `terminal` | string | Phone model. ARCEP: "Type de téléphone". |
| `source_file` | string | MIRROR: the ARCEP file this row was read from; it names the campaign, zone (Metropole or Outremer), usage (voix or data) and setting (habitations or transports). |
| `geometry` | geometry | Point from `longitude_start` and `latitude_start` (WGS 84, OGC:CRS84). |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS n_rows
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/crowdsourcing-measurements/crowdsourcing-measurements.parquet');
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md).

## Map styles

| Style | What it shows |
|---|---|
| `protocol` (default) | Each measurement at its start point, coloured by test protocol (protocole): DOWNLOAD #1b9e77, UPLOAD #a6761d. Circle layer: no legend. |
| `operator` | Each measurement coloured by the operator tested (operator): Orange #ff7900, SFR #d7191c, Bouygues #1f78b4, Free #6a3d9a. Circle layer: no legend. |

## Known limitations

- ARCEP: "Les protocoles de mesure reconnus par l'Arcep sont décrits dans le kit du régulateur" ([source](https://data.arcep.fr/mobile/mesures_crowdsourcing/documentation_crowdsourcing.md))
- ARCEP: "La fréquence de publication de ces données peut dépendre du type de contrat passé avec le fournisseur." ([source](https://data.arcep.fr/mobile/mesures_crowdsourcing/documentation_crowdsourcing.md))
- The Ookla file of the same quarter is excluded on purpose (see the description); read it at the source under Ookla's terms.
- The file has no test date column; the data date is the delivery quarter.

## Provenance

- Producer: [ARCEP](https://www.arcep.fr/), [Mon Réseau Mobile on data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) (the [Mon réseau mobile](https://monreseaumobile.arcep.fr/) map is ARCEP's own viewer).
- Processing: Listed ARCEP's public object store (the target of data.arcep.fr's redirects) and took every file of the newest vintage folder, checked against the listing's size and ETag (the MD5 for a single-part upload; a multipart upload's ETag, ending in `-N`, is not a file MD5, so those files were checked by size only). DuckDB read every column as text; a column whose every value is a number (point or comma decimal separator) with no leading zero became BIGINT or DOUBLE, and code columns (INSEE, MCC/MNC, identifiers, dates) stayed text. Text is trimmed and an empty string or `NA` is NULL. 93 columns with no value in any row were dropped: `acess_duration`, `average_mos_couple`, `axis`, `axis_name`, `axis_precision`, `band_serving`, `band_start`, `call_direction`, `call_number`, `call_setup_time_to_alerting`, `call_type`, `cell_id`, `crspa`, `date_time_end`, `date_time_start`, `date_start`, `date_end`, `download_ok`, `hour_start`, `hour_end`, `descoping`, `descoping_reason`, `detail`, `dialed_number`, `dl_superior_3mbps`, `dl_volume`, `ec_n0`, `helicopter_measure`, `id_measure`, `id_sending_terminal`, `imei`, `imsi`, `insee_com`, `insee_dep`, `intra_inter_op_couple`, `lac`, `latency_result`, `latitude_end`, `list_mos`, `loaded_in_less_10_secondes`, `loaded_in_less_5_secondes`, `longitude_end`, `mcc_end`, `min_mos`, `min_mos_couple`, `mnc_end`, `mos_average`, `nom_com`, `nom_dep`, `nom_reg`, `operator_called`, `operator_calling`, `operator_identical`, `operating_system`, `operating_system_version`, `pci`, `ping_result`, `quality_correct`, `quality_perfect`, `real_communiation_time`, `reason_of_failed`, `result`, `rscp`, `rsrp`, `rsrq`, `rx_lev`, `rx_level`, `rx_qual`, `situation`, `sms_content`, `sms_delai`, `sms_reception_date_time`, `sms_sending_date_time`, `sms_sending_number`, `sms_success`, `tac`, `techno_end`, `techno_start`, `territory`, `time_to_call`, `trace_name`, `traffic_time`, `transfert_duration`, `transfert_file_size`, `ul_volume`, `upload_ok`, `url`, `video_freez_duration`, `video_initialisation_duration`, `video_viewing_duration`, `zone`, `zone_name`, `zone_precision`. Point geometry from `longitude_start` and `latitude_start` (EPSG:4326); a row with missing or implausible coordinates keeps a NULL geometry. Row counts are checked against the source. Hilbert-sorted GeoParquet 1.1 with a bbox covering column (gpio 1.8.0). PMTiles: tippecanoe 2.82.0 (`-Z0 -z12 -r1 --drop-densest-as-needed --extend-zooms-if-still-dropping`). The Ookla file of the same vintage is excluded: its terms forbid redistribution.
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile).
