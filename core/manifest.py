"""results/manifest.json: the only place a published number may come from.

Every value names the evidence file it was read from. Documents are rendered from
templates that call v('key'), so a number that no run produced cannot reach a page.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

FORMATS = {"int", "pct1", "float1", "float2", "text", "date"}


def format_value(value: Any, fmt: str) -> str:
    if value is None:
        return "none"
    if fmt == "int":
        return f"{int(value):,}"
    if fmt == "pct1":
        return f"{float(value) * 100:.1f}%"
    if fmt == "float1":
        return f"{float(value):,.1f}"
    if fmt == "float2":
        return f"{float(value):,.2f}"
    return str(value)


@dataclass(frozen=True)
class Value:
    value: Any
    fmt: str
    source: str


@dataclass(frozen=True)
class Table:
    columns: list[str]
    formats: list[str]
    rows: list[list[Any]]
    source: str


@dataclass
class Manifest:
    generated: str
    values: dict[str, Value] = field(default_factory=dict)
    tables: dict[str, Table] = field(default_factory=dict)

    def text(self, key: str) -> str:
        if key not in self.values:
            raise KeyError(f"manifest has no value {key!r}")
        entry = self.values[key]
        return format_value(entry.value, entry.fmt)

    def raw(self, key: str) -> Any:
        return self.values[key].value

    def table_markdown(self, key: str) -> str:
        if key not in self.tables:
            raise KeyError(f"manifest has no table {key!r}")
        t = self.tables[key]
        head = "| " + " | ".join(t.columns) + " |"
        rule = "| " + " | ".join("---:" if f != "text" else "---" for f in t.formats) + " |"
        body = [
            "| " + " | ".join(format_value(v, f) for v, f in zip(row, t.formats, strict=True)) + " |" for row in t.rows
        ]
        return "\n".join([head, rule, *body])

    def to_json(self) -> str:
        data = {
            "generated": self.generated,
            "values": {
                k: {"value": v.value, "format": v.fmt, "source": v.source} for k, v in sorted(self.values.items())
            },
            "tables": {
                k: {"columns": t.columns, "formats": t.formats, "rows": t.rows, "source": t.source}
                for k, t in sorted(self.tables.items())
            },
        }
        return json.dumps(data, indent=2, sort_keys=False) + "\n"

    @classmethod
    def load(cls, path: Path) -> Manifest:
        data = json.loads(path.read_text(encoding="utf-8"))
        m = cls(generated=data["generated"])
        for k, v in data.get("values", {}).items():
            m.values[k] = Value(v["value"], v["format"], v["source"])
        for k, t in data.get("tables", {}).items():
            m.tables[k] = Table(t["columns"], t["formats"], t["rows"], t["source"])
        return m


class ManifestBuilder:
    def __init__(self, generated: str) -> None:
        self.manifest = Manifest(generated=generated)

    def value(self, key: str, value: Any, fmt: str, *, source: str) -> None:
        if fmt not in FORMATS:
            raise ValueError(f"unknown format {fmt!r} for {key}")
        if key in self.manifest.values:
            raise ValueError(f"manifest value {key} set twice")
        if not source:
            raise ValueError(f"manifest value {key} has no source file")
        self.manifest.values[key] = Value(value, fmt, source)

    def table(self, key: str, columns: list[str], formats: list[str], rows: list[list[Any]], *, source: str) -> None:
        if len(columns) != len(formats):
            raise ValueError(f"table {key}: columns and formats differ in length")
        for row in rows:
            if len(row) != len(columns):
                raise ValueError(f"table {key}: a row has {len(row)} cells, expected {len(columns)}")
        self.manifest.tables[key] = Table(columns, formats, rows, source)

    def build(self) -> Manifest:
        return self.manifest
