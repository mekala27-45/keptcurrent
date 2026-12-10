"""Build results/manifest.json from the parts each step writes and from the ledger.

A part is results/parts/<name>.json with the same shape as the manifest. Every value
names its source file, and the source file must exist, or the build stops.
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.ledger import STATUSES, Ledger  # noqa: E402
from core.manifest import ManifestBuilder  # noqa: E402

PARTS = ROOT / "results" / "parts"
MANIFEST = ROOT / "results" / "manifest.json"
LEDGER = ROOT / "evidence" / "ledger.yaml"


def build(generated: str) -> str:
    b = ManifestBuilder(generated)
    ledger = Ledger.load(LEDGER)
    src = LEDGER.relative_to(ROOT).as_posix()
    b.value("ledger.capabilities", len(ledger.entries), "int", source=src)
    for status in STATUSES:
        key = "ledger." + status.replace(" ", "_")
        b.value(key, sum(1 for e in ledger.entries if e.status == status), "int", source=src)
    missing: list[str] = []
    for part in sorted(PARTS.glob("*.json")):
        data = json.loads(part.read_text(encoding="utf-8"))
        for key, v in data.get("values", {}).items():
            if not (ROOT / v["source"]).exists():
                missing.append(f"{part.name}: {key} cites {v['source']}, which does not exist")
            b.value(key, v["value"], v["format"], source=v["source"])
        for key, t in data.get("tables", {}).items():
            if not (ROOT / t["source"]).exists():
                missing.append(f"{part.name}: {key} cites {t['source']}, which does not exist")
            b.table(key, t["columns"], t["formats"], t["rows"], source=t["source"])
    if missing:
        raise SystemExit("manifest refused:\n" + "\n".join(missing))
    return b.build().to_json()


def main() -> int:
    previous = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    stamp = datetime.now(UTC).strftime("%Y-%m-%d")
    text = build(stamp)
    if previous:
        old = dict(previous)
        new = json.loads(text)
        old.pop("generated", None)
        new.pop("generated", None)
        if old == new:
            text = build(previous["generated"])
    MANIFEST.write_text(text, encoding="utf-8")
    print(f"manifest written: {MANIFEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
