"""Check each deploy base image against the end of life dates in policy/eol.yaml.

Usage: python -m policy.eol [--tree PATH] [--on YYYY-MM-DD] [--json]

A base image is supported on a day when every part it names (runtime, operating system)
still gets free security updates on that day. An image the table does not know is
reported as unknown, never as supported.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
FROM = re.compile(r"^FROM\s+(?P<ref>\S+)", re.MULTILINE)


@dataclass
class ImageCheck:
    file: str
    image: str
    verdict: str  # supported, ended, unknown
    ended: list[str]
    parts: list[dict[str, str]]


def load(path: Path | None = None) -> dict[str, Any]:
    table: dict[str, Any] = yaml.safe_load((path or ROOT / "policy" / "eol.yaml").read_text(encoding="utf-8"))
    return table


def base_image(dockerfile: Path) -> str:
    match = FROM.search(dockerfile.read_text(encoding="utf-8"))
    if not match:
        raise ValueError(f"{dockerfile} has no FROM line")
    return match["ref"].split("@", 1)[0]


def check_image(image: str, table: dict[str, Any], on: date) -> tuple[str, list[str], list[dict[str, str]]]:
    keys = table["images"].get(image)
    if keys is None:
        return "unknown", [], []
    parts = []
    ended = []
    for key in keys:
        part = table["components"][key]
        parts.append({"name": part["name"], "eol": str(part["eol"]), "source": part["source"]})
        if date.fromisoformat(str(part["eol"])) < on:
            ended.append(f"{part['name']} ended {part['eol']}")
    return ("ended" if ended else "supported"), ended, parts


def check_tree(tree: Path, on: date, table: dict[str, Any] | None = None) -> list[ImageCheck]:
    table = table or load()
    results = []
    for dockerfile in sorted((tree / "estate" / "deploy" / "images").glob("*/Dockerfile")):
        image = base_image(dockerfile)
        verdict, ended, parts = check_image(image, table, on)
        results.append(ImageCheck(dockerfile.relative_to(tree).as_posix(), image, verdict, ended, parts))
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tree", type=Path, default=ROOT)
    parser.add_argument("--on", type=date.fromisoformat, default=date.today())
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    results = check_tree(args.tree.resolve(), args.on)
    if args.json:
        print(json.dumps([asdict(r) for r in results], indent=2))
    else:
        for r in results:
            detail = "; ".join(r.ended) if r.ended else ""
            print(f"{r.verdict:<9} {r.image:<40} {detail}")
    return 0 if all(r.verdict == "supported" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
