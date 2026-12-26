"""MapLibre styles for each collection, written by tools/make_catalog.py.

``coverage_styles`` and ``point_styles`` return the styles of a collection, each with id,
title, whether it is the default, the style JSON, and ``checks``: the
(column, labels) pairs its ``match`` expressions colour by.
tests/test_layout.py holds every label to the values tools/build.py measured,
so a legend never lists a value the data does not have.

The browser derives a legend only from a ``fill`` layer whose ``fill-color``
is a ``match`` or ``step`` expression. The coverage styles are fill layers
with a legend; the point styles are circle layers, which get no legend, and
their descriptions say what each colour means.

The PMTiles source href is relative to the style file (``styles/x.json`` ->
``../<cid>.pmtiles``).
"""
from __future__ import annotations

# make_catalog.py replaces this with the collection attribution, which names the vintage.
ATTRIBUTION = "Arcep, Mon réseau mobile"

# Commercial names of the four metropolitan operators, as tools/spec.py
# gives them, and the colour each gets wherever operators are compared.
METRO = [(20801, "Orange France", "#ff7900"), (20810, "SFR", "#d7191c"),
         (20820, "Bouygues Telecom", "#1f78b4"), (20815, "Free Mobile", "#6a3d9a")]
# Each metropolitan operator's short code in the coverage maps'
# operateur_commercial and operateur_infra, as the 2026 files give them.
METRO_SHORT = {20801: "OF", 20810: "SFR0", 20820: "BOUY", 20815: "FREE"}
# Coverage an operator offers through roaming on another operator's network
# (operateur_commercial differs from operateur_infra).
ROAMING_COLOUR = "#737373"
OTHER_COLOURS = ["#1b9e77", "#a6761d", "#e7298a", "#66a61e", "#e6ab02", "#7570b3",
                 "#17becf", "#8c564b", "#bcbd22", "#525252", "#9e0142"]

# One sequential palette per technology, darkest for the best level, so the
# sibling coverage collections do not read as one dataset.
LEVEL_PALETTES = {
    "coverage-2g-voice": ("#006d2c", "#41ab5d", "#a1d99b"),
    "coverage-2g3g-voice": ("#54278f", "#807dba", "#bcbddc"),
    "coverage-3g-data": ("#a63603", "#f16913", "#fdae6b"),
    "coverage-4g-data": ("#08519c", "#4292c6", "#9ecae1"),
    "coverage-5g-data": ("#a50f15", "#ef3b2c", "#fc9272"),
}
LEVELS = ["Très bonne couverture", "Bonne couverture", "Couverture limitée"]


def lower_first(text: str) -> str:
    """'Theoretical 2G voice coverage' -> 'theoretical 2G voice coverage'."""
    return text[:1].lower() + text[1:]


def _style(cid: str, name: str, desc: str, layers: list, maxzoom: int) -> dict:
    return {"version": 8, "name": name, "metadata": {"portolan:description": desc},
            "sources": {cid: {"type": "vector", "url": f"pmtiles://../{cid}.pmtiles",
                              "minzoom": 0, "maxzoom": maxzoom, "attribution": ATTRIBUTION}},
            "layers": layers}


def _match(col: str, pairs: list[tuple], fallback: str) -> list:
    expr: list = ["match", ["get", col]]
    for value, colour in pairs:
        expr += [value, colour]
    return expr + [fallback]


def _measured(profile: list) -> list:
    return [v for v, _n in profile if v is not None]


def _operators(rep: dict) -> list[str]:
    """Operator names in the coverage collection, metropolitan ones first."""
    names: dict[str, int] = {}
    for item in rep["items"].values():
        for v, n in item["profiles"]["operateur_nom"]:
            if v is not None:
                names[v] = names.get(v, 0) + n
    metro = [m[1] for m in METRO if m[1] in names]
    return metro + sorted(n for n in names if n not in metro)


def _levels(rep: dict, codes: set[int] | None = None) -> list[str]:
    """Level labels present, over every item (or only metropole, where they exist)."""
    found = set()
    for item in rep["items"].values():
        found.update(_measured(item["profiles"]["niveau_libelle"]))
    return [lv for lv in LEVELS if lv in found]


def _op_colours(names: list[str]) -> list[tuple[str, str]]:
    metro = {m[1]: m[2] for m in METRO}
    others = iter(OTHER_COLOURS)
    return [(n, metro.get(n) or next(others)) for n in names]


def _roaming(rep: dict, short: str) -> bool:
    """True when the metropolitan map has rows where ``short`` is the commercial
    operator on another operator's network: more commercial rows than own rows."""
    p = rep["items"]["metropole"]["profiles"]
    com = dict(map(tuple, p.get("operateur_commercial") or []))
    infra = dict(map(tuple, p.get("operateur_infra") or []))
    return com.get(short, 0) > infra.get(short, 0)


def coverage_styles(cid: str, rep: dict, title: str) -> list[dict]:
    mz = rep["pmtiles"]["maxzoom"]
    names = _operators(rep)
    levels = _levels(rep)
    pal = dict(zip(LEVELS, LEVEL_PALETTES[cid]))
    has_metro = "metropole" in rep["items"]
    out = []
    metro_present = [m for m in METRO if m[1] in names] if has_metro else []
    for code, name, colour in metro_present:
        short = METRO_SHORT[code]
        roams = _roaming(rep, short)
        own = ["all", ["==", ["get", "operateur_commercial"], short],
               ["==", ["get", "operateur_infra"], short]]
        if levels:
            fill = _match("niveau_libelle", [(lv, pal[lv]) for lv in levels], "#bdbdbd")
            checks = [("niveau_libelle", levels)]
            desc = (f"{name} ({code}) {lower_first(title)} in metropolitan France on its own "
                    "network, coloured by ARCEP's coverage level (niveau): " +
                    ", ".join(f"{lv} ({k})" for k, lv in
                              zip(("TBC", "BC", "CL"), LEVELS) if lv in levels) + ".")
        else:
            fill = _match("operateur_infra", [(short, colour)], "#bdbdbd")
            checks = [("operateur_infra", [short])]
            desc = (f"{name} ({code}) {lower_first(title)} in metropolitan France on its own "
                    f"network, in {colour}. ARCEP's maps for this technology have no coverage "
                    "level.")
        layers = [{"id": "coverage", "type": "fill", "source": cid, "source-layer": "coverage",
                   "filter": own, "paint": {"fill-color": fill, "fill-opacity": 0.75}}]
        if roams:
            desc += (f" Coverage {name} offers through roaming on another operator's network "
                     f"(operateur_commercial {short}, a different operateur_infra) is drawn "
                     f"in grey ({ROAMING_COLOUR}) beneath it.")
            layers.insert(0, {"id": "roaming", "type": "fill", "source": cid,
                              "source-layer": "coverage",
                              "filter": ["all", ["==", ["get", "operateur_commercial"], short],
                                         ["!=", ["get", "operateur_infra"], short]],
                              "paint": {"fill-color": ROAMING_COLOUR, "fill-opacity": 0.5}})
        desc += " Overseas maps are drawn by the all-operators style."
        sid = name.lower().replace(" ", "-")
        out.append({
            "id": sid, "title": f"{name}: {lower_first(title)}",
            "default": code == 20801,
            "checks": checks,
            "json": _style(cid, f"{name}: {title}", desc, layers, mz),
        })
    pairs = _op_colours(names)
    # Roaming rows (a commercial operator on another operator's network, whose
    # operateur_infra is itself a commercial code) are left out, so each
    # network is painted once. The Zeop 5G row's operateur_infra is 64740,
    # not a short code, and it is Zeop's own coverage, so it stays.
    shorts = sorted({v for it in rep["items"].values()
                     for v in _measured(it["profiles"].get("operateur_commercial") or [])})
    own_only = ["!", ["all", ["!=", ["get", "operateur_commercial"], ["get", "operateur_infra"]],
                      ["in", ["get", "operateur_infra"], ["literal", shorts]]]]
    desc = ("Every network operator's own map (operateur) drawn on top of the others, each in "
            "its own colour at low opacity, in metropolitan France and the overseas "
            "territories. Darker areas are covered by more networks. Coverage an operator "
            "sells through roaming on another network is left out, since it adds no network. "
            "Operators: " + ", ".join(names) + ".")
    out.append({
        "id": "all-operators", "title": f"All operators: {lower_first(title)}",
        "default": not metro_present,
        "checks": [("operateur_nom", names)],
        "json": _style(cid, f"All operators: {title}", desc, [
            {"id": "coverage", "type": "fill", "source": cid, "source-layer": "coverage",
             "filter": own_only,
             "paint": {"fill-color": _match("operateur_nom", pairs, "#bdbdbd"),
                       "fill-opacity": 0.3}}], mz),
    })
    return out


RADIUS = ["interpolate", ["linear"], ["zoom"], 3, 1.2, 8, 2.5, 12, 5]


def _circles(cid: str, colour, filt=None) -> dict:
    layer = {"id": cid, "type": "circle", "source": cid, "source-layer": cid,
             "paint": {"circle-color": colour, "circle-radius": RADIUS,
                       "circle-stroke-width": 0.3, "circle-stroke-color": "#ffffff",
                       "circle-opacity": 0.85}}
    if filt:
        layer["filter"] = filt
    return layer


def point_styles(cid: str, rep: dict) -> list[dict]:
    mz = rep["pmtiles"]["maxzoom"]
    prof = rep["profiles"]
    out = []
    if cid == "mobile-sites":
        vals = _measured(prof["site_5g"])
        out.append({"id": "5g-sites", "title": "Sites with 5G", "default": True,
                    "checks": [("site_5g", vals)],
                    "json": _style(cid, "Sites with 5G",
                                   "Each site, magenta where it is equipped for 5G (site_5g = 1) "
                                   "and grey otherwise. Circle layer: no legend.",
                                   [_circles(cid, _match("site_5g", [(1, "#c51b7d"), (0, "#9e9e9e")],
                                                         "#9e9e9e"))], mz)})
        names = [v for v in _measured(prof["nom_op"])]
        pairs = [(n, c) for n, c in (("Orange", "#ff7900"), ("SFR", "#d7191c"),
                                     ("Bouygues Telecom", "#1f78b4"), ("Free Mobile", "#6a3d9a"))
                 if n in names]
        out.append({"id": "operator", "title": "Sites by operator", "default": False,
                    "checks": [("nom_op", [p[0] for p in pairs])],
                    # The overseas operators share the fallback colour on purpose.
                    "exhaustive": False,
                    "json": _style(cid, "Sites by operator",
                                   "Each site coloured by operator (nom_op): Orange orange, SFR "
                                   "red, Bouygues Telecom blue, Free Mobile purple, overseas "
                                   "operators teal. A site shared by several operators is one "
                                   "row per operator, so the circles overlap. Circle layer: no "
                                   "legend.",
                                   [_circles(cid, _match("nom_op", pairs, "#1b9e77"))], mz)})
    elif cid in ("qos-measurements", "crowdsourcing-measurements"):
        # Every measured protocol gets a colour while the palette lasts; any
        # beyond it is drawn grey, and the description says so.
        protos = _measured(prof["protocole"])
        pairs = list(zip(protos, OTHER_COLOURS))
        extra = protos[len(pairs):]
        out.append({"id": "protocol", "title": "Measurements by test protocol", "default": True,
                    "checks": [("protocole", [p for p, _c in pairs])],
                    "exhaustive": not extra,
                    "json": _style(cid, "Measurements by test protocol",
                                   "Each measurement at its start point, coloured by test "
                                   "protocol (protocole): " +
                                   ", ".join(f"{p} {c}" for p, c in pairs) +
                                   (f"; {', '.join(extra)} grey" if extra else "") +
                                   ". Circle layer: no legend.",
                                   [_circles(cid, _match("protocole", pairs, "#bdbdbd"))], mz)})
        ops = _measured(prof["operator"])
        metro = {"Orange": "#ff7900", "SFR": "#d7191c", "Bouygues": "#1f78b4",
                 "Bouygues Telecom": "#1f78b4", "Free": "#6a3d9a", "Free Mobile": "#6a3d9a"}
        others = iter(OTHER_COLOURS)
        opairs = [(o, metro.get(o) or next(others, None)) for o in ops]
        oextra = [o for o, c in opairs if c is None]
        opairs = [(o, c) for o, c in opairs if c is not None]
        out.append({"id": "operator", "title": "Measurements by operator", "default": False,
                    "checks": [("operator", [o for o, _c in opairs])],
                    "exhaustive": not oextra,
                    "json": _style(cid, "Measurements by operator",
                                   "Each measurement coloured by the operator tested (operator): "
                                   + ", ".join(f"{o} {c}" for o, c in opairs) +
                                   (f"; {', '.join(oextra)} grey" if oextra else "") +
                                   ". Circle layer: no legend.",
                                   [_circles(cid, _match("operator", opairs, "#bdbdbd"))], mz)})
    elif cid in ("targeted-coverage-sites", "fixed-4g-sites"):
        vals = _measured(prof["sites_mes"])
        out.append({"id": "in-service", "title": "Sites in service", "default": True,
                    "checks": [("sites_mes", vals)],
                    "json": _style(cid, "Sites in service",
                                   "Each planned site, green where ARCEP records it as in "
                                   "service (sites_mes = 1) and orange where it is not yet "
                                   "(sites_mes = 0). Circle layer: no legend.",
                                   [_circles(cid, _match("sites_mes", [(1, "#1a9850"),
                                                                        (0, "#f46d43")],
                                                         "#9e9e9e"))], mz)})
        if cid == "targeted-coverage-sites":
            measured = _measured(prof["op_leader"])
            leads = [m for m in METRO if m[0] in measured]
            # ARCEP: op_leader 0 means the lead operator is not yet determined.
            if 0 in measured:
                leads.append((0, "not yet determined", "#9e9e9e"))
            out.append({"id": "lead-operator", "title": "Sites by lead operator",
                        "default": False, "checks": [("op_leader", [m[0] for m in leads])],
                        "json": _style(cid, "Sites by lead operator",
                                       "Each planned site coloured by the operator leading its "
                                       "deployment (op_leader): " +
                                       ", ".join(f"{m[1]} ({m[0]}) {m[2]}" for m in leads) +
                                       "; any other code black. Circle layer: no legend.",
                                       [_circles(cid, _match("op_leader",
                                                             [(m[0], m[2]) for m in leads],
                                                             "#000000"))], mz)})
    elif cid == "targeted-coverage-zones":
        named = [v for v in ("France Mobile", "ZBCB", "800 sites stratégiques")
                 if v in _measured(prof["origine_zone"])]
        pairs = list(zip(named, ("#e41a1c", "#377eb8", "#4daf4a")))
        out.append({"id": "programme", "title": "Points by earlier programme", "default": True,
                    "checks": [("origine_zone", named)],
                    # Zones from the decrees themselves share the dark grey
                    # fallback on purpose; only the earlier programmes get colours.
                    "exhaustive": False,
                    "json": _style(cid, "Points by earlier programme",
                                   "Each point to cover, coloured where its zone comes from an "
                                   "earlier coverage programme (origine_zone): " +
                                   ", ".join(f"{p} {c}" for p, c in pairs) +
                                   "; other points dark grey. Circle layer: no legend.",
                                   [_circles(cid, _match("origine_zone", pairs, "#525252"))],
                                   mz)})
    return out
