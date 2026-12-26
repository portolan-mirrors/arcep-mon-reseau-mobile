#!/usr/bin/env python3
"""Layout, item-mirror and style gates for every collection.

1. The root links exactly the collections in tools/spec.py.
2. A point collection is one file: a collection-level `data` asset and no
   items, which exempts it from the items.parquet rule. Its row count is the
   one the build report measured.
3. A coverage collection has one item per territory the build report lists,
   each with one `data` asset and the measured row count, and an
   `items.parquet` collection-mirror asset (PORTO-FMT-040/041). With
   QUERY_DATA_DIR set, that file is read and must index exactly the items.
4. Every column has a description. Every collection has one PMTiles asset
   with role visual and the same href as its one `pmtiles` link, exactly one
   default style, and a thumbnail.
5. The style assets are exactly the styles tools/styles.py makes. For each
   `match` a style colours by, every label is a value the build measured in
   that column. A style that is not filtered colours every measured value.
6. Each style's vector source is the collection's own PMTiles, and its
   attribution is the collection's.
7. No file under catalog/ holds the template's TODO(setup) placeholder.

    python3 tests/test_layout.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import spec  # noqa: E402
from styles import coverage_styles, point_styles  # noqa: E402

CAT = ROOT / "catalog"
failures: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)
    print(f"FAIL  {msg}")


def gets(node) -> set[str]:
    """Every column a style expression reads with ["get", column]."""
    out: set[str] = set()
    if isinstance(node, list):
        if len(node) == 2 and node[0] == "get" and isinstance(node[1], str):
            out.add(node[1])
        for x in node:
            out |= gets(x)
    elif isinstance(node, dict):
        for x in node.values():
            out |= gets(x)
    return out


def match_labels(layer: dict, column: str) -> list:
    out = []

    def walk(expr):
        if isinstance(expr, list):
            if len(expr) > 2 and expr[0] == "match" and expr[1] == ["get", column]:
                for lab in expr[2:-1][0::2]:
                    out.extend(lab if isinstance(lab, list) else [lab])
            for x in expr:
                walk(x)
    walk(list(layer.get("paint", {}).values()))
    return out


for f in sorted(CAT.rglob("*")):
    if f.is_file() and f.suffix in (".md", ".json") and "TODO(setup)" in f.read_text():
        fail(f"{f.relative_to(ROOT)}: still holds a TODO(setup) placeholder")

root = json.loads((CAT / "catalog.json").read_text())
children = sorted(lk["href"] for lk in root["links"] if lk["rel"] == "child")
if children != sorted(f"./{c}/collection.json" for c in spec.COLLECTION_IDS):
    fail(f"root child links {children} are not the collections in tools/spec.py")

data_dir = os.environ.get("QUERY_DATA_DIR")

for cid in spec.COLLECTION_IDS:
    path = CAT / cid / "collection.json"
    if not path.exists():
        fail(f"{cid}: no collection.json")
        continue
    coll = json.loads(path.read_text())
    rep = json.loads((ROOT / "tools" / "reports" / f"{cid}.json").read_text())
    assets = coll["assets"]
    items = [lk for lk in coll["links"] if lk["rel"] == "item"]
    data = [k for k, a in assets.items() if "data" in a.get("roles", [])]
    for c in coll.get("table:columns", []):
        if not c.get("description"):
            fail(f"{cid}: column {c['name']} has no description")

    if rep["kind"] == "points":
        want = ["data", "sites-5g-counts"] if "counts_5g" in rep else ["data"]
        if items or sorted(data) != want:
            fail(f"{cid}: a single-file collection needs collection-level data assets {want} "
                 f"and no items; has items={len(items)} data={data}")
        if coll.get("table:row_count") != rep["rows"] or \
                assets["data"].get("table:row_count") != rep["rows"]:
            fail(f"{cid}: table:row_count does not match the build report")
        profiles = rep["profiles"]
    else:
        mirror = [a for a in assets.values() if "collection-mirror" in a.get("roles", [])
                  and a["href"] == "./items.parquet"]
        if len(mirror) != 1:
            fail(f"{cid}: has {len(items)} items but no items.parquet collection-mirror asset")
        if data:
            fail(f"{cid}: data assets belong on the items, not the collection: {data}")
        names = sorted(lk["href"].split("/")[1] for lk in items)
        if names != sorted(rep["items"]):
            fail(f"{cid}: items {names} are not the build report's {sorted(rep['items'])}")
        profiles: dict = {}
        for name in names:
            item = json.loads((CAT / cid / name / f"{name}.json").read_text())
            props = item["properties"]
            irep = rep["items"][name]
            if props.get("table:row_count") != irep["rows"]:
                fail(f"{cid}/{name}: table:row_count does not match the build report")
            if props.get("proj:code") != f"EPSG:{irep['epsg']}":
                fail(f"{cid}/{name}: proj:code {props.get('proj:code')}, built EPSG:{irep['epsg']}")
            for c in props.get("table:columns", []):
                if not c.get("description"):
                    fail(f"{cid}/{name}: column {c['name']} has no description")
            if list(item["assets"]) != ["data"]:
                fail(f"{cid}/{name}: item assets {list(item['assets'])}, expected data")
            if item["assets"]["data"]["file:checksum"] != irep["file"]["checksum"]:
                fail(f"{cid}/{name}: data checksum is not the built file's")
            for col, prof in irep["profiles"].items():
                profiles.setdefault(col, []).extend(prof)
        if data_dir and mirror:
            import duckdb
            ip = Path(data_dir) / cid / "items.parquet"
            try:
                rel = duckdb.sql(f"SELECT * FROM read_parquet('{ip}')")
                cols = rel.columns
                ids = sorted(r[0] for r in duckdb.sql(
                    f"SELECT id FROM read_parquet('{ip}')").fetchall())
            except duckdb.Error as exc:
                fail(f"{cid}: items.parquet unreadable: {exc}")
            else:
                for col in ("stac_version", "assets", "bbox", "geometry", "id"):
                    if col not in cols:
                        fail(f"{cid}: items.parquet has no {col} column")
                if ids != names:
                    fail(f"{cid}: items.parquet rows {ids} are not the item links {names}")

    pm_links = [lk for lk in coll["links"] if lk["rel"] == "pmtiles"]
    pm_assets = [a for a in assets.values() if a.get("type") == "application/vnd.pmtiles"]
    if len(pm_links) != 1 or not pm_links[0].get("pmtiles:layers"):
        fail(f"{cid}: needs one pmtiles link with pmtiles:layers")
    if len(pm_assets) != 1 or "visual" not in pm_assets[0]["roles"] or \
            (pm_links and pm_assets[0]["href"] != pm_links[0]["href"]):
        fail(f"{cid}: needs one PMTiles visual asset matching the pmtiles link")
    pm = rep["pmtiles"]
    if not pm["minzoom"] <= pm["center_zoom"] < pm["maxzoom"]:
        fail(f"{cid}: PMTiles center_zoom {pm['center_zoom']} outside "
             f"[{pm['minzoom']}, {pm['maxzoom']})")
    defaults = [k for k, a in assets.items() if {"style", "default"} <= set(a.get("roles", []))]
    if len(defaults) != 1:
        fail(f"{cid}: {len(defaults)} default styles")
    if "thumbnail" not in assets:
        fail(f"{cid}: no thumbnail asset")

    title = coll["title"].split(" (")[0]
    built = (coverage_styles(cid, rep, title) if rep["kind"] == "coverage"
             else point_styles(cid, rep))
    styles = {k: a for k, a in assets.items() if "style" in a.get("roles", [])}
    if set(styles) != {f"style-{st['id']}" for st in built}:
        fail(f"{cid}: style assets {sorted(styles)} are not tools/styles.py's")
    for st in built:
        asset = styles.get(f"style-{st['id']}")
        if asset is None:
            continue
        if ("default" in asset["roles"]) != bool(st["default"]):
            fail(f"{cid}/{st['id']}: default role does not match tools/styles.py")
        style = json.loads((path.parent / asset["href"]).read_text())
        for name, src in style["sources"].items():
            if src["type"] == "vector" and src.get("url") != f"pmtiles://../{cid}.pmtiles":
                fail(f"{cid}/{st['id']}: source {name} is {src.get('url')}")
            if src.get("attribution") != coll["attribution"]:
                fail(f"{cid}/{st['id']}: source {name} attribution is not the collection's")
        drawn = [lay for lay in style["layers"] if lay.get("source") == cid]
        if not drawn:
            fail(f"{cid}/{st['id']}: draws no layer from the collection's PMTiles")
        # Every attribute a filter or paint reads must be in the tiles the
        # report describes, or the style draws nothing.
        tile_fields = set((rep["pmtiles"].get("fields") or {}).get(
            rep["pmtiles"]["layers"][0], rep["pmtiles"].get("attributes") or []))
        for col in sorted({c for lay in drawn for c in gets(lay)} - tile_fields):
            fail(f"{cid}/{st['id']}: reads {col!r}, which the PMTiles do not carry")
        for column, labels in st["checks"]:
            prof = profiles.get(column)
            if prof is None:
                fail(f"{cid}/{st['id']}: the build did not profile {column}")
                continue
            present = {v for v, _n in prof if v is not None}
            used = {lb for lay in drawn for lb in match_labels(lay, column)}
            if used != set(labels):
                fail(f"{cid}/{st['id']}: colours {column} by {sorted(used, key=str)}, "
                     "not the checked list")
            for lb in sorted(set(labels) - present, key=str):
                fail(f"{cid}/{st['id']}: colours {lb!r}, which {column} does not have")
            if not any("filter" in lay for lay in drawn) and st.get("exhaustive", True):
                for lb in sorted(present - set(labels), key=str):
                    fail(f"{cid}/{st['id']}: measured {column} value {lb!r} has no colour")
    print(f"ok    {cid}")

if failures:
    raise SystemExit(1)
print("layout, item-mirror and style gates passed")
