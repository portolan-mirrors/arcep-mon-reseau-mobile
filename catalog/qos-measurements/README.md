# ARCEP quality of service measurements (mesures de qualité de service)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/qos-measurements/collection.json) · [Source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile) · [Report a problem](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile/issues) · [Hosting page](https://source.coop/portolan-mirrors/arcep-mon-reseau-mobile)

License: [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf), as the data.gouv.fr record gives it (`fr-lo`). The licence asks re-users to "Mentionner la paternité de « l'Information » : sa source (a minima le nom du « Producteur ») et la date de sa dernière mise à jour." Attribution: **Arcep, Mon réseau mobile (2026)**

[ARCEP](https://www.arcep.fr/) Mon réseau mobile, vintage 2026: every drive-test and walk-test point of ARCEP's latest annual campaign, in metropolitan France and overseas, for voice, SMS and data tests. Mirrored from [data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) as GeoParquet with PMTiles, with ARCEP's column names and values, under the [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

ARCEP: "Les données de qualité de service ... regroupent un ensemble de mesures réalisées sur le terrain par des agents mandatés par l'Arcep afin d'évaluer la qualité des réseaux des différents opérateurs mobiles à un instant donné. Ces données sont mesurées à la fois sur les axes de transports (axes routiers, axes ferrés, métros, etc.) et dans les zones d'habitation." ([documentation_qos_arcep.md](https://data.arcep.fr/mobile/mesures_qualite_arcep/documentation_qos_arcep.md)). The campaign files are split by zone (Metropole, Outremer), usage (voix, data) and setting (habitations, transports); they share one header, so they are merged here and `source_file` keeps the split. Each row is one test; `protocole` says which, and the columns that test fills are listed in ARCEP's "Clés de lecture" table (for example VOIX fills the MOS and call columns, DOWNLOAD fills `bitrate_dl`). The geometry is the start point.

## Data date

Vintage **2026**; the temporal extent is 2026-05-04 to 2026-10-02. ARCEP's last publication of these files is in the table below (`arcep:sources` in [collection.json](collection.json) holds the same listing). The mirror checks ARCEP's files every day; see [How this mirror stays current](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile#how-this-mirror-stays-current).

| ARCEP file | Vintage | Size | Last modified |
|---|---|---|---|
| [`2026_QoS_Metropole_data_habitations.csv`](https://data.arcep.fr/mobile/mesures_qualite_arcep/2026/Metropole/2026_QoS_Metropole_data_habitations.csv) | 2026 | 99.7 MB | 2026-11-18 |
| [`2026_QoS_Metropole_data_transports.csv`](https://data.arcep.fr/mobile/mesures_qualite_arcep/2026/Metropole/2026_QoS_Metropole_data_transports.csv) | 2026 | 251.1 MB | 2026-11-18 |
| [`2026_QoS_Metropole_voix_habitations.csv`](https://data.arcep.fr/mobile/mesures_qualite_arcep/2026/Metropole/2026_QoS_Metropole_voix_habitations.csv) | 2026 | 69.9 MB | 2026-11-18 |
| [`2026_QoS_Metropole_voix_transports.csv`](https://data.arcep.fr/mobile/mesures_qualite_arcep/2026/Metropole/2026_QoS_Metropole_voix_transports.csv) | 2026 | 86.2 MB | 2026-11-18 |
| [`2026_QoS_Outremer_data_habitations.csv`](https://data.arcep.fr/mobile/mesures_qualite_arcep/2026/Outremer/2026_QoS_Outremer_data_habitations.csv) | 2026 | 101.9 MB | 2026-12-17 |
| [`2026_QoS_Outremer_data_transports.csv`](https://data.arcep.fr/mobile/mesures_qualite_arcep/2026/Outremer/2026_QoS_Outremer_data_transports.csv) | 2026 | 140.9 MB | 2026-12-17 |
| [`2026_QoS_Outremer_voix_habitations.csv`](https://data.arcep.fr/mobile/mesures_qualite_arcep/2026/Outremer/2026_QoS_Outremer_voix_habitations.csv) | 2026 | 34.0 MB | 2026-12-17 |
| [`2026_QoS_Outremer_voix_transports.csv`](https://data.arcep.fr/mobile/mesures_qualite_arcep/2026/Outremer/2026_QoS_Outremer_voix_transports.csv) | 2026 | 34.0 MB | 2026-12-17 |

## Contents

One GeoParquet file of 2,240,588 rows (points in OGC:CRS84); 3 of them have no usable coordinates and a NULL geometry.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `acess_duration` | float64 | Web page access time (s). ARCEP: "Durée d'accès au site web (en seconde)". |
| `average_mos_couple` | float64 | Mean MOS score of the caller-callee pair. ARCEP: "Note MOS moyenne du couple appelant-appelé". |
| `axis` | string | Transport axis type: intercites_ter, metros, routes, tgv, tgv_internationaux, transiliens_rer. ARCEP: "Type d'axe de transport". |
| `axis_name` | string | Axis label. ARCEP: "Label de l'axe". |
| `axis_precision` | string | Detail, for example direction of travel on the axis. ARCEP: "Précisions : exemple, sens de circulation sur l'axe". |
| `band_serving` | int64 | Band on the receiving phone (MHz). ARCEP: "Bande sur le mobile recepteur (en MHz)". |
| `band_start` | int64 | Band when the call started (MHz). ARCEP: "Bande au lancement de l'appel (en MHz)". |
| `bitrate_dl` | float64 | Measured downlink throughput (Mbit/s). ARCEP: "Débit mesuré en downlink (en Mbit/s)". |
| `bitrate_ul` | float64 | Measured uplink throughput (Mbit/s). ARCEP: "Débit mesuré en uplink (en Mbit/s)". |
| `call_direction` | string | Call direction: entrant (MTC) or sortant (MOC). ARCEP: "Sens de l'appel : MOC (sortant) ou MTC (entrant)". |
| `call_setup_time_to_alerting` | float64 | Call set-up time to first ring (s). ARCEP: "Temps d'établissement de l'appel après la première sonnerie (en seconde)". |
| `call_type` | string | Operator pair, caller - callee. ARCEP: "Couple d'opérateurs. APPELANT-APPELE". |
| `cell_id` | string | Cell identifier at the time of the measurement. ARCEP: "CellId (identifiant de la cellule) au moment de la mesure". |
| `crspa` | int64 | 1 if a 2-minute call had no audible disturbance (CRSPA), 0 if not. ARCEP: "1 si communication de 2 minutes sans perturbations audibles (CRSPA), 0 sinon". |
| `date_end` | string | End date of the measurement (DD/MM/YYYY, text). ARCEP: "Date de fin de la mesure". |
| `date_start` | string | Start date of the measurement (DD/MM/YYYY, text). ARCEP: "Date de début de la mesure". |
| `date_time_end` | string | End date and time (DD/MM/YYYY hh:mm:ss.s, text). ARCEP: "Date et heure de fin de la mesure". |
| `date_time_start` | string | Start date and time (DD/MM/YYYY hh:mm:ss.s, text). ARCEP: "Date et heure du début de la mesure". |
| `detail` | string | Measurement detail. ARCEP: "Détail de la mesure". |
| `dialed_number` | string | Number dialled. ARCEP: "Numéro appelé". |
| `dl_superior_3mbps` | int64 | 1 if the downlink throughput on a 250 MB file exceeded 3 Mbit/s. ARCEP: "Débit descendant sur fichier 250Mo supérieur à 3Mbps (1 si OK, 0 sinon)". |
| `dl_volume` | float64 | Downlink volume transferred (MB). ARCEP: "Volume transféré en downlink (en Mo)". |
| `download_ok` | int64 | 1 if the 5 MB file was fully received within 30 s. ARCEP: "Fichier intégralement reçu (DLH) dans un délai de 30s (1 si OK, 0 sinon). Le fichier fait 5 Mo.". |
| `ec_n0` | float64 | Ec/N0 at the time of the measurement. ARCEP: "EC/N0 (downlink carrier-to-interference ratio) au moment de la mesure". |
| `helicopter_measure` | int64 | 1 if measured by helicopter. ARCEP: "1 si mesuré par helicoptère, 0 sinon". |
| `hour_end` | string | End time (hh:mm:ss, text). ARCEP: "Heure de fin de la mesure". |
| `hour_start` | string | Start time (hh:mm:ss, text). ARCEP: "Heure de début de la mesure". |
| `id_measure` | string | Measurement number. ARCEP: "Numéro de la mesure". |
| `imei` | string | IMEI of the test phone. ARCEP: "Code IMEI (International Mobile Equipment Identity) du téléphone". |
| `imsi` | string | IMSI of the test phone. ARCEP: "Code IMSI (International Mobile Subscriber Identity) du téléphone". |
| `insee_com` | string | INSEE code of the commune of the measurement (text). ARCEP: "Code INSEE de la commune dans laquelle a été réalisée la mesure". |
| `insee_dep` | string | INSEE code of the department of the measurement (text). ARCEP: "Code INSEE du département dans lequel a été réalisée la mesure". |
| `intra_inter_op_couple` | string | Intra- or inter-operator call pair. ARCEP: "Couple d'appel Intra/Inter-Opérateurs". |
| `lac` | string | Location Area Code at the time of the measurement. ARCEP: "LAC (Location Area Code) au moment de la mesure". |
| `latency_result` | float64 | Measured latency (ms). ARCEP: "Latence mesurée (en millisecondes)". |
| `latitude_end` | float64 | Latitude at the end of the measurement (WGS 84). ARCEP: "Latitude à la fin de la mesure". |
| `latitude_start` | float64 | Latitude at the start of the measurement (WGS 84); the geometry is built from it. ARCEP: "Latitude au début de la mesure". |
| `list_mos` | string | List of MOS scores measured during the test (text). ARCEP: "Liste des MOS mesurés durant le test". |
| `loaded_in_less_10_secondes` | int64 | 1 if the web page loaded in under 10 s. ARCEP: "Accès au site internet dans un délai inférieur à 10s (1 si OK, 0 sinon)". |
| `loaded_in_less_5_secondes` | int64 | 1 if the web page loaded in under 5 s. ARCEP: "Accès au site internet dans un délai inférieur à 5s (1 si OK, 0 sinon)". |
| `longitude_end` | float64 | Longitude at the end of the measurement (WGS 84). ARCEP: "Longitude à la fin de la mesure". |
| `longitude_start` | float64 | Longitude at the start of the measurement (WGS 84); the geometry is built from it. ARCEP: "Longitude au début de la mesure". |
| `mcc_end` | string | Mobile Country Code at the end of the measurement (text). ARCEP: "MCC (Mobile Country Code) à la fin de la mesure". |
| `mcc_start` | string | Mobile Country Code at the start of the measurement (text). ARCEP: "MCC (Mobile Country Code) au début de la mesure". |
| `min_mos` | float64 | Minimum MOS score of the call. ARCEP: "Note MOS mimimum de l'appel (MOC ou MTC)". |
| `min_mos_couple` | float64 | Minimum MOS score of the caller-callee pair. ARCEP: "Note MOS mimimum du couple "APPELANT-APPELE"". |
| `mnc_end` | string | Mobile Network Code at the end of the measurement (text). ARCEP: "MNC (Mobile Network code) à la fin de la mesure". |
| `mnc_start` | string | Mobile Network Code at the start of the measurement (text). ARCEP: "MNC (Mobile Network Code) au début de la mesure". |
| `mos_average` | float64 | Mean MOS score of the call. ARCEP: "Note MOS moyenne de l'appel (MOC ou MTC)". |
| `nom_com` | string | Commune of the start point. ARCEP: "Nom de la commune dans laquelle a été réalisée la mesure (par rapport aux coordonnées du début de la mesure)". |
| `nom_dep` | string | Department of the start point. ARCEP: "Nom du département dans lequel a été réalisée la mesure (par rapport aux coordonnées du début de la mesure)". |
| `nom_reg` | string | Region of the start point. ARCEP: "Nom de la région dans laquelle a été réalisée la mesure (par rapport aux coordonnées du début de la mesure)". |
| `operating_system` | string | Operating system of the phone. ARCEP: "Type de système d'exploitation utilisé". |
| `operating_system_version` | string | Operating system version. ARCEP: "Version du système d'exploitation utilisée". |
| `operator` | string | Operator name. ARCEP: "Nom de l'opérateur". |
| `operator_called` | string | Operator called. ARCEP: "Opérateur appelé". |
| `operator_calling` | string | Operator calling. ARCEP: "Opérateur appelant". |
| `operator_identical` | string | Call type: INTRA or INTER operator. ARCEP: "Type d'appel : INTRA ou INTER opérateurs". |
| `pci` | string | Physical Cell Identity at the time of the measurement. ARCEP: "PCI au moment de la mesure (Physical Cell Identity)". |
| `protocole` | string | Test protocol: WEB, STREAM, DOWNLOAD, UPLOAD, DLH, ULH, PING, LATENCE (the files write LATENCY), VOIX (voice call), SMS, and OTT in the 2026 files. ARCEP: "Protocole du test effectué". |
| `quality_correct` | int64 | 1 if the video played with correct or acceptable quality. ARCEP: "Taux de diffusion réussies et qualité vidéo correcte (1 si diffusion qualité correcte ou acceptable 0 sinon)". |
| `quality_perfect` | int64 | 1 if the video played with perfect quality. ARCEP: "Taux de diffusion réussies et de qualité vidéo parfaite (1 si diffusion qualité parfaite, 0 sinon)". |
| `real_communiation_time` | float64 | Actual call duration (s); ARCEP's spelling. ARCEP: "Durée réelle de la communication. (en seconde)". |
| `reason_of_failed` | string | Reason the script failed. ARCEP: "Raison échec script". |
| `result` | string | Script result. ARCEP: "Résultats scripts". |
| `rscp` | float64 | RSCP (dBm). ARCEP: "RSCP (Received Signal Code Power) au moment de la mesure (en dBm)". |
| `rsrp` | float64 | RSRP (dBm). ARCEP: "RSRP (Reference Signal Receive Power) au moment de la mesure (en dBm)". |
| `rsrq` | float64 | RSRQ (dB). ARCEP: "RSRQ (Reference Signal Receive Quality) au moment de la mesure (en dB)". |
| `rx_lev` | int64 | RxLev, 0 to 64. ARCEP: "RxLev (Received signal level) au moment de la mesure". |
| `rx_level` | int64 | RxLev in GSM (dBm). ARCEP: "Rxlev lorsque le mobile est en GSM (en dBm)". |
| `rx_qual` | int64 | RxQual, 0 to 7. ARCEP: "RXQual (Received signal quality) au moment de la mesure". |
| `situation` | string | INCAR (moving, in a car), INTRAIN, OUTDOOR or INDOOR (static). ARCEP: "INCAR (dynamique) ou INTRAIN ou OUTDOOR (statique) ou INDOOR (Statique)". |
| `sms_content` | string | Content of the SMS sent. ARCEP: "Contenu du SMS envoyé (ID unique + IMEI + alphabet)". |
| `sms_delai` | string | SMS delivery delay (s, text as ARCEP writes it). ARCEP: "délai de reception = Heure de reception du SMS - Heure d'envoi du SMS (en seconde)". |
| `sms_reception_date_time` | string | SMS reception time (text). ARCEP: "Heure de reception du SMS". |
| `sms_sending_date_time` | string | SMS sending time (text). ARCEP: "Heure d'envoi du SMS". |
| `sms_sending_number` | string | Number the SMS was sent to. ARCEP: "Numéro vers lequel le est envoyé le SMS". |
| `sms_success` | int64 | 1 if the SMS arrived within 10 s. ARCEP: "Le sms a-t-il été reçu en moins de 10 secondes". |
| `tac` | string | Type Allocation Code at the time of the measurement. ARCEP: "TAC (Type Allocation Code) au moment de la mesure". |
| `techno_end` | string | Technology at the end: 2G, 3G, 4G, 5G, Pas de service (no service), Inconnue (unknown). ARCEP: "Techno à la fin de la mesure". |
| `techno_start` | string | Technology at the start: 2G, 3G, 4G, 5G, Pas de service (no service), Inconnue (unknown). ARCEP: "Techno au début de la mesure". |
| `terminal` | string | Phone model. ARCEP: "Type de téléphone". |
| `territory` | string | Territory of the measurement: METROPOLE, GUADELOUPE, MARTINIQUE, GUYANE, LA REUNION, MAYOTTE (and SAINT-MARTIN, SAINT-BARTHELEMY in the files). ARCEP: "Indique le territoire sur lequel a été effectuée la mesure.". |
| `time_to_call` | float64 | Call set-up time (s). ARCEP: "Durée d'établissement d'appel (en seconde)". |
| `trace_name` | string | Trace name. ARCEP: "Nom de la trace". |
| `transfert_duration` | float64 | File transfer duration (s). ARCEP: "Durée de  transfert du fichier (en seconde)". |
| `transfert_file_size` | float64 | Size of the file transferred (MB). ARCEP: "Taille du fichier transféré (en Mo)". |
| `ul_volume` | float64 | Uplink volume transferred (MB). ARCEP: "Volume transféré en Uplink (en Mo)". |
| `upload_ok` | int64 | 1 if the 1 MB file was fully sent within 30 s. ARCEP: "Fichier intégralement envoyé (ULH) dans un délai de 30s (1 si OK, 0 sinon). Le fichier fait 1 Mo.". |
| `url` | string | URL of the web page or file. ARCEP: "URL de la page web ou du fichier téléchargé". |
| `video_freez_duration` | float64 | Video freeze duration (s). ARCEP: "Durée de freez de la vidéo (en seconde)". |
| `video_initialisation_duration` | float64 | Video start-up time (s). ARCEP: "Durée d'initialisation de la vidéo (en seconde)". |
| `video_viewing_duration` | float64 | Video viewing time (s). ARCEP: "Durée de visionnage de la vidéo (en seconde)". |
| `zone` | string | Zone type: zones denses, zones intermédiaires, zones rurales, zones touristiques. ARCEP: "Type de zone". |
| `zone_name` | string | Name of the commune or axis. ARCEP: "Nom de la commune ou de l'axe". |
| `zone_precision` | string | Detail, for example the name of a tourist site. ARCEP: "Précisions : exemple, nom du site touristique". |
| `source_file` | string | MIRROR: the ARCEP file this row was read from; it names the campaign, zone (Metropole or Outremer), usage (voix or data) and setting (habitations or transports). |
| `geometry` | geometry | Point from `longitude_start` and `latitude_start` (WGS 84, OGC:CRS84). |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS n_rows
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/qos-measurements/qos-measurements.parquet');
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md).

## Map styles

| Style | What it shows |
|---|---|
| `protocol` (default) | Each measurement at its start point, coloured by test protocol (protocole): WEB #1b9e77, SMS #a6761d, VOIX #e7298a, DOWNLOAD #66a61e, STREAM #e6ab02, UPLOAD #7570b3, OTT #17becf, LATENCY #8c564b. Circle layer: no legend. |
| `operator` | Each measurement coloured by the operator tested (operator): Orange #ff7900, Free #6a3d9a, SFR #d7191c, Bouygues #1f78b4, Digicel #1b9e77, SRR #a6761d, Zeop #e7298a, Dauphin #66a61e, UTS #e6ab02, Only #7570b3. Circle layer: no legend. |

## Known limitations

- ARCEP: "Lorsqu'une mesure n'est pas concernée par un champ, la valeur est à Null." ([source](https://data.arcep.fr/mobile/mesures_qualite_arcep/documentation_qos_arcep.md))
- ARCEP: "2026 | Outre-mer - Zone Océan Indien | Septembre 2026 | Octobre 2026" ([source](https://data.arcep.fr/mobile/mesures_qualite_arcep/documentation_qos_arcep.md))
- Only the newest campaign is mirrored. ARCEP keeps earlier campaigns, and a pre-2022 "historique" format, on data.arcep.fr.
- Upstream, `2026_QoS_Outremer_voix_transports.csv` is byte-identical to `2026_QoS_Outremer_voix_habitations.csv` (same MD5), and every row in it is INDOOR or OUTDOOR. It is read once; overseas voice tests in transport are not in the 2026 files.
- Numbers are parsed with a point or a comma as the decimal separator (the files mix both). Dates stay text as ARCEP writes them (DD/MM/YYYY). Text is trimmed: `situation` was written both `INTRAIN` and `INTRAIN `.

## Provenance

- Producer: [ARCEP](https://www.arcep.fr/), [Mon Réseau Mobile on data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) (the [Mon réseau mobile](https://monreseaumobile.arcep.fr/) map is ARCEP's own viewer).
- Processing: Listed ARCEP's public object store (the target of data.arcep.fr's redirects) and took every file of the newest vintage folder, checked against the listing's size and ETag (the MD5 for a single-part upload; a multipart upload's ETag, ending in `-N`, is not a file MD5, so those files were checked by size only). DuckDB read every column as text; a column whose every value is a number (point or comma decimal separator) with no leading zero became BIGINT or DOUBLE, and code columns (INSEE, MCC/MNC, identifiers, dates) stayed text. Text is trimmed and an empty string or `NA` is NULL. 6 columns with no value in any row were dropped: `call_number`, `descoping`, `descoping_reason`, `id_sending_terminal`, `traffic_time`, `ping_result`. Point geometry from `longitude_start` and `latitude_start` (EPSG:4326); a row with missing or implausible coordinates keeps a NULL geometry. Row counts are checked against the source. Skipped as byte-identical to a file already read: `2026_QoS_Outremer_voix_transports.csv` (same MD5 as `2026_QoS_Outremer_voix_habitations.csv`). Hilbert-sorted GeoParquet 1.1 with a bbox covering column (gpio 1.8.0). PMTiles: tippecanoe 2.82.0 (`-Z0 -z12 -r1 --drop-densest-as-needed --extend-zooms-if-still-dropping`).
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile).
