"""Read every advisory id named in inventory/planted.yaml in the open source vulnerability database.

For each dependency item, ask OSV which advisories affect that package at that version,
then fetch each named advisory. An id is confirmed only when OSV returns it for that
package and version. The raw answers are kept as evidence, with the date they were read.
"""

from __future__ import annotations

import json
import sys
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.osv.dev/v1"


def post(path: str, body: dict[str, Any]) -> dict[str, Any]:
    req = urllib.request.Request(
        API + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        result: dict[str, Any] = json.load(r)
        return result


def get(path: str) -> dict[str, Any]:
    with urllib.request.urlopen(API + path, timeout=60) as r:
        result: dict[str, Any] = json.load(r)
        return result


def main() -> int:
    items = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))["items"]
    deps = [i for i in items if i["type"] == "dependency"]
    queries = [{"package": {"ecosystem": d["ecosystem"], "name": d["package"]}, "version": d["version"]} for d in deps]
    batch = post("/querybatch", {"queries": queries})["results"]
    read_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    records: list[dict[str, Any]] = []
    problems: list[str] = []
    for dep, result in zip(deps, batch, strict=True):
        affecting = {v["id"] for v in result.get("vulns", [])}
        for adv in dep["advisories"]:
            if adv not in affecting:
                problems.append(f"{dep['id']}: OSV does not list {adv} for {dep['package']} {dep['version']}")
                continue
            vuln = get(f"/vulns/{adv}")
            records.append(
                {
                    "item": dep["id"],
                    "id": vuln["id"],
                    "aliases": vuln.get("aliases", []),
                    "summary": vuln.get("summary", ""),
                    "published": vuln.get("published"),
                    "modified": vuln.get("modified"),
                    "package": dep["package"],
                    "ecosystem": dep["ecosystem"],
                    "version": dep["version"],
                    "affecting_count": len(affecting),
                }
            )
    out = {"read_at": read_at, "source": API, "confirmed": records, "problems": problems}
    day = read_at[:10]
    path = ROOT / "evidence" / "advisories" / f"osv-{day}.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"{len(records)} advisories confirmed, {len(problems)} problems, written to {path.relative_to(ROOT)}")
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
