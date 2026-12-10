"""SQL files follow the house rules without a server: a header, uppercase keywords, the ten pieces."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SQL = ROOT / "ops" / "sql"


def test_every_sql_file_starts_with_a_header_comment() -> None:
    files = sorted(SQL.rglob("*.sql"))
    assert len(files) >= 20
    for f in files:
        assert f.read_text(encoding="utf-8").startswith("--"), f


def test_keywords_are_uppercase() -> None:
    lower = re.compile(r"^\s*(select|insert|update|delete|create|alter|from|where)\b", re.M)
    for f in sorted(SQL.rglob("*.sql")):
        assert not lower.search(f.read_text(encoding="utf-8")), f


def test_ten_pieces_three_worked_seven_practice() -> None:
    tunings = yaml.safe_load((SQL / "tuning" / "tunings.yaml").read_text(encoding="utf-8"))["tunings"]
    assert len(tunings) == 10
    assert sorted(k for k, v in tunings.items() if v["kind"] == "worked") == ["S01", "S02", "S03"]
    for spec in tunings.values():
        for side in ("before", "after"):
            for name in [*spec[side].get("setup", []), spec[side].get("measure") or spec[side].get("check")]:
                if not name.startswith("practice/"):
                    assert (SQL / name).exists(), name
