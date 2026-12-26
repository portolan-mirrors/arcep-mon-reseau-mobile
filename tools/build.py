#!/usr/bin/env python3
"""Convert the upstream ARCEP files of one or more collections.

    python3 tools/build.py --raw RAW --out PUBLISH [--collection ID ...]

RAW holds the files tools/download.py fetched (``<theme>/<vintage>/...``).
PUBLISH receives ``<collection>/...`` data files, ready for
tools/upload_data.py. Each build writes ``tools/reports/<collection>.json``:
the upstream files it read (key, size, ETag, LastModified), rows, columns,
value profiles of the styled columns, extents, and the size and sha256
multihash of every output. tools/make_catalog.py writes the STAC from these
reports alone, so a rebuild with unchanged input writes the same catalog.

Point collections (CSV): DuckDB reads every column as text, then each column
whose every value parses as a number (with a comma or a point as the decimal
separator) and has no leading zero becomes BIGINT or DOUBLE. Columns that hold
codes (INSEE codes, MCC/MNC, identifiers) stay text whatever they look like.
Point geometry comes from the coordinate columns ARCEP documents for each file.

Coverage collections (GeoPackage in 7z): one item per territory, holding every
operator's map for that territory in the territory's source CRS. Each
feature is kept as ARCEP ships it: one multipolygon per operator, level and
(in metropolitan France) department. Text attributes are trimmed and an
empty string becomes NULL; no other value changes.

Guards: every output row count equals the source row count, every coverage
operator code has a name in tools/spec.py, every GeoPackage's SRID is the one
ARCEP documents for its territory, and a
byte-identical duplicate upstream file is read once and recorded.
"""
from __future__ import annotations

import argparse
import datetime
import gzip
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import spec  # noqa: E402
import upstream  # noqa: E402

REPORTS = ROOT / "tools" / "reports"

# Columns kept as text whatever their values look like: codes and identifiers.
TEXT_COLS = re.compile(
    r"^(insee_.*|code_insee|codgeo|id_.*|num_.*|numero_.*|identifiant_.*|imei|imsi|mcc.*|mnc.*|"
    r"cell_id|lac|tac|pci|dialed_number|call_number|sms_sending_number|sms_content|trace_name|"
    r"departement|nom_.*|url|lien_arrete|terminal|operating_system_version|date.*|hour.*|"
    r"num_arrete|num_zone_arrete|id_dossier)$",
    re.I,
)

# Point geometry: (x column, y column, EPSG) per collection, from ARCEP's docs.
POINT_GEOM = {
    "mobile-sites": ("longitude", "latitude", 4326),
    "qos-measurements": ("longitude_start", "latitude_start", 4326),
    "crowdsourcing-measurements": ("longitude_start", "latitude_start", 4326),
    "targeted-coverage-zones": ("x_lambert_93", "y_lambert_93", 2154),
    "targeted-coverage-sites": ("x_lambert_93", "y_lambert_93", 2154),
    "fixed-4g-sites": ("x_lambert_93", "y_lambert_93", 2154),
}
# Coordinate columns dropped after the geometry is built from them: the
# geometry holds the same numbers. The measurement files keep theirs, since
# they also carry an end point.
DROP_AFTER_GEOM = {"mobile-sites", "targeted-coverage-zones", "targeted-coverage-sites",
                   "fixed-4g-sites"}

# Projection of the x/y columns of the sites files, per department, from
# documentation_sites.md ("Les coordonnées sont indiquées dans les systèmes de
# projection suivants").
SITES_XY_EPSG = {"971": 5490, "972": 5490, "973": 2972, "974": 2975, "976": 4471,
                 "977": 32620, "978": 32620}

# Columns profiled for the styles and docs.
PROFILE = {
    "mobile-sites": ["nom_op", "code_op", "site_5g", "site_4g", "site_3g", "site_2g", "source_file"],
    "qos-measurements": ["protocole", "operator", "situation", "techno_start", "territory",
                         "source_file"],
    "crowdsourcing-measurements": ["protocole", "operator", "techno_start", "source_file"],
    "targeted-coverage-zones": ["origine_zone", "origine_coordonnees", "num_arrete"],
    "targeted-coverage-sites": ["op_leader", "sites_mes", "origine_zone", "num_arrete"],
    "fixed-4g-sites": ["sites_mes", "20801", "20810", "num_arrete"],
}
COVERAGE_PROFILE = ["operateur", "operateur_nom", "niveau", "niveau_libelle", "techno", "usage",
                    "date", "dept", "operateur_infra", "operateur_commercial"]
COVERAGE_TILE_ATTRS = ["operateur", "operateur_nom", "operateur_commercial", "operateur_infra",
                       "niveau", "niveau_libelle", "date"]

TIPPECANOE_POINTS = ["-z12", "-r1", "--drop-densest-as-needed", "--extend-zooms-if-still-dropping"]

# PMTiles header centre: tippecanoe writes the maxzoom as the centre zoom and
# the middle of the bbox, which for France with its overseas territories is
# in the Atlantic. The browser opens at the centre, so it is set to
# metropolitan France at zoom 5.
CENTER = (2.5, 46.6, 5)
# Coverage tiles in two passes, joined with tile-join. A metropolitan map has
# 5.6 million polygon parts and 170 million vertices, and tippecanoe builds
# each low-zoom tile on one thread, so tiling it whole ran for hours. Zooms
# 0-8 come from the parts of at least 1 km2 (about 3 pixels at zoom 8),
# simplified to 200 m in the source CRS; zooms 9-10 from every part, without
# that pre-simplification (tippecanoe still simplifies each tile, and may
# merge parts smaller than a pixel at zoom 9). Beyond zoom 10 the map
# overzooms; the GeoParquet holds full detail. Neither pass may drop
# features, so both lift the tile size and feature count limits.
LOW_MIN_AREA_M2 = 1_000_000
LOW_SIMPLIFY_M = 200
TIPPECANOE_COVERAGE_LOW = ["-Z0", "-z8", "--simplification=4", "--no-tile-size-limit",
                           "--no-feature-limit"]
TIPPECANOE_COVERAGE_HIGH = ["-Z9", "-z10", "--simplification=4", "--no-tile-size-limit",
                            "--no-feature-limit", "--no-tiny-polygon-reduction-at-maximum-zoom"]


def run(args, **kw) -> None:
    print("+", " ".join(str(a) for a in args), flush=True)
    subprocess.run([str(a) for a in args], check=True, **kw)


def duck(default: str = "24GB"):
    """A DuckDB connection with spatial loaded. ARCEP_DUCKDB_MEMORY, when set,
    overrides the memory limit (the sync workflow sets it for a 16 GB runner)."""
    memory = os.environ.get("ARCEP_DUCKDB_MEMORY", default)
    import duckdb
    con = duckdb.connect()
    con.execute(f"INSTALL spatial; LOAD spatial; SET memory_limit = '{memory}'; "
                "SET preserve_insertion_order = true; SET enable_progress_bar = false; "
                "SET geometry_always_xy = true; "
                # The metropolitan coverage features pass 2 GB of text in one
                # Arrow buffer on their way to GeoJSONSeq.
                "SET arrow_large_buffer_size = true")
    return con


def multihash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def file_entry(path: Path, out_root: Path) -> dict:
    return {"path": path.relative_to(out_root).as_posix(), "size": path.stat().st_size,
            "checksum": multihash(path)}


def src_entry(f: upstream.UpstreamFile) -> dict:
    return {**f.to_json(), "url": f.url, "page_url": f.page_url, "vintage": f.vintage}


def gpio(*args) -> None:
    """gpio through tools/gpio_wrap.py (see its docstring), with gpio's own Python."""
    exe = shutil.which("gpio")
    if not exe:
        raise SystemExit("gpio is not on PATH (uv tool install geoparquet-io==1.8.0)")
    py = Path(exe).resolve().parent / "python"
    run([py, ROOT / "tools" / "gpio_wrap.py", *args])


# --------------------------------------------------------------------------- CSV


def csv_relation(paths: list[Path]) -> str:
    """A DuckDB read_csv call over the files, every column as text."""
    files = "[" + ", ".join(f"'{p}'" for p in paths) + "]"
    return (f"read_csv({files}, all_varchar = true, header = true, union_by_name = true, "
            "filename = true, nullstr = ['', 'NA'], strict_mode = false, sample_size = -1)")


def infer_types(con, rel: str, cols: list[str]) -> dict[str, str]:
    """BIGINT or DOUBLE for each column whose every value is a number with no
    leading zero; VARCHAR for the rest and for TEXT_COLS."""
    out = {}
    cand = [c for c in cols if c != "filename" and not TEXT_COLS.match(c)]
    if cand:
        exprs = []
        for c in cand:
            q = f'"{c}"'
            v = f"replace(trim({q}), ',', '.')"
            # TRY_CAST('4.9' AS BIGINT) rounds rather than failing, so an
            # integer column is one whose every value is digits only.
            exprs += [f"count({q})", f"count(TRY_CAST({v} AS DOUBLE))",
                      f"count_if(regexp_matches(trim({q}), '^-?[0-9]{{1,18}}$'))",
                      f"count_if(regexp_matches(trim({q}), '^-?0[0-9]'))"]
        row = con.execute(f"SELECT {', '.join(exprs)} FROM {rel}").fetchone()
        for i, c in enumerate(cand):
            n, dbl, big, lead = row[4 * i: 4 * i + 4]
            if n and dbl == n and lead == 0:
                out[c] = "BIGINT" if big == n else "DOUBLE"
    return {c: out.get(c, "VARCHAR") for c in cols if c != "filename"}


def empty_columns(con, rel: str, cols: list[str]) -> list[str]:
    """Columns with no value in any row of any file read. ARCEP's measurement
    files share one header of about 100 columns whichever test they hold, and
    the crowdsourcing file fills fewer than ten; a trailing separator on every
    line of the 4G fixe file makes DuckDB invent ``column18``. The report
    lists every column dropped."""
    cand = [c for c in cols if c != "filename"]
    row = con.execute("SELECT " + ", ".join(f'count(NULLIF(trim("{c}"), \'\'))' for c in cand)
                      + f" FROM {rel}").fetchone()
    return [c for c, n in zip(cand, row) if n == 0]


def typed_select(types: dict[str, str]) -> str:
    parts = []
    for c, t in types.items():
        q = f'"{c}"'
        if t == "VARCHAR":
            # Text is trimmed: the 2026 QoS files spell `situation` both
            # INTRAIN and "INTRAIN ".
            parts.append(f"NULLIF(trim({q}), '') AS {q}")
        else:
            parts.append(f"CAST(replace(trim({q}), ',', '.') AS {t}) AS {q}")
    return ", ".join(parts)


def build_points(cid: str, files: list[upstream.UpstreamFile], raw: Path, out: Path) -> dict:
    con = duck()
    cdir = out / cid
    cdir.mkdir(parents=True, exist_ok=True)
    read, dupes, seen = [], [], {}
    for f in files:
        if spec.collection_of(f)[1] == "counts":
            continue
        if f.etag in seen:
            dupes.append({"key": f.key, "same_as": seen[f.etag]})
            continue
        seen[f.etag] = f.key
        read.append(f)
    paths = [raw / f.key.removeprefix(upstream.BUCKET_PREFIX) for f in read]
    rel = csv_relation(paths)
    cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM {rel}").fetchall()]
    # A UTF-8 byte order mark that survives into a header name is removed.
    clean = {c: c.lstrip("\ufeff").strip() for c in cols}
    dropped = empty_columns(con, rel, cols)
    cols = [c for c in cols if c not in dropped]
    types = infer_types(con, rel, cols)
    src_rows = con.execute(f"SELECT count(*) FROM {rel}").fetchone()[0]
    xcol, ycol, epsg = POINT_GEOM[cid]
    if types.get(xcol) not in ("DOUBLE", "BIGINT") or types.get(ycol) not in ("DOUBLE", "BIGINT"):
        raise SystemExit(f"{cid}: coordinate columns {xcol}/{ycol} are not numeric: "
                         f"{types.get(xcol)}/{types.get(ycol)}")
    con.execute(f"CREATE TEMP TABLE t AS SELECT {typed_select(types)}, "
                f"regexp_extract(filename, '[^/]+$') AS source_file FROM {rel}")
    for old, new in clean.items():
        if old != new and old != "filename":
            con.execute(f'ALTER TABLE t RENAME COLUMN "{old}" TO "{new}"')
    # Plausible-coordinate guard: France and its overseas territories. A row
    # outside keeps its attributes and gets a NULL geometry.
    if epsg == 4326:
        ok = (f'"{xcol}" BETWEEN -180 AND 180 AND "{ycol}" BETWEEN -90 AND 90 '
              f'AND NOT ("{xcol}" = 0 AND "{ycol}" = 0)')
    else:
        ok = f'"{xcol}" BETWEEN 0 AND 1300000 AND "{ycol}" BETWEEN 6000000 AND 7200000'
    geom = (f"CASE WHEN {ok} THEN ST_SetCRS(ST_Point(\"{xcol}\", \"{ycol}\"), 'EPSG:{epsg}') "
            "END AS geometry")
    extra = ""
    if cid == "mobile-sites":
        cases = " ".join(f"WHEN '{d}' THEN {e}" for d, e in SITES_XY_EPSG.items())
        extra = f", CASE insee_dep {cases} ELSE 2154 END AS xy_epsg"
    keep = [c for c in con.execute("DESCRIBE t").fetchall()]
    names = [k[0] for k in keep]
    if cid in DROP_AFTER_GEOM:
        names = [n for n in names if n not in (xcol, ycol)]
    select = ", ".join(f'"{n}"' for n in names)
    stage = cdir / f"{cid}.stage.parquet"
    target = cdir / f"{cid}.parquet"
    con.execute(f"COPY (SELECT {select}{extra}, {geom} FROM t) TO '{stage}' (FORMAT parquet)")
    no_geom = con.execute(f"SELECT count(*) FROM t WHERE NOT coalesce({ok}, false)").fetchone()[0]
    gpio("convert", "geoparquet", stage, target, "--overwrite", "--no-repair-geometry")
    stage.unlink()
    rows = con.execute("SELECT count(*) FROM read_parquet(?)", [str(target)]).fetchone()[0]
    if rows != src_rows:
        raise SystemExit(f"{cid}: wrote {rows} rows, read {src_rows}")
    rep = {
        "collection": cid,
        "kind": "points",
        "sources": [src_entry(f) for f in files],
        "duplicates_skipped": dupes,
        "empty_columns_dropped": dropped,
        "rows": rows,
        "rows_without_geometry": no_geom,
        "rows_per_file": dict(con.execute(
            "SELECT source_file, count(*) FROM t GROUP BY 1 ORDER BY 1").fetchall()),
        "epsg": epsg,
        "geometry_from": [xcol, ycol],
        "file": file_entry(target, out),
        **describe(con, target, epsg),
        "profiles": profiles(con, target, PROFILE.get(cid, [])),
    }
    if "date_start" in names:
        # ARCEP writes dates as DD/MM/YYYY; the range is the campaign's span.
        rep["date_range"] = [str(v) if v else None for v in con.execute(
            "SELECT min(d), max(d) FROM (SELECT TRY_STRPTIME(date_start, '%d/%m/%Y')::DATE d "
            "FROM t)").fetchone()]
    counts = [f for f in files if spec.collection_of(f)[1] == "counts"]
    if counts:
        rep["counts_5g"] = build_counts(con, counts[0], raw, out)
    rep["pmtiles"] = tile_points(cid, target, cdir, out)
    return rep


def build_counts(con, f: upstream.UpstreamFile, raw: Path, out: Path) -> dict:
    """The 5G site count table, as plain (non-spatial) Parquet."""
    path = raw / f.key.removeprefix(upstream.BUCKET_PREFIX)
    rel = csv_relation([path])
    cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM {rel}").fetchall()]
    types = infer_types(con, rel, cols)
    target = out / "mobile-sites" / "sites-5g-counts.parquet"
    con.execute(f"COPY (SELECT {typed_select(types)} FROM {rel} ORDER BY ALL) TO '{target}' "
                "(FORMAT parquet, COMPRESSION zstd)")
    rows = con.execute(f"SELECT count(*) FROM read_parquet('{target}')").fetchone()[0]
    src = con.execute(f"SELECT count(*) FROM {rel}").fetchone()[0]
    if rows != src:
        raise SystemExit(f"5G counts: wrote {rows} rows, read {src}")
    tcols = con.execute(f"DESCRIBE SELECT * FROM read_parquet('{target}')").fetchall()
    return {"source": src_entry(f), "rows": rows, "file": file_entry(target, out),
            "columns": [{"name": c[0].lstrip("\ufeff"), "type": c[1]} for c in tcols],
            "profiles": profiles(con, target, ["NIVGEO", "nom_operateur"]),
            "date_range": [str(v) for v in con.execute(
                f"SELECT min(date), max(date) FROM read_parquet('{target}')").fetchone()]}


# --------------------------------------------------------------------------- coverage


def gpkg_epsg(gpkg: Path) -> int | None:
    """EPSG code of the GeoPackage's layer CRS. Some ARCEP files store
    Lambert-93 under a private srs_id (100000, organization NONE), so the WKT
    is resolved with pyproj rather than trusting the id."""
    from pyproj import CRS
    with sqlite3.connect(f"file:{gpkg}?mode=ro", uri=True) as lite:
        srid, org, org_id, wkt = lite.execute(
            "SELECT s.srs_id, s.organization, s.organization_coordsys_id, s.definition "
            "FROM gpkg_geometry_columns g JOIN gpkg_spatial_ref_sys s USING (srs_id)").fetchone()
    if str(org).upper() == "EPSG":
        return int(org_id)
    return CRS.from_wkt(wkt).to_epsg(min_confidence=70)


def extract_gpkg(archive: Path, tmp: Path) -> Path:
    run(["7z", "x", "-y", f"-o{tmp}", archive], stdout=subprocess.DEVNULL)
    found = list(tmp.glob("*.gpkg"))
    if len(found) != 1:
        raise SystemExit(f"{archive.name}: expected one .gpkg, found {[p.name for p in found]}")
    return found[0]


def convert_item(con, cid: str, item: str, ifiles: list[upstream.UpstreamFile], epsg: int,
                 raw: Path, stage: Path, target: Path, work: Path) -> dict:
    """Unpack each operator's GeoPackage of one territory, check it, and write
    the territory's GeoParquet. Returns the per-file feature counts."""
    ops = " ".join(f"WHEN {k} THEN '{v}'" for k, v in spec.OPERATORS.items())
    lv = " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in spec.NIVEAUX.items())
    parts_stage = []
    per_file = {}
    with tempfile.TemporaryDirectory(dir=work) as td:
        for n, f in enumerate(ifiles):
            ex = Path(td) / str(n)
            ex.mkdir()
            gpkg = extract_gpkg(raw / f.key.removeprefix(upstream.BUCKET_PREFIX), ex)
            desc = con.execute("DESCRIBE SELECT * FROM ST_Read(?)", [str(gpkg)]).fetchall()
            gcols = [c for c, t, *_ in desc if str(t).startswith("GEOMETRY")]
            if len(gcols) != 1:
                raise SystemExit(f"{gpkg.name}: geometry columns {gcols}")
            g = f'"{gcols[0]}"'
            attrs = [c for c, *_ in desc if c not in ("fid", gcols[0])]
            expected = {"operateur", "date", "techno", "usage", "niveau", "dept"}
            missing = expected - set(attrs)
            if missing:
                raise SystemExit(f"{gpkg.name}: missing columns {sorted(missing)}")
            found = gpkg_epsg(gpkg)
            if found != epsg:
                raise SystemExit(f"{gpkg.name}: CRS EPSG:{found}, ARCEP documents EPSG:{epsg}")
            src_rows, src_parts = con.execute(
                f"SELECT count(*), sum(ST_NumGeometries({g})) FROM ST_Read(?)",
                [str(gpkg)]).fetchone()
            p = Path(td) / f"{n}.parquet"
            # Text attributes keep their value; an empty string (ARCEP's
            # 3G and overseas maps have no level) becomes NULL.
            sel = ", ".join(
                f'NULLIF(trim(CAST("{c}" AS VARCHAR)), \'\') AS "{c}"' if c != "operateur" else
                'CAST("operateur" AS BIGINT) AS "operateur"' for c in attrs)
            con.execute(f"""
                COPY (
                  SELECT {sel},
                         CASE CAST(operateur AS BIGINT) {ops} END AS operateur_nom,
                         CASE NULLIF(trim(niveau), '') {lv} END AS niveau_libelle,
                         '{f.name}' AS source_file,
                         ST_SetCRS({g}, 'EPSG:{epsg}') AS geometry
                  FROM ST_Read(?)
                ) TO '{p}' (FORMAT parquet)""", [str(gpkg)])
            got = con.execute(f"SELECT count(*) FROM '{p}'").fetchone()[0]
            unknown = con.execute(f"SELECT DISTINCT operateur FROM '{p}' "
                                  "WHERE operateur_nom IS NULL").fetchall()
            if unknown:
                raise SystemExit(f"{gpkg.name}: operator codes {unknown} are not in "
                                 "spec.OPERATORS; add them with their source")
            if got != src_rows:
                raise SystemExit(f"{gpkg.name}: {got} features written, {src_rows} in "
                                 "the source")
            per_file[f.name] = {"features": src_rows, "polygons": src_parts}
            parts_stage.append(p)
            gpkg.unlink()
        files_sql = "[" + ", ".join(f"'{p}'" for p in parts_stage) + "]"
        con.execute(f"COPY (SELECT * FROM read_parquet({files_sql}, union_by_name = true)) "
                    f"TO '{stage}' (FORMAT parquet)")
    gpio("convert", "geoparquet", stage, target, "--overwrite", "--no-repair-geometry")
    stage.unlink()
    return per_file


def build_coverage(cid: str, files: list[upstream.UpstreamFile], raw: Path, out: Path,
                   work: Path, resume: bool = False) -> dict:
    """One GeoParquet per territory, then one PMTiles for the collection.

    With ``resume``, an item whose GeoParquet was finished by an earlier run
    from the same source files (recorded in ``WORK/<cid>-<item>.done.json``)
    is not converted again."""
    # Below the 40G cgroup the manual rebuild runs under (AGENTS.md).
    con = duck("30GB")
    cdir = out / cid
    cdir.mkdir(parents=True, exist_ok=True)
    by_item: dict[str, list[upstream.UpstreamFile]] = {}
    for f in files:
        by_item.setdefault(spec.collection_of(f)[1], []).append(f)
    # A resumed run keeps the finished items of this file set and nothing
    # else: a territory no longer published, or an interrupted stage file,
    # must not stay in the publish dir, which upload_data.py uploads whole.
    for d in cdir.iterdir():
        if d.is_dir() and d.name not in by_item:
            shutil.rmtree(d)
    for st in cdir.glob("*/*.stage.parquet"):
        st.unlink()
    # The conversion also reads tools/spec.py, so a change there redoes it.
    spec_sig = hashlib.sha256(json.dumps(
        [sorted(spec.OPERATORS.items()), sorted(spec.NIVEAUX.items()),
         sorted(spec.TERRITORIES.items())], default=str).encode()).hexdigest()
    items = {}
    seqs: list[Path] = []
    lows: list[Path] = []
    for item, ifiles in sorted(by_item.items()):
        terr = spec.coverage_parts(ifiles[0])[1]
        _iid, terr_name, epsg = spec.TERRITORIES[terr]
        idir = cdir / item
        idir.mkdir(parents=True, exist_ok=True)
        stage = idir / f"{item}.stage.parquet"
        target = idir / f"{item}.parquet"
        done = work / f"{cid}-{item}.done.json"
        sig = [[f.key, f.etag, f.size] for f in ifiles] + [["spec", spec_sig, epsg]]
        prev = json.loads(done.read_text()) if resume and done.exists() else None
        if prev and prev["sources"] == sig and target.exists() \
                and file_entry(target, out)["checksum"] == prev["checksum"]:
            per_file = prev["per_file"]
            print(f"{cid}/{item}: reusing {target.name} from an earlier run", flush=True)
        else:
            done.unlink(missing_ok=True)
            per_file = convert_item(con, cid, item, ifiles, epsg, raw, stage, target, work)
            done.write_text(json.dumps({"sources": sig, "per_file": per_file,
                                        "checksum": file_entry(target, out)["checksum"]}))
        rows = con.execute("SELECT count(*) FROM read_parquet(?)", [str(target)]).fetchone()[0]
        if rows != sum(v["features"] for v in per_file.values()):
            raise SystemExit(f"{cid}/{item}: row count mismatch")
        seq = work / f"{cid}-{item}.geojsonseq"
        seqs += export_seq_parts(con, target, epsg, COVERAGE_TILE_ATTRS, seq, explode=True)
        low = work / f"{cid}-{item}.low.geojsonseq"
        export_seq(con, target, epsg, COVERAGE_TILE_ATTRS, low, explode=True,
                   min_area=LOW_MIN_AREA_M2, simplify=LOW_SIMPLIFY_M)
        lows.append(low)
        items[item] = {
            "territory": terr, "territory_name": terr_name, "epsg": epsg,
            "sources": [src_entry(f) for f in ifiles],
            "per_file": per_file, "rows": rows,
            "file": file_entry(target, out),
            **describe(con, target, epsg),
            "profiles": profiles(con, target, COVERAGE_PROFILE),
        }
        print(f"{cid}/{item}: {rows} features from {len(ifiles)} files", flush=True)
    pm = cdir / f"{cid}.pmtiles"
    pm_low, pm_high = work / f"{cid}.low.pmtiles", work / f"{cid}.high.pmtiles"
    run(["tippecanoe", "-o", pm_low, "--force", "-P", "--quiet", "-l", "coverage",
         *TIPPECANOE_COVERAGE_LOW, *[p for p in lows if p.stat().st_size]])
    run(["tippecanoe", "-o", pm_high, "--force", "-P", "--quiet", "-l", "coverage",
         *TIPPECANOE_COVERAGE_HIGH, *[p for p in seqs if p.stat().st_size]])
    run(["tile-join", "-o", pm, "--force", "--quiet", "--no-tile-size-limit", pm_low, pm_high])
    for p in [*seqs, *lows, pm_low, pm_high]:
        p.unlink()
    if "metropole" in items:
        set_center(pm, *CENTER)
    else:
        b = next(iter(items.values()))["bbox"]
        set_center(pm, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, 9)
    return {"collection": cid, "kind": "coverage", "items": items,
            "pmtiles": {**pmtiles_meta(pm), **file_entry(pm, out),
                        "tippecanoe": {"low": TIPPECANOE_COVERAGE_LOW,
                                       "high": TIPPECANOE_COVERAGE_HIGH,
                                       "low_min_area_m2": LOW_MIN_AREA_M2,
                                       "low_simplify_m": LOW_SIMPLIFY_M}}}


# --------------------------------------------------------------------------- shared


def export_seq_parts(con, parquet: Path, epsg: int, attrs: list[str], seq: Path,
                     parts: int | None = None, explode: bool = False) -> list[Path]:
    """export_seq split over several cursors and files (tippecanoe reads them
    all): reprojecting a metropolitan coverage item on one thread takes
    minutes. Each row goes to exactly one part. The number of parts is bounded
    by memory (parallel_workers)."""
    from concurrent.futures import ThreadPoolExecutor
    parts = parts or parallel_workers(con, str(parquet))
    if parts == 1:
        export_seq(con, parquet, epsg, attrs, seq, explode=explode)
        return [seq]
    out = [seq.with_name(f"{seq.stem}-{i:02d}{seq.suffix}") for i in range(parts)]

    def one(i: int) -> None:
        export_seq(con.cursor(), parquet, epsg, attrs, out[i], where=f"r % {parts} = {i}",
                   explode=explode)
    with ThreadPoolExecutor(parts) as ex:
        list(ex.map(one, range(parts)))
    return [p for p in out if p.exists()]


def export_seq(con, parquet: Path, epsg: int, attrs: list[str], seq: Path,
               where: str = "true", explode: bool = False, min_area: float = 0,
               simplify: float = 0) -> None:
    """GeoJSON text sequence in WGS 84 for tippecanoe. With ``explode``, one
    feature per polygon part; ``min_area`` (m2) and ``simplify`` (m) then apply
    to each part in the source CRS, which is metric for every coverage item."""
    cols = ", ".join(f'"{a}"' for a in attrs)
    src = (f"read_parquet('{parquet}')" if where == "true" else
           f"(SELECT *, row_number() OVER () AS r FROM read_parquet('{parquet}'))")
    src = f"(SELECT * FROM {src} WHERE geometry IS NOT NULL AND {where})"
    if explode:
        src = f"(SELECT {cols}, UNNEST(ST_Dump(geometry)).geom AS geometry FROM {src})"
        if min_area:
            src = f"(SELECT * FROM {src} WHERE ST_Area(geometry) >= {min_area})"
    g = f"ST_Simplify(geometry, {simplify})" if simplify else "geometry"
    geom = (g if epsg == 4326 else
            f"ST_Transform({g}, 'EPSG:{epsg}', 'EPSG:4326', always_xy := true)")
    con.execute(f"""
        COPY (SELECT {cols}, {geom} AS geometry FROM {src})
        TO '{seq}' (FORMAT gdal, DRIVER 'GeoJSONSeq', LAYER_CREATION_OPTIONS 'RS=NO')""")


def tile_points(cid: str, parquet: Path, cdir: Path, out: Path) -> dict:
    con = duck()
    attrs = {
        "mobile-sites": ["code_op", "nom_op", "num_site", "nom_com", "site_2g", "site_3g",
                         "site_4g", "site_5g", "date_ouverturecommerciale_5g"],
        "qos-measurements": ["operator", "protocole", "situation", "techno_start", "result",
                             "bitrate_dl", "bitrate_ul", "source_file"],
        "crowdsourcing-measurements": ["operator", "protocole", "techno_start", "bitrate_dl",
                                       "bitrate_ul", "latency_result"],
        "targeted-coverage-zones": ["num_arrete", "nom_point_arrete", "nom_commune",
                                    "origine_zone", "20801", "20810", "20815", "20820"],
        "targeted-coverage-sites": ["num_arrete", "nom_site_arrete", "nom_de_la_zone", "op_leader",
                                    "sites_mes", "20801", "20810", "20815", "20820"],
        "fixed-4g-sites": ["num_arrete", "nom_site_arrete", "20801", "20810", "sites_mes"],
    }[cid]
    have = {r[0] for r in con.execute(
        "SELECT name FROM parquet_schema(?)", [str(parquet)]).fetchall()}
    attrs = [a for a in attrs if a in have]
    seq = cdir / f"{cid}.geojsonseq"
    export_seq(con, parquet, POINT_GEOM[cid][2], attrs, seq)
    pm = cdir / f"{cid}.pmtiles"
    run(["tippecanoe", "-o", pm, "--force", "-Z0", "-P", "--quiet", "-l", cid,
         *TIPPECANOE_POINTS, seq])
    seq.unlink()
    set_center(pm, *CENTER)
    return {**pmtiles_meta(pm), **file_entry(pm, out), "tippecanoe": TIPPECANOE_POINTS,
            "attributes": attrs}


def parallel_workers(con, p: str, cap: int = 16) -> int:
    """How many cursors may each scan the file at once. A coverage item is one
    row group, so every cursor decodes the whole geometry column before it
    filters its rows: allow as many as fit three times over in DuckDB's
    memory limit (the sync runner's 9 GB allows one for a metropolitan item)."""
    limit = con.execute("SELECT current_setting('memory_limit')").fetchone()[0]
    num, prefix, binary = re.match(r"([\d.]+)\s*([KMGT])(i?)B", limit).groups()
    limit_bytes = float(num) * (1024 if binary else 1000) ** (" KMGT".index(prefix))
    geom = con.execute("SELECT coalesce(sum(total_uncompressed_size), 0) FROM parquet_metadata(?) "
                       "WHERE path_in_schema = 'geometry'", [p]).fetchone()[0]
    fit = int(limit_bytes // max(3 * geom, 1))
    return max(1, min(cap, os.cpu_count() or 1, fit))


def count_invalid(con, p: str) -> int:
    """Rows whose geometry is not OGC-valid. A coverage item is one row group
    of a few hundred very large multipolygons, which DuckDB checks on one
    thread, so split the rows over several cursors, as many as memory allows."""
    from concurrent.futures import ThreadPoolExecutor
    n = con.execute("SELECT count(*) FROM read_parquet(?)", [p]).fetchone()[0]
    workers = parallel_workers(con, p)
    if n < 10_000 and workers > 1:
        def part(i: int) -> int:
            return con.cursor().execute(
                "SELECT count(*) FROM (SELECT geometry, row_number() OVER () AS r "
                "FROM read_parquet(?)) WHERE r % ? = ? AND geometry IS NOT NULL "
                "AND NOT ST_IsValid(geometry)", [p, workers, i]).fetchone()[0]
        with ThreadPoolExecutor(workers) as ex:
            return sum(ex.map(part, range(workers)))
    return con.execute("SELECT count(*) FROM read_parquet(?) WHERE geometry IS NOT NULL "
                       "AND NOT ST_IsValid(geometry)", [p]).fetchone()[0]


def describe(con, path: Path, epsg: int) -> dict:
    p = str(path)
    cols = con.execute("SELECT column_name, column_type FROM (DESCRIBE SELECT * FROM "
                       "read_parquet(?))", [p]).fetchall()
    gtypes = sorted(r[0] for r in con.execute(
        "SELECT DISTINCT ST_GeometryType(geometry)::VARCHAR FROM read_parquet(?) "
        "WHERE geometry IS NOT NULL", [p]).fetchall())
    native = con.execute(
        "SELECT min(bbox.xmin), min(bbox.ymin), max(bbox.xmax), max(bbox.ymax) "
        "FROM read_parquet(?)", [p]).fetchone()
    if epsg == 4326:
        wgs = native
    else:
        # Each row's envelope, with 20 points on every edge, transformed:
        # it bounds the transformed geometry closely, while transforming the
        # metropolitan coverage features themselves (millions of vertices
        # each) takes minutes.
        edge = ("list_transform(range(21), lambda i: ST_Point(x0 + (x1 - x0) * i / 20, y0)) || "
                "list_transform(range(21), lambda i: ST_Point(x0 + (x1 - x0) * i / 20, y1)) || "
                "list_transform(range(21), lambda i: ST_Point(x0, y0 + (y1 - y0) * i / 20)) || "
                "list_transform(range(21), lambda i: ST_Point(x1, y0 + (y1 - y0) * i / 20))")
        wgs = con.execute(
            "SELECT ST_XMin(e), ST_YMin(e), ST_XMax(e), ST_YMax(e) FROM (SELECT ST_Extent_Agg("
            f"ST_Transform(ST_Collect({edge}), 'EPSG:{epsg}', 'EPSG:4326', always_xy := true)) e "
            "FROM (SELECT bbox.xmin AS x0, bbox.ymin AS y0, bbox.xmax AS x1, bbox.ymax AS y1 "
            "FROM read_parquet(?) WHERE geometry IS NOT NULL))", [p]).fetchone()
    invalid = count_invalid(con, p)
    return {
        "columns": [{"name": n, "type": str(t)} for n, t in cols if n != "bbox"],
        "geometry_types": gtypes,
        "bbox_native": [round(v, 3) for v in native],
        "bbox": [round(v, 6) for v in wgs],
        "invalid_geometries": invalid,
    }


def profiles(con, path: Path, cols: list[str]) -> dict:
    have = {r[0] for r in con.execute("SELECT name FROM parquet_schema(?)", [str(path)]).fetchall()}
    out = {}
    for c in cols:
        if c not in have:
            continue
        rows = con.execute(f'SELECT "{c}", count(*) FROM read_parquet(?) GROUP BY 1 '
                           "ORDER BY 2 DESC, 1 LIMIT 60", [str(path)]).fetchall()
        out[c] = [[v if v is None or isinstance(v, (int, float)) else str(v), n] for v, n in rows]
    return out


def set_center(path: Path, lon: float, lat: float, zoom: int) -> None:
    """Rewrite the PMTiles v3 header's centre (bytes 118-126) in place."""
    with open(path, "r+b") as f:
        head = f.read(127)
        if head[:7] != b"PMTiles" or head[7] != 3:
            raise SystemExit(f"{path} is not a PMTiles v3 archive")
        f.seek(118)
        f.write(bytes([zoom]) + int(round(lon * 1e7)).to_bytes(4, "little", signed=True)
                + int(round(lat * 1e7)).to_bytes(4, "little", signed=True))


def pmtiles_meta(path: Path) -> dict:
    with open(path, "rb") as f:
        head = f.read(127)
        if head[:7] != b"PMTiles" or head[7] != 3:
            raise SystemExit(f"{path} is not a PMTiles v3 archive")
        off = int.from_bytes(head[24:32], "little")
        ln = int.from_bytes(head[32:40], "little")
        f.seek(off)
        raw = f.read(ln)
    if head[97] == 2:
        raw = gzip.decompress(raw)
    meta = json.loads(raw)
    return {"minzoom": head[100], "maxzoom": head[101],
            "center_zoom": head[118],
            "center": [int.from_bytes(head[119:123], "little", signed=True) / 1e7,
                       int.from_bytes(head[123:127], "little", signed=True) / 1e7],
            "layers": [v["id"] for v in meta.get("vector_layers", [])],
            "fields": {v["id"]: sorted(v.get("fields", {})) for v in meta.get("vector_layers", [])}}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--raw", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--work", type=Path, help="scratch for extraction (default: OUT/../work)")
    ap.add_argument("--collection", action="append", choices=spec.COLLECTION_IDS)
    ap.add_argument("--resume", action="store_true",
                    help="keep coverage items an earlier run finished from the same files")
    ap.add_argument("--snapshot", type=Path,
                    help="upstream listing to build from (default: RAW/_snapshot.json, "
                         "written by tools/download.py)")
    a = ap.parse_args()
    out = a.out.resolve()
    work = (a.work or out.parent / "work").resolve()
    work.mkdir(parents=True, exist_ok=True)
    snap = a.snapshot or a.raw / "_snapshot.json"
    listing = [upstream.UpstreamFile(**d) for d in json.loads(snap.read_text())]
    groups = spec.group_files(upstream.current_files(listing))
    REPORTS.mkdir(parents=True, exist_ok=True)
    for cid in a.collection or spec.COLLECTION_IDS:
        files = groups.get(cid)
        if not files:
            raise SystemExit(f"{cid}: no upstream files")
        if not a.resume:
            shutil.rmtree(out / cid, ignore_errors=True)
        if cid.startswith("coverage-"):
            rep = build_coverage(cid, files, a.raw, out, work, a.resume)
        else:
            rep = build_points(cid, files, a.raw, out)
        if cid.startswith("coverage-"):
            # Maps ARCEP stopped refreshing, which the mirror leaves out.
            rep["withdrawn"] = [src_entry(f) for f in upstream.withdrawn_files(listing)
                                if (spec.collection_of(f) or ("",))[0] == cid]
        rep["built"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        (REPORTS / f"{cid}.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False,
                                                        default=str) + "\n")
        print(f"{cid}: report written", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
