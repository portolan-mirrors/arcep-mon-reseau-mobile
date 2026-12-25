"""Upstream inventory of ARCEP "Mon réseau mobile".

The data.gouv.fr record (dataset 58c98b1888ee38770950152b) lists six
resources. Each points at a folder on data.arcep.fr, which redirects every file
to the public OVH object store ``arcep.s3.rbx.io.cloud.ovh.net`` (bucket
``arcep``, prefix ``mobile/``). That store answers an anonymous S3
ListObjectsV2, so the inventory comes from the listing: key, size, ETag (MD5 for
single-part uploads) and LastModified, with no download.

``current_files()`` picks the files this mirror carries: the newest vintage
(``AAAA_TN`` folder) of each file family. Families are keyed so that a 2G map
published only in T2 and T4 stays current while the 4G map moves on each
quarter.
"""
from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass

S3 = "https://arcep.s3.rbx.io.cloud.ovh.net"
BUCKET_PREFIX = "mobile/"
DATAGOUV_API = "https://www.data.gouv.fr/api/1/datasets/mon-reseau-mobile/"
DATASET_PAGE = "https://www.data.gouv.fr/datasets/mon-reseau-mobile"
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
# ARCEP's store is a public regulator's host: at most one request a second.
PAUSE = 1.0
UA = "portolan-mirror/1.0 (+https://github.com/portolan-mirrors/arcep-mon-reseau-mobile)"

# Themes (data.arcep.fr folder names) this mirror reads.
THEMES = (
    "sites",
    "couvertures_theoriques",
    "mesures_qualite_arcep",
    "mesures_crowdsourcing",
    "dispositif_couverture_ciblee",
    "4G_fixe",
)

# Crowdsourcing partners whose terms forbid redistribution. ARCEP's
# documentation_crowdsourcing.md says of Ookla data: "may not be copied,
# redistributed, or used for commercial purposes ... without express written
# permission". The mirror never downloads or republishes these files.
EXCLUDED_PARTNERS = ("ookla",)

VINTAGE = re.compile(r"^(\d{4})(?:_T([1-4]))?$")


@dataclass(frozen=True)
class UpstreamFile:
    key: str
    size: int
    etag: str
    last_modified: str

    @property
    def url(self) -> str:
        return f"{S3}/{urllib.parse.quote(self.key)}"

    @property
    def name(self) -> str:
        return self.key.rsplit("/", 1)[-1]

    @property
    def theme(self) -> str:
        return self.key.split("/")[1]

    @property
    def vintage(self) -> str:
        return self.key.split("/")[2]

    @property
    def page_url(self) -> str:
        """The data.arcep.fr URL a person would click (it redirects here)."""
        return "https://data.arcep.fr/" + urllib.parse.quote(self.key)

    def to_json(self) -> dict:
        return asdict(self)


def _get(url: str, retries: int = 4) -> bytes:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception:  # noqa: BLE001 - network retry
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt * 5)
    raise AssertionError


def list_prefix(prefix: str) -> list[UpstreamFile]:
    """All objects under ``prefix``, paging through ListObjectsV2."""
    out: list[UpstreamFile] = []
    token = None
    while True:
        q = {"list-type": "2", "prefix": prefix, "max-keys": "1000"}
        if token:
            q["continuation-token"] = token
        root = ET.fromstring(_get(f"{S3}/?{urllib.parse.urlencode(q)}"))
        for c in root.findall("s3:Contents", NS):
            out.append(
                UpstreamFile(
                    key=c.findtext("s3:Key", namespaces=NS),
                    size=int(c.findtext("s3:Size", namespaces=NS)),
                    etag=c.findtext("s3:ETag", namespaces=NS).strip('"'),
                    last_modified=c.findtext("s3:LastModified", namespaces=NS),
                )
            )
        if root.findtext("s3:IsTruncated", namespaces=NS) != "true":
            return out
        token = root.findtext("s3:NextContinuationToken", namespaces=NS)
        time.sleep(PAUSE)


def vintage_key(v: str) -> tuple[int, int] | None:
    m = VINTAGE.match(v)
    if not m:
        return None
    return int(m.group(1)), int(m.group(2) or 0)


def family(f: UpstreamFile) -> str | None:
    """The file family a file belongs to, or None when the mirror skips it.

    The family is the file name with the vintage prefix removed, so
    ``2026_T2_couv_971_OMT_2G_voix.gpkg.7z`` and
    ``2026_T3_couv_971_OMT_2G_voix.gpkg.7z`` are the same family.
    """
    if f.theme not in THEMES or vintage_key(f.vintage) is None:
        return None
    name = f.name
    if any(p in name.lower() for p in EXCLUDED_PARTNERS):
        return None
    if f.theme == "couvertures_theoriques":
        if not name.endswith(".gpkg.7z"):
            return None
    elif f.theme == "mesures_qualite_arcep":
        # Point files only. The xlsx global indicators are summary tables.
        if not name.endswith(".csv"):
            return None
    elif not name.endswith(".csv"):
        return None
    m = re.match(r"^\d{4}(?:_T[1-4])?_(.+)$", name)
    if not m:
        return None
    return f"{f.theme}/{m.group(1)}"


def current_files(listing: list[UpstreamFile]) -> dict[str, UpstreamFile]:
    """The files the mirror carries, keyed by family.

    Coverage maps (``couvertures_theoriques``): the newest vintage of each
    family. 2G, 2G3G and 3G maps are published in T2 and T4 only, while 4G maps
    are published every quarter, so the current set mixes two vintages. A
    family whose newest vintage is older than the newest vintage of its
    territory and technology-usage group is a map ARCEP no longer refreshes
    and is dropped; ``withdrawn_files()`` lists them. ARCEP stopped the
    Metropole Free Mobile 2G map in 2024 T4, and several overseas operators'
    2G maps stop in 2024 or 2025 (the 2G networks are being switched off).

    Every other theme: all files in the theme's newest vintage folder. Older
    folders hold superseded editions or one-off deliveries (for example the
    2021 monthly 5G site lists), not current data.
    """
    cov: dict[str, UpstreamFile] = {}
    newest: dict[str, tuple[int, int]] = {}
    for f in listing:
        if family(f) is None:
            continue
        v = vintage_key(f.vintage)
        if f.theme not in newest or v > newest[f.theme]:
            newest[f.theme] = v
    out: dict[str, UpstreamFile] = {}
    for f in listing:
        fam = family(f)
        if fam is None:
            continue
        if f.theme == "couvertures_theoriques":
            cur = cov.get(fam)
            if cur is None or vintage_key(f.vintage) > vintage_key(cur.vintage):
                cov[fam] = f
        elif vintage_key(f.vintage) == newest[f.theme]:
            out[fam] = f
    group_latest: dict[str, tuple[int, int]] = {}
    for fam, f in cov.items():
        g = group_of(fam)
        v = vintage_key(f.vintage)
        if g not in group_latest or v > group_latest[g]:
            group_latest[g] = v
    for fam, f in cov.items():
        if vintage_key(f.vintage) == group_latest[group_of(fam)]:
            out[fam] = f
    return dict(sorted(out.items()))


def withdrawn_files(listing: list[UpstreamFile]) -> list[UpstreamFile]:
    """The newest file of each coverage family that ``current_files`` drops
    because its territory and technology have newer maps from other
    operators."""
    cur = current_files(listing)
    newest: dict[str, UpstreamFile] = {}
    for f in listing:
        fam = family(f)
        if fam is None or f.theme != "couvertures_theoriques":
            continue
        if fam not in newest or vintage_key(f.vintage) > vintage_key(newest[fam].vintage):
            newest[fam] = f
    return sorted((f for fam, f in newest.items() if fam not in cur), key=lambda f: f.key)


def group_of(fam: str) -> str:
    """Territory and technology-usage of a coverage family, e.g.
    ``Metropole_4G_data`` for ``couv_Metropole_OF_4G_data``.

    The territory is part of the key because ARCEP refreshes territories on
    their own schedule: the newest metropolitan 5G maps are 2025 T4 while the
    overseas ones are 2026 T2, and neither withdraws the other.
    """
    rest = fam.split("/", 1)[1].removesuffix(".gpkg.7z")
    parts = rest.split("_")
    if parts[0] != "couv" or len(parts) < 5:
        raise ValueError(f"unexpected coverage family {fam}")
    return "_".join([parts[1], *parts[-2:]])


def snapshot() -> list[UpstreamFile]:
    out: list[UpstreamFile] = []
    for t in THEMES:
        out.extend(list_prefix(f"{BUCKET_PREFIX}{t}/"))
        time.sleep(PAUSE)
    return out


def datagouv_record() -> dict:
    """The data.gouv.fr record: last_modified per resource, licence."""
    d = json.loads(_get(DATAGOUV_API))
    return {
        "id": d["id"],
        "license": d["license"],
        "last_modified": d["last_modified"],
        "resources": {
            r["id"]: {"title": r["title"], "url": r["url"], "last_modified": r["last_modified"]}
            for r in d["resources"]
        },
    }


if __name__ == "__main__":
    cur = current_files(snapshot())
    for fam, f in cur.items():
        print(f.vintage, f.size, f.etag, f.key, sep="\t")
    print(len(cur), "files", sum(f.size for f in cur.values()) / 1e9, "GB")
