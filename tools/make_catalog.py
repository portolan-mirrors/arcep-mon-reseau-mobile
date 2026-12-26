#!/usr/bin/env python3
"""Write the STAC metadata, styles and READMEs under catalog/.

    python3 tools/make_catalog.py [--data-dir ../arcep-mon-reseau-mobile-work/publish]

Inputs, all in git: tools/reports/*.json (what tools/build.py measured),
tools/spec.py, tools/columns.py (ARCEP's column definitions), tools/texts.py
(prose) and tools/styles.py.

With --data-dir it also writes each coverage collection's items.parquet
(stac-geoparquet, from the item JSON) into the data dir, so
tools/upload_data.py uploads it.

Generated, never hand-edited: catalog.json, every collection.json and item
JSON, styles/*.json and every README.md. The AGENTS.md files are hand-written;
this script never touches them. A second run with the same reports changes
nothing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import columns  # noqa: E402
import spec  # noqa: E402
from styles import coverage_styles, lower_first, point_styles  # noqa: E402
from texts import (CODE_NOTES, DATAGOUV, MRM, OVERSEAS_4G_LEVELS_NOTE, ROAMING_NOTE,  # noqa: E402
                   TEXTS)

CAT = ROOT / "catalog"
REPORTS = ROOT / "tools" / "reports"
SLUG = "arcep-mon-reseau-mobile"
PUBLIC = f"https://data.source.coop/portolan-mirrors/{SLUG}"
HOSTING = f"https://source.coop/portolan-mirrors/{SLUG}"
REPO = f"https://github.com/portolan-mirrors/{SLUG}"
BROWSER = "https://browser.portolan-sdi.org/#/external/"
CONTACT = "nissim@radiant.earth"
SCHEMA = "https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json"
FILE_EXT = "https://stac-extensions.github.io/file/v2.1.0/schema.json"
TABLE_EXT = "https://stac-extensions.github.io/table/v1.2.0/schema.json"
PROJ_EXT = "https://stac-extensions.github.io/projection/v2.0.0/schema.json"
WEBMAP_EXT = "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json"
LICENCE_URL = "https://www.etalab.gouv.fr/wp-content/uploads/2014/05/Licence_Ouverte.pdf"
LICENCE_TITLE = "Licence Ouverte / Open Licence (Etalab, version 1.0)"
ARCEP = "https://www.arcep.fr/"
ARCEP_DATA = "https://data.arcep.fr/mobile/"
ROOT_TITLE = "ARCEP Mon réseau mobile: France mobile coverage, sites and measurements"
ATTRIBUTION_FMT = "Arcep, Mon réseau mobile ({date})"
LICENCE_QUOTE = ("Mentionner la paternité de « l'Information » : sa source (a minima le nom du "
                 "« Producteur ») et la date de sa dernière mise à jour.")

PROVIDERS = [
    {"name": "Arcep (Autorité de régulation des communications électroniques, des postes et "
             "de la distribution de la presse)",
     "description": "France's telecoms regulator. Collects the coverage maps and site lists "
                    "from the operators, runs the quality of service campaigns, and publishes "
                    "them as \"Mon réseau mobile\" on data.gouv.fr.",
     "roles": ["producer", "licensor"],
     "url": ARCEP},
    {"name": "Portolan Mirrors",
     "description": "Converts ARCEP's CSV and GeoPackage files to GeoParquet and PMTiles, "
                    "writes the documentation and map styles, and hosts the mirror on Source "
                    "Cooperative. Values are copied unchanged; see the processing notes.",
     "roles": ["processor", "host"],
     "url": REPO,
     "email": CONTACT},
]

TYPE_MAP = {"VARCHAR": "string", "BIGINT": "int64", "INTEGER": "int32", "DOUBLE": "float64",
            "BOOLEAN": "boolean", "DATE": "date"}


# ------------------------------------------------------------------ helpers

def browser(url: str) -> str:
    return BROWSER + url.removeprefix("https://")


def nav_links(json_url: str, title: str) -> list[dict]:
    return [
        {"rel": "alternate", "href": browser(json_url), "type": "text/html",
         "title": f"{title} in the Portolan data browser"},
        {"rel": "vcs", "href": REPO, "type": "text/html", "title": "Source repository"},
        {"rel": "issues", "href": REPO + "/issues", "type": "text/html", "title": "Issue tracker"},
        {"rel": "about", "href": HOSTING, "type": "text/html",
         "title": "Hosting page on Source Cooperative"},
    ]


def nav_line(json_url: str) -> str:
    return (f"[Open in data browser]({browser(json_url)}) · [Source repository]({REPO}) · "
            f"[Report a problem]({REPO}/issues) · [Hosting page]({HOSTING})")


def multihash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def finfo(path: Path) -> dict:
    return {"file:size": path.stat().st_size, "file:checksum": multihash(path)}


def rinfo(entry: dict) -> dict:
    return {"file:size": entry["size"], "file:checksum": entry["checksum"]}


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def col_type(t: str) -> str:
    if t.startswith("GEOMETRY"):
        return "geometry"
    return TYPE_MAP.get(t, t.lower())


def quarter_end(vintage: str) -> str:
    """'2026_T3' -> '2026-09-30T00:00:00Z'; '2026' -> None."""
    if "_T" not in vintage:
        return None
    y, q = vintage.split("_T")
    return f"{y}-{('03-31', '06-30', '09-30', '12-31')[int(q) - 1]}T00:00:00Z"


def union_bbox(boxes: list[list[float]]) -> list[float]:
    return [min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes)]


def bbox_polygon(b: list[float]) -> dict:
    w, s, e, n = b
    return {"type": "Polygon", "coordinates": [[[w, s], [e, s], [e, n], [w, n], [w, s]]]}


def sources_prop(sources: list[dict]) -> list[dict]:
    """The upstream files, as an `arcep:sources` property: where to get each and its listing."""
    return [{"url": s["page_url"], "key": s["key"], "vintage": s["vintage"], "size": s["size"],
             "etag": s["etag"], "last_modified": s["last_modified"]} for s in sources]


def table_columns(cid: str, cols: list[dict], epsg: int | None = None) -> list[dict]:
    return [{"name": c["name"], "type": col_type(c["type"]),
             "description": columns.describe(cid, c["name"], epsg)} for c in cols]


def theme_url(sources: list[dict]) -> str:
    """The data.arcep.fr folder of the newest vintage the collection reads."""
    s = max(sources, key=lambda s: s["vintage"])
    parts = s["key"].split("/")
    return ARCEP_DATA + parts[1] + "/" + parts[2] + "/"


def data_dates(rep: dict) -> tuple[str, str, list[str]]:
    """(start, end, vintages) of what the collection describes."""
    if rep["kind"] == "coverage":
        srcs = [s for it in rep["items"].values() for s in it["sources"]]
    else:
        srcs = rep["sources"]
    vintages = sorted({s["vintage"] for s in srcs})
    if rep.get("date_range") and rep["date_range"][0]:
        return rep["date_range"][0] + "T00:00:00Z", rep["date_range"][1] + "T23:59:59Z", vintages
    ends = [quarter_end(v) for v in vintages if quarter_end(v)]
    return min(ends), max(ends), vintages


# ------------------------------------------------------------------ items.parquet

def write_items_parquet(item_paths: list[Path], out: Path) -> None:
    """stac-geoparquet from the item JSON, one row per item, sorted by id."""
    import duckdb
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; SET threads = 1")
    files = [str(p) for p in sorted(item_paths)]
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.parquet")
    con.execute(f"""
        COPY (
          SELECT type, stac_version, stac_extensions, id,
                 ST_GeomFromGeoJSON(to_json(geometry)) AS geometry,
                 {{'xmin': bbox[1], 'ymin': bbox[2], 'xmax': bbox[3], 'ymax': bbox[4]}} AS bbox,
                 collection, links, assets, properties.*
          FROM read_json(?, format = 'auto', union_by_name = true, maximum_object_size = 67108864)
          ORDER BY id
        ) TO '{tmp}' (FORMAT parquet, COMPRESSION zstd)""", [files])
    tmp.replace(out)


# ------------------------------------------------------------------ collections

def style_assets(cid: str, cdir: Path, styles: list[dict], attrib: str) -> dict:
    # A style no longer generated (an operator whose map ARCEP withdrew) is
    # removed, so it is neither committed nor published.
    keep = {st["id"] for st in styles}
    for f in sorted((cdir / "styles").glob("*.json")):
        if f.stem not in keep:
            f.unlink()
            print(f"removed stale style {cid}/{f.name}")
    out = {}
    for st in styles:
        spath = cdir / "styles" / f"{st['id']}.json"
        obj = st["json"]
        for src in obj["sources"].values():
            src["attribution"] = attrib
        dump(spath, obj)
        out[f"style-{st['id']}"] = {
            "href": f"./styles/{st['id']}.json",
            "type": "application/vnd.mapbox.style+json",
            "title": st["title"],
            "description": obj["metadata"]["portolan:description"],
            "roles": ["style", "default"] if st["default"] else ["style"],
            **finfo(spath),
        }
    return out


def processing_notes(cid: str, rep: dict) -> str:
    n = []
    if rep["kind"] == "coverage":
        n.append("Listed ARCEP's public object store (the target of data.arcep.fr's redirects) "
                 "and took the newest vintage of each coverage map; 2G, 2G3G and 3G maps are "
                 "published in T2 and T4, 4G maps every quarter. Each `.gpkg.7z` was checked "
                 "against the listing's size and ETag (the MD5 for a single-part upload; a multipart upload's ETag, ending in `-N`, is not a file MD5, so those files were checked by size only) and unpacked with 7-Zip.")
        n.append("Every territory's maps (one per operator) were read with DuckDB `ST_Read` "
                 "into one GeoParquet per territory in ARCEP's CRS for that territory (EPSG "
                 "code checked against the GeoPackage SRID), one row per source feature, with "
                 "two derived columns, `operateur_nom` and `niveau_libelle`, and "
                 "`source_file`. Empty strings are NULL; no other value changes. Hilbert-sorted "
                 "GeoParquet 1.1 with a bbox covering column, written by gpio 1.8.0 without "
                 "geometry repair.")
        tp = rep["pmtiles"]["tippecanoe"]
        n.append("PMTiles: tippecanoe 2.82.0 over every item, reprojected to WGS 84, one "
                 "layer `coverage` with the attributes listed on the asset, in two passes "
                 "joined with tile-join: zooms 0-8 from the polygon parts of at least "
                 f"{tp['low_min_area_m2'] / 1e6:g} km², simplified to {tp['low_simplify_m']} m "
                 f"(`{' '.join(tp['low'])}`), and zooms 9-10 from every part without that "
                 f"pre-simplification (`{' '.join(tp['high'])}`; tippecanoe still "
                 "simplifies within each tile and may merge sub-pixel parts at zoom 9). "
                 "Smaller parts appear from zoom 9; beyond zoom 10 the map overzooms, and "
                 "the GeoParquet has full detail.")
    else:
        n.append("Listed ARCEP's public object store (the target of data.arcep.fr's redirects) "
                 "and took every file of the newest vintage folder, checked "
                 "against the listing's size and ETag (the MD5 for a single-part upload; a multipart upload's ETag, ending in `-N`, is not a file MD5, so those files were checked by size only).")
        n.append("DuckDB read every column as text; a column whose every value is a number "
                 "(point or comma decimal separator) with no leading zero became BIGINT or "
                 "DOUBLE, and code columns (INSEE, MCC/MNC, identifiers, dates) stayed text. "
                 "Text is trimmed and an empty string or `NA` is NULL.")
        if rep.get("empty_columns_dropped"):
            n.append(f"{len(rep['empty_columns_dropped'])} columns with no value in any row "
                     "were dropped: " + ", ".join(f"`{c}`" for c in rep["empty_columns_dropped"])
                     + ".")
        x, y = rep["geometry_from"]
        n.append(f"Point geometry from `{x}` and `{y}` (EPSG:{rep['epsg']}); a row with "
                 "missing or implausible coordinates keeps a NULL geometry. Row counts are "
                 "checked against the source.")
        if rep.get("duplicates_skipped"):
            n.append("Skipped as byte-identical to a file already read: " +
                     ", ".join(f"`{d['key'].rsplit('/', 1)[1]}` (same MD5 as "
                               f"`{d['same_as'].rsplit('/', 1)[1]}`)"
                               for d in rep["duplicates_skipped"]) + ".")
        n.append("Hilbert-sorted GeoParquet 1.1 with a bbox covering column (gpio 1.8.0). "
                 "PMTiles: tippecanoe 2.82.0 (`-Z0 " + " ".join(rep["pmtiles"]["tippecanoe"]) +
                 "`).")
    if cid == "crowdsourcing-measurements":
        n.append("The Ookla file of the same vintage is excluded: its terms forbid "
                 "redistribution.")
    return " ".join(n)


def _measured_any(profile: list) -> bool:
    return any(v is not None for v, _n in profile)


def known_issues(cid: str, rep: dict | None = None) -> list[str]:
    t = TEXTS[cid]
    out = [f"ARCEP: \"{q}\" ([source]({u}))" for q, u in t["limitations"]] + t["mirror_notes"]
    if rep and rep.get("kind") == "coverage":
        codes = {v for it in rep["items"].values() for v, _n in it["profiles"]["operateur"]}
        # Each note names its code, so no lead-in is needed.
        out += [note for code, note in CODE_NOTES.items() if code in codes]
        roam = []
        for item, it in sorted(rep["items"].items()):
            com = dict(map(tuple, it["profiles"].get("operateur_commercial") or []))
            infra = dict(map(tuple, it["profiles"].get("operateur_infra") or []))
            # Only where every infra value is also a commercial code: the
            # 2026 T2 Zeop 5G map gives operateur_infra 64740, not a short code.
            if set(infra) <= set(com):
                roam += [f"{k} in {item}" for k, n in sorted(com.items())
                         if n > infra.get(k, 0)]
        if roam:
            out.append(ROAMING_NOTE.format(which=", ".join(roam)))
        overseas = [it for i, it in rep["items"].items() if i != "metropole"]
        if cid == "coverage-4g-data" and overseas and all(
                _measured_any(it["profiles"]["niveau"]) for it in overseas):
            out.append(OVERSEAS_4G_LEVELS_NOTE)
    gone = (rep or {}).get("withdrawn") or []
    if gone:
        out.append("Left out because ARCEP no longer refreshes them (other operators in the "
                   "same territory have newer maps): " +
                   ", ".join(f"[`{w['key'].rsplit('/', 1)[1]}`]({w['page_url']})" for w in gone) +
                   ". Each is the operator's last map of this kind; it stays on data.arcep.fr.")
    return out


def thumbnail_asset(cid: str, cdir: Path, title: str) -> dict:
    if not (cdir / "thumbnail.png").exists():
        return {}
    where = "metropolitan France"
    return {"thumbnail": {
        "href": "./thumbnail.png", "type": "image/png",
        "title": f"{title}: default style over a light basemap",
        "description": f"Render of the default style over {where}, 3:2.",
        "roles": ["thumbnail"], **finfo(cdir / "thumbnail.png")}}


def pmtiles_asset(cid: str, pm: dict, attrs: list[str], title: str) -> dict:
    return {
        "href": f"./{cid}.pmtiles",
        "type": "application/vnd.pmtiles",
        "title": f"{title}, PMTiles (zoom {pm['minzoom']}-{pm['maxzoom']})",
        "description": ("Vector tiles for the styles, in Web Mercator. Layer `" + pm["layers"][0] +
                        "` with " + ", ".join(f"`{a}`" for a in attrs) +
                        ". Query the GeoParquet for every column."),
        "roles": ["visual"],
        **rinfo(pm),
        "pmtiles:layers": pm["layers"],
    }


def base_links(cid: str, url: str, title: str, rep: dict) -> list[dict]:
    srcs = ([s for it in rep["items"].values() for s in it["sources"]]
            if rep["kind"] == "coverage" else rep["sources"])
    return [
        {"rel": "root", "href": "../catalog.json", "type": "application/json", "title": ROOT_TITLE},
        {"rel": "parent", "href": "../catalog.json", "type": "application/json", "title": ROOT_TITLE},
        {"rel": "self", "href": url, "type": "application/json", "title": title},
        {"rel": "describedby", "href": "./README.md", "type": "text/markdown",
         "title": "Collection README"},
        {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown",
         "title": "Collection agent guide"},
        {"rel": "via", "href": DATAGOUV, "type": "text/html",
         "title": "Mon Réseau Mobile on data.gouv.fr (original source)"},
        {"rel": "via", "href": theme_url(srcs), "type": "text/html",
         "title": "ARCEP's folder for this vintage on data.arcep.fr"},
        {"rel": "describedby", "href": columns.DOCS[doc_key(cid)], "type": "text/markdown",
         "title": "ARCEP's documentation for this dataset (French)"},
        {"rel": "license", "href": LICENCE_URL, "type": "application/pdf", "title": LICENCE_TITLE},
    ]


def doc_key(cid: str) -> str:
    if cid.startswith("coverage-"):
        return "COUV"
    return {"mobile-sites": "SITES", "qos-measurements": "QOS",
            "crowdsourcing-measurements": "CROWD", "targeted-coverage-zones": "DCC",
            "targeted-coverage-sites": "DCC", "fixed-4g-sites": "4GF"}[cid]


def build_points_collection(cid: str, rep: dict) -> dict:
    t = TEXTS[cid]
    cdir = CAT / cid
    url = f"{PUBLIC}/{cid}/collection.json"
    title = t["title"]
    start, end, vintages = data_dates(rep)
    attrib = ATTRIBUTION_FMT.format(date=", ".join(vintages))
    assets = {"data": {
        "href": f"./{cid}.parquet",
        "type": "application/vnd.apache.parquet",
        "title": f"{title.split(' (')[0]}, GeoParquet (every column)",
        "description": f"Every row ARCEP publishes for vintage {', '.join(vintages)}, "
                       "Hilbert-sorted, with a bbox covering column.",
        "roles": ["data"],
        **rinfo(rep["file"]),
        "table:primary_geometry": "geometry",
        "table:row_count": rep["rows"],
        "proj:code": "OGC:CRS84" if rep["epsg"] == 4326 else f"EPSG:{rep['epsg']}",
    }}
    if "counts_5g" in rep:
        c = rep["counts_5g"]
        assets["sites-5g-counts"] = {
            "href": "./sites-5g-counts.parquet",
            "type": "application/vnd.apache.parquet",
            "title": "5G site counts by operator over time (historique comptage), Parquet",
            "description": (f"ARCEP's `{c['source']['key'].rsplit('/', 1)[1]}`, no geometry: the "
                            "number of 5G sites per operator, band and geographic level, at month "
                            f"ends then quarter ends from {c['date_range'][0]} to "
                            f"{c['date_range'][1]}."),
            "roles": ["data"],
            **rinfo(c["file"]),
            "table:row_count": c["rows"],
            "table:columns": table_columns("sites-5g-counts", c["columns"]),
        }
    pm_attrs = rep["pmtiles"]["attributes"]
    assets["pmtiles"] = pmtiles_asset(cid, rep["pmtiles"], pm_attrs, title.split(" (")[0])
    styles = point_styles(cid, rep)
    assets.update(style_assets(cid, cdir, styles, attrib))
    assets.update(thumbnail_asset(cid, cdir, title.split(" (")[0]))
    links = base_links(cid, url, title, rep)
    links.append({"rel": "pmtiles", "href": f"./{cid}.pmtiles", "type": "application/vnd.pmtiles",
                  "title": assets["pmtiles"]["title"], "pmtiles:layers": rep["pmtiles"]["layers"]})
    links += nav_links(url, title)
    coll = {
        "type": "Collection",
        "stac_version": "1.1.0",
        "stac_extensions": [SCHEMA, FILE_EXT, TABLE_EXT, PROJ_EXT, WEBMAP_EXT],
        "id": cid,
        "title": title,
        "description": description(cid, rep, vintages),
        "license": "other",
        "keywords": ["ARCEP", "Mon réseau mobile", "France", "mobile networks", *t["keywords"]],
        "providers": PROVIDERS,
        "attribution": attrib,
        "extent": {"spatial": {"bbox": [rep["bbox"]]}, "temporal": {"interval": [[start, end]]}},
        "updated": rep["built"],
        "arcep:vintages": vintages,
        "arcep:sources": sources_prop(rep["sources"]),
        "assets": assets,
        "links": links,
        "table:row_count": rep["rows"],
        "table:columns": table_columns(cid, rep["columns"], rep["epsg"]),
    }
    dump(cdir / "collection.json", coll)
    write_text(cdir / "README.md", points_readme(cid, coll, rep, styles))
    return coll


def build_coverage_collection(cid: str, rep: dict, data_dir: Path | None) -> dict:
    t = TEXTS[cid]
    cdir = CAT / cid
    url = f"{PUBLIC}/{cid}/collection.json"
    title = t["title"]
    start, end, vintages = data_dates(rep)
    attrib = ATTRIBUTION_FMT.format(date=", ".join(vintages))
    item_links, item_paths = [], []
    for iid, it in sorted(rep["items"].items()):
        ipath = cdir / iid / f"{iid}.json"
        ivint = sorted({s["vintage"] for s in it["sources"]})
        dt = quarter_end(ivint[-1])
        ops = [v for v, _n in it["profiles"]["operateur_nom"] if v is not None]
        item = {
            "type": "Feature",
            "stac_version": "1.1.0",
            "stac_extensions": [FILE_EXT, TABLE_EXT, PROJ_EXT],
            "id": iid,
            "collection": cid,
            "geometry": bbox_polygon(it["bbox"]),
            "bbox": it["bbox"],
            "properties": {
                "title": f"{t['title'].split(' (')[0]}: {it['territory_name']}",
                "description": (f"ARCEP's {', '.join(ivint)} {lower_first(t['title'].split(' (')[0])} "
                                f"maps for {it['territory_name']}, {len(it['sources'])} "
                                f"operator map{'s' if len(it['sources']) != 1 else ''} "
                                f"({', '.join(ops)}), in EPSG:{it['epsg']}."),
                "datetime": dt,
                "arcep:territory": it["territory"],
                "arcep:vintages": ivint,
                "arcep:sources": sources_prop(it["sources"]),
                "proj:code": f"EPSG:{it['epsg']}",
                "proj:bbox": it["bbox_native"],
                "table:primary_geometry": "geometry",
                "table:row_count": it["rows"],
                "table:columns": table_columns(cid, it["columns"]),
            },
            "assets": {"data": {
                "href": f"./{iid}.parquet",
                "type": "application/vnd.apache.parquet",
                "title": f"{it['territory_name']}, GeoParquet (EPSG:{it['epsg']})",
                "description": "Every feature of the territory's operator maps, one row per "
                               "operator, level and department, Hilbert-sorted, with a bbox "
                               "covering column.",
                "roles": ["data"],
                **rinfo(it["file"]),
                "table:row_count": it["rows"],
            }},
            "links": [
                {"rel": "root", "href": "../../catalog.json", "type": "application/json"},
                {"rel": "parent", "href": "../collection.json", "type": "application/json"},
                {"rel": "collection", "href": "../collection.json", "type": "application/json"},
                {"rel": "self", "href": f"{PUBLIC}/{cid}/{iid}/{iid}.json",
                 "type": "application/geo+json"},
            ],
        }
        dump(ipath, item)
        item_paths.append(ipath)
        item_links.append({"rel": "item", "href": f"./{iid}/{iid}.json",
                           "type": "application/geo+json", "title": it["territory_name"]})
    # An item ARCEP no longer publishes (a territory's map withdrawn) loses
    # its JSON here, so it never stays in git or in the bucket's listing.
    for d in sorted(p for p in cdir.iterdir() if p.is_dir() and p.name not in rep["items"]):
        if (d / f"{d.name}.json").exists():
            (d / f"{d.name}.json").unlink()
            print(f"removed withdrawn item {cid}/{d.name}")
            if not any(d.iterdir()):
                d.rmdir()
    assets: dict = {}
    if data_dir is not None:
        ip = data_dir / cid / "items.parquet"
        write_items_parquet(item_paths, ip)
        info = finfo(ip)
    else:
        old = json.loads((cdir / "collection.json").read_text())["assets"]["items"]
        info = {k: old[k] for k in ("file:size", "file:checksum")}
    assets["items"] = {
        "href": "./items.parquet",
        "type": "application/vnd.apache.parquet",
        "title": "Item index (stac-geoparquet), one row per territory",
        "description": "A derived copy of the item JSON, for querying the item list with DuckDB; "
                       "the item JSON is normative.",
        "roles": ["collection-mirror"],
        **info,
    }
    assets["pmtiles"] = pmtiles_asset(cid, rep["pmtiles"],
                                      [f for f in rep["pmtiles"]["fields"]["coverage"]],
                                      t["title"].split(" (")[0])
    assets["pmtiles"]["roles"] = ["visual", "overview"]
    assets["pmtiles"]["description"] += (" It holds every territory, so it is also the "
                                         "collection's overview.")
    styles = coverage_styles(cid, rep, t["title"].split(" (")[0])
    assets.update(style_assets(cid, cdir, styles, attrib))
    assets.update(thumbnail_asset(cid, cdir, t["title"].split(" (")[0]))
    links = base_links(cid, url, title, rep)
    links.append({"rel": "pmtiles", "href": f"./{cid}.pmtiles", "type": "application/vnd.pmtiles",
                  "title": assets["pmtiles"]["title"], "pmtiles:layers": rep["pmtiles"]["layers"]})
    links += item_links + nav_links(url, title)
    boxes = [it["bbox"] for it in rep["items"].values()]
    first = next(iter(rep["items"].values()))
    coll = {
        "type": "Collection",
        "stac_version": "1.1.0",
        "stac_extensions": [SCHEMA, FILE_EXT, TABLE_EXT, PROJ_EXT, WEBMAP_EXT],
        "id": cid,
        "title": title,
        "description": description(cid, rep, vintages),
        "license": "other",
        "keywords": ["ARCEP", "Mon réseau mobile", "France", "mobile networks", *t["keywords"]],
        "providers": PROVIDERS,
        "attribution": attrib,
        "extent": {"spatial": {"bbox": [union_bbox(boxes), *boxes]},
                   "temporal": {"interval": [[start, end]]}},
        "updated": rep["built"],
        "arcep:vintages": vintages,
        "item_assets": {"data": {"type": "application/vnd.apache.parquet", "roles": ["data"],
                                 "title": "Territory GeoParquet"}},
        "assets": assets,
        "links": links,
        "table:columns": table_columns(cid, first["columns"]),
    }
    dump(cdir / "collection.json", coll)
    write_text(cdir / "README.md", coverage_readme(cid, coll, rep, styles))
    return coll


def description(cid: str, rep: dict, vintages: list[str]) -> str:
    t = TEXTS[cid]
    s = t["summary"]
    form = ("one GeoParquet item per territory, with PMTiles" if rep["kind"] == "coverage"
            else "GeoParquet with PMTiles")
    return (f"[ARCEP]({ARCEP}) Mon réseau mobile, vintage {', '.join(vintages)}: "
            f"{s[0].lower() + s[1:]} Mirrored from [data.gouv.fr]({DATAGOUV}) as {form}, "
            f"with ARCEP's column names and values, under the [{LICENCE_TITLE}]({LICENCE_URL}). "
            "Read the "
            "[agent guide](AGENTS.md) before you query.")


# ------------------------------------------------------------------ READMEs

def columns_md(cols: list[dict]) -> str:
    rows = "\n".join(f"| `{c['name']}` | {c['type']} | {c['description'].replace('|', '/')} |"
                     for c in cols)
    return "| Column | Type | Meaning |\n|---|---|---|\n" + rows


def sources_md(sources: list[dict]) -> str:
    rows = "\n".join(
        f"| [`{s['key'].rsplit('/', 1)[1]}`]({s['page_url']}) | {s['vintage']} | "
        f"{s['size'] / 1e6:,.1f} MB | {s['last_modified'][:10]} |" for s in sources)
    return "| ARCEP file | Vintage | Size | Last modified |\n|---|---|---|---|\n" + rows


def styles_md(coll: dict, styles: list[dict]) -> str:
    return "| Style | What it shows |\n|---|---|\n" + "\n".join(
        f"| `{st['id']}`{' (default)' if st['default'] else ''} | "
        f"{coll['assets']['style-' + st['id']]['description']} |" for st in styles)


def header(coll: dict, url: str) -> str:
    return (f"# {coll['title']}\n\n{nav_line(url)}\n\n"
            f"License: [{LICENCE_TITLE}]({LICENCE_URL}), as the data.gouv.fr record gives it "
            f"(`fr-lo`). The licence asks re-users to \"{LICENCE_QUOTE}\" Attribution: "
            f"**{coll['attribution']}**\n\n{coll['description']}\n")


def points_readme(cid: str, coll: dict, rep: dict, styles: list[dict]) -> str:
    t = TEXTS[cid]
    url = f"{PUBLIC}/{cid}/collection.json"
    known = "\n".join(f"- {k}" for k in known_issues(cid))
    href = f"{PUBLIC}/{cid}/{cid}.parquet"
    counts = ""
    if "counts_5g" in rep:
        counts = ("\n### 5G site counts (`sites-5g-counts.parquet`)\n\n" +
                  columns_md(coll["assets"]["sites-5g-counts"]["table:columns"]) + "\n")
    nogeom = rep["rows_without_geometry"]
    return f"""{header(coll, url)}
## What the data describes

{t['narrative']}

## Data date

Vintage **{', '.join(coll['arcep:vintages'])}**; the temporal extent is {coll['extent']['temporal']['interval'][0][0][:10]} to {coll['extent']['temporal']['interval'][0][1][:10]}. ARCEP's last publication of these files is in the table below (`arcep:sources` in [collection.json](collection.json) holds the same listing). The mirror checks ARCEP's files every day; see [How this mirror stays current]({REPO}#how-this-mirror-stays-current).

{sources_md(rep['sources'])}

## Contents

One GeoParquet file of {rep['rows']:,} rows (points in {coll['assets']['data']['proj:code']}); {nogeom:,} of them have no usable coordinates and a NULL geometry.

## Columns

{columns_md(coll['table:columns'])}
{counts}
## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS n_rows
FROM read_parquet('{href}');
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md).

## Map styles

{styles_md(coll, styles)}

## Known limitations

{known}

## Provenance

- Producer: [ARCEP]({ARCEP}), [Mon Réseau Mobile on data.gouv.fr]({DATAGOUV}) (the [Mon réseau mobile]({MRM}) map is ARCEP's own viewer).
- Processing: {processing_notes(cid, rep)}
- Host: Portolan Mirrors ({CONTACT}), built from the [source repository]({REPO}).
"""


def coverage_readme(cid: str, coll: dict, rep: dict, styles: list[dict]) -> str:
    t = TEXTS[cid]
    url = f"{PUBLIC}/{cid}/collection.json"
    known = "\n".join(f"- {k}" for k in known_issues(cid, rep))
    rows = "\n".join(
        f"| [{it['territory_name']}]({browser(f'{PUBLIC}/{cid}/{iid}/{iid}.json')}) | "
        f"EPSG:{it['epsg']} | {len(it['sources'])} | {it['rows']:,} | "
        f"`{PUBLIC}/{cid}/{iid}/{iid}.parquet` |"
        for iid, it in sorted(rep["items"].items()))
    srcs = [s for it in rep["items"].values() for s in it["sources"]]
    first = sorted(rep["items"])[0]
    return f"""{header(coll, url)}
## What the data describes

{t['narrative']}

## Data date

Vintage **{', '.join(coll['arcep:vintages'])}**: each map describes the network at the quarter end in its `date` column. Each item's `arcep:sources` lists the ARCEP archives it was built from, with their size, ETag (an MD5 unless it ends in `-N`, a multipart upload) and last-modified time. The mirror checks ARCEP's files every day; see [How this mirror stays current]({REPO}#how-this-mirror-stays-current).

{sources_md(sorted(srcs, key=lambda s: s['key']))}

## Contents

| Territory | CRS | Operator maps | Rows | GeoParquet |
|---|---|---|---|---|
{rows}

## Columns

{columns_md(coll['table:columns'])}

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT operateur_nom, count(*) AS n_features
FROM read_parquet('{PUBLIC}/{cid}/{first}/{first}.parquet')
GROUP BY ALL ORDER BY 1;
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md).

## Map styles

{styles_md(coll, styles)}

## Known limitations

{known}

## Provenance

- Producer: [ARCEP]({ARCEP}), [Mon Réseau Mobile on data.gouv.fr]({DATAGOUV}) (the [Mon réseau mobile]({MRM}) map is ARCEP's own viewer).
- Processing: {processing_notes(cid, rep)}
- Host: Portolan Mirrors ({CONTACT}), built from the [source repository]({REPO}).
"""


# ------------------------------------------------------------------ root

GROUPS = [
    ("Coverage maps", [c for c in spec.COVERAGE.values()]),
    ("Sites", ["mobile-sites"]),
    ("Measurements", ["qos-measurements", "crowdsourcing-measurements"]),
    ("New Deal mobile obligations", ["targeted-coverage-zones", "targeted-coverage-sites",
                                     "fixed-4g-sites"]),
]


def root(colls: dict[str, dict]) -> None:
    url = f"{PUBLIC}/catalog.json"
    desc = (f"Mirror of [ARCEP]({ARCEP})'s [Mon Réseau Mobile]({DATAGOUV}) open data, the "
            "official record of France's mobile networks: the operators' theoretical coverage "
            "maps per technology (2G and 2G/3G voice, 3G, 4G and 5G data), the mobile sites, "
            "ARCEP's quality of service campaign, crowdsourced "
            "measurements, and the New Deal mobile coverage obligations, for metropolitan "
            "France and the overseas territories. Converted from ARCEP's CSV and GeoPackage "
            "files to GeoParquet and PMTiles with ARCEP's column names and values, under the "
            f"[{LICENCE_TITLE}]({LICENCE_URL}). Each collection records the vintage it holds "
            "and is refreshed when ARCEP publishes a new one. Start with the "
            "[agent guide](AGENTS.md).")
    ordered = [colls[c] for _g, ids in GROUPS for c in ids if c in colls]
    links = [
        {"rel": "root", "href": "./catalog.json", "type": "application/json", "title": ROOT_TITLE},
        {"rel": "self", "href": url, "type": "application/json", "title": ROOT_TITLE},
        {"rel": "describedby", "href": "./README.md", "type": "text/markdown",
         "title": "Catalog README"},
        {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown",
         "title": "Catalog agent guide"},
        {"rel": "icon", "href": "./_assets/icon.png", "type": "image/png",
         "title": "Radio mast with coverage rings (not an ARCEP logo)"},
        {"rel": "via", "href": DATAGOUV, "type": "text/html",
         "title": "Mon Réseau Mobile on data.gouv.fr (original source)"},
        {"rel": "via", "href": ARCEP_DATA, "type": "text/html",
         "title": "ARCEP's open data folders on data.arcep.fr"},
        {"rel": "license", "href": LICENCE_URL, "type": "application/pdf", "title": LICENCE_TITLE},
        *[{"rel": "child", "href": f"./{c['id']}/collection.json", "type": "application/json",
           "title": c["title"]} for c in ordered],
        *nav_links(url, ROOT_TITLE),
    ]
    cat = {"type": "Catalog", "stac_version": "1.1.0", "stac_extensions": [SCHEMA],
           "id": SLUG, "title": ROOT_TITLE, "description": desc,
           "updated": max(c["updated"] for c in ordered), "links": links}
    dump(CAT / "catalog.json", cat)

    def size_of(c):
        if "table:row_count" in c:
            return f"{c['table:row_count']:,} rows"
        return f"{len([lk for lk in c['links'] if lk['rel'] == 'item'])} territories"
    parts = []
    for g, ids in GROUPS:
        rows = "\n".join(
            f"| [{colls[c]['title']}]({browser(PUBLIC + '/' + c + '/collection.json')}) | "
            f"{', '.join(colls[c]['arcep:vintages'])} | {size_of(colls[c])} | "
            f"[README]({c}/README.md) · [AGENTS.md]({c}/AGENTS.md) |"
            for c in ids if c in colls)
        parts.append(f"### {g}\n\n| Collection | Vintage | Size | Docs |\n|---|---|---|---|\n{rows}")
    write_text(CAT / "README.md", f"""# {ROOT_TITLE}

{nav_line(url)}

License: [{LICENCE_TITLE}]({LICENCE_URL}), the `fr-lo` licence of the data.gouv.fr record. It allows reuse, redistribution and commercial use, provided re-users "{LICENCE_QUOTE}" Attribution: **Arcep, Mon réseau mobile**, with the vintage each collection gives. The crowdsourced Ookla file is not in this mirror: ARCEP's documentation says its contents "may not be copied, redistributed, or used for commercial purposes ... without express written permission".

{desc}

ARCEP describes Mon Réseau Mobile as "la plateforme cartographique regroupant l'ensemble des données géographiques en lien avec les réseaux dits « mobiles » (2G, 3G, 4G, 5G) régulés par l'Arcep" ([data.gouv.fr]({DATAGOUV})): the mapping platform for all geographic data on the mobile networks ARCEP regulates. Its own viewer is [monreseaumobile.arcep.fr]({MRM}).

## Collections

{chr(10).join(parts)}

Operators are identified by their MCC-MNC code everywhere: `operateur` in the coverage maps, `code_op` in the sites, the `20801`... flag columns in the New Deal files. See [AGENTS.md](AGENTS.md) for the joins.

## Not mirrored

- Earlier vintages. ARCEP keeps every quarter since 2017 on [data.arcep.fr]({ARCEP_DATA}); this mirror holds the newest of each file family.
- The Ookla crowdsourcing file (licence, above), and the QoS "indicateurs globaux" spreadsheets (summary tables, not geodata).

## Provenance

- Producer: [ARCEP]({ARCEP}), through [data.gouv.fr]({DATAGOUV}) and [data.arcep.fr]({ARCEP_DATA}).
- Host: Portolan Mirrors ({CONTACT}), from the [source repository]({REPO}).
- The mirror lists ARCEP's files every day and rebuilds only the collections whose files changed; see [How this mirror stays current]({REPO}#how-this-mirror-stays-current).
""")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data-dir", type=Path, help="write items.parquet here (the publish dir)")
    a = ap.parse_args()
    missing = [c for c in spec.COLLECTION_IDS if not (REPORTS / f"{c}.json").exists()]
    if missing:
        raise SystemExit(f"no build report for {missing}; run tools/build.py")
    colls = {}
    for cid in spec.COLLECTION_IDS:
        rep = json.loads((REPORTS / f"{cid}.json").read_text())
        if rep["kind"] == "coverage":
            colls[cid] = build_coverage_collection(
                cid, rep, a.data_dir.resolve() if a.data_dir else None)
        else:
            colls[cid] = build_points_collection(cid, rep)
    root(colls)
    print(f"catalog written: {len(colls)} collections")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
