"""scripts/cast.py turns a terminal recording into an asciicast v2 file."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("cast", ROOT / "scripts" / "cast.py")
assert spec and spec.loader
cast = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cast)

OUT = "Script started on 2026-12-12\n== Gates\r\npass ✓\r\n\nScript done on 2026-12-12\n".encode()


def test_events_keep_order_time_and_text() -> None:
    timing = "0.5 10\n0.25 5\n1.0 5\n"
    lines = cast.convert(OUT, timing, 80, 24, "t").splitlines()
    header = json.loads(lines[0])
    assert header["version"] == 2 and header["width"] == 80
    events = [json.loads(line) for line in lines[1:]]
    assert [e[0] for e in events] == [0.5, 0.75, 1.75]
    assert "".join(e[2] for e in events) == "== Gates\r\npass ✓\r\n"


def test_a_character_split_across_chunks_is_not_broken() -> None:
    timing = "0.1 15\n0.1 1\n0.1 4\n"
    text = "".join(json.loads(line)[2] for line in cast.convert(OUT, timing, 80, 24, "t").splitlines()[1:])
    assert "�" not in text
    assert text.endswith("✓\r\n")


def test_the_committed_recording_ends_with_the_test_suite() -> None:
    lines = (ROOT / "docs" / "demo" / "demo.cast").read_text(encoding="utf-8").splitlines()
    text = "".join(json.loads(line)[2] for line in lines[1:])
    for heading in ("== Clean clone", "== Gates", "== Summary", "== Full test suite"):
        assert heading in text, heading
