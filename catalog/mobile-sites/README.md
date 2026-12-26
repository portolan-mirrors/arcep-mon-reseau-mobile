# Mobile network sites (sites fournissant un service mobile)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/mobile-sites/collection.json) · [Source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile) · [Report a problem](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile/issues) · [Hosting page](https://source.coop/portolan-mirrors/arcep-mon-reseau-mobile)

License: [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf), as the data.gouv.fr record gives it (`fr-lo`). The licence asks re-users to "Mentionner la paternité de « l'Information » : sa source (a minima le nom du « Producteur ») et la date de sa dernière mise à jour." Attribution: **Arcep, Mon réseau mobile (2026_T3)**

[ARCEP](https://www.arcep.fr/) Mon réseau mobile, vintage 2026_T3: every 2G/3G/4G/5G site open commercially in France with an EIRP above 5 W, one row per operator and site, with the technologies and 5G bands it carries. Mirrored from [data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) as GeoParquet with PMTiles, with ARCEP's column names and values, under the [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

ARCEP: "Les sites désignent les équipements, généralement placés sur des points hauts, nécessaires à la transmission radio des réseaux mobiles. Un site comporte d'ordinaire plusieurs antennes et peut comporter plusieurs technologies (2G, 3G, 4G, 5G). Certains sites sont partagés entre plusieurs opérateurs : on dit alors que le site est mutualisé." ([documentation_sites.md](https://data.arcep.fr/mobile/sites/documentation_sites.md)). The operators report their sites to ARCEP every quarter. The list covers sites "ouverts commercialement en France, dont la puissance isotrope rayonnée équivalente (PIRE) est supérieure à 5W". The metropolitan and overseas files are merged here; `source_file` says which a row came from. The collection also carries ARCEP's 5G site count table (`sites_5G_historique_comptage`) as a second, non-spatial Parquet asset.

## Data date

Vintage **2026_T3**; the temporal extent is 2026-09-30 to 2026-09-30. ARCEP's last publication of these files is in the table below (`arcep:sources` in [collection.json](collection.json) holds the same listing). The mirror checks ARCEP's files every day; see [How this mirror stays current](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile#how-this-mirror-stays-current).

| ARCEP file | Vintage | Size | Last modified |
|---|---|---|---|
| [`2026_T3_sites_5G_historique_comptage.csv`](https://data.arcep.fr/mobile/sites/2026_T3/2026_T3_sites_5G_historique_comptage.csv) | 2026_T3 | 0.8 MB | 2026-12-17 |
| [`2026_T3_sites_Metropole.csv`](https://data.arcep.fr/mobile/sites/2026_T3/2026_T3_sites_Metropole.csv) | 2026_T3 | 20.6 MB | 2026-12-17 |
| [`2026_T3_sites_Outremer.csv`](https://data.arcep.fr/mobile/sites/2026_T3/2026_T3_sites_Outremer.csv) | 2026_T3 | 0.5 MB | 2026-12-17 |

## Contents

One GeoParquet file of 130,216 rows (points in OGC:CRS84); 0 of them have no usable coordinates and a NULL geometry.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `code_op` | int64 | Operator code (MCC and MNC, 5 digits). ARCEP: "Code de l'opérateur". |
| `nom_op` | string | Operator's commercial name. ARCEP: "Nom commercial de l'opérateur". |
| `num_site` | string | Site identifier in the operator's information system. ARCEP: "Identifiant du site issu du SI de l'opérateur". |
| `id_site_partage` | string | Identifier of a site shared between operators (metropolitan file only). ARCEP: "Identifiant du site mutualisé entre opérateurs". |
| `id_station_anfr` | string | ANFR (Agence nationale des fréquences) station identifier. ARCEP: "Identifiant de station ANFR (Agence Nationale des Fréquences)". |
| `x` | float64 | x coordinate in the projection of the site's territory (see `xy_epsg`). ARCEP: "Coordonnée x dans le système de projection en vigueur". |
| `y` | float64 | y coordinate in the projection of the site's territory (see `xy_epsg`). ARCEP: "Coordonnée y dans le système de projection en vigueur". |
| `nom_reg` | string | Region name (official geographic code of the current year). ARCEP: "Nom de la région d'implantation du site (Code Officiel Géographique de l'année courante)". |
| `nom_dep` | string | Department name. ARCEP: "Nom du département d'implantation du site (Code Officiel Géographique de l'année courante)". |
| `insee_dep` | string | INSEE department code (text: 01, 2A, 971...). ARCEP: "Code du département d'implantation du site (Code Officiel Géographique de l'année courante)". |
| `nom_com` | string | Commune name. ARCEP: "Nom de la commune d'implantation du site (Code Officiel Géographique de l'année courante)". |
| `insee_com` | string | INSEE commune code (text). ARCEP: "Code Insee de la commune d'implantation du site (Code Officiel Géographique de l'année courante)". |
| `site_2g` | int64 | 1 if the site carries 2G, 0 if not. ARCEP: "Equipement du site en technologie 2G". |
| `site_3g` | int64 | 1 if the site carries 3G, 0 if not. ARCEP: "Equipement du site en technologie 3G". |
| `site_4g` | int64 | 1 if the site carries 4G, 0 if not. ARCEP: "Equipement du site en technologie 4G". |
| `site_5g` | int64 | 1 if the site carries 5G, 0 if not. ARCEP: "Equipement du site en technologie 5G". |
| `mes_4g_trim` | int64 | 1 if the site was equipped with 4G during the last quarter (metropolitan file only). ARCEP: "Equipement du site en technologie 4g au cours du dernier trimestre". |
| `site_ZB` | int64 | 1 if the site comes from the 'zones blanches – centres-bourgs' programme (metropolitan file only). ARCEP: "Site issu du programme "zones blanches – centres-bourgs"". |
| `site_DCC` | int64 | 1 if the site comes from the targeted coverage scheme (metropolitan file only). ARCEP: "Site issu du "Dispositif de Couverture Ciblée"". |
| `site_strategique` | int64 | 1 if the site comes from the 'France Mobile' programme (metropolitan file only). ARCEP: "Site issu du programme "France Mobile"". |
| `site_capa_240mbps` | int64 | 1 if the site's theoretical maximum capacity is 240 Mbit/s or more (metropolitan file only). ARCEP: "Site dont la capacité maximum théorique est supérieure ou égale à 240 Mbs". |
| `date_ouverturecommerciale_5g` | string | Date 5G first opened commercially on the site (text: an ISO timestamp such as 2025-02-10T00:00:00Z in the metropolitan file, YYYY-MM-DD in the overseas file; `left(date_ouverturecommerciale_5g, 10)::DATE` reads both). ARCEP: "Date de la première ouverture commerciale de la 5G sur le site". |
| `site_5g_700_m_hz` | int64 | 1 if the site has 5G in the 700 MHz band. ARCEP: "Site 5G sur la bande de fréquences 700 Mhz". |
| `site_5g_800_m_hz` | int64 | 1 if the site has 5G in the 800 MHz band. ARCEP: "Site 5G sur la bande de fréquences 800 Mhz". |
| `site_5g_1800_m_hz` | int64 | 1 if the site has 5G in the 1800 MHz band. ARCEP: "Site 5G sur la bande de fréquences 1800 Mhz". |
| `site_5g_2100_m_hz` | int64 | 1 if the site has 5G in the 2100 MHz band. ARCEP: "Site 5G sur la bande de fréquences 2100 Mhz". |
| `site_5g_3500_m_hz` | int64 | 1 if the site has 5G in the 3500 MHz band. ARCEP: "Site 5G sur la bande de fréquences 3500 Mhz". |
| `source_file` | string | MIRROR: the ARCEP file this row was read from (the metropolitan or the overseas site list). |
| `xy_epsg` | int32 | MIRROR: EPSG code of `x` and `y`, from ARCEP's projection table by `insee_dep` (2154 metropolitan France, 5490 Guadeloupe and Martinique, 2972 Guyane, 2975 La Réunion, 4471 Mayotte, 32620 Saint-Barthélemy and Saint-Martin). |
| `geometry` | geometry | Point from ARCEP's `latitude` and `longitude` (WGS 84, OGC:CRS84). |

### 5G site counts (`sites-5g-counts.parquet`)

| Column | Type | Meaning |
|---|---|---|
| `NIVGEO` | string | Geographic level: FRNAT (all of France), ZONE (metropolitan vs overseas), REG (region), DEP (department). ARCEP: "Niveau géographique". |
| `CODGEO` | string | Code of the geographic unit: FRNAT, FRMET or FROM for ZONE, or the INSEE region or department code. ARCEP: "Code de l'entité géographique (Code Officiel Géographique de l'année courante)". |
| `LIBGEO` | string | Name of the geographic unit. ARCEP: "Libellé de l'entité géographique (Code Officiel Géographique de l'année courante)". |
| `nom_operateur` | string | Operator's commercial name. ARCEP: "Nom commercial de l'opérateur". |
| `date` | string | Count date (YYYY-MM-DD, text): month ends from 2020-11-30 to 2021-06-30, then quarter ends. ARCEP: "Date du comptage". |
| `nb_sites5G_freq_700_MHz` | int64 | Number of 5G sites equipped in the 700 MHz band. ARCEP: "Nombre de sites 5G équipés sur les bandes de fréquences 700 MhZ". |
| `nb_sites5G_freq_2100_MHz` | int64 | Number of 5G sites equipped in the 2100 MHz band. ARCEP's documentation lists `nb_sites5G_freq_1800_MHz` here; the 2026 T3 file has this column instead. |
| `nb_sites5G_freq_3500_MHz` | int64 | Number of 5G sites equipped in the 3500 MHz band. ARCEP: "Nombre de sites 5G équipés sur les bandes de fréquences 3500 MhZ". |
| `nb_sites5G_total` | int64 | Total number of 5G sites; a site on several bands counts once, so it can be less than the sum. ARCEP: "Nombre de sites 5G total". |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS n_rows
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/mobile-sites/mobile-sites.parquet');
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md).

## Map styles

| Style | What it shows |
|---|---|
| `5g-sites` (default) | Each site, magenta where it is equipped for 5G (site_5g = 1) and grey otherwise. Circle layer: no legend. |
| `operator` | Each site coloured by operator (nom_op): Orange orange, SFR red, Bouygues Telecom blue, Free Mobile purple, overseas operators teal. A site shared by several operators is one row per operator, so the circles overlap. Circle layer: no legend. |

## Known limitations

- ARCEP: "Le reporting mensuel 5G n'est plus publié depuis juillet 2021 : il est possible de reconstituer la liste des sites 5G à date à partir des informations disponibles dans ce fichier sites général." ([source](https://data.arcep.fr/mobile/sites/documentation_sites.md))
- ARCEP: "Ces 6 champs ne sont présents que dans le fichier des sites de France métropolitaine et non dans le fichier des sites d'outre-mer." ([source](https://data.arcep.fr/mobile/sites/documentation_sites.md))
- A shared site (mutualisé) is one row per operator, each with its own `id_station_anfr`; in the metropolitan file `id_site_partage` names the shared site.
- `x` and `y` are in a different projection in each territory; `xy_epsg` names it. The geometry is built from ARCEP's `latitude` and `longitude` (WGS 84), which are then dropped.
- Operator names differ from the coverage maps: the sites file writes `Orange` where the coverage table writes `Orange France`. Join on `code_op` = `operateur`.

## Provenance

- Producer: [ARCEP](https://www.arcep.fr/), [Mon Réseau Mobile on data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) (the [Mon réseau mobile](https://monreseaumobile.arcep.fr/) map is ARCEP's own viewer).
- Processing: Listed ARCEP's public object store (the target of data.arcep.fr's redirects) and took every file of the newest vintage folder, checked against the listing's size and ETag (the MD5 for a single-part upload; a multipart upload's ETag, ending in `-N`, is not a file MD5, so those files were checked by size only). DuckDB read every column as text; a column whose every value is a number (point or comma decimal separator) with no leading zero became BIGINT or DOUBLE, and code columns (INSEE, MCC/MNC, identifiers, dates) stayed text. Text is trimmed and an empty string or `NA` is NULL. Point geometry from `longitude` and `latitude` (EPSG:4326); a row with missing or implausible coordinates keeps a NULL geometry. Row counts are checked against the source. Hilbert-sorted GeoParquet 1.1 with a bbox covering column (gpio 1.8.0). PMTiles: tippecanoe 2.82.0 (`-Z0 -z12 -r1 --drop-densest-as-needed --extend-zooms-if-still-dropping`).
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile).
