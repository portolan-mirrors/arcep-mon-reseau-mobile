# Theoretical 2G/3G voice coverage (couverture théorique 2G3G voix)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/collection.json) · [Source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile) · [Report a problem](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile/issues) · [Hosting page](https://source.coop/portolan-mirrors/arcep-mon-reseau-mobile)

License: [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf), as the data.gouv.fr record gives it (`fr-lo`). The licence asks re-users to "Mentionner la paternité de « l'Information » : sa source (a minima le nom du « Producteur ») et la date de sa dernière mise à jour." Attribution: **Arcep, Mon réseau mobile (2026_T2)**

[ARCEP](https://www.arcep.fr/) Mon réseau mobile, vintage 2026_T2: where 2G or 3G together should carry calls and SMS, by operator and level. Mirrored from [data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) as one GeoParquet item per territory, with PMTiles, with ARCEP's column names and values, under the [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

ARCEP: "Les cartes de couverture théorique sont le produit de simulations numériques permettant d'estimer les zones du territoire où un accès au réseau devrait être possible" (theoretical coverage maps are simulations of where network access should be possible). The operators produce them and ARCEP checks them by field tests; they are not measurements. One item per territory holds every operator's map for that territory, in the territory's own CRS, one row per commercial operator (`operateur_commercial`), network (`operateur_infra`), coverage level (where the map has levels) and (in metropolitan France) department. `operateur` is the network the coverage is on (`operateur_infra`); where an operator's customers roam on another network, the row's `operateur_commercial` names the operator selling the service. ARCEP's coverage levels: "TBC: Très bonne couverture", "BC: Bonne couverture", "CL: Couverture limitée" ([documentation_couverture.md](https://data.arcep.fr/mobile/couvertures_theoriques/documentation_couverture.md)).

## Data date

Vintage **2026_T2**: each map describes the network at the quarter end in its `date` column. Each item's `arcep:sources` lists the ARCEP archives it was built from, with their size, ETag (an MD5 unless it ends in `-N`, a multipart upload) and last-modified time. The mirror checks ARCEP's files every day; see [How this mirror stays current](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile#how-this-mirror-stays-current).

| ARCEP file | Vintage | Size | Last modified |
|---|---|---|---|
| [`2026_T2_couv_Metropole_BOUY_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Metropole/00_Metropole/2026_T2_couv_Metropole_BOUY_2G3G_voix.gpkg.7z) | 2026_T2 | 291.4 MB | 2026-09-24 |
| [`2026_T2_couv_Metropole_FREE_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Metropole/00_Metropole/2026_T2_couv_Metropole_FREE_2G3G_voix.gpkg.7z) | 2026_T2 | 349.0 MB | 2026-09-24 |
| [`2026_T2_couv_Metropole_OF_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Metropole/00_Metropole/2026_T2_couv_Metropole_OF_2G3G_voix.gpkg.7z) | 2026_T2 | 107.1 MB | 2026-09-24 |
| [`2026_T2_couv_Metropole_SFR0_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Metropole/00_Metropole/2026_T2_couv_Metropole_SFR0_2G3G_voix.gpkg.7z) | 2026_T2 | 282.4 MB | 2026-09-24 |
| [`2026_T2_couv_971_DIGIC_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/971_Guadeloupe/2026_T2_couv_971_DIGIC_2G3G_voix.gpkg.7z) | 2026_T2 | 3.9 MB | 2026-09-24 |
| [`2026_T2_couv_971_FRCA_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/971_Guadeloupe/2026_T2_couv_971_FRCA_2G3G_voix.gpkg.7z) | 2026_T2 | 2.0 MB | 2026-09-24 |
| [`2026_T2_couv_971_OMT_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/971_Guadeloupe/2026_T2_couv_971_OMT_2G3G_voix.gpkg.7z) | 2026_T2 | 3.5 MB | 2026-09-24 |
| [`2026_T2_couv_971_ORCA_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/971_Guadeloupe/2026_T2_couv_971_ORCA_2G3G_voix.gpkg.7z) | 2026_T2 | 1.2 MB | 2026-09-24 |
| [`2026_T2_couv_972_DIGIC_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/972_Martinique/2026_T2_couv_972_DIGIC_2G3G_voix.gpkg.7z) | 2026_T2 | 3.0 MB | 2026-09-24 |
| [`2026_T2_couv_972_FRCA_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/972_Martinique/2026_T2_couv_972_FRCA_2G3G_voix.gpkg.7z) | 2026_T2 | 2.6 MB | 2026-09-24 |
| [`2026_T2_couv_972_OMT_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/972_Martinique/2026_T2_couv_972_OMT_2G3G_voix.gpkg.7z) | 2026_T2 | 2.3 MB | 2026-09-24 |
| [`2026_T2_couv_972_ORCA_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/972_Martinique/2026_T2_couv_972_ORCA_2G3G_voix.gpkg.7z) | 2026_T2 | 1.7 MB | 2026-09-24 |
| [`2026_T2_couv_973_DIGIC_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/973_Guyane/2026_T2_couv_973_DIGIC_2G3G_voix.gpkg.7z) | 2026_T2 | 2.1 MB | 2026-09-24 |
| [`2026_T2_couv_973_FRCA_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/973_Guyane/2026_T2_couv_973_FRCA_2G3G_voix.gpkg.7z) | 2026_T2 | 1.7 MB | 2026-09-24 |
| [`2026_T2_couv_973_OMT_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/973_Guyane/2026_T2_couv_973_OMT_2G3G_voix.gpkg.7z) | 2026_T2 | 4.6 MB | 2026-09-24 |
| [`2026_T2_couv_973_ORCA_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/973_Guyane/2026_T2_couv_973_ORCA_2G3G_voix.gpkg.7z) | 2026_T2 | 2.0 MB | 2026-09-24 |
| [`2026_T2_couv_974_OF_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/974_LaReunion/2026_T2_couv_974_OF_2G3G_voix.gpkg.7z) | 2026_T2 | 1.9 MB | 2026-09-24 |
| [`2026_T2_couv_974_SRR_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/974_LaReunion/2026_T2_couv_974_SRR_2G3G_voix.gpkg.7z) | 2026_T2 | 3.9 MB | 2026-09-24 |
| [`2026_T2_couv_974_TELC_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/974_LaReunion/2026_T2_couv_974_TELC_2G3G_voix.gpkg.7z) | 2026_T2 | 0.7 MB | 2026-09-24 |
| [`2026_T2_couv_974_ZEOP_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/974_LaReunion/2026_T2_couv_974_ZEOP_2G3G_voix.gpkg.7z) | 2026_T2 | 4.0 MB | 2026-09-24 |
| [`2026_T2_couv_976_OF_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/976_Mayotte/2026_T2_couv_976_OF_2G3G_voix.gpkg.7z) | 2026_T2 | 0.4 MB | 2026-09-24 |
| [`2026_T2_couv_976_SRR_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/976_Mayotte/2026_T2_couv_976_SRR_2G3G_voix.gpkg.7z) | 2026_T2 | 1.2 MB | 2026-09-24 |
| [`2026_T2_couv_976_TELC_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/976_Mayotte/2026_T2_couv_976_TELC_2G3G_voix.gpkg.7z) | 2026_T2 | 0.1 MB | 2026-09-24 |
| [`2026_T2_couv_977_DAUPH_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/977_SaintBarthelemy/2026_T2_couv_977_DAUPH_2G3G_voix.gpkg.7z) | 2026_T2 | 0.1 MB | 2026-09-24 |
| [`2026_T2_couv_977_DIGIC_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/977_SaintBarthelemy/2026_T2_couv_977_DIGIC_2G3G_voix.gpkg.7z) | 2026_T2 | 0.1 MB | 2026-09-24 |
| [`2026_T2_couv_977_FRCA_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/977_SaintBarthelemy/2026_T2_couv_977_FRCA_2G3G_voix.gpkg.7z) | 2026_T2 | 0.1 MB | 2026-09-24 |
| [`2026_T2_couv_977_ORCA_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/977_SaintBarthelemy/2026_T2_couv_977_ORCA_2G3G_voix.gpkg.7z) | 2026_T2 | 0.1 MB | 2026-09-24 |
| [`2026_T2_couv_978_DAUPH_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/978_SaintMartin/2026_T2_couv_978_DAUPH_2G3G_voix.gpkg.7z) | 2026_T2 | 0.2 MB | 2026-09-24 |
| [`2026_T2_couv_978_DIGIC_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/978_SaintMartin/2026_T2_couv_978_DIGIC_2G3G_voix.gpkg.7z) | 2026_T2 | 0.2 MB | 2026-09-24 |
| [`2026_T2_couv_978_FRCA_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/978_SaintMartin/2026_T2_couv_978_FRCA_2G3G_voix.gpkg.7z) | 2026_T2 | 0.1 MB | 2026-09-24 |
| [`2026_T2_couv_978_ORCA_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/978_SaintMartin/2026_T2_couv_978_ORCA_2G3G_voix.gpkg.7z) | 2026_T2 | 0.1 MB | 2026-09-24 |
| [`2026_T2_couv_978_UTS_2G3G_voix.gpkg.7z`](https://data.arcep.fr/mobile/couvertures_theoriques/2026_T2/Outremer/978_SaintMartin/2026_T2_couv_978_UTS_2G3G_voix.gpkg.7z) | 2026_T2 | 0.3 MB | 2026-09-24 |

## Contents

| Territory | CRS | Operator maps | Rows | GeoParquet |
|---|---|---|---|---|
| [Guadeloupe](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/971-guadeloupe/971-guadeloupe.json) | EPSG:5490 | 4 | 12 | `https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/971-guadeloupe/971-guadeloupe.parquet` |
| [Martinique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/972-martinique/972-martinique.json) | EPSG:5490 | 4 | 12 | `https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/972-martinique/972-martinique.parquet` |
| [Guyane](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/973-guyane/973-guyane.json) | EPSG:2972 | 4 | 12 | `https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/973-guyane/973-guyane.parquet` |
| [La Réunion](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/974-la-reunion/974-la-reunion.json) | EPSG:2975 | 4 | 12 | `https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/974-la-reunion/974-la-reunion.parquet` |
| [Mayotte](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/976-mayotte/976-mayotte.json) | EPSG:4471 | 3 | 9 | `https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/976-mayotte/976-mayotte.parquet` |
| [Saint-Barthélemy](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/977-saint-barthelemy/977-saint-barthelemy.json) | EPSG:5490 | 4 | 12 | `https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/977-saint-barthelemy/977-saint-barthelemy.parquet` |
| [Saint-Martin](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/978-saint-martin/978-saint-martin.json) | EPSG:5490 | 5 | 15 | `https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/978-saint-martin/978-saint-martin.parquet` |
| [France métropolitaine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/metropole/metropole.json) | EPSG:2154 | 4 | 1,430 | `https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/metropole/metropole.parquet` |

## Columns

| Column | Type | Meaning |
|---|---|---|
| `operateur` | int64 | Operator code: MCC and MNC concatenated (5 digits). In the 2026 maps it is the network operator (`operateur_infra`), also on roaming rows. ARCEP: "Concaténation des code MCC et MNC de l'opérateur". |
| `operateur_commercial` | string | Short code of the commercial operator (coverage through roaming). ARCEP: "Abbréviation du nom de l'opérateur commercial (couverture en itinérance)". |
| `operateur_infra` | string | Short code of the infrastructure operator (own coverage). ARCEP: "Abbréviation du nom de l'opérateur d'infrastructure (couverture propre)". |
| `date` | string | Quarter end date the map describes (YYYY-MM-DD, text). ARCEP: "Date butoir du trimestre". |
| `techno` | string | Technology of the coverage map: 2G, 2G3G, 3G, 4G (and 5G in the overseas 5G maps). ARCEP: "Technologie de la couverture". |
| `usage` | string | Usage: voix (voice and SMS) or data. ARCEP: "Usage de la couverture". |
| `niveau` | string | Coverage level: TBC (très bonne couverture, very good), BC (bonne couverture, good), CL (couverture limitée, limited). NULL where the map has no levels: 3G data and the 5G maps. ARCEP: "Niveau de qualité de la couverture : couverture limitée, bonne couverture, très bonne couverture". |
| `dept` | string | INSEE department code (text). In metropolitan France each feature is one department. ARCEP: "Code INSEE du département". |
| `operateur_nom` | string | MIRROR: commercial name of `operateur`, from ARCEP's operator table in documentation_couverture.md; any code the table lists differently or not at all is explained under Known limitations. |
| `niveau_libelle` | string | MIRROR: ARCEP's label for `niveau` (Très bonne couverture, Bonne couverture, Couverture limitée), from documentation_couverture.md; NULL where `niveau` is NULL. |
| `source_file` | string | MIRROR: the ARCEP archive this row was read from. |
| `geometry` | geometry | Coverage multipolygon in the territory's source CRS (proj:code on the item), as ARCEP ships it. |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT operateur_nom, count(*) AS n_features
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/971-guadeloupe/971-guadeloupe.parquet')
GROUP BY ALL ORDER BY 1;
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md).

## Map styles

| Style | What it shows |
|---|---|
| `orange-france` (default) | Orange France (20801) theoretical 2G/3G voice coverage in metropolitan France on its own network, coloured by ARCEP's coverage level (niveau): Très bonne couverture (TBC), Bonne couverture (BC), Couverture limitée (CL). Overseas maps are drawn by the all-operators style. |
| `sfr` | SFR (20810) theoretical 2G/3G voice coverage in metropolitan France on its own network, coloured by ARCEP's coverage level (niveau): Très bonne couverture (TBC), Bonne couverture (BC), Couverture limitée (CL). Overseas maps are drawn by the all-operators style. |
| `bouygues-telecom` | Bouygues Telecom (20820) theoretical 2G/3G voice coverage in metropolitan France on its own network, coloured by ARCEP's coverage level (niveau): Très bonne couverture (TBC), Bonne couverture (BC), Couverture limitée (CL). Overseas maps are drawn by the all-operators style. |
| `free-mobile` | Free Mobile (20815) theoretical 2G/3G voice coverage in metropolitan France on its own network, coloured by ARCEP's coverage level (niveau): Très bonne couverture (TBC), Bonne couverture (BC), Couverture limitée (CL). Coverage Free Mobile offers through roaming on another operator's network (operateur_commercial FREE, a different operateur_infra) is drawn in grey (#737373) beneath it. Overseas maps are drawn by the all-operators style. |
| `all-operators` | Every network operator's own map (operateur) drawn on top of the others, each in its own colour at low opacity, in metropolitan France and the overseas territories. Darker areas are covered by more networks. Coverage an operator sells through roaming on another network is left out, since it adds no network. Operators: Orange France, SFR, Bouygues Telecom, Free Mobile, Dauphin Telecom, Digicel AFG, Free Caraïbe, Orange Caraïbe, Outremer Telecom, SRR, Telco-OI, UTS, Zeop Mobile. |

## Known limitations

- ARCEP: "Les données sont collectées tous les trimestres (4G) ou tous les semestres (2G et 2G3G voix, 3G data) par l'Arcep auprès des opérateurs." ([source](https://data.arcep.fr/mobile/couvertures_theoriques/documentation_couverture.md))
- ARCEP: "À compter du T4 2026, dont la publication est prévue le 25 mars 2027 ... Le remplacement des cartes 2G3G par des cartes voix toutes technologies ... Les cartes 2G ne seront plus publiées à compter de l'arrêt du réseau 2G fin 2026." ([source](https://data.arcep.fr/mobile/couvertures_theoriques/documentation_couverture.md))
- Operator names in `operateur_nom` come from ARCEP's operator table in documentation_couverture.md.
- Values are unchanged except that empty strings are NULL (a map with no coverage levels leaves `niveau` empty).
- Code 64704 (Zeop Mobile, La Réunion) is not in ARCEP's coverage operator table; its name comes from `nom_op` in ARCEP's overseas sites file, which gives the same code.
- Code 34003 (UTS, Saint-Martin) is as the maps give it; ARCEP's coverage operator table lists UTS as 34012, its QoS table as 34003.
- Coverage an operator sells through roaming on another network is filed under the host network's code: such a row has the host's `operateur` and `operateur_infra` and the roaming operator's `operateur_commercial` (FREE in metropole). Group by `operateur_commercial` for what each operator sells, and filter `operateur_commercial = operateur_infra` for each network's own coverage.

## Provenance

- Producer: [ARCEP](https://www.arcep.fr/), [Mon Réseau Mobile on data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) (the [Mon réseau mobile](https://monreseaumobile.arcep.fr/) map is ARCEP's own viewer).
- Processing: Listed ARCEP's public object store (the target of data.arcep.fr's redirects) and took the newest vintage of each coverage map; 2G, 2G3G and 3G maps are published in T2 and T4, 4G maps every quarter. Each `.gpkg.7z` was checked against the listing's size and ETag (the MD5 for a single-part upload; a multipart upload's ETag, ending in `-N`, is not a file MD5, so those files were checked by size only) and unpacked with 7-Zip. Every territory's maps (one per operator) were read with DuckDB `ST_Read` into one GeoParquet per territory in ARCEP's CRS for that territory (EPSG code checked against the GeoPackage SRID), one row per source feature, with two derived columns, `operateur_nom` and `niveau_libelle`, and `source_file`. Empty strings are NULL; no other value changes. Hilbert-sorted GeoParquet 1.1 with a bbox covering column, written by gpio 1.8.0 without geometry repair. PMTiles: tippecanoe 2.82.0 over every item, reprojected to WGS 84, one layer `coverage` with the attributes listed on the asset, in two passes joined with tile-join: zooms 0-8 from the polygon parts of at least 1 km², simplified to 200 m (`-Z0 -z8 --simplification=4 --no-tile-size-limit --no-feature-limit`), and zooms 9-10 from every part without that pre-simplification (`-Z9 -z10 --simplification=4 --no-tile-size-limit --no-feature-limit --no-tiny-polygon-reduction-at-maximum-zoom`; tippecanoe still simplifies within each tile and may merge sub-pixel parts at zoom 9). Smaller parts appear from zoom 9; beyond zoom 10 the map overzooms, and the GeoParquet has full detail.
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile).
