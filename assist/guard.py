"""Checks that run on the context before anything leaves the repository.

Two scans: secrets (the fake credentials planted in the estate, and the usual shapes of real ones) and
identifiers (the same scan the gates run on every commit). A hit blocks the proposal. The block message
names the kind and the line, never the value.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from core.gates import find_identifiers

SECRET_SHAPES = {
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "AWS access key": re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    "password assignment": re.compile(r"(?i)\b(password|passwd|pwd|secret|api_?key)\s*[:=]\s*['\"][^'\"]{6,}['\"]"),
    "connection string password": re.compile(r"(?i)\bpassword=[^;\s]{6,}"),
}


def planted_values(inventory: Path = Path("inventory/fake-credentials.yaml")) -> list[str]:
    if not inventory.exists():
        return []
    data = yaml.safe_load(inventory.read_text(encoding="utf-8")) or {}
    values: list[str] = []

    def walk(node: object) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key in {"value", "secret", "password", "token"} and isinstance(value, str) and len(value) >= 6:
                    values.append(value)
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(data)
    return values


def scan(text: str, planted: list[str] | None = None) -> list[str]:
    """Return one line per hit: the kind and the line number. Values are never echoed."""
    hits = []
    planted = planted if planted is not None else planted_values()
    for number, line in enumerate(text.splitlines(), start=1):
        for kind, pattern in SECRET_SHAPES.items():
            if pattern.search(line):
                hits.append(f"line {number}: {kind}")
        if any(value in line for value in planted):
            hits.append(f"line {number}: planted fake credential")
    for number, kind in find_identifiers(text):
        hits.append(f"line {number}: {kind.split(' ')[0]} identifier")
    return hits
