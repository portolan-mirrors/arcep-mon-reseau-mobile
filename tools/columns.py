"""Column meanings, quoted from ARCEP's documentation files.

Each entry is (English gloss, ARCEP's French definition quoted verbatim, the
documentation file it comes from). The English is this mirror's reading of the
French and adds nothing the French does not say; the French is the authority.
Columns this mirror adds are marked MIRROR, with how they are derived.

Sources (all under https://data.arcep.fr/mobile/, redirected to the OVH bucket):
  SITES  sites/documentation_sites.md
  COUV   couvertures_theoriques/documentation_couverture.md
  QOS    mesures_qualite_arcep/documentation_qos_arcep.md
  CROWD  mesures_crowdsourcing/documentation_crowdsourcing.md
  DCC    dispositif_couverture_ciblee/documentation_dcc.md
  4GF    4G_fixe/documentation_4Gf.md
"""
from __future__ import annotations

DOC_BASE = "https://data.arcep.fr/mobile/"
DOCS = {
    "SITES": DOC_BASE + "sites/documentation_sites.md",
    "COUV": DOC_BASE + "couvertures_theoriques/documentation_couverture.md",
    "QOS": DOC_BASE + "mesures_qualite_arcep/documentation_qos_arcep.md",
    "CROWD": DOC_BASE + "mesures_crowdsourcing/documentation_crowdsourcing.md",
    "DCC": DOC_BASE + "dispositif_couverture_ciblee/documentation_dcc.md",
    "4GF": DOC_BASE + "4G_fixe/documentation_4Gf.md",
}

MIRROR = "MIRROR"
GEOM = "Point geometry"

SITES = {
    "code_op": ("Operator code (MCC and MNC, 5 digits).", "Code de l'opérateur"),
    "nom_op": ("Operator's commercial name.", "Nom commercial de l'opérateur"),
    "num_site": ("Site identifier in the operator's information system.",
                 "Identifiant du site issu du SI de l'opérateur"),
    "id_site_partage": ("Identifier of a site shared between operators (metropolitan file only).",
                        "Identifiant du site mutualisé entre opérateurs"),
    "id_station_anfr": ("ANFR (Agence nationale des fréquences) station identifier.",
                        "Identifiant de station ANFR (Agence Nationale des Fréquences)"),
    "x": ("x coordinate in the projection of the site's territory (see `xy_epsg`).",
          "Coordonnée x dans le système de projection en vigueur"),
    "y": ("y coordinate in the projection of the site's territory (see `xy_epsg`).",
          "Coordonnée y dans le système de projection en vigueur"),
    "nom_reg": ("Region name (official geographic code of the current year).",
                "Nom de la région d'implantation du site (Code Officiel Géographique de l'année courante)"),
    "nom_dep": ("Department name.", "Nom du département d'implantation du site (Code Officiel Géographique de l'année courante)"),
    "insee_dep": ("INSEE department code (text: 01, 2A, 971...).",
                  "Code du département d'implantation du site (Code Officiel Géographique de l'année courante)"),
    "nom_com": ("Commune name.", "Nom de la commune d'implantation du site (Code Officiel Géographique de l'année courante)"),
    "insee_com": ("INSEE commune code (text).",
                  "Code Insee de la commune d'implantation du site (Code Officiel Géographique de l'année courante)"),
    "site_2g": ("1 if the site carries 2G, 0 if not.", "Equipement du site en technologie 2G"),
    "site_3g": ("1 if the site carries 3G, 0 if not.", "Equipement du site en technologie 3G"),
    "site_4g": ("1 if the site carries 4G, 0 if not.", "Equipement du site en technologie 4G"),
    "site_5g": ("1 if the site carries 5G, 0 if not.", "Equipement du site en technologie 5G"),
    "mes_4g_trim": ("1 if the site was equipped with 4G during the last quarter (metropolitan file only).",
                    "Equipement du site en technologie 4g au cours du dernier trimestre"),
    "site_ZB": ("1 if the site comes from the 'zones blanches – centres-bourgs' programme (metropolitan file only).",
                "Site issu du programme \"zones blanches – centres-bourgs\""),
    "site_DCC": ("1 if the site comes from the targeted coverage scheme (metropolitan file only).",
                 "Site issu du \"Dispositif de Couverture Ciblée\""),
    "site_strategique": ("1 if the site comes from the 'France Mobile' programme (metropolitan file only).",
                         "Site issu du programme \"France Mobile\""),
    "site_capa_240mbps": ("1 if the site's theoretical maximum capacity is 240 Mbit/s or more (metropolitan file only).",
                          "Site dont la capacité maximum théorique est supérieure ou égale à 240 Mbs"),
    "date_ouverturecommerciale_5g": ("Date 5G first opened commercially on the site (text: an ISO timestamp such as "
                                     "2025-02-10T00:00:00Z in the metropolitan file, YYYY-MM-DD in the overseas "
                                     "file; `left(date_ouverturecommerciale_5g, 10)::DATE` reads both).",
                                     "Date de la première ouverture commerciale de la 5G sur le site"),
    "site_5g_700_m_hz": ("1 if the site has 5G in the 700 MHz band.", "Site 5G sur la bande de fréquences 700 Mhz"),
    "site_5g_800_m_hz": ("1 if the site has 5G in the 800 MHz band.", "Site 5G sur la bande de fréquences 800 Mhz"),
    "site_5g_1800_m_hz": ("1 if the site has 5G in the 1800 MHz band.", "Site 5G sur la bande de fréquences 1800 Mhz"),
    "site_5g_2100_m_hz": ("1 if the site has 5G in the 2100 MHz band.", "Site 5G sur la bande de fréquences 2100 Mhz"),
    "site_5g_3500_m_hz": ("1 if the site has 5G in the 3500 MHz band.", "Site 5G sur la bande de fréquences 3500 Mhz"),
    "xy_epsg": ("MIRROR: EPSG code of `x` and `y`, from ARCEP's projection table by `insee_dep` "
                "(2154 metropolitan France, 5490 Guadeloupe and Martinique, 2972 Guyane, 2975 La Réunion, "
                "4471 Mayotte, 32620 Saint-Barthélemy and Saint-Martin).", None),
    "source_file": ("MIRROR: the ARCEP file this row was read from (the metropolitan or the overseas "
                    "site list).", None),
}

COUNTS = {
    "NIVGEO": ("Geographic level: FRNAT (all of France), ZONE (metropolitan vs overseas), REG (region), DEP (department).",
               "Niveau géographique"),
    "CODGEO": ("Code of the geographic unit: FRNAT, FRMET or FROM for ZONE, or the INSEE region or department code.",
               "Code de l'entité géographique (Code Officiel Géographique de l'année courante)"),
    "LIBGEO": ("Name of the geographic unit.", "Libellé de l'entité géographique (Code Officiel Géographique de l'année courante)"),
    "nom_operateur": ("Operator's commercial name.", "Nom commercial de l'opérateur"),
    "date": ("Count date (YYYY-MM-DD, text): month ends from 2020-11-30 to 2021-06-30, then quarter ends.",
             "Date du comptage"),
    "nb_sites5G_freq_700_MHz": ("Number of 5G sites equipped in the 700 MHz band.",
                                "Nombre de sites 5G équipés sur les bandes de fréquences 700 MhZ"),
    "nb_sites5G_freq_1800_MHz": ("Number of 5G sites equipped in the 1800 MHz band.",
                                 "Nombre de sites 5G équipés sur les bandes de fréquences 1800 MhZ"),
    "nb_sites5G_freq_2100_MHz": ("Number of 5G sites equipped in the 2100 MHz band. ARCEP's documentation lists "
                                 "`nb_sites5G_freq_1800_MHz` here; the 2026 T3 file has this column instead.", None),
    "nb_sites5G_freq_3500_MHz": ("Number of 5G sites equipped in the 3500 MHz band.",
                                 "Nombre de sites 5G équipés sur les bandes de fréquences 3500 MhZ"),
    "nb_sites5G_total": ("Total number of 5G sites; a site on several bands counts once, so it can be less than the sum.",
                         "Nombre de sites 5G total"),
}

COVERAGE = {
    "operateur": ("Operator code: MCC and MNC concatenated (5 digits). In the 2026 maps it is the "
                  "network operator (`operateur_infra`), also on roaming rows.",
                  "Concaténation des code MCC et MNC de l'opérateur"),
    "operateur_commercial": ("Short code of the commercial operator (coverage through roaming).",
                             "Abbréviation du nom de l'opérateur commercial (couverture en itinérance)"),
    "operateur_infra": ("Short code of the infrastructure operator (own coverage).",
                        "Abbréviation du nom de l'opérateur d'infrastructure (couverture propre)"),
    "date": ("Quarter end date the map describes (YYYY-MM-DD, text).", "Date butoir du trimestre"),
    "techno": ("Technology of the coverage map: 2G, 2G3G, 3G, 4G (and 5G in the overseas 5G maps).",
               "Technologie de la couverture"),
    "usage": ("Usage: voix (voice and SMS) or data.", "Usage de la couverture"),
    "niveau": ("Coverage level: TBC (très bonne couverture, very good), BC (bonne couverture, good), "
               "CL (couverture limitée, limited). NULL where the map has no levels: 3G data and the 5G "
               "maps.",
               "Niveau de qualité de la couverture : couverture limitée, bonne couverture, très bonne couverture"),
    "dept": ("INSEE department code (text). In metropolitan France each feature is one department.",
             "Code INSEE du département"),
    "operateur_nom": ("MIRROR: commercial name of `operateur`, from ARCEP's operator table in "
                      "documentation_couverture.md; any code the table lists differently or not at all is explained under Known limitations.", None),
    "niveau_libelle": ("MIRROR: ARCEP's label for `niveau` (Très bonne couverture, Bonne couverture, "
                       "Couverture limitée), from documentation_couverture.md; NULL where `niveau` is NULL.", None),
    "source_file": ("MIRROR: the ARCEP archive this row was read from.", None),
}

MEASURES = {
    "acess_duration": ("Web page access time (s).", "Durée d'accès au site web (en seconde)"),
    "average_mos_couple": ("Mean MOS score of the caller-callee pair.", "Note MOS moyenne du couple appelant-appelé"),
    "axis": ("Transport axis type: intercites_ter, metros, routes, tgv, tgv_internationaux, transiliens_rer.",
             "Type d'axe de transport"),
    "axis_name": ("Axis label.", "Label de l'axe"),
    "axis_precision": ("Detail, for example direction of travel on the axis.",
                       "Précisions : exemple, sens de circulation sur l'axe"),
    "band_serving": ("Band on the receiving phone (MHz).", "Bande sur le mobile recepteur (en MHz)"),
    "band_start": ("Band when the call started (MHz).", "Bande au lancement de l'appel (en MHz)"),
    "bitrate_dl": ("Measured downlink throughput (Mbit/s).", "Débit mesuré en downlink (en Mbit/s)"),
    "bitrate_ul": ("Measured uplink throughput (Mbit/s).", "Débit mesuré en uplink (en Mbit/s)"),
    "call_direction": ("Call direction: entrant (MTC) or sortant (MOC).",
                       "Sens de l'appel : MOC (sortant) ou MTC (entrant)"),
    "call_number": ("Call number in the running script.", "Numéro d'appel sur le script en cours"),
    "call_setup_time_to_alerting": ("Call set-up time to first ring (s).",
                                    "Temps d'établissement de l'appel après la première sonnerie (en seconde)"),
    "call_type": ("Operator pair, caller - callee.", "Couple d'opérateurs. APPELANT-APPELE"),
    "cell_id": ("Cell identifier at the time of the measurement.",
                "CellId (identifiant de la cellule) au moment de la mesure"),
    "crspa": ("1 if a 2-minute call had no audible disturbance (CRSPA), 0 if not.",
              "1 si communication de 2 minutes sans perturbations audibles (CRSPA), 0 sinon"),
    "date_end": ("End date of the measurement (DD/MM/YYYY, text).", "Date de fin de la mesure"),
    "date_start": ("Start date of the measurement (DD/MM/YYYY, text).", "Date de début de la mesure"),
    "date_time_end": ("End date and time (DD/MM/YYYY hh:mm:ss.s, text).", "Date et heure de fin de la mesure"),
    "date_time_start": ("Start date and time (DD/MM/YYYY hh:mm:ss.s, text).", "Date et heure du début de la mesure"),
    "descoping": ("1 if the measurement was descoped, 0 if not.", "Descopage 0 pour non, 1 pour oui"),
    "descoping_reason": ("Reason for descoping.", "Raison du descopage"),
    "detail": ("Measurement detail.", "Détail de la mesure"),
    "dialed_number": ("Number dialled.", "Numéro appelé"),
    "dl_superior_3mbps": ("1 if the downlink throughput on a 250 MB file exceeded 3 Mbit/s.",
                          "Débit descendant sur fichier 250Mo supérieur à 3Mbps (1 si OK, 0 sinon)"),
    "dl_volume": ("Downlink volume transferred (MB).", "Volume transféré en downlink (en Mo)"),
    "download_ok": ("1 if the 5 MB file was fully received within 30 s.",
                    "Fichier intégralement reçu (DLH) dans un délai de 30s (1 si OK, 0 sinon). Le fichier fait 5 Mo."),
    "ec_n0": ("Ec/N0 at the time of the measurement.",
              "EC/N0 (downlink carrier-to-interference ratio) au moment de la mesure"),
    "helicopter_measure": ("1 if measured by helicopter.", "1 si mesuré par helicoptère, 0 sinon"),
    "hour_end": ("End time (hh:mm:ss, text).", "Heure de fin de la mesure"),
    "hour_start": ("Start time (hh:mm:ss, text).", "Heure de début de la mesure"),
    "id_measure": ("Measurement number.", "Numéro de la mesure"),
    "id_sending_terminal": ("Phone identifier: operator plus a unique code.",
                            "Identifiant du mobile : Operateur + code unique"),
    "imei": ("IMEI of the test phone.", "Code IMEI (International Mobile Equipment Identity) du téléphone"),
    "imsi": ("IMSI of the test phone.", "Code IMSI (International Mobile Subscriber Identity) du téléphone"),
    "insee_com": ("INSEE code of the commune of the measurement (text).",
                  "Code INSEE de la commune dans laquelle a été réalisée la mesure"),
    "insee_dep": ("INSEE code of the department of the measurement (text).",
                  "Code INSEE du département dans lequel a été réalisée la mesure"),
    "intra_inter_op_couple": ("Intra- or inter-operator call pair.", "Couple d'appel Intra/Inter-Opérateurs"),
    "lac": ("Location Area Code at the time of the measurement.",
            "LAC (Location Area Code) au moment de la mesure"),
    "latency_result": ("Measured latency (ms).", "Latence mesurée (en millisecondes)"),
    "latitude_end": ("Latitude at the end of the measurement (WGS 84).", "Latitude à la fin de la mesure"),
    "latitude_start": ("Latitude at the start of the measurement (WGS 84); the geometry is built from it.",
                       "Latitude au début de la mesure"),
    "list_mos": ("List of MOS scores measured during the test (text).", "Liste des MOS mesurés durant le test"),
    "loaded_in_less_10_secondes": ("1 if the web page loaded in under 10 s.",
                                   "Accès au site internet dans un délai inférieur à 10s (1 si OK, 0 sinon)"),
    "loaded_in_less_5_secondes": ("1 if the web page loaded in under 5 s.",
                                  "Accès au site internet dans un délai inférieur à 5s (1 si OK, 0 sinon)"),
    "longitude_end": ("Longitude at the end of the measurement (WGS 84).", "Longitude à la fin de la mesure"),
    "longitude_start": ("Longitude at the start of the measurement (WGS 84); the geometry is built from it.",
                        "Longitude au début de la mesure"),
    "mcc_end": ("Mobile Country Code at the end of the measurement (text).",
                "MCC (Mobile Country Code) à la fin de la mesure"),
    "mcc_start": ("Mobile Country Code at the start of the measurement (text).",
                  "MCC (Mobile Country Code) au début de la mesure"),
    "min_mos": ("Minimum MOS score of the call.", "Note MOS mimimum de l'appel (MOC ou MTC)"),
    "min_mos_couple": ("Minimum MOS score of the caller-callee pair.",
                       "Note MOS mimimum du couple \"APPELANT-APPELE\""),
    "mnc_end": ("Mobile Network Code at the end of the measurement (text).",
                "MNC (Mobile Network code) à la fin de la mesure"),
    "mnc_start": ("Mobile Network Code at the start of the measurement (text).",
                  "MNC (Mobile Network Code) au début de la mesure"),
    "mos_average": ("Mean MOS score of the call.", "Note MOS moyenne de l'appel (MOC ou MTC)"),
    "nom_com": ("Commune of the start point.",
                "Nom de la commune dans laquelle a été réalisée la mesure (par rapport aux coordonnées du début de la mesure)"),
    "nom_dep": ("Department of the start point.",
                "Nom du département dans lequel a été réalisée la mesure (par rapport aux coordonnées du début de la mesure)"),
    "nom_reg": ("Region of the start point.",
                "Nom de la région dans laquelle a été réalisée la mesure (par rapport aux coordonnées du début de la mesure)"),
    "operator": ("Operator name.", "Nom de l'opérateur"),
    "operator_called": ("Operator called.", "Opérateur appelé"),
    "operator_calling": ("Operator calling.", "Opérateur appelant"),
    "operator_identical": ("Call type: INTRA or INTER operator.", "Type d'appel : INTRA ou INTER opérateurs"),
    "operating_system": ("Operating system of the phone.", "Type de système d'exploitation utilisé"),
    "operating_system_version": ("Operating system version.", "Version du système d'exploitation utilisée"),
    "pci": ("Physical Cell Identity at the time of the measurement.",
            "PCI au moment de la mesure (Physical Cell Identity)"),
    "ping_result": ("PING result: 1 success, 0 failure.", "Resultat du test PING : 1 succès, 0 échec"),
    "protocole": ("Test protocol: WEB, STREAM, DOWNLOAD, UPLOAD, DLH, ULH, PING, LATENCE (the files write LATENCY), "
                  "VOIX (voice call), SMS, and OTT in the 2026 files.", "Protocole du test effectué"),
    "quality_correct": ("1 if the video played with correct or acceptable quality.",
                        "Taux de diffusion réussies et qualité vidéo correcte (1 si diffusion qualité correcte ou acceptable 0 sinon)"),
    "quality_perfect": ("1 if the video played with perfect quality.",
                        "Taux de diffusion réussies et de qualité vidéo parfaite (1 si diffusion qualité parfaite, 0 sinon)"),
    "real_communiation_time": ("Actual call duration (s); ARCEP's spelling.",
                               "Durée réelle de la communication. (en seconde)"),
    "reason_of_failed": ("Reason the script failed.", "Raison échec script"),
    "result": ("Script result.", "Résultats scripts"),
    "rscp": ("RSCP (dBm).", "RSCP (Received Signal Code Power) au moment de la mesure (en dBm)"),
    "rsrp": ("RSRP (dBm).", "RSRP (Reference Signal Receive Power) au moment de la mesure (en dBm)"),
    "rsrq": ("RSRQ (dB).", "RSRQ (Reference Signal Receive Quality) au moment de la mesure (en dB)"),
    "rx_lev": ("RxLev, 0 to 64.", "RxLev (Received signal level) au moment de la mesure"),
    "rx_level": ("RxLev in GSM (dBm).", "Rxlev lorsque le mobile est en GSM (en dBm)"),
    "rx_qual": ("RxQual, 0 to 7.", "RXQual (Received signal quality) au moment de la mesure"),
    "situation": ("INCAR (moving, in a car), INTRAIN, OUTDOOR or INDOOR (static).",
                  "INCAR (dynamique) ou INTRAIN ou OUTDOOR (statique) ou INDOOR (Statique)"),
    "sms_content": ("Content of the SMS sent.", "Contenu du SMS envoyé (ID unique + IMEI + alphabet)"),
    "sms_delai": ("SMS delivery delay (s, text as ARCEP writes it).",
                  "délai de reception = Heure de reception du SMS - Heure d'envoi du SMS (en seconde)"),
    "sms_reception_date_time": ("SMS reception time (text).", "Heure de reception du SMS"),
    "sms_sending_date_time": ("SMS sending time (text).", "Heure d'envoi du SMS"),
    "sms_sending_number": ("Number the SMS was sent to.", "Numéro vers lequel le est envoyé le SMS"),
    "sms_success": ("1 if the SMS arrived within 10 s.", "Le sms a-t-il été reçu en moins de 10 secondes"),
    "tac": ("Type Allocation Code at the time of the measurement.",
            "TAC (Type Allocation Code) au moment de la mesure"),
    "techno_end": ("Technology at the end: 2G, 3G, 4G, 5G, Pas de service (no service), Inconnue (unknown).",
                   "Techno à la fin de la mesure"),
    "techno_start": ("Technology at the start: 2G, 3G, 4G, 5G, Pas de service (no service), Inconnue (unknown).",
                     "Techno au début de la mesure"),
    "terminal": ("Phone model.", "Type de téléphone"),
    "territory": ("Territory of the measurement: METROPOLE, GUADELOUPE, MARTINIQUE, GUYANE, LA REUNION, MAYOTTE "
                  "(and SAINT-MARTIN, SAINT-BARTHELEMY in the files).",
                  "Indique le territoire sur lequel a été effectuée la mesure."),
    "time_to_call": ("Call set-up time (s).", "Durée d'établissement d'appel (en seconde)"),
    "trace_name": ("Trace name.", "Nom de la trace"),
    "traffic_time": ("Call duration set in the script (s, text as ARCEP writes it).",
                     "Durée de communication définie dans le script (en seconde)"),
    "transfert_duration": ("File transfer duration (s).", "Durée de  transfert du fichier (en seconde)"),
    "transfert_file_size": ("Size of the file transferred (MB).", "Taille du fichier transféré (en Mo)"),
    "ul_volume": ("Uplink volume transferred (MB).", "Volume transféré en Uplink (en Mo)"),
    "upload_ok": ("1 if the 1 MB file was fully sent within 30 s.",
                  "Fichier intégralement envoyé (ULH) dans un délai de 30s (1 si OK, 0 sinon). Le fichier fait 1 Mo."),
    "url": ("URL of the web page or file.", "URL de la page web ou du fichier téléchargé"),
    "video_freez_duration": ("Video freeze duration (s).", "Durée de freez de la vidéo (en seconde)"),
    "video_initialisation_duration": ("Video start-up time (s).", "Durée d'initialisation de la vidéo (en seconde)"),
    "video_viewing_duration": ("Video viewing time (s).", "Durée de visionnage de la vidéo (en seconde)"),
    "zone": ("Zone type: zones denses, zones intermédiaires, zones rurales, zones touristiques.", "Type de zone"),
    "zone_name": ("Name of the commune or axis.", "Nom de la commune ou de l'axe"),
    "zone_precision": ("Detail, for example the name of a tourist site.",
                       "Précisions : exemple, nom du site touristique"),
    "source_file": ("MIRROR: the ARCEP file this row was read from; it names the campaign, zone (Metropole or "
                    "Outremer), usage (voix or data) and setting (habitations or transports).", None),
}

_DCC_COMMON = {
    "num_arrete": ("Number of the decree (arrêté) that requests the site or defines the point.",
                   "Numéro de l'arrêté dans lequel le site est demandé"),
    "id_dossier": ("Unique file number: one zone to cover with one or more sites by the same operators.",
                   "Numéro de dossier unique auquel le site est rattaché, correspondant à une zone à couvrir par un ou plusieurs sites par les mêmes opérateurs"),
    "region": ("Region name; a site shared by several territories lists each, separated by \" / \".",
               "Nom de la région dans laquelle se situe la zone à couvrir (Code Officiel Géographique de l'année courante)"),
    "departement": ("Department name.", "Nom du département dans lequel se situe la zone à couvrir (Code Officiel Géographique de l'année courante)"),
    "insee_dep": ("INSEE department code (text).",
                  "Code INSEE du département dans lequel se situe la zone à couvrir (Code Officiel Géographique de l'année courante)"),
    "20801": ("1 if Orange is designated to cover the zone, 0 if not.",
              "`1` si l'opérateur Orange est désigné pour couvrir la zone, `0` sinon"),
    "20810": ("1 if SFR is designated to cover the zone, 0 if not.",
              "`1` si l'opérateur SFR est désigné pour couvrir la zone, `0` sinon"),
    "20815": ("1 if Free Mobile is designated to cover the zone, 0 if not.",
              "`1` si l'opérateur Free Mobile est désigné pour couvrir la zone, `0` sinon"),
    "20820": ("1 if Bouygues Telecom is designated to cover the zone, 0 if not.",
              "`1` si l'opérateur Bouygues Telecom est désigné pour couvrir la zone, `0` sinon"),
    "sites_demandes": ("1 if the site is in the decree.", "`1` si le site figure dans l'arrêté, `0` sinon"),
    "sites_mes": ("1 if the site is in service.", "`1` si le site est mis en service, `0` sinon"),
    "sites_6_mois": ("1 if the site is to be deployed within six months.",
                     "`1` si le site est à déployer dans les six mois, `0` sinon"),
    "sites_6_24_mois": ("1 if the site is to be deployed in six to twenty-four months.",
                        "`1` si le site est à déployer entre six et vingt-quatre mois, `0` sinon"),
    "sites_attente_deploiement": ("1 if the site is another site awaiting deployment. The four status "
                                  "columns are mutually exclusive.",
                                  "`1` si le site est un autre site en attente de déploiement, `0` sinon"),
    "nom_site_arrete": ("Site name in the decree.", "Nom du site figurant dans l'arrêté"),
    "nom_de_la_zone": ("Name of the zone to cover.", "Nom de la zone à couvrir par un ou plusieurs sites"),
    "numero_site": ("Unique site identifier.", "Identifiant unique du site"),
    "source_file": ("MIRROR: the ARCEP file the rows were read from.", None),
}

DCC_SITES = {
    **_DCC_COMMON,
    "date_publication_arrete": ("Publication date of the decree in the Journal officiel (text, as ARCEP writes it).",
                                "Date de publication au JORF de l'arrêté dans lequel le site est défini"),
    "nom_site_operateurs": ("Identifier of the site when several operators share it.",
                            "Identifiant unique désignant le site s'il est partagé par plusieurs opérateurs"),
    "site_physique": ("1 if the site is requested for the first time in a decree, 0 if an earlier decree already requested it.",
                      "`1` si le site est demandé pour la première fois dans un arrêté, `0` si le site a déjà été demandé dans un arrêté précédent"),
    "numero_site_physique": ("Unique identifier of the physical site.", "Identificant unique désigant le site physique"),
    "op_leader": ("MCC-MNC of the lead operator on the site, or 0 if not yet determined.",
                  "Identifiant (MCC MNC) de l'opérateur leader sur le site ou `0` si l'opérateur leader n'a pas encore été déterminée"),
    "origine_zone": ("Zone identifier in the decree, or the name of the earlier programme the site moved from.",
                     "Identifiant de la zone figurant dans l'arrêté (ou nom de l'ancien programme si bascule du site dans le DCC)"),
    "num_zone_arrete": ("Identifier of the zone in the decree.", "Identifiant de la zone arrêtée et dans laquelle se situe le site"),
}

DCC_POI = {
    **_DCC_COMMON,
    "20801": ("1 if Orange is designated to cover this point, 0 if not.",
              "`1` si l'opérateur Orange est désigné pour couvrir ce point, `0` sinon"),
    "20810": ("1 if SFR is designated to cover this point, 0 if not.",
              "`1` si l'opérateur SFR est désigné pour couvrir ce point, `0` sinon"),
    "20815": ("1 if Free Mobile is designated to cover this point, 0 if not.",
              "`1` si l'opérateur Free Mobile est désigné pour couvrir ce point, `0` sinon"),
    "20820": ("1 if Bouygues Telecom is designated to cover this point, 0 if not.",
              "`1` si l'opérateur Bouygues Telecom est désigné pour couvrir ce point, `0` sinon"),
    "num_arrete": ("Number of the decree that defines the point of interest.",
                   "Numéro de l'arrêté dans lequel le point d'intérêt à couvrir (POI) est défini"),
    "date_publication_arrete": ("Publication date of the decree in the Journal officiel (DD/MM/YYYY, text).",
                                "Date de publication au JORF de l'arrêté dans lequel le POI est défini"),
    "id_point": ("Point of interest identifier, in order of publication.",
                 "Identifiant du point d'intérêt par ordre de publication au JORF"),
    "id_dossier": ("Unique file number the point belongs to: a zone to cover with one or more sites by the same operators.",
                   "Numéro de dossier unique auquel le POI est rattaché, correspondant à une zone à couvrir par un ou plusieurs sites par les mêmes opérateurs"),
    "nom_dossier": ("Name of the file the point belongs to.", "Nom du dossier unique auquel le POI est rattaché"),
    "nb_sites_dossier": ("Number of sites needed to cover every point of the file.",
                         "Nombre de sites nécessaires pour couvrir l'ensemble des POI du dossier"),
    "code_insee": ("INSEE code of the commune of the point (text).",
                   "Code INSEE de la commune où se trouve le POI (Code Officiel Géographique de l'année courante)"),
    "nom_commune": ("Commune name.", "Nom de la commune dans laquelle se situe le POI (Code Officiel Géographique de l'année courante)"),
    "departement": ("Department name.", "Nom du département dans lequel se situe le POI (Code Officiel Géographique de l'année courante)"),
    "insee_dep": ("INSEE department code (text).",
                  "Code INSEE du département dans lequel se trouve le POI (Code Officiel Géographique de l'année courante)"),
    "region": ("Region name.", "Nom de la région dans laquelle se trouve le POI (Code Officiel Géographique de l'année courante)"),
    "origine_zone": ("Zone identifier in the decree, or the name of the earlier programme the point moved from.",
                     "Identifiant de la zone figurant dans l'arrêté (ou nom de l'ancien programme si bascule du POI dans le DCC)"),
    "origine_coordonnees": ("Where the coordinates come from: the decree (arrete), or ARCEP at the commune's chief town "
                            "(Arcep chef-lieu) or another settlement (Arcep autre). ARCEP's documentation spells the "
                            "column origine_coordonnes.",
                            "les coordonnées géographiques des POI peuvent figurer dans les arrêtés (arrete) ou ont été définies par l'Arcep quand elles ne figurent pas dans les arretes, au niveau du chef-lieu de la commune ('Arcep chef-lieu') ou d'un autre lieu de peuplement ('Arcep autre')"),
    "num_zone_arrete": ("Identifier of the zone in the decree.", "Identifiant de la zone arrêtée et dans laquelle se situe le POI"),
    "nom_point_arrete": ("Name of the point in the decree, where given.", "Nom du point arrêté (si disponible)"),
    "identifiant_site": ("Identifier of the site in the decree meant to cover the point, where given.",
                         "Identifiant du site figurant dans l'arrêté et devant permettre la couverture du POI (si disponible)"),
    "lien_arrete": ("Link to the decree in the Journal officiel.", "Lien vers l'arrêté publié au JORF"),
}

FIXED_4G = {
    **_DCC_COMMON,
    "date_publication_arrete": ("Publication date of the decree (text as ARCEP writes it, for example 28-déc-19).",
                                "Date de publication au JORF de l'arrêté dans lequel le site est défini"),
}

DICTS = {
    "mobile-sites": ("SITES", SITES),
    "qos-measurements": ("QOS", MEASURES),
    "crowdsourcing-measurements": ("QOS", MEASURES),
    "targeted-coverage-zones": ("DCC", DCC_POI),
    "targeted-coverage-sites": ("DCC", DCC_SITES),
    "fixed-4g-sites": ("4GF", FIXED_4G),
}


def describe(cid: str, col: str, epsg: int | None = None) -> str:
    if col == "geometry":
        if cid.startswith("coverage-"):
            return ("Coverage multipolygon in the territory's source CRS (proj:code on the item), as "
                    "ARCEP ships it.")
        if cid == "mobile-sites":
            return "Point from ARCEP's `latitude` and `longitude` (WGS 84, OGC:CRS84)."
        if epsg == 2154:
            return "Point from ARCEP's `x_lambert_93` and `y_lambert_93` (EPSG:2154, RGF93 / Lambert-93)."
        return "Point from `longitude_start` and `latitude_start` (WGS 84, OGC:CRS84)."
    if col == "bbox":
        return "Bounding box of `geometry` (GeoParquet 1.1 covering column)."
    if cid.startswith("coverage-"):
        key, table = "COUV", COVERAGE
    elif cid == "sites-5g-counts":
        key, table = "SITES", COUNTS
    else:
        key, table = DICTS[cid]
    if col not in table:
        raise SystemExit(f"{cid}: no description for column {col}")
    en, fr = table[col]
    if fr is None:
        return en
    return f'{en} ARCEP: "{fr}".'
