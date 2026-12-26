# Targeted coverage scheme: points to cover (dispositif de couverture ciblée, POI)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/targeted-coverage-zones/collection.json) · [Source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile) · [Report a problem](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile/issues) · [Hosting page](https://source.coop/portolan-mirrors/arcep-mon-reseau-mobile)

License: [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf), as the data.gouv.fr record gives it (`fr-lo`). The licence asks re-users to "Mentionner la paternité de « l'Information » : sa source (a minima le nom du « Producteur ») et la date de sa dernière mise à jour." Attribution: **Arcep, Mon réseau mobile (2026_T3)**

[ARCEP](https://www.arcep.fr/) Mon réseau mobile, vintage 2026_T3: the points of interest (POI) that government decrees require the four metropolitan operators to cover under the New Deal mobile's targeted coverage scheme. Mirrored from [data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) as GeoParquet with PMTiles, with ARCEP's column names and values, under the [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

ARCEP: "Le dispositif de couverture ciblée fait partie des obligations du New Deal mobile. Il a pour objectif d'assurer la couverture de 5 000 zones par chacun des quatre opérateurs ... Chaque arrêté contient une liste de zones à couvrir. Les zones à couvrir sont materialisées par un ensemble de points d'intérêt (POI) qui devront être couverts dans un délai de 24 mois maximum par les opérateurs désignés." ([documentation_dcc.md](https://data.arcep.fr/mobile/dispositif_couverture_ciblee/documentation_dcc.md), [New Deal mobile](https://www.arcep.fr/cartes-et-donnees/suivi-du-new-deal-mobile.html)). Columns `20801`, `20810`, `20815` and `20820` flag the operators designated for each point. Join to the sites of the same scheme on `id_dossier`.

## Data date

Vintage **2026_T3**; the temporal extent is 2026-09-30 to 2026-09-30. ARCEP's last publication of these files is in the table below (`arcep:sources` in [collection.json](collection.json) holds the same listing). The mirror checks ARCEP's files every day; see [How this mirror stays current](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile#how-this-mirror-stays-current).

| ARCEP file | Vintage | Size | Last modified |
|---|---|---|---|
| [`2026_T3_dcc_Metropole_POI.csv`](https://data.arcep.fr/mobile/dispositif_couverture_ciblee/2026_T3/2026_T3_dcc_Metropole_POI.csv) | 2026_T3 | 3.7 MB | 2026-12-17 |

## Contents

One GeoParquet file of 12,765 rows (points in EPSG:2154); 8 of them have no usable coordinates and a NULL geometry.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `num_arrete` | string | Number of the decree that defines the point of interest. ARCEP: "Numéro de l'arrêté dans lequel le point d'intérêt à couvrir (POI) est défini". |
| `date_publication_arrete` | string | Publication date of the decree in the Journal officiel (DD/MM/YYYY, text). ARCEP: "Date de publication au JORF de l'arrêté dans lequel le POI est défini". |
| `id_point` | string | Point of interest identifier, in order of publication. ARCEP: "Identifiant du point d'intérêt par ordre de publication au JORF". |
| `id_dossier` | string | Unique file number the point belongs to: a zone to cover with one or more sites by the same operators. ARCEP: "Numéro de dossier unique auquel le POI est rattaché, correspondant à une zone à couvrir par un ou plusieurs sites par les mêmes opérateurs". |
| `nom_dossier` | string | Name of the file the point belongs to. ARCEP: "Nom du dossier unique auquel le POI est rattaché". |
| `nb_sites_dossier` | int64 | Number of sites needed to cover every point of the file. ARCEP: "Nombre de sites nécessaires pour couvrir l'ensemble des POI du dossier". |
| `code_insee` | string | INSEE code of the commune of the point (text). ARCEP: "Code INSEE de la commune où se trouve le POI (Code Officiel Géographique de l'année courante)". |
| `nom_commune` | string | Commune name. ARCEP: "Nom de la commune dans laquelle se situe le POI (Code Officiel Géographique de l'année courante)". |
| `departement` | string | Department name. ARCEP: "Nom du département dans lequel se situe le POI (Code Officiel Géographique de l'année courante)". |
| `insee_dep` | string | INSEE department code (text). ARCEP: "Code INSEE du département dans lequel se trouve le POI (Code Officiel Géographique de l'année courante)". |
| `region` | string | Region name. ARCEP: "Nom de la région dans laquelle se trouve le POI (Code Officiel Géographique de l'année courante)". |
| `20801` | int64 | 1 if Orange is designated to cover this point, 0 if not. ARCEP: "`1` si l'opérateur Orange est désigné pour couvrir ce point, `0` sinon". |
| `20810` | int64 | 1 if SFR is designated to cover this point, 0 if not. ARCEP: "`1` si l'opérateur SFR est désigné pour couvrir ce point, `0` sinon". |
| `20815` | int64 | 1 if Free Mobile is designated to cover this point, 0 if not. ARCEP: "`1` si l'opérateur Free Mobile est désigné pour couvrir ce point, `0` sinon". |
| `20820` | int64 | 1 if Bouygues Telecom is designated to cover this point, 0 if not. ARCEP: "`1` si l'opérateur Bouygues Telecom est désigné pour couvrir ce point, `0` sinon". |
| `origine_zone` | string | Zone identifier in the decree, or the name of the earlier programme the point moved from. ARCEP: "Identifiant de la zone figurant dans l'arrêté (ou nom de l'ancien programme si bascule du POI dans le DCC)". |
| `origine_coordonnees` | string | Where the coordinates come from: the decree (arrete), or ARCEP at the commune's chief town (Arcep chef-lieu) or another settlement (Arcep autre). ARCEP's documentation spells the column origine_coordonnes. ARCEP: "les coordonnées géographiques des POI peuvent figurer dans les arrêtés (arrete) ou ont été définies par l'Arcep quand elles ne figurent pas dans les arretes, au niveau du chef-lieu de la commune ('Arcep chef-lieu') ou d'un autre lieu de peuplement ('Arcep autre')". |
| `num_zone_arrete` | string | Identifier of the zone in the decree. ARCEP: "Identifiant de la zone arrêtée et dans laquelle se situe le POI". |
| `nom_point_arrete` | string | Name of the point in the decree, where given. ARCEP: "Nom du point arrêté (si disponible)". |
| `identifiant_site` | string | Identifier of the site in the decree meant to cover the point, where given. ARCEP: "Identifiant du site figurant dans l'arrêté et devant permettre la couverture du POI (si disponible)". |
| `lien_arrete` | string | Link to the decree in the Journal officiel. ARCEP: "Lien vers l'arrêté publié au JORF". |
| `source_file` | string | MIRROR: the ARCEP file the rows were read from. |
| `geometry` | geometry | Point from ARCEP's `x_lambert_93` and `y_lambert_93` (EPSG:2154, RGF93 / Lambert-93). |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS n_rows
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/targeted-coverage-zones/targeted-coverage-zones.parquet');
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md).

## Map styles

| Style | What it shows |
|---|---|
| `programme` (default) | Each point to cover, coloured where its zone comes from an earlier coverage programme (origine_zone): France Mobile #e41a1c, ZBCB #377eb8, 800 sites stratégiques #4daf4a; other points dark grey. Circle layer: no legend. |

## Known limitations

- ARCEP: "Les coordonnées des 300 premiers points d'intérêts ne figurent pas dans les arrêtés et ont été recalculés à titre indicatif pour donner une information sur la zone à couvrir, mais ne constituent pas la zone." ([source](https://data.arcep.fr/mobile/dispositif_couverture_ciblee/documentation_dcc.md))
- Rows with no coordinates keep their attributes and a NULL geometry.
- The source writes missing values as `NA`; they are NULL here.

## Provenance

- Producer: [ARCEP](https://www.arcep.fr/), [Mon Réseau Mobile on data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) (the [Mon réseau mobile](https://monreseaumobile.arcep.fr/) map is ARCEP's own viewer).
- Processing: Listed ARCEP's public object store (the target of data.arcep.fr's redirects) and took every file of the newest vintage folder, checked against the listing's size and ETag (the MD5 for a single-part upload; a multipart upload's ETag, ending in `-N`, is not a file MD5, so those files were checked by size only). DuckDB read every column as text; a column whose every value is a number (point or comma decimal separator) with no leading zero became BIGINT or DOUBLE, and code columns (INSEE, MCC/MNC, identifiers, dates) stayed text. Text is trimmed and an empty string or `NA` is NULL. Point geometry from `x_lambert_93` and `y_lambert_93` (EPSG:2154); a row with missing or implausible coordinates keeps a NULL geometry. Row counts are checked against the source. Hilbert-sorted GeoParquet 1.1 with a bbox covering column (gpio 1.8.0). PMTiles: tippecanoe 2.82.0 (`-Z0 -z12 -r1 --drop-densest-as-needed --extend-zooms-if-still-dropping`).
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile).
