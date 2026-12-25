"""Download the current upstream files into a raw directory.

One worker, a pause between files. A file already on disk with the listed size
and (for single-part uploads) the listed MD5 is skipped. Multipart ETags
(``<hex>-<parts>``) are checked by size only.

    python3 tools/download.py --raw /scratch/work/arcep-mon-reseau-mobile/raw [--collection ID ...]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spec  # noqa: E402
import upstream  # noqa: E402


def md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def ok(path: Path, f: upstream.UpstreamFile) -> bool:
    if not path.exists() or path.stat().st_size != f.size:
        return False
    return "-" in f.etag or md5(path) == f.etag


def local_path(raw: Path, f: upstream.UpstreamFile) -> Path:
    return raw / f.key.removeprefix(upstream.BUCKET_PREFIX)


def fetch(f: upstream.UpstreamFile, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(5):
        try:
            req = urllib.request.Request(f.url, headers={"User-Agent": upstream.UA})
            with urllib.request.urlopen(req, timeout=300) as r, tmp.open("wb") as out:
                while chunk := r.read(1 << 22):
                    out.write(chunk)
            tmp.replace(dest)
            if not ok(dest, f):
                raise OSError(f"checksum or size mismatch for {f.key}")
            return
        except Exception as exc:  # noqa: BLE001
            print(f"retry {attempt + 1} {f.key}: {exc}", flush=True)
            time.sleep(30 * (attempt + 1))
    raise SystemExit(f"failed: {f.key}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, required=True)
    ap.add_argument("--collection", action="append", choices=spec.COLLECTION_IDS,
                    help="only these collections' files (default: every collection)")
    args = ap.parse_args()
    listing = upstream.snapshot()
    args.raw.mkdir(parents=True, exist_ok=True)
    # The build reads this listing, so it converts exactly what was fetched.
    (args.raw / "_snapshot.json").write_text(
        json.dumps([f.to_json() for f in listing], indent=0) + "\n")
    groups = spec.group_files(upstream.current_files(listing))
    todo = [f for cid, files in groups.items() for f in files
            if not args.collection or cid in args.collection]
    total = sum(f.size for f in todo)
    print(f"{len(todo)} files, {total / 1e9:.2f} GB", flush=True)
    for i, f in enumerate(sorted(todo, key=lambda f: f.size)):
        dest = local_path(args.raw, f)
        if ok(dest, f):
            continue
        fetch(f, dest)
        print(f"[{i + 1}/{len(todo)}] {f.key} {f.size / 1e6:.1f} MB", flush=True)
        time.sleep(upstream.PAUSE)


if __name__ == "__main__":
    main()
