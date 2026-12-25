#!/usr/bin/env python3
"""Keep the mirror in step with ARCEP, one collection at a time.

ARCEP publishes Mon réseau mobile quarterly (coverage, sites, New Deal
files), half-yearly (2G and 3G maps), yearly (QoS campaigns) and irregularly
(crowdsourcing, corrections), so the job runs daily and almost always does
nothing.

probe (every run, about ten requests, no data)
    1. GET the data.gouv.fr record and note each resource's `last_modified`
       (recorded in tools/upstream.json for the reader; it is not the trigger,
       because ARCEP also edits the record's text).
    2. List ARCEP's object store (S3 ListObjectsV2 on the bucket behind
       data.arcep.fr) for the six themes, pick the current files with
       tools/upstream.py, and group them by collection with tools/spec.py.
    3. A collection changed when its set of (key, ETag, size) differs from the
       one in tools/upstream.json: a new vintage, a corrected file (same key,
       new ETag), or a file added or withdrawn.

    nothing changed -> changed=false, exit 0.
    some changed    -> changed=<space-separated collection ids>.

rebuild (only the changed collections, or those named with --collection)
    1. tools/download.py fetches the changed collections' files (checked
       against size and MD5) and writes the listing it used.
    2. tools/build.py converts each collection from that listing; its guards
       stop a collection whose files no longer match what tools/spec.py
       expects.
    3. tools/thumbnail.py renders the thumbnails if a chiitiler server is up
       (a failed render keeps the previous image), then tools/make_catalog.py
       regenerates the catalog and items.parquet, and tools/upstream.json
       records the new state.
    4. The offline gates run (tests/run_all.py with CI_LIGHT=1). Only then are
       the rebuilt data files uploaded and the metadata published.
    5. The work files are deleted (a dry run keeps work/publish to inspect).
       work/publish is emptied before each run, so only this run's files
       upload.

    A failure restores catalog/ and tools/, so the next run sees the same
    collections as changed again, and exits 1 so the workflow opens an issue.
    Earlier vintages are not archived: ARCEP keeps every vintage on
    data.arcep.fr and files.data.gouv.fr.

    python3 tools/sync.py --probe-only
    python3 tools/sync.py --work ../arcep-mon-reseau-mobile-work/sync [--collection ID ...] [--dry-run]

--dry-run builds, regenerates and gates locally but writes nothing to the
bucket; the workflow commits nothing after a dry run.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import spec  # noqa: E402
import upstream  # noqa: E402

STATE = ROOT / "tools" / "upstream.json"
REPORTS = ROOT / "tools" / "reports"
CATALOG = ROOT / "catalog"
PY = sys.executable


def output(**kv) -> None:
    for k, v in kv.items():
        print(f"{k}={v}")
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a") as f:
            for k, v in kv.items():
                f.write(f"{k}={v}\n")


def run(args: list, **kw) -> None:
    print("+", " ".join(str(a) for a in args), flush=True)
    subprocess.run([str(a) for a in args], check=True, cwd=ROOT, **kw)


def collection_state(listing: list[upstream.UpstreamFile]) -> dict[str, list[list]]:
    groups = spec.group_files(upstream.current_files(listing))
    return {cid: [[f.key, f.etag, f.size] for f in files] for cid, files in sorted(groups.items())}


def changed_collections(old: dict, new: dict) -> list[str]:
    """Collections whose (key, ETag, size) set differs, in catalog order."""
    def norm(v):
        return sorted(map(tuple, v or []))
    return [c for c in spec.COLLECTION_IDS if norm(new.get(c)) != norm(old.get(c))]


def probe() -> tuple[dict, dict, list[str]]:
    listing = upstream.snapshot()
    new = collection_state(listing)
    old = json.loads(STATE.read_text()) if STATE.exists() else {"collections": {}}
    changed = changed_collections(old.get("collections", {}), new)
    try:
        record = upstream.datagouv_record()
    except Exception as exc:  # noqa: BLE001 - informational only
        print(f"warning: data.gouv.fr record not read ({exc})")
        record = old.get("datagouv")
    for c in changed:
        before = {k for k, *_ in old.get("collections", {}).get(c, [])}
        after = {k for k, *_ in new.get(c, [])}
        print(f"changed {c}: +{sorted(after - before)} -{sorted(before - after)}"
              + (" (same keys, new ETag or size)" if before == after else ""))
    return {"collections": new, "datagouv": record}, old, changed


def snapshot_files(paths: list[Path]) -> dict[Path, bytes | None]:
    out = {}
    for p in paths:
        if p.is_dir():
            for f in p.rglob("*"):
                if f.is_file():
                    out[f] = f.read_bytes()
        elif p.exists():
            out[p] = p.read_bytes()
        else:
            out[p] = None
    return out


def restore(saved: dict[Path, bytes | None], roots: list[Path]) -> None:
    for root in roots:
        if root.is_dir():
            for f in list(root.rglob("*")):
                if f.is_file() and f not in saved:
                    f.unlink()
    for p, data in saved.items():
        if data is None:
            p.unlink(missing_ok=True)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)


def chiitiler_up(port: int) -> bool:
    try:
        urllib.request.urlopen(f"http://localhost:{port}/health", timeout=5).read()
        return True
    except OSError:
        return False


def rebuild(changed: list[str], state: dict, work: Path, dry_run: bool) -> None:
    raw, out = work / "raw", work / "publish"
    # Start from an empty publish dir: tools/upload_data.py uploads all of it,
    # and a stale build of another collection left there must never upload.
    shutil.rmtree(out, ignore_errors=True)
    saved = snapshot_files([CATALOG, REPORTS, STATE])
    try:
        run([PY, "tools/download.py", "--raw", raw, *sum((["--collection", c] for c in changed), [])])
        run([PY, "tools/build.py", "--raw", raw, "--out", out, "--work", work / "tmp",
             *sum((["--collection", c] for c in changed), [])])
        port = int(os.environ.get("CHIITILER_PORT", 13654))
        if chiitiler_up(port):
            # Thumbnails read the styles make_catalog writes, so write them first.
            run([PY, "tools/make_catalog.py"])
            try:
                run([PY, "tools/thumbnail.py", "--data-dir", out, "--only", ",".join(changed)])
            except subprocess.CalledProcessError:
                print("warning: a thumbnail failed its blank check; the previous images stay")
        else:
            print("warning: no chiitiler server; the thumbnails are not refreshed")
        run([PY, "tools/make_catalog.py", "--data-dir", out])
        STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False) + "\n")
        run([PY, "tests/run_all.py"], env={**os.environ, "CI_LIGHT": "1"})
        if dry_run:
            print("dry run: nothing uploaded or published")
            return
        # From here the bucket may change even if the run then fails.
        output(upload_started="true")
        run([PY, "tools/upload_data.py", "--confirm", "--data-dir", out])
        run([PY, "tools/publish.py", "--confirm"])
    except Exception:
        restore(saved, [CATALOG, REPORTS])
        raise
    finally:
        shutil.rmtree(raw, ignore_errors=True)
        shutil.rmtree(work / "tmp", ignore_errors=True)
        if not dry_run:
            shutil.rmtree(out, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--probe-only", action="store_true")
    ap.add_argument("--collection", action="append", choices=spec.COLLECTION_IDS,
                    help="rebuild these whatever the probe says (repeatable)")
    ap.add_argument("--work", type=Path, default=ROOT.parent / "arcep-mon-reseau-mobile-work" / "sync")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    state, _old, changed = probe()
    if a.collection:
        changed = sorted(set(changed) | set(a.collection), key=spec.COLLECTION_IDS.index)
    if not changed:
        output(changed="false")
        return 0
    if a.probe_only:
        output(changed=" ".join(changed))
        return 0
    a.work.mkdir(parents=True, exist_ok=True)
    rebuild(changed, state, a.work.resolve(), a.dry_run)
    output(changed="false" if a.dry_run else "true")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
