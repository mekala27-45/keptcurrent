"""Write the generated data files of the owner labs. Same seed, same bytes.

Usage: uv run python owner-labs/make_data.py
All rows are generated. No real member, provider or claim.
"""

from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATUSES = ("RECEIVED", "PENDED", "PAID", "DENIED")
HEADER = ["claim_id", "member_id", "provider_id", "service_date", "amount", "status"]


def claims(rng: random.Random, n: int = 200) -> list[list[str]]:
    rows = []
    start = date(2026, 1, 1)
    for i in range(n):
        rows.append(
            [
                str(900001 + i),
                f"M{rng.randint(10000, 10999)}",
                f"P{rng.randint(100, 140)}",
                (start + timedelta(days=rng.randint(0, 300))).isoformat(),
                f"{rng.randint(1500, 250000) / 100:.2f}",
                rng.choice(STATUSES),
            ]
        )
    return rows


def write_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    path.write_text("\n".join(",".join(r) for r in [header, *rows]) + "\n", encoding="utf-8", newline="\n")


def main(base: Path = HERE) -> None:
    rng = random.Random(20261212)
    data = base / "integration-services" / "data"
    data.mkdir(parents=True, exist_ok=True)
    rows = claims(rng)
    write_csv(data / "claims.csv", HEADER, rows)
    renamed = ["claim_id", "memberid", "provider_id", "service_date", "amount", "status"]
    write_csv(data / "break-renamed-column.csv", renamed, rows[:20])
    too_long = [r[:] for r in rows[:20]]
    too_long[7][5] = "RECEIVED-AWAITING-MEDICAL-RECORDS-REVIEW"
    write_csv(data / "break-too-long.csv", HEADER, too_long)
    bad_type = [r[:] for r in rows[:20]]
    bad_type[11][4] = "12.5O"
    write_csv(data / "break-bad-type.csv", HEADER, bad_type)

    events = []
    for i in range(500):
        events.append(
            {
                "claim_id": 900001 + rng.randint(0, 199),
                "status": rng.choice(STATUSES),
                "amount": rng.randint(1500, 250000) / 100,
                "at": f"2026-12-01T{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}:00Z",
                "seq": i + 1,
            }
        )
    out = base / "kafka-pyspark" / "data" / "events.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(e, sort_keys=True) + "\n" for e in events), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
