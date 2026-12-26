#!/usr/bin/env python3
"""Offline checks of tools/check_sync.py, the guard publish.yml runs before
it overwrites the bucket's metadata. fetch and load_config are stubbed over a
temporary catalog, so no network is used.

    python3 tests/test_check_sync.py
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import check_sync  # noqa: E402

failures: list[str] = []


def check(cond: bool, msg: str) -> None:
    print(("ok    " if cond else "FAIL  ") + msg)
    if not cond:
        failures.append(msg)


def run(remote: dict[str, bytes | None], allow_behind: bool, local: dict[str, bytes]) -> int:
    with tempfile.TemporaryDirectory() as td:
        pub = Path(td) / "catalog"
        for rel, data in local.items():
            (pub / rel).parent.mkdir(parents=True, exist_ok=True)
            (pub / rel).write_bytes(data)
        check_sync.ROOT = Path(td)
        check_sync.load_config = lambda: {"public_base": "https://x.invalid/p",
                                          "publish_dir": "catalog"}
        check_sync.fetch = lambda url: remote.get(url.removeprefix("https://x.invalid/p/"))
        sys.argv = ["check_sync.py", *(["--allow-behind"] if allow_behind else [])]
        with contextlib.redirect_stdout(io.StringIO()):
            return check_sync.main()


def coll(updated: str) -> bytes:
    return json.dumps({"type": "Collection", "updated": updated}).encode()


local = {"a/collection.json": coll("2026-12-01T00:00:00Z")}
same = dict(local)
newer = {"a/collection.json": coll("2027-01-01T00:00:00Z")}
older = {"a/collection.json": coll("2026-11-01T00:00:00Z")}

check(run(same, False, local) == 0, "identical metadata passes")
check(run(newer, False, local) == 1, "a newer bucket fails")
check(run(newer, True, local) == 1, "a newer bucket fails even with --allow-behind")
check(run(older, True, local) == 0, "an older bucket passes with --allow-behind")
check(run(older, False, local) == 1, "an older bucket fails without --allow-behind")
check(run({}, True, local) == 0, "a file not yet published passes with --allow-behind")
check(run({}, False, local) == 1, "a file not yet published fails without --allow-behind")

if failures:
    raise SystemExit(1)
print("check_sync gates passed")
