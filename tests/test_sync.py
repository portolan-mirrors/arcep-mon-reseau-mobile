#!/usr/bin/env python3
"""Offline checks of the upstream file selection and tools/sync.py's change
detection. No network: the probe itself runs in the scheduled workflow.

    python3 tests/test_sync.py
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import spec  # noqa: E402
import sync  # noqa: E402
from upstream import UpstreamFile, current_files, withdrawn_files  # noqa: E402

failures: list[str] = []


def check(cond: bool, msg: str) -> None:
    print(("ok    " if cond else "FAIL  ") + msg)
    if not cond:
        failures.append(msg)


def f(key: str, etag: str = "e" * 32, size: int = 1) -> UpstreamFile:
    return UpstreamFile("mobile/" + key, size, etag, "2026-12-17T17:00:00.000Z")


COV = "couvertures_theoriques"
listing = [
    f(f"{COV}/2026_T2/Metropole/00_Metropole/2026_T2_couv_Metropole_OF_2G_voix.gpkg.7z"),
    f(f"{COV}/2025_T4/Metropole/00_Metropole/2025_T4_couv_Metropole_OF_2G_voix.gpkg.7z"),
    # Withdrawn: the newest Free 2G map is older than the group's newest.
    f(f"{COV}/2024_T2/Metropole/00_Metropole/2024_T2_couv_Metropole_FREE_2G_voix.gpkg.7z"),
    # A territory refreshed on its own schedule is not withdrawn by another's.
    f(f"{COV}/2025_T4/Metropole/00_Metropole/2025_T4_couv_Metropole_OF_5G_data.gpkg.7z"),
    f(f"{COV}/2026_T2/Outremer/974_LaReunion/2026_T2_couv_974_OF_5G_data.gpkg.7z"),
    f(f"{COV}/2026_T3/Metropole/00_Metropole/2026_T3_couv_Metropole_OF_4G_data.gpkg.7z"),
    f(f"{COV}/2026_T2/Metropole/00_Metropole/2026_T2_couv_Metropole_OF_4G_data.gpkg.7z"),
    f("sites/2026_T3/2026_T3_sites_Metropole.csv"),
    f("sites/2026_T2/2026_T2_sites_Metropole.csv"),
    f("sites/2026_T3/2026_T3_sites_5G_historique_comptage.csv"),
    f("mesures_crowdsourcing/2026_T3/2026_T3_crowd_SpeedChecker.csv"),
    f("mesures_crowdsourcing/2026_T3/2026_T3_crowd_Ookla.csv"),
    f("mesures_qualite_arcep/2026/2026_QoS_indicateurs_globaux.xlsx"),
]
cur = current_files(listing)
keys = sorted(x.key.split("/")[-1] for x in cur.values())
check(keys == sorted(["2026_T2_couv_Metropole_OF_2G_voix.gpkg.7z",
                      "2025_T4_couv_Metropole_OF_5G_data.gpkg.7z",
                      "2026_T2_couv_974_OF_5G_data.gpkg.7z",
                      "2026_T3_couv_Metropole_OF_4G_data.gpkg.7z",
                      "2026_T3_sites_Metropole.csv",
                      "2026_T3_sites_5G_historique_comptage.csv",
                      "2026_T3_crowd_SpeedChecker.csv"]),
      f"current files are the newest of each family, withdrawn maps and Ookla dropped: {keys}")
groups = spec.group_files(cur)
check([w.name for w in withdrawn_files(listing)] == ["2024_T2_couv_Metropole_FREE_2G_voix.gpkg.7z"],
      "the withdrawn map is listed as withdrawn, and nothing else")
check(sorted(groups) == sorted(["coverage-2g-voice", "coverage-4g-data", "coverage-5g-data",
                                "mobile-sites",
                                "crowdsourcing-measurements"]),
      f"files group into their collections: {sorted(groups)}")
check(len(groups["mobile-sites"]) == 2, "the 5G count table travels with mobile-sites")

try:
    spec.group_files(current_files([f(f"{COV}/2026_T4/Metropole/00_Metropole/"
                                      "2026_T4_couv_Metropole_OF_MTVS_voix.gpkg.7z")]))
    check(False, "an unknown coverage technology stops the sync")
except (ValueError, SystemExit):
    check(True, "an unknown coverage technology stops the sync")

state = json.loads((ROOT / "tools" / "upstream.json").read_text())["collections"]
check(sorted(state) == sorted(spec.COLLECTION_IDS),
      "tools/upstream.json records every collection in tools/spec.py")
for cid in spec.COLLECTION_IDS:
    rep = json.loads((ROOT / "tools" / "reports" / f"{cid}.json").read_text())
    srcs = ([s for it in rep["items"].values() for s in it["sources"]]
            if rep["kind"] == "coverage" else rep["sources"])
    built = sorted((s["key"], s["etag"], s["size"]) for s in srcs)
    # sources lists every upstream file, a skipped byte-duplicate included;
    # the duplicate and the file it repeats must share an ETag there.
    etags = {s["key"]: s["etag"] for s in srcs}
    for d in rep.get("duplicates_skipped", []):
        check(d["key"] in etags and etags.get(d["key"]) == etags.get(d["same_as"]),
              f"{cid}: skipped duplicate {d['key']} has the ETag of {d['same_as']}")
    check(sorted(built) == sorted(map(tuple, state[cid])),
          f"{cid}: the build report was built from the files upstream.json records")

check(sync.changed_collections(state, copy.deepcopy(state)) == [], "an identical probe is no change")
new = copy.deepcopy(state)
new["mobile-sites"][0][1] = "0" * 32
check(sync.changed_collections(state, new) == ["mobile-sites"], "a new ETag changes one collection")
new = copy.deepcopy(state)
new["coverage-4g-data"].append(["mobile/x.gpkg.7z", "e", 1])
check(sync.changed_collections(state, new) == ["coverage-4g-data"], "an added file is a change")
new = copy.deepcopy(state)
new["coverage-4g-data"].reverse()
check(sync.changed_collections(state, new) == [], "the order of the listing is no change")
new = copy.deepcopy(state)
del new["fixed-4g-sites"]
check(sync.changed_collections(state, new) == ["fixed-4g-sites"],
      "a collection whose files vanished is a change (its build then fails loudly)")

if failures:
    raise SystemExit(1)
print("sync gates passed")
