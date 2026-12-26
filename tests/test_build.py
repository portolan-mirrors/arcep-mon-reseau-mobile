#!/usr/bin/env python3
"""Offline checks of tools/build.py's CSV typing and the operator table.

1. Typing on a small CSV: digits-only columns become BIGINT, numbers with a
   point or a comma become DOUBLE, a code with a leading zero stays text, a
   code column named in TEXT_COLS stays text, `NA` and '' are NULL, text is
   trimmed, and a column with no value is reported empty.
2. Every operator code and every territory the build reports saw is in
   tools/spec.py, and every coverage level is one ARCEP documents.
3. Every column of every built file has a description in tools/columns.py.

    python3 tests/test_build.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build  # noqa: E402
import columns  # noqa: E402
import spec  # noqa: E402

failures: list[str] = []


def check(cond: bool, msg: str) -> None:
    print(("ok    " if cond else "FAIL  ") + msg)
    if not cond:
        failures.append(msg)


with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "t.csv"
    p.write_text("n;x;code;insee_dep;s;e\n"
                 "1;4,5;01;971;INTRAIN ;\n"
                 "2;4.91363;12;2A;NA;\n"
                 "-3;7;;01; a ;\n")
    con = build.duck("1GB")
    rel = build.csv_relation([p])
    cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM {rel}").fetchall()]
    types = build.infer_types(con, rel, cols)
    check(types["n"] == "BIGINT", f"digits only is BIGINT ({types['n']})")
    check(types["x"] == "DOUBLE", f"point and comma decimals are DOUBLE ({types['x']})")
    check(types["code"] == "VARCHAR", f"a leading zero keeps a code as text ({types['code']})")
    check(types["insee_dep"] == "VARCHAR", "insee_dep stays text")
    check(build.empty_columns(con, rel, cols) == ["e"], "an all-empty column is reported")
    rows = con.execute(f"SELECT {build.typed_select(types)} FROM {rel}").fetchall()
    check([r[1] for r in rows] == [4.5, 4.91363, 7.0], "decimals keep their digits")
    check([r[4] for r in rows] == ["INTRAIN", None, "a"], "text is trimmed and NA is NULL")
    check(rows[2][2] is None, "an empty code is NULL")

    # The split export writes every non-NULL row to exactly one part, also
    # when there are fewer rows than parts.
    for n_rows, n_parts in ((7, 3), (2, 5)):
        src = Path(td) / f"g{n_rows}.parquet"
        con.execute(f"COPY (SELECT i AS id, CASE WHEN i = 0 THEN NULL ELSE "
                    f"ST_SetCRS(ST_Point(700000 + i, 6600000), 'EPSG:2154') END AS geometry "
                    f"FROM range({n_rows}) t(i)) TO '{src}' (FORMAT parquet)")
        outs = build.export_seq_parts(con, src, 2154, ["id"], Path(td) / f"s{n_rows}.geojsonseq",
                                      parts=n_parts)
        ids = sorted(json.loads(line)["properties"]["id"] for o in outs for line in open(o))
        check(ids == list(range(1, n_rows)),
              f"{n_rows} rows over {n_parts} parts: each non-NULL row once ({ids})")

    # Exploded coverage export: each polygon part once, with its attributes;
    # the low-zoom export keeps only the parts of at least LOW_MIN_AREA_M2.
    mp = Path(td) / "mp.parquet"
    con.execute(f"COPY (SELECT 20801 AS operateur, ST_SetCRS(ST_GeomFromText("
                "'MULTIPOLYGON(((700000 6600000, 702000 6600000, 702000 6602000, "
                "700000 6602000, 700000 6600000)), ((710000 6600000, 710100 6600000, "
                "710100 6600100, 710000 6600100, 710000 6600000)))'), 'EPSG:2154') AS geometry) "
                f"TO '{mp}' (FORMAT parquet)")
    outs = build.export_seq_parts(con, mp, 2154, ["operateur"], Path(td) / "mp.geojsonseq",
                                  parts=2, explode=True)
    feats = [json.loads(line) for o in outs for line in open(o)]
    check(len(feats) == 2 and all(f["properties"]["operateur"] == 20801 for f in feats)
          and all(f["geometry"]["type"] == "Polygon" for f in feats),
          "the exploded export writes each part once, with its attributes")
    low = Path(td) / "mp.low.geojsonseq"
    build.export_seq(con, mp, 2154, ["operateur"], low, explode=True,
                     min_area=build.LOW_MIN_AREA_M2, simplify=build.LOW_SIMPLIFY_M)
    check(sum(1 for _ in open(low)) == 1, "the low-zoom export keeps only the 4 km2 part")

docs = {"COUV", "SITES", "QOS", "CROWD", "DCC", "4GF"}
check(docs <= set(columns.DOCS), "tools/columns.py links every ARCEP documentation file")

reports = ROOT / "tools" / "reports"
for cid in spec.COLLECTION_IDS:
    path = reports / f"{cid}.json"
    if not path.exists():
        check(False, f"{cid}: build report exists")
        continue
    rep = json.loads(path.read_text())
    if rep["kind"] == "coverage":
        for iid, it in rep["items"].items():
            codes = {v for v, _n in it["profiles"]["operateur"] if v is not None}
            check(codes <= set(spec.OPERATORS), f"{cid}/{iid}: operator codes {sorted(codes)} known")
            lv = {v for v, _n in it["profiles"]["niveau"] if v is not None}
            check(lv <= set(spec.NIVEAUX), f"{cid}/{iid}: levels {sorted(lv)} are ARCEP's")
            check(it["territory"] in spec.TERRITORIES, f"{cid}/{iid}: territory known")
            for c in it["columns"]:
                try:
                    columns.describe(cid, c["name"], it["epsg"])
                except SystemExit:
                    check(False, f"{cid}/{iid}: column {c['name']} has no description")
    else:
        for c in rep["columns"]:
            try:
                columns.describe(cid, c["name"], rep["epsg"])
            except SystemExit:
                check(False, f"{cid}: column {c['name']} has no description")
        if "counts_5g" in rep:
            for c in rep["counts_5g"]["columns"]:
                try:
                    columns.describe("sites-5g-counts", c["name"])
                except SystemExit:
                    check(False, f"sites-5g-counts: column {c['name']} has no description")
    print(f"ok    {cid}: columns described")

if failures:
    raise SystemExit(1)
print("build gates passed")
