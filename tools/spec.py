"""What each collection is built from.

``collection_of(file)`` maps an upstream file (see tools/upstream.py) to the
collection it feeds and, for coverage, the item. Everything the build and the
catalog generator need to know about a collection's shape lives here.
"""
from __future__ import annotations

import re

from upstream import UpstreamFile

# Coverage technology-usage codes in ARCEP file names -> collection id.
COVERAGE = {
    "2G_voix": "coverage-2g-voice",
    "2G3G_voix": "coverage-2g3g-voice",
    "3G_data": "coverage-3g-data",
    "4G_data": "coverage-4g-data",
    "5G_data": "coverage-5g-data",
}

# Territory codes in coverage file names -> (item id, name, source EPSG).
# Names and EPSG codes from ARCEP's documentation_couverture.md
# ("Clés de lecture des données").
TERRITORIES = {
    "Metropole": ("metropole", "France métropolitaine", 2154),
    "971": ("971-guadeloupe", "Guadeloupe", 5490),
    "972": ("972-martinique", "Martinique", 5490),
    "973": ("973-guyane", "Guyane", 2972),
    "974": ("974-la-reunion", "La Réunion", 2975),
    "976": ("976-mayotte", "Mayotte", 4471),
    "977": ("977-saint-barthelemy", "Saint-Barthélemy", 5490),
    "978": ("978-saint-martin", "Saint-Martin", 5490),
}

# MCC-MNC -> commercial name, as ARCEP's documentation_couverture.md table
# lists them ("Nom commercial de l'opérateur").
OPERATORS = {
    20801: "Orange France",
    20810: "SFR",
    20815: "Free Mobile",
    20820: "Bouygues Telecom",
    34001: "Orange Caraïbe",
    34002: "Outremer Telecom",
    34004: "Free Caraïbe",
    34008: "Dauphin Telecom",
    34012: "UTC Caraïbe",
    # The UTS maps and the sites file use 34003, not the 34012 the table
    # gives; the sites file names 34003 "UTS".
    34003: "UTS",
    34020: "Digicel AFG",
    64700: "Orange France",
    64710: "SRR",
    64703: "Telco-OI",
    64702: "Telco-OI",
    64701: "Maoré Mobile",
    # Not in ARCEP's coverage table. The name is the `nom_op` ARCEP gives code
    # 64704 in the sites file (2026_T3_sites_Outremer.csv).
    64704: "Zeop Mobile",
    # The 2026 T2 ZEOP 5G map gives 64740 (operateur and operateur_infra),
    # with operateur_commercial ZEOP; every other ZEOP map gives 64704.
    # The value is kept; the name follows operateur_commercial.
    64740: "Zeop Mobile",
}

# Coverage level codes -> ARCEP's labels (documentation_couverture.md).
NIVEAUX = {"TBC": "Très bonne couverture", "BC": "Bonne couverture", "CL": "Couverture limitée"}

POINT_COLLECTIONS = {
    "mobile-sites": {"theme": "sites", "pattern": r"_sites_(Metropole|Outremer)\.csv$"},
    "qos-measurements": {"theme": "mesures_qualite_arcep", "pattern": r"_QoS_.*\.csv$"},
    "crowdsourcing-measurements": {"theme": "mesures_crowdsourcing", "pattern": r"_crowd_.*\.csv$"},
    "targeted-coverage-zones": {"theme": "dispositif_couverture_ciblee", "pattern": r"_dcc_.*_POI\.csv$"},
    "targeted-coverage-sites": {"theme": "dispositif_couverture_ciblee", "pattern": r"_dcc_.*_sites\.csv$"},
    "fixed-4g-sites": {"theme": "4G_fixe", "pattern": r"_4G[Ff]_.*_sites\.csv$"},
}

# The 5G site count table rides in mobile-sites as a second (non-spatial) asset.
SITES_5G_COUNTS = r"_sites_5G_historique_comptage\.csv$"

# Byte-identical duplicates upstream: in the 2026 Outremer campaign,
# voix_transports has the same ETag (MD5) as voix_habitations. The build
# drops a file whose ETag equals one already read, and records it.
COV_NAME = re.compile(r"^(\d{4}_T[1-4])_couv_([^_]+)_([^_]+)_(\w+?)\.gpkg\.7z$")

COLLECTION_IDS = [*COVERAGE.values(), *POINT_COLLECTIONS]


def coverage_parts(f: UpstreamFile) -> tuple[str, str, str, str]:
    """(vintage, territory, operator code, techno_usage) from a coverage file name."""
    m = COV_NAME.match(f.name)
    if not m:
        raise ValueError(f"unexpected coverage file name {f.name}")
    return m.group(1), m.group(2), m.group(3), m.group(4)


def collection_of(f: UpstreamFile) -> tuple[str, str | None] | None:
    """(collection id, item id or None) for an upstream file, or None."""
    if f.theme == "couvertures_theoriques":
        _v, terr, _op, tu = coverage_parts(f)
        if tu not in COVERAGE:
            raise ValueError(f"unknown coverage technology {tu} in {f.name}")
        if terr not in TERRITORIES:
            raise ValueError(f"unknown territory {terr} in {f.name}")
        return COVERAGE[tu], TERRITORIES[terr][0]
    if f.theme == "sites" and re.search(SITES_5G_COUNTS, f.name):
        return "mobile-sites", "counts"
    for cid, spec in POINT_COLLECTIONS.items():
        if f.theme == spec["theme"] and re.search(spec["pattern"], f.name):
            return cid, None
    return None


def group_files(files: dict[str, UpstreamFile]) -> dict[str, list[UpstreamFile]]:
    out: dict[str, list[UpstreamFile]] = {c: [] for c in COLLECTION_IDS}
    unmapped = []
    for f in files.values():
        c = collection_of(f)
        if c is None:
            unmapped.append(f.key)
            continue
        out[c[0]].append(f)
    if unmapped:
        raise SystemExit(f"upstream files with no collection: {unmapped}; update tools/spec.py")
    return {c: sorted(v, key=lambda f: f.key) for c, v in out.items() if v}
