# ARCEP Mon réseau mobile: France mobile coverage, sites and measurements

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/catalog.json) · [Source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile) · [Report a problem](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile/issues) · [Hosting page](https://source.coop/portolan-mirrors/arcep-mon-reseau-mobile)

License: [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf), the `fr-lo` licence of the data.gouv.fr record. It allows reuse, redistribution and commercial use, provided re-users "Mentionner la paternité de « l'Information » : sa source (a minima le nom du « Producteur ») et la date de sa dernière mise à jour." Attribution: **Arcep, Mon réseau mobile**, with the vintage each collection gives. The crowdsourced Ookla file is not in this mirror: ARCEP's documentation says its contents "may not be copied, redistributed, or used for commercial purposes ... without express written permission".

Mirror of [ARCEP](https://www.arcep.fr/)'s [Mon Réseau Mobile](https://www.data.gouv.fr/datasets/mon-reseau-mobile) open data, the official record of France's mobile networks: the operators' theoretical coverage maps per technology (2G and 2G/3G voice, 3G, 4G and 5G data), the mobile sites, ARCEP's quality of service campaign, crowdsourced measurements, and the New Deal mobile coverage obligations, for metropolitan France and the overseas territories. Converted from ARCEP's CSV and GeoPackage files to GeoParquet and PMTiles with ARCEP's column names and values, under the [Licence Ouverte / Open Licence (Etalab, version 1.0)](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf). Each collection records the vintage it holds and is refreshed when ARCEP publishes a new one. Start with the [agent guide](AGENTS.md).

ARCEP describes Mon Réseau Mobile as "la plateforme cartographique regroupant l'ensemble des données géographiques en lien avec les réseaux dits « mobiles » (2G, 3G, 4G, 5G) régulés par l'Arcep" ([data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile)): the mapping platform for all geographic data on the mobile networks ARCEP regulates. Its own viewer is [monreseaumobile.arcep.fr](https://monreseaumobile.arcep.fr/).

## Collections

### Coverage maps

| Collection | Vintage | Size | Docs |
|---|---|---|---|
| [Theoretical 2G voice coverage (couverture théorique 2G voix)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g-voice/collection.json) | 2026_T2 | 8 territories | [README](coverage-2g-voice/README.md) · [AGENTS.md](coverage-2g-voice/AGENTS.md) |
| [Theoretical 2G/3G voice coverage (couverture théorique 2G3G voix)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-2g3g-voice/collection.json) | 2026_T2 | 8 territories | [README](coverage-2g3g-voice/README.md) · [AGENTS.md](coverage-2g3g-voice/AGENTS.md) |
| [Theoretical 3G data coverage (couverture théorique 3G data)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-3g-data/collection.json) | 2026_T2 | 8 territories | [README](coverage-3g-data/README.md) · [AGENTS.md](coverage-3g-data/AGENTS.md) |
| [Theoretical 4G data coverage (couverture théorique 4G data)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-4g-data/collection.json) | 2026_T3 | 8 territories | [README](coverage-4g-data/README.md) · [AGENTS.md](coverage-4g-data/AGENTS.md) |
| [Theoretical 5G data coverage (couverture théorique 5G data)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-5g-data/collection.json) | 2025_T4, 2026_T2 | 3 territories | [README](coverage-5g-data/README.md) · [AGENTS.md](coverage-5g-data/AGENTS.md) |
### Sites

| Collection | Vintage | Size | Docs |
|---|---|---|---|
| [Mobile network sites (sites fournissant un service mobile)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/mobile-sites/collection.json) | 2026_T3 | 130,216 rows | [README](mobile-sites/README.md) · [AGENTS.md](mobile-sites/AGENTS.md) |
### Measurements

| Collection | Vintage | Size | Docs |
|---|---|---|---|
| [ARCEP quality of service measurements (mesures de qualité de service)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/qos-measurements/collection.json) | 2026 | 2,240,588 rows | [README](qos-measurements/README.md) · [AGENTS.md](qos-measurements/AGENTS.md) |
| [Crowdsourced mobile measurements (mesures de crowdsourcing): Speedchecker](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/crowdsourcing-measurements/collection.json) | 2026_T3 | 201,563 rows | [README](crowdsourcing-measurements/README.md) · [AGENTS.md](crowdsourcing-measurements/AGENTS.md) |
### New Deal mobile obligations

| Collection | Vintage | Size | Docs |
|---|---|---|---|
| [Targeted coverage scheme: points to cover (dispositif de couverture ciblée, POI)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/targeted-coverage-zones/collection.json) | 2026_T3 | 12,765 rows | [README](targeted-coverage-zones/README.md) · [AGENTS.md](targeted-coverage-zones/AGENTS.md) |
| [Targeted coverage scheme: sites (dispositif de couverture ciblée, sites)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/targeted-coverage-sites/collection.json) | 2026_T3 | 5,352 rows | [README](targeted-coverage-sites/README.md) · [AGENTS.md](targeted-coverage-sites/AGENTS.md) |
| [Fixed 4G extension scheme: sites (dispositif d'extension de la 4G fixe)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/fixed-4g-sites/collection.json) | 2026_T3 | 1,000 rows | [README](fixed-4g-sites/README.md) · [AGENTS.md](fixed-4g-sites/AGENTS.md) |

Operators are identified by their MCC-MNC code everywhere: `operateur` in the coverage maps, `code_op` in the sites, the `20801`... flag columns in the New Deal files. See [AGENTS.md](AGENTS.md) for the joins.

## Not mirrored

- Earlier vintages. ARCEP keeps every quarter since 2017 on [data.arcep.fr](https://data.arcep.fr/mobile/); this mirror holds the newest of each file family.
- The Ookla crowdsourcing file (licence, above), and the QoS "indicateurs globaux" spreadsheets (summary tables, not geodata).

## Provenance

- Producer: [ARCEP](https://www.arcep.fr/), through [data.gouv.fr](https://www.data.gouv.fr/datasets/mon-reseau-mobile) and [data.arcep.fr](https://data.arcep.fr/mobile/).
- Host: Portolan Mirrors (nissim@radiant.earth), from the [source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile).
- The mirror lists ARCEP's files every day and rebuilds only the collections whose files changed; see [How this mirror stays current](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile#how-this-mirror-stays-current).
