"""Fetch the priority feeds for the current findings and lock what was received.

Usage: python -m policy.fetch [--snapshot results/findings/findings.parquet]

Reads the advisory ids of every dependency finding, fetches each advisory from OSV (for its
CVE aliases and its fixed versions), the whole CISA known exploited catalog, and the FIRST
exploit prediction score of every CVE. Raw answers go to evidence/feeds/ gzip compressed;
their digests go to evidence/feeds/feeds.lock.json.
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import duckdb

from policy import feeds

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "evidence" / "feeds"
LOCK = FOLDER / "feeds.lock.json"


def get(url: str) -> bytes:
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                body: bytes = r.read()
                return body
        except urllib.error.HTTPError as exc:
            if exc.code == 404 or attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))
    raise RuntimeError("unreachable")


def advisory_ids(snapshot: Path) -> list[str]:
    con = duckdb.connect()
    rows = con.execute(
        "SELECT DISTINCT unnest(advisories) FROM read_parquet(?) WHERE weakness_class = 'vulnerable-dependency'",
        [str(snapshot)],
    ).fetchall()
    return sorted(r[0] for r in rows if r[0])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", default=str(ROOT / "results" / "findings" / "findings.parquet"))
    args = parser.parse_args(argv)
    ids = advisory_ids(Path(args.snapshot))

    def one(adv: str) -> tuple[str, Any]:
        try:
            return adv, json.loads(get(f"{feeds.OSV_API}/vulns/{adv}"))
        except OSError as exc:
            return adv, {"id": adv, "error": str(exc)}

    with ThreadPoolExecutor(max_workers=8) as pool:
        records: dict[str, Any] = dict(pool.map(one, ids))
    entries = [
        feeds.store_raw(
            FOLDER,
            "osv-records.json.gz",
            f"{feeds.OSV_API}/vulns/<id>",
            json.dumps(records, sort_keys=True).encode(),
            len(records),
        )
    ]
    kev_body = get(feeds.KEV_URL)
    version, kev = feeds.parse_kev(json.loads(kev_body))
    entries.append(feeds.store_raw(FOLDER, "kev.json.gz", feeds.KEV_URL, kev_body, len(kev)))
    cves = sorted(
        {i for i in ids if i.startswith("CVE-")}
        | {a for r in records.values() for a in r.get("aliases", []) if a.startswith("CVE-")}
    )
    epss: dict[str, Any] = {"data": []}
    for start in range(0, len(cves), 80):
        chunk = cves[start : start + 80]
        answer = json.loads(get(f"{feeds.EPSS_API}?cve={','.join(chunk)}&limit=100"))
        epss["data"] += answer.get("data", [])
    entries.append(
        feeds.store_raw(
            FOLDER, "epss.json.gz", f"{feeds.EPSS_API}?cve=<list>", json.dumps(epss).encode(), len(epss["data"])
        )
    )
    feeds.save_lock(LOCK, entries)
    print(f"osv records {len(records)}, kev catalog {version} with {len(kev)} entries, epss scores {len(epss['data'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
