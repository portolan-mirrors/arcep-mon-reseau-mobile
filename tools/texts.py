"""Collection prose. English, with ARCEP's French terms quoted.

Every quotation is from ARCEP's documentation files on data.arcep.fr or the
data.gouv.fr record (tools/columns.py lists the files). Numbers are not
written here: tools/make_catalog.py takes them from the build reports.
"""
from __future__ import annotations

from columns import DOCS

DATAGOUV = "https://www.data.gouv.fr/datasets/mon-reseau-mobile"
MRM = "https://monreseaumobile.arcep.fr/"
NEW_DEAL = "https://www.arcep.fr/cartes-et-donnees/suivi-du-new-deal-mobile.html"

_COV_COMMON = (
    "ARCEP: \"Les cartes de couverture théorique sont le produit de simulations numériques "
    "permettant d'estimer les zones du territoire où un accès au réseau devrait être possible\" "
    "(theoretical coverage maps are simulations of where network access should be possible). "
    "The operators produce them and ARCEP checks them by field tests; they are not measurements. "
    "One item per territory holds every operator's map for that territory, in the territory's "
    "own CRS, one row per commercial operator (`operateur_commercial`), network "
    "(`operateur_infra`), coverage level (where the map has levels) and (in metropolitan "
    "France) department. `operateur` is the network the coverage is on "
    "(`operateur_infra`); where an operator's customers roam on another network, the row's "
    "`operateur_commercial` names the operator selling the service."
)

_COV_LIMITS = [
    ("Les données sont collectées tous les trimestres (4G) ou tous les semestres (2G et 2G3G "
     "voix, 3G data) par l'Arcep auprès des opérateurs.", DOCS["COUV"]),
    ("À compter du T4 2026, dont la publication est prévue le 25 mars 2027 ... Le remplacement "
     "des cartes 2G3G par des cartes voix toutes technologies ... Les cartes 2G ne seront plus "
     "publiées à compter de l'arrêt du réseau 2G fin 2026.", DOCS["COUV"]),
]

TEXTS: dict[str, dict] = {
    "mobile-sites": {
        "title": "Mobile network sites (sites fournissant un service mobile)",
        "summary": ("Every 2G/3G/4G/5G site open commercially in France with an EIRP above 5 W, "
                    "one row per operator and site, with the technologies and 5G bands it carries."),
        "narrative": (
            "ARCEP: \"Les sites désignent les équipements, généralement placés sur des points hauts, "
            "nécessaires à la transmission radio des réseaux mobiles. Un site comporte d'ordinaire "
            "plusieurs antennes et peut comporter plusieurs technologies (2G, 3G, 4G, 5G). Certains "
            "sites sont partagés entre plusieurs opérateurs : on dit alors que le site est "
            "mutualisé.\" ([documentation_sites.md](" + DOCS["SITES"] + ")). The operators report "
            "their sites to ARCEP every quarter. The list covers sites \"ouverts commercialement en "
            "France, dont la puissance isotrope rayonnée équivalente (PIRE) est supérieure à 5W\". "
            "The metropolitan and overseas files are merged here; `source_file` says which a row "
            "came from. The collection also carries ARCEP's 5G site count table "
            "(`sites_5G_historique_comptage`) as a second, non-spatial Parquet asset."),
        "limitations": [
            ("Le reporting mensuel 5G n'est plus publié depuis juillet 2021 : il est possible de "
             "reconstituer la liste des sites 5G à date à partir des informations disponibles dans "
             "ce fichier sites général.", DOCS["SITES"]),
            ("Ces 6 champs ne sont présents que dans le fichier des sites de France métropolitaine "
             "et non dans le fichier des sites d'outre-mer.", DOCS["SITES"]),
        ],
        "mirror_notes": [
            "A shared site (mutualisé) is one row per operator, each with its own "
            "`id_station_anfr`; in the metropolitan file `id_site_partage` names the shared "
            "site.",
            "`x` and `y` are in a different projection in each territory; `xy_epsg` names it. "
            "The geometry is built from ARCEP's `latitude` and `longitude` (WGS 84), which are "
            "then dropped.",
            "Operator names differ from the coverage maps: the sites file writes `Orange` where "
            "the coverage table writes `Orange France`. Join on `code_op` = `operateur`.",
        ],
        "keywords": ["mobile sites", "antennas", "5G", "4G", "base stations"],
    },
    "qos-measurements": {
        "title": "ARCEP quality of service measurements (mesures de qualité de service)",
        "summary": ("Every drive-test and walk-test point of ARCEP's latest annual campaign, in "
                    "metropolitan France and overseas, for voice, SMS and data tests."),
        "narrative": (
            "ARCEP: \"Les données de qualité de service ... regroupent un ensemble de mesures "
            "réalisées sur le terrain par des agents mandatés par l'Arcep afin d'évaluer la "
            "qualité des réseaux des différents opérateurs mobiles à un instant donné. Ces données "
            "sont mesurées à la fois sur les axes de transports (axes routiers, axes ferrés, "
            "métros, etc.) et dans les zones d'habitation.\" ([documentation_qos_arcep.md]("
            + DOCS["QOS"] + ")). The campaign files are split by zone (Metropole, Outremer), "
            "usage (voix, data) and setting (habitations, transports); they share one header, "
            "so they are merged here and `source_file` keeps the split. Each row is one test; "
            "`protocole` says which, and the columns that test fills are listed in ARCEP's "
            "\"Clés de lecture\" table (for example VOIX fills the MOS and call columns, "
            "DOWNLOAD fills `bitrate_dl`). The geometry is the start point."),
        "limitations": [
            ("Lorsqu'une mesure n'est pas concernée par un champ, la valeur est à Null.",
             DOCS["QOS"]),
            ("2026 | Outre-mer - Zone Océan Indien | Septembre 2026 | Octobre 2026", DOCS["QOS"]),
        ],
        "mirror_notes": [
            "Only the newest campaign is mirrored. ARCEP keeps earlier campaigns, and a "
            "pre-2022 \"historique\" format, on data.arcep.fr.",
            "Upstream, `2026_QoS_Outremer_voix_transports.csv` is byte-identical to "
            "`2026_QoS_Outremer_voix_habitations.csv` (same MD5), and every row in it is "
            "INDOOR or OUTDOOR. It is read once; overseas voice tests in transport are not in "
            "the 2026 files.",
            "Numbers are parsed with a point or a comma as the decimal separator (the files mix "
            "both). Dates stay text as ARCEP writes them (DD/MM/YYYY). Text is trimmed: "
            "`situation` was written both `INTRAIN` and `INTRAIN `.",
        ],
        "keywords": ["quality of service", "drive test", "QoS", "throughput", "voice calls"],
    },
    "crowdsourcing-measurements": {
        "title": "Crowdsourced mobile measurements (mesures de crowdsourcing): Speedchecker",
        "summary": ("Throughput test points that the crowdsourcing company Speedchecker delivered "
                    "to ARCEP for the latest quarter, in the shared QoS format."),
        "narrative": (
            "ARCEP: \"Les mesures de crowdsourcing sont des mesures de qualité de service (QoS) "
            "des réseaux mobiles effectuées par des acteurs tiers.\" "
            "([documentation_crowdsourcing.md](" + DOCS["CROWD"] + ")). The newest quarter "
            "has two partners, Ookla and Speedchecker. Only Speedchecker is mirrored: ARCEP's "
            "documentation attaches a special warning to the Ookla data, \"The contents of this "
            "Ookla, LLC report are proprietary and may not be copied, redistributed, or used for "
            "commercial purposes ... without express written permission\", so this mirror does "
            "not redistribute it. The columns are those of ARCEP's QoS format; columns with no "
            "value in any row are dropped."),
        "limitations": [
            ("Les protocoles de mesure reconnus par l'Arcep sont décrits dans le kit du régulateur",
             DOCS["CROWD"]),
            ("La fréquence de publication de ces données peut dépendre du type de contrat passé "
             "avec le fournisseur.", DOCS["CROWD"]),
        ],
        "mirror_notes": [
            "The Ookla file of the same quarter is excluded on purpose (see the description); "
            "read it at the source under Ookla's terms.",
            "The file has no test date column; the data date is the delivery quarter.",
        ],
        "keywords": ["crowdsourcing", "Speedchecker", "throughput", "speed test"],
    },
    "targeted-coverage-zones": {
        "title": "Targeted coverage scheme: points to cover (dispositif de couverture ciblée, POI)",
        "summary": ("The points of interest (POI) that government decrees require the four "
                    "metropolitan operators to cover under the New Deal mobile's targeted "
                    "coverage scheme."),
        "narrative": (
            "ARCEP: \"Le dispositif de couverture ciblée fait partie des obligations du New Deal "
            "mobile. Il a pour objectif d'assurer la couverture de 5 000 zones par chacun des "
            "quatre opérateurs ... Chaque arrêté contient une liste de zones à couvrir. Les "
            "zones à couvrir sont materialisées par un ensemble de points d'intérêt (POI) qui "
            "devront être couverts dans un délai de 24 mois maximum par les opérateurs "
            "désignés.\" ([documentation_dcc.md](" + DOCS["DCC"] + "), [New Deal mobile]("
            + NEW_DEAL + ")). Columns `20801`, `20810`, `20815` and `20820` flag the operators "
            "designated for each point. Join to the sites of the same scheme on `id_dossier`."),
        "limitations": [
            ("Les coordonnées des 300 premiers points d'intérêts ne figurent pas dans les arrêtés "
             "et ont été recalculés à titre indicatif pour donner une information sur la zone à "
             "couvrir, mais ne constituent pas la zone.", DOCS["DCC"]),
        ],
        "mirror_notes": [
            "Rows with no coordinates keep their attributes and a NULL geometry.",
            "The source writes missing values as `NA`; they are NULL here.",
        ],
        "keywords": ["New Deal mobile", "targeted coverage", "white zones", "decrees"],
    },
    "targeted-coverage-sites": {
        "title": "Targeted coverage scheme: sites (dispositif de couverture ciblée, sites)",
        "summary": ("The sites planned or built to cover the targeted coverage zones, with the "
                    "operators involved, the lead operator and the deployment status."),
        "narrative": (
            "ARCEP: \"Ce fichier liste l'ensemble des sites permettant la couverture des zones "
            "identifiées par les pouvoirs publics en France métropolitaine dans le cadre du "
            "dispositif de couverture ciblée.\" ([documentation_dcc.md](" + DOCS["DCC"] + ")). "
            "ARCEP: \"Pour obtenir le nombre de site mis en service par opérateur : filtrer les "
            "données sur sites_mes=1 et comptabiliser les données de la colonne de chaque "
            "opérateur.\" The four status columns (`sites_mes`, `sites_6_mois`, "
            "`sites_6_24_mois`, `sites_attente_deploiement`) are mutually exclusive."),
        "limitations": [
            ("Certains sites sont partagés par plusieurs départements : dans ce cas, les champs "
             "region, departement et insee_dep contienne les noms ou codes de chaque territoire "
             "concerné séparés par \" / \".", DOCS["DCC"]),
        ],
        "mirror_notes": [
            "Sites with no coordinates yet (mostly sites not in service) keep their attributes "
            "and a NULL geometry; the README gives the count.",
        ],
        "keywords": ["New Deal mobile", "targeted coverage", "site deployment"],
    },
    "fixed-4g-sites": {
        "title": "Fixed 4G extension scheme: sites (dispositif d'extension de la 4G fixe)",
        "summary": ("The sites Orange and SFR must build to provide fixed 4G home internet in "
                    "up to 500 zones each, with their deployment status."),
        "narrative": (
            "ARCEP: \"Le dispositif d'extension de la 4G fixe fait partie des obligations du New "
            "Deal mobile. Orange et SFR sont tenus de participer au dispositif d'extension de la "
            "couverture « 4G fixe ». A ce titre, ils sont chacun tenus de fournir un service de "
            "« 4G fixe » sur un maximum de 500 zones identifiées par arrêtés du ministre chargé "
            "des communications électroniques, grâce à l'installation de nouveaux sites 4G.\" "
            "([documentation_4Gf.md](" + DOCS["4GF"] + ")). Each point is the centroid of a "
            "zone to cover (\"barycentre de la zone à couvrir\")."),
        "limitations": [
            ("Orange et SFR ont deux ans à partir de la date de publication des arrêtés pour "
             "couvrir les zones identifiées.", DOCS["4GF"]),
        ],
        "mirror_notes": [
            "Each line of the source ends with a separator, which adds an empty unnamed column; "
            "it is dropped.",
            "`date_publication_arrete` stays text as ARCEP writes it (for example `28-déc-19`).",
        ],
        "keywords": ["New Deal mobile", "fixed 4G", "home internet"],
    },
}

_COV = {
    "coverage-2g-voice": ("2G voice", "2G voix",
                          "Where a 2G network should carry calls and SMS, by operator and level."),
    "coverage-2g3g-voice": ("2G/3G voice", "2G3G voix",
                            "Where 2G or 3G together should carry calls and SMS, by operator and level."),
    "coverage-3g-data": ("3G data", "3G data",
                         "Where a 3G network should carry mobile data, by operator; no levels."),
    "coverage-4g-data": ("4G data", "4G data",
                         "Where a 4G network should carry mobile data, by operator and "
                         "level."),
    "coverage-5g-data": ("5G data", "5G data",
                         "Where a 5G network should carry mobile data, by operator, in the "
                         "territories ARCEP has 5G maps for; no levels."),
}

for cid, (label, fr, summary) in _COV.items():
    notes = [
        "Operator names in `operateur_nom` come from ARCEP's operator table in "
        "documentation_couverture.md.",
        "Values are unchanged except that empty strings are NULL (a map with no coverage "
        "levels leaves `niveau` empty).",
    ]
    limits = list(_COV_LIMITS)
    if cid == "coverage-2g-voice":
        limits.append(("La carte 2G de Free Mobile en Métropole n'est plus publiée depuis le 2024 "
                       "T4", DOCS["COUV"]))
    if cid == "coverage-4g-data":
        limits.append(("Pour le périmètre France métropolitaine : les couvertures 4G jusqu'au "
                       "2024 T4 ne sont pas définies par niveau de qualité, les couvertures 4G à "
                       "partir du 2025 T1 sont définies par niveau de qualité. Pour le périmètre "
                       "France d'outremer : les couvertures 4G ne sont pas définies par niveau de "
                       "qualité", DOCS["COUV"]))
    if cid == "coverage-5g-data":
        limits.append(("Les cartes 5G ne sont actuellement pas mises à disposition.", DOCS["COUV"]))
        notes.append("ARCEP's documentation says the 5G maps are not published, yet ARCEP's "
                     "store holds 5G maps for the territories listed under Contents. ARCEP "
                     "refreshes each territory on its own schedule, so the items can hold "
                     "different vintages; each item's datetime and `date` column give its own.")
    TEXTS[cid] = {
        "title": f"Theoretical {label} coverage (couverture théorique {fr})",
        "summary": summary,
        "narrative": _COV_COMMON + (
            " ARCEP's coverage levels: \"TBC: Très bonne couverture\", \"BC: Bonne couverture\", "
            "\"CL: Couverture limitée\" ([documentation_couverture.md](" + DOCS["COUV"] + "))."
            if cid != "coverage-3g-data" and cid != "coverage-5g-data" else
            " These maps have no coverage levels."),
        "limitations": limits,
        "mirror_notes": notes,
        "keywords": ["mobile coverage", label, "coverage map", "operators"],
    }


# Operator codes in the coverage maps that ARCEP's coverage operator table
# (documentation_couverture.md) does not list as the map gives them.
# tools/make_catalog.py adds a note for each code a collection's data holds.
CODE_NOTES = {
    64704: ("Code 64704 (Zeop Mobile, La Réunion) is not in ARCEP's coverage operator table; "
            "its name comes from `nom_op` in ARCEP's overseas sites file, which gives the same "
            "code."),
    64740: ("Code 64740 is as the Zeop 5G map gives it, in `operateur` and in `operateur_infra` "
            "(where other maps give a short code); every other Zeop map gives 64704. The name "
            "Zeop Mobile follows the map's `operateur_commercial` ZEOP. The row is Zeop's own "
            "coverage, not roaming, although `operateur_commercial = operateur_infra` is false "
            "for it."),
    34003: ("Code 34003 (UTS, Saint-Martin) is as the maps give it; ARCEP's coverage operator "
            "table lists UTS as 34012, its QoS table as 34003."),
}


# Added by tools/make_catalog.py when a coverage report shows roaming rows
# (more operateur_commercial rows than operateur_infra rows for an operator).
ROAMING_NOTE = ("Coverage an operator sells through roaming on another network is filed under "
                "the host network's code: such a row has the host's `operateur` and "
                "`operateur_infra` and the roaming operator's `operateur_commercial` ({which}). "
                "Group by `operateur_commercial` for what each operator sells, and filter "
                "`operateur_commercial = operateur_infra` for each network's own coverage.")
# Added when the overseas items of a 4G report have coverage levels, which
# ARCEP's documentation (quoted under Known limitations) says they lack.
OVERSEAS_4G_LEVELS_NOTE = ("ARCEP's documentation says the overseas 4G maps have no coverage "
                           "levels, but the overseas maps mirrored here give TBC, BC and CL rows, "
                           "as the metropolitan maps do.")
