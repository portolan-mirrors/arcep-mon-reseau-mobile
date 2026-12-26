# ARCEP Mon réseau mobile (France): Portolan mirror

A [Portolan](https://www.portolan-sdi.org/) catalog of [ARCEP](https://www.arcep.fr/)'s
[Mon Réseau Mobile](https://www.data.gouv.fr/datasets/mon-reseau-mobile) open data, the official
record of France's mobile networks. ARCEP (Autorité de régulation des communications
électroniques, des postes et de la distribution de la presse) is France's telecoms regulator. It
describes Mon Réseau Mobile as "la plateforme cartographique regroupant l'ensemble des données
géographiques en lien avec les réseaux dits « mobiles » (2G, 3G, 4G, 5G) régulés par l'Arcep".
The point files are GeoParquet and the coverage maps are GeoParquet in each territory's CRS. Every
collection also has PMTiles map tiles, data-driven styles, a thumbnail and documentation, and
records the ARCEP vintage it holds.

- Catalog: <https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/catalog.json>
- Hosting page: <https://source.coop/portolan-mirrors/arcep-mon-reseau-mobile>
- Data browser: <https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/catalog.json>
- Request: [portolan-data#211](https://github.com/portolan-sdi/portolan-data/issues/211)
- Contact: nissim@radiant.earth

| Collection | ARCEP files | Layout |
|---|---|---|
| `coverage-2g-voice` | `couv_*_2G_voix` | theoretical 2G voice coverage, one item per territory |
| `coverage-2g3g-voice` | `couv_*_2G3G_voix` | theoretical 2G/3G voice coverage, one item per territory |
| `coverage-3g-data` | `couv_*_3G_data` | theoretical 3G data coverage, one item per territory |
| `coverage-4g-data` | `couv_*_4G_data` | theoretical 4G data coverage, one item per territory |
| `coverage-5g-data` | `couv_*_5G_data` | theoretical 5G data coverage: metropolitan France (2025 T4), La Réunion and Mayotte (2026 T2) |
| `mobile-sites` | `sites_Metropole`, `sites_Outremer`, `sites_5G_historique_comptage` | one GeoParquet of every site, plus the 5G count table |
| `qos-measurements` | `QoS_*` | one GeoParquet of ARCEP's newest drive and walk test campaign |
| `crowdsourcing-measurements` | `crowd_SpeedChecker` | one GeoParquet of crowdsourced throughput tests |
| `targeted-coverage-zones` | `dcc_Metropole_POI` | New Deal mobile targeted coverage points |
| `targeted-coverage-sites` | `dcc_Metropole_sites` | New Deal mobile targeted coverage sites |
| `fixed-4g-sites` | `4GF_Metropole_sites` | New Deal mobile fixed 4G sites |

How many 5G sites each operator has:

```sql
SELECT nom_op, count(*) AS sites_5g
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/mobile-sites/mobile-sites.parquet')
WHERE site_5g = 1
GROUP BY nom_op
ORDER BY sites_5g DESC;
```

## License

The [data.gouv.fr record](https://www.data.gouv.fr/datasets/mon-reseau-mobile) gives the licence
as `fr-lo`, the [Licence Ouverte / Open Licence](https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf)
(Etalab, version 1.0). It allows reuse, redistribution and commercial use on one condition:
"Mentionner la paternité de « l'Information » : sa source (a minima le nom du « Producteur ») et la
date de sa dernière mise à jour." Each collection's `attribution` field names ARCEP and the
vintage, for example "Arcep, Mon réseau mobile (2026_T3)". ARCEP's own pages do not say which
version of the Licence Ouverte applies.

ARCEP also publishes crowdsourced measurements from Ookla. They are not in this mirror: ARCEP's
documentation says "The contents of this Ookla, LLC report are proprietary and may not be copied,
redistributed, or used for commercial purposes ... without express written permission."

## How this mirror stays current

ARCEP publishes on several cadences, on no fixed day: 4G coverage maps, sites and the New Deal
files every quarter, 2G, 2G/3G and 3G maps every half year (T2 and T4), the quality of service
campaign once a year, and crowdsourcing deliveries when they arrive. It also corrects files in
place. The [Sync workflow](.github/workflows/sync.yml) runs every day with no person or agent
involved:

1. **Probe** (about ten requests, a few hundred kB, no data): read the
   [data.gouv.fr record](https://www.data.gouv.fr/api/1/datasets/mon-reseau-mobile/) and list
   ARCEP's object store, which every data.arcep.fr link redirects to. The listing gives each
   file's size, ETag (the MD5 of a single-part upload) and last-modified time. [`tools/upstream.py`](tools/upstream.py) picks
   the current file of each family, and the probe compares each collection's files with
   [`tools/upstream.json`](tools/upstream.json). A new vintage, a corrected file or a withdrawn
   file is a change. Most days the run stops here.
2. **Rebuild**, only for the collections that changed: download their files (one worker, checked
   against the MD5 ETag, or by size for a multipart upload), convert them with [`tools/build.py`](tools/build.py), regenerate the metadata,
   `items.parquet` and the thumbnails, and run the offline gates. Then upload the new data and
   publish the metadata through the org-wide Source Cooperative OIDC role. No secret is stored.
   `build.py` stops when ARCEP adds a technology, territory, operator code or column that
   [`tools/spec.py`](tools/spec.py) and [`tools/columns.py`](tools/columns.py) do not know. This
   is on purpose: such a change needs a person to document it.
3. **Commit**: a separate job with no cloud credentials commits the new metadata, the build
   reports and `tools/upstream.json`. When a run fails, the catalog is restored, the changed
   collections are retried the next day, and the run opens an issue.

`workflow_dispatch` takes collection ids to rebuild by hand and a dry-run switch that builds and
regenerates without writing anything. A [Docs check](.github/workflows/docs-check.yml) runs every
documented query against the bucket each week, runs rashid on the published catalog, and opens an
issue when either fails.

Only the newest vintage of each file family is mirrored. ARCEP keeps every vintage since 2017 on
[data.arcep.fr](https://data.arcep.fr/mobile/).

## Not mirrored

- Earlier vintages (see above).
- The Ookla crowdsourcing files (licence, above).
- The quality of service "indicateurs globaux" spreadsheets. These are summary tables, not
  geodata.

## Working on it

See [AGENTS.md](AGENTS.md) for the generators, the rebuild commands and the publish path, and
[docs/conformance.md](docs/conformance.md) for the validator gate.
