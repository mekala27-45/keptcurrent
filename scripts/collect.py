"""Turn evidence files into manifest parts, one area at a time.

Usage: python scripts/collect.py <area> [<area> ...]

Each area reads only files under evidence/ (or the inventory) and writes
results/parts/<area>.json. scripts/build_manifest.py then merges the parts.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "results" / "parts"
UNITS = [
    ("claims-intake", "Java 8, Spring Boot 2.5, Maven"),
    ("eligibility-api", "Java 17, Spring Boot 2.7, Maven"),
    ("remit-batch", "Java 11, Gradle"),
    ("audit-export", "Python 3.9"),
    ("recon-etl", "Python 3.9 and SQL"),
    ("edge-jobs", "PySpark and Kafka, Python 3.9"),
    ("provider-sync", "PowerShell 7"),
    ("member-portal", "React 16, Node"),
    ("rules-service", ".NET 8"),
    ("deploy", "Dockerfiles and manifests"),
]


class Part:
    def __init__(self) -> None:
        self.values: dict[str, dict[str, Any]] = {}
        self.tables: dict[str, dict[str, Any]] = {}

    def value(self, key: str, value: Any, fmt: str, source: str) -> None:
        self.values[key] = {"value": value, "format": fmt, "source": source}

    def table(self, key: str, columns: list[str], formats: list[str], rows: list[list[Any]], source: str) -> None:
        self.tables[key] = {"columns": columns, "formats": formats, "rows": rows, "source": source}

    def write(self, area: str) -> None:
        PARTS.mkdir(parents=True, exist_ok=True)
        body = {"values": self.values, "tables": self.tables}
        (PARTS / f"{area}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def inventory() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))[
        "items"
    ]
    return items


def estate(part: Part) -> None:
    folder = ROOT / "evidence" / "estate"
    items = inventory()
    planted = Counter(i["unit"] for i in items)
    rows: list[list[Any]] = []
    total_tests = total_checks = 0
    for unit, stack in UNITS:
        run = json.loads((folder / f"{unit}.json").read_text(encoding="utf-8"))
        prac_path = folder / f"{unit}-practice.json"
        checks = json.loads(prac_path.read_text(encoding="utf-8"))["tests"] if prac_path.exists() else 0
        if run["failures"] or run["exit_code"]:
            raise SystemExit(f"{unit}: the recorded unit run did not pass")
        rows.append([unit, stack, run["runtime"].replace('"', ""), run["tests"], checks, planted[unit]])
        total_tests += run["tests"]
        total_checks += checks
    src = rel(folder)
    part.table(
        "estate.units",
        ["Unit", "Stack", "Runtime that ran the tests", "Unit tests", "Practice checks", "Planted items"],
        ["text", "text", "text", "int", "int", "int"],
        rows,
        src,
    )
    part.value("estate.unit_tests", total_tests, "int", src)
    part.value("estate.practice_checks", total_checks, "int", src)
    inv = "inventory/planted.yaml"
    part.value("inventory.items", len(items), "int", inv)
    part.value("inventory.worked", sum(1 for i in items if i["kind"] == "worked"), "int", inv)
    part.value("inventory.practice", sum(1 for i in items if i["kind"] == "practice"), "int", inv)
    part.value("inventory.code", sum(1 for i in items if i["type"] == "code"), "int", inv)
    part.value("inventory.dependencies", sum(1 for i in items if i["type"] == "dependency"), "int", inv)
    adv = sorted((ROOT / "evidence" / "advisories").glob("osv-*.json"))[-1]
    part.value(
        "inventory.advisories_read", len(json.loads(adv.read_text(encoding="utf-8"))["confirmed"]), "int", rel(adv)
    )


AREAS = {"estate": estate}


def main(argv: list[str]) -> int:
    for area in argv or list(AREAS):
        part = Part()
        AREAS[area](part)
        part.write(area)
        print(f"part written: results/parts/{area}.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
