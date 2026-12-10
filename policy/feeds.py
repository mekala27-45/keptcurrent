"""Priority feeds: the known exploited list, exploit prediction scores, and fixed versions from OSV.

Ported from unscheduled (packages/sources: kev.py, epss.py, locks.py; see docs/borrowed.md),
cut down to what this lab needs and rewritten without polars and pydantic. Every raw file is
hashed as it arrives and recorded in a lock with its URL, size and fetch time. Before a raw
file is parsed again its digest and size are checked, and a mismatch stops the run.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
EPSS_API = "https://api.first.org/data/v1/epss"
OSV_API = "https://api.osv.dev/v1"


class LockMismatch(RuntimeError):
    """A raw file does not match the digest or the size its lock recorded."""


@dataclass(frozen=True)
class LockEntry:
    name: str
    url: str
    sha256: str
    size: int
    fetched_at: str
    rows: int


def content_digest(path: Path) -> tuple[str, int]:
    """SHA-256 and size of a raw file as it was received; a stored .json.gz is read through gzip first."""
    digest = hashlib.sha256()
    size = 0
    opener: Any = gzip.open if path.name.endswith((".json.gz", ".csv.gz")) else open
    with opener(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
            size += len(block)
    return digest.hexdigest(), size


def verify(path: Path, entry: LockEntry) -> None:
    if not path.exists():
        raise LockMismatch(f"{path} is missing; the lock expects {entry.sha256[:12]}")
    sha, size = content_digest(path)
    if sha != entry.sha256 or size != entry.size:
        raise LockMismatch(
            f"{path.name} does not match its lock: sha256 {sha[:12]} size {size}, "
            f"the lock says sha256 {entry.sha256[:12]} size {entry.size}"
        )


def store_raw(folder: Path, name: str, url: str, body: bytes, rows: int) -> LockEntry:
    """Keep a raw answer gzip compressed, and lock the digest of the bytes as received."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    with gzip.GzipFile(path, "wb", mtime=0) as handle:
        handle.write(body)
    sha = hashlib.sha256(body).hexdigest()
    return LockEntry(name, url, sha, len(body), datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), rows)


def save_lock(path: Path, entries: list[LockEntry]) -> None:
    current = {e["name"]: e for e in json.loads(path.read_text(encoding="utf-8"))["entries"]} if path.exists() else {}
    for e in entries:
        current[e.name] = asdict(e)
    body = {"entries": [current[k] for k in sorted(current)]}
    path.write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8")


def load_lock(path: Path) -> dict[str, LockEntry]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {e["name"]: LockEntry(**e) for e in data["entries"]}


def read_raw(folder: Path, name: str, lock: dict[str, LockEntry]) -> bytes:
    path = folder / name
    verify(path, lock[name])
    with gzip.open(path, "rb") as handle:
        data: bytes = handle.read()
    return data


# --------------------------------------------------------------------- KEV


@dataclass(frozen=True)
class KevEntry:
    cve_id: str
    date_added: str
    due_date: str
    ransomware: str


def parse_kev(catalog: dict[str, Any]) -> tuple[str, dict[str, KevEntry]]:
    version = str(catalog.get("catalogVersion") or "")
    rows: dict[str, KevEntry] = {}
    for v in catalog.get("vulnerabilities") or []:
        cve = str(v["cveID"]).strip()
        rows[cve] = KevEntry(
            cve, str(v.get("dateAdded", "")), str(v.get("dueDate", "")), str(v.get("knownRansomwareCampaignUse", ""))
        )
    return version, rows


# --------------------------------------------------------------------- EPSS


def read_header(first_line: str) -> tuple[str | None, date | None]:
    """model_version and score date from '#model_version:v2025.03.14,score_date:2025-03-17T00:00:00+0000'."""
    if not first_line.startswith("#"):
        return None, None
    fields: dict[str, str] = {}
    for part in first_line[1:].strip().split(","):
        key, _, value = part.partition(":")
        fields[key.strip()] = value.strip()
    raw = fields.get("score_date")
    when = datetime.fromisoformat(raw.replace("Z", "+00:00")) if raw else None
    return fields.get("model_version") or None, when.date() if when else None


def read_scores(data: bytes, file_day: date) -> tuple[dict[str, tuple[float, float | None]], str | None, date]:
    """cve -> (epss, percentile) from the daily CSV, with or without its header line."""
    text = gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data
    lines = text.decode("utf-8", "replace").splitlines()
    model, score_day = read_header(lines[0]) if lines else (None, None)
    body = lines[1:] if lines and lines[0].startswith("#") else lines
    scores: dict[str, tuple[float, float | None]] = {}
    for row in csv.DictReader(io.StringIO("\n".join(body))):
        pct = row.get("percentile")
        scores[row["cve"].strip()] = (float(row["epss"]), float(pct) if pct not in (None, "") else None)
    return scores, model, score_day or file_day


def parse_epss_api(answer: dict[str, Any]) -> dict[str, tuple[float, float | None, str]]:
    """cve -> (epss, percentile, date) from the FIRST API answer for a list of CVEs."""
    out: dict[str, tuple[float, float | None, str]] = {}
    for row in answer.get("data", []):
        pct = row.get("percentile")
        out[row["cve"]] = (float(row["epss"]), float(pct) if pct is not None else None, str(row.get("date", "")))
    return out


# --------------------------------------------------------------------- OSV fixed versions


def fixed_versions(record: dict[str, Any], package: str, ecosystem: str) -> list[str]:
    """The fixed events OSV lists for this package, across every range."""
    fixed: list[str] = []
    for affected in record.get("affected", []):
        pkg = affected.get("package", {})
        if pkg.get("ecosystem") != ecosystem or pkg.get("name", "").lower() != package.lower():
            continue
        for rng in affected.get("ranges", []):
            for event in rng.get("events", []):
                if "fixed" in event:
                    fixed.append(str(event["fixed"]))
    return sorted(set(fixed))
