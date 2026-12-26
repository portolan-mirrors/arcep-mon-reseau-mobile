# Fixed 4G extension scheme: sites (dispositif d'extension de la 4G fixe)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/fixed-4g-sites/collection.json) · [Source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile) · [Report a problem](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile/issues) · [Hosting page](https://source.coop/portolan-mirrors/arcep-mon-reseau-mobile)

License: [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf), as the data.gouv.fr record gives it (`fr-lo`). The licence asks re-users to "Mentionner la paternité de « l'Information » : sa source (a minima le nom du « Producteur ») et la date de sa dernière mise à jour." Attribution: **Arcep, Mon réseau mobile (2026_T3)**

[ARCEP](https://www.arcep.fr/) Mon réseau mobile, vintage 2026_T3: the sites Orange and SFR must build to provide fixed 4G home internet in up to 500 zones each, with their deployment status. Mirrored from [data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) as GeoParquet with PMTiles, with ARCEP's column names and values, under the [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

ARCEP: "Le dispositif d'extension de la 4G fixe fait partie des obligations du New Deal mobile. Orange et SFR sont tenus de participer au dispositif d'extension de la couverture « 4G fixe ». A ce titre, ils sont chacun tenus de fournir un service de « 4G fixe » sur un maximum de 500 zones identifiées par arrêtés du ministre chargé des communications électroniques, grâce à l'installation de nouveaux sites 4G." ([documentation_4Gf.md](https://data.arcep.fr/mobile/4G_fixe/documentation_4Gf.md)). Each point is the centroid of a zone to cover ("barycentre de la zone à couvrir").

## Data date

Vintage **2026_T3**; the temporal extent is 2026-09-30 to 2026-09-30. ARCEP's last publication of these files is in the table below (`arcep:sources` in [collection.json](collection.json) holds the same listing). The mirror checks ARCEP's files every day; see [How this mirror stays current](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile#how-this-mirror-stays-current).

| ARCEP file | Vintage | Size | Last modified |
|---|---|---|---|
| [`2026_T3_4GF_Metropole_sites.csv`](https://data.arcep.fr/mobile/4G_fixe/2026_T3/2026_T3_4GF_Metropole_sites.csv) | 2026_T3 | 0.1 MB | 2026-12-17 |

## Contents

One GeoParquet file of 1,000 rows (points in EPSG:2154); 9 of them have no usable coordinates and a NULL geometry.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `num_arrete` | string | Number of the decree (arrêté) that requests the site or defines the point. ARCEP: "Numéro de l'arrêté dans lequel le site est demandé". |
| `date_publication_arrete` | string | Publication date of the decree (text as ARCEP writes it, for example 28-déc-19). ARCEP: "Date de publication au JORF de l'arrêté dans lequel le site est défini". |
| `numero_site` | string | Unique site identifier. ARCEP: "Identifiant unique du site". |
| `nom_site_arrete` | string | Site name in the decree. ARCEP: "Nom du site figurant dans l'arrêté". |
| `id_dossier` | string | Unique file number: one zone to cover with one or more sites by the same operators. ARCEP: "Numéro de dossier unique auquel le site est rattaché, correspondant à une zone à couvrir par un ou plusieurs sites par les mêmes opérateurs". |
| `nom_de_la_zone` | string | Name of the zone to cover. ARCEP: "Nom de la zone à couvrir par un ou plusieurs sites". |
| `region` | string | Region name; a site shared by several territories lists each, separated by " / ". ARCEP: "Nom de la région dans laquelle se situe la zone à couvrir (Code Officiel Géographique de l'année courante)". |
| `departement` | string | Department name. ARCEP: "Nom du département dans lequel se situe la zone à couvrir (Code Officiel Géographique de l'année courante)". |
| `insee_dep` | string | INSEE department code (text). ARCEP: "Code INSEE du département dans lequel se situe la zone à couvrir (Code Officiel Géographique de l'année courante)". |
| `20801` | int64 | 1 if Orange is designated to cover the zone, 0 if not. ARCEP: "`1` si l'opérateur Orange est désigné pour couvrir la zone, `0` sinon". |
| `20810` | int64 | 1 if SFR is designated to cover the zone, 0 if not. ARCEP: "`1` si l'opérateur SFR est désigné pour couvrir la zone, `0` sinon". |
| `sites_demandes` | int64 | 1 if the site is in the decree. ARCEP: "`1` si le site figure dans l'arrêté, `0` sinon". |
| `sites_mes` | int64 | 1 if the site is in service. ARCEP: "`1` si le site est mis en service, `0` sinon". |
| `sites_6_mois` | int64 | 1 if the site is to be deployed within six months. ARCEP: "`1` si le site est à déployer dans les six mois, `0` sinon". |
| `sites_6_24_mois` | int64 | 1 if the site is to be deployed in six to twenty-four months. ARCEP: "`1` si le site est à déployer entre six et vingt-quatre mois, `0` sinon". |
| `sites_attente_deploiement` | int64 | 1 if the site is another site awaiting deployment. The four status columns are mutually exclusive. ARCEP: "`1` si le site est un autre site en attente de déploiement, `0` sinon". |
| `source_file` | string | MIRROR: the ARCEP file the rows were read from. |
| `geometry` | geometry | Point from ARCEP's `x_lambert_93` and `y_lambert_93` (EPSG:2154, RGF93 / Lambert-93). |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS n_rows
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/fixed-4g-sites/fixed-4g-sites.parquet');
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md).

## Map styles

| Style | What it shows |
|---|---|
| `in-service` (default) | Each planned site, green where ARCEP records it as in service (sites_mes = 1) and orange where it is not yet (sites_mes = 0). Circle layer: no legend. |

## Known limitations

- ARCEP: "Orange et SFR ont deux ans à partir de la date de publication des arrêtés pour couvrir les zones identifiées." ([source](https://data.arcep.fr/mobile/4G_fixe/documentation_4Gf.md))
- Each line of the source ends with a separator, which adds an empty unnamed column; it is dropped.
- `date_publication_arrete` stays text as ARCEP writes it (for example `28-déc-19`).

## Provenance

- Producer: [ARCEP](https://www.arcep.fr/), [Mon Réseau Mobile on data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) (the [Mon réseau mobile](https://monreseaumobile.arcep.fr/) map is ARCEP's own viewer).
- Processing: Listed ARCEP's public object store (the target of data.arcep.fr's redirects) and took every file of the newest vintage folder, checked against the listing's size and ETag (the MD5 for a single-part upload; a multipart upload's ETag, ending in `-N`, is not a file MD5, so those files were checked by size only). DuckDB read every column as text; a column whose every value is a number (point or comma decimal separator) with no leading zero became BIGINT or DOUBLE, and code columns (INSEE, MCC/MNC, identifiers, dates) stayed text. Text is trimmed and an empty string or `NA` is NULL. 1 columns with no value in any row were dropped: `column18`. Point geometry from `x_lambert_93` and `y_lambert_93` (EPSG:2154); a row with missing or implausible coordinates keeps a NULL geometry. Row counts are checked against the source. Hilbert-sorted GeoParquet 1.1 with a bbox covering column (gpio 1.8.0). PMTiles: tippecanoe 2.82.0 (`-Z0 -z12 -r1 --drop-densest-as-needed --extend-zooms-if-still-dropping`).
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile).
