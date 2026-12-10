"""The inventory is the truth: every anchor is where it says, every advisory was read."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pytest
import yaml

# The inventory describes main, where every planted item is still in place. The answers branch fixes them.
pytestmark = pytest.mark.planted

ROOT = Path(__file__).resolve().parents[2]
ITEMS = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))["items"]
UNITS = {
    "claims-intake",
    "remit-batch",
    "eligibility-api",
    "audit-export",
    "provider-sync",
    "recon-etl",
    "member-portal",
    "rules-service",
    "edge-jobs",
    "deploy",
}


def test_ids_are_unique() -> None:
    dupes = [k for k, n in Counter(i["id"] for i in ITEMS).items() if n > 1]
    assert dupes == []


def test_every_unit_is_a_real_unit_folder() -> None:
    assert {i["unit"] for i in ITEMS} <= UNITS
    assert all((ROOT / "estate" / u).is_dir() for u in UNITS)


def test_every_code_anchor_appears_exactly_once_in_its_file() -> None:
    for item in ITEMS:
        if item["type"] != "code" or item.get("state") == "fixed":
            continue
        text = (ROOT / item["file"]).read_text(encoding="utf-8")
        assert text.count(item["anchor"]) == 1, item["id"]


def test_every_dependency_version_is_declared_or_locked() -> None:
    for item in ITEMS:
        if item["type"] != "dependency" or item.get("state") == "fixed":
            continue
        unit = ROOT / "estate" / item["unit"]
        texts = [
            p.read_text(encoding="utf-8")
            for p in unit.rglob("*")
            if p.is_file()
            and p.name
            in {
                "pom.xml",
                "build.gradle",
                "gradle.lockfile",
                "requirements.txt",
                "package-lock.json",
                "packages.lock.json",
            }
        ]
        if item["path"] == "direct":
            assert any(item["version"] in t for t in texts), item["id"]


def test_every_advisory_id_was_read_in_osv() -> None:
    evidence = sorted((ROOT / "evidence" / "advisories").glob("osv-*.json"))
    assert evidence, "no advisory evidence"
    data = json.loads(evidence[-1].read_text(encoding="utf-8"))
    read = {(r["item"], r["id"]) for r in data["confirmed"]}
    assert data["problems"] == []
    for item in ITEMS:
        for adv in item.get("advisories", []):
            assert (item["id"], adv) in read, (item["id"], adv)


def test_about_one_item_in_six_is_worked() -> None:
    worked = sum(1 for i in ITEMS if i["kind"] == "worked")
    assert 0.12 <= worked / len(ITEMS) <= 0.22, worked / len(ITEMS)


def test_every_practice_code_item_has_a_check_in_its_unit() -> None:
    for item in ITEMS:
        if item["type"] != "code" or item["unit"] == "deploy" or item["kind"] != "practice":
            continue
        unit = ROOT / "estate" / item["unit"]
        tests = "".join(
            p.read_text(encoding="utf-8")
            for p in unit.rglob("*")
            if p.is_file() and "practice" in p.as_posix().lower() and p.suffix in {".java", ".py", ".ps1", ".js", ".cs"}
        )
        tests += (
            (unit / "tests" / "RulesService.Tests" / "RuleStoreTests.cs").read_text()
            if item["unit"] == "rules-service"
            else ""
        )
        assert item["check"] in tests, item["id"]


def test_every_fake_credential_is_in_its_file() -> None:
    creds = yaml.safe_load((ROOT / "inventory" / "fake-credentials.yaml").read_text(encoding="utf-8"))["credentials"]
    assert len(creds) >= 8
    for c in creds:
        assert c["value"] in (ROOT / c["file"]).read_text(encoding="utf-8"), c["item"]
