# Agent guide: ARCEP Mon réseau mobile

Every claim in this file is quoted from ARCEP's documentation or measured from the data. Every query was run against the published files.

## What this catalog is

A mirror of [ARCEP](https://www.arcep.fr/)'s [Mon Réseau Mobile](https://www.data.gouv.fr/datasets/mon-reseau-mobile) open data: the official coverage maps, sites, quality of service measurements and New Deal mobile obligations of the mobile networks in France. ARCEP is France's telecoms regulator. The operators produce the coverage maps and the site lists; ARCEP collects, checks and publishes them. ARCEP runs the quality of service campaigns itself.

Only the newest vintage of each ARCEP file family is here. ARCEP keeps every vintage since 2017 on [data.arcep.fr](https://data.arcep.fr/mobile/).

Licence: Licence Ouverte / Open Licence 1.0 (the `fr-lo` licence of the data.gouv.fr record). Credit "Arcep, Mon réseau mobile" and the vintage. The Ookla crowdsourcing file is not mirrored, because its terms forbid redistribution.

## Collections and their keys

| Collection | Rows are | Geometry and CRS | Key columns |
|---|---|---|---|
| `coverage-2g-voice`, `coverage-2g3g-voice`, `coverage-3g-data`, `coverage-4g-data`, `coverage-5g-data` | one multipolygon per operator, coverage level and (in metropolitan France) department; one item per territory | MultiPolygon in the territory's CRS (EPSG:2154 in metropolitan France) | `operateur`, `niveau`, `dept` |
| `mobile-sites` | one site of one operator | Point, OGC:CRS84 | `code_op`, `id_station_anfr`, `insee_com` |
| `qos-measurements` | one test of ARCEP's campaign | Point (start of test), OGC:CRS84 | `operator`, `protocole`, `insee_com` |
| `crowdsourcing-measurements` | one Speedchecker throughput test | Point, OGC:CRS84 | `operator`, `protocole` |
| `targeted-coverage-zones` | one point of interest to cover | Point, EPSG:2154 | `id_dossier`, `id_point`, `code_insee` |
| `targeted-coverage-sites` | one planned or built site | Point, EPSG:2154 | `id_dossier`, `numero_site` |
| `fixed-4g-sites` | one fixed 4G site | Point, EPSG:2154 | `id_dossier`, `numero_site` |

## Joins

- **Operator.** The MCC-MNC code is the one key shared by every file. It is `operateur` in the coverage maps, `code_op` in the sites, and the column names `20801` (Orange), `20810` (SFR), `20815` (Free Mobile) and `20820` (Bouygues Telecom) in the New Deal files. The names differ between files: the sites file says `Orange`, the coverage `operateur_nom` says `Orange France`, and the QoS files say `Orange`, `Free` and `Bouygues`. Join on the code, not the name. The QoS files carry `mcc_start` and `mnc_start` as text, so build the code with `mcc_start || mnc_start`.
- **Place.** `insee_com` and `insee_dep` are INSEE codes kept as text (`01`, `2A`, `971`). In the coverage maps, `dept` is the department code.
- **Space.** The coverage maps are in each territory's own projected CRS. To test a WGS 84 point against them, transform the point, not the polygons:

```sql
INSTALL spatial; LOAD spatial; SET geometry_always_xy = true;
-- Which operators' 4G reaches the centre of Mende (Lozère), and at what level?
WITH p AS (SELECT ST_Transform(ST_Point(3.4997, 44.5181), 'EPSG:4326', 'EPSG:2154') AS g)
SELECT c.operateur_nom, c.niveau
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/coverage-4g-data/metropole/metropole.parquet') c, p
WHERE c.dept = '48' AND ST_Intersects(c.geometry, p.g)
ORDER BY 1;
```

## The question the issue asked: 5G sites by operator

```sql
SELECT nom_op, count(*) AS sites_5g
FROM read_parquet('https://data.source.coop/portolan-mirrors/arcep-mon-reseau-mobile/mobile-sites/mobile-sites.parquet')
WHERE site_5g = 1
GROUP BY nom_op
ORDER BY sites_5g DESC;
```

ARCEP's own count table (`sites-5g-counts.parquet` in `mobile-sites`) gives the same totals for the same quarter, bar one Orange site.

## Quirks that change answers

- A site shared between operators is one row per operator. Each row has its own `id_station_anfr`.
- Coverage levels (`niveau`: TBC, BC, CL) exist for 2G and 2G3G voice and for metropolitan 4G. The 3G data maps, the overseas 4G maps and the 5G maps leave `niveau` NULL.
- A coverage feature covers one operator. Overlapping features of different operators are normal. Do not union them across operators.
- In the coverage maps, operator code 64740 (the 2026 T2 Zeop 5G map) and 34003 (UTS) are as ARCEP wrote them. ARCEP's coverage table lists Zeop as 64704 and UTS as 34012.
- The QoS files hold every protocol in one table. A column a protocol does not use is NULL (ARCEP: "Lorsqu'une mesure n'est pas concernée par un champ, la valeur est à Null"). Filter on `protocole` before you aggregate.
- Dates are text in ARCEP's formats: `DD/MM/YYYY` in the measurement and New Deal files, `YYYY-MM-DD` in the sites and coverage files. Parse them with `strptime`.
- Each collection's `arcep:sources` (collection or item) lists the ARCEP files it was built from, with size, MD5 ETag and last-modified time.

## Rebuild

See the [source repository](https://github.com/portolan-mirrors/arcep-mon-reseau-mobile). `tools/sync.py` checks ARCEP's files every day and rebuilds only the collections whose files changed.
