"""The base image comparison works on sets of ids, on generated grype reports."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from ops.images.diff import compare, read_report, summary_lines

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "ops" / "images" / "audit-export.yaml"


def report(distro: tuple[str, str], *matches: tuple[str, ...]) -> dict[str, Any]:
    return {
        "distro": {"name": distro[0], "version": distro[1]},
        "matches": [
            {
                "vulnerability": {"id": m[0], "severity": m[1], "fix": {"state": m[4] if len(m) > 4 else "fixed"}},
                "artifact": {"name": m[2], "version": m[3]},
            }
            for m in matches
        ],
    }


OLD = report(
    ("debian", "10"),
    ("CVE-0000-0001", "High", "libssl1.1", "1.1.1n"),
    ("CVE-0000-0001", "High", "openssl", "1.1.1n", "not-fixed"),
    ("CVE-0000-0002", "Medium", "zlib1g", "1.2.11"),
    ("CVE-0000-0003", "Low", "bash", "5.0"),
)
NEW = report(
    ("debian", "12"),
    ("CVE-0000-0003", "Low", "bash", "5.2"),
    ("CVE-0000-0004", "Negligible", "coreutils", "9.1", "wont-fix"),
)


def test_sets_not_counts() -> None:
    result = compare(read_report(OLD, "old"), read_report(NEW, "new"))
    assert [i["id"] for i in result["gone"]["ids"]] == ["CVE-0000-0001", "CVE-0000-0002"]
    assert [i["id"] for i in result["new"]["ids"]] == ["CVE-0000-0004"]
    assert [i["id"] for i in result["kept"]["ids"]] == ["CVE-0000-0003"]
    assert result["before"]["ids"] == 3  # one id on two packages counts once
    assert result["gone"]["ids"][0]["packages"] == ["libssl1.1 1.1.1n", "openssl 1.1.1n"]
    assert result["kept"]["ids"][0]["packages"] == ["bash 5.2"]  # the package as it is after the move


def test_distro_and_severity_are_recorded() -> None:
    result = compare(read_report(OLD, "old"), read_report(NEW, "new"))
    assert result["before"]["distro"] == "debian 10"
    assert result["after"]["distro"] == "debian 12"
    assert result["gone"]["by_severity"] == {"High": 1, "Medium": 1}
    lines = summary_lines(result, "base")
    assert lines[0].startswith("base: before old (debian 10): 3 ids")


def test_a_clean_old_image_is_not_read_as_safe() -> None:
    # An end of life image can scan clean. The comparison reports that plainly as an empty before set.
    result = compare(read_report(report(("debian", "10")), "old"), read_report(NEW, "new"))
    assert result["before"]["ids"] == 0
    assert result["new"]["count"] == 2
    assert result["gone"]["count"] == 0


def test_plan_images_are_pinned_and_the_dockerfile_uses_the_after_image() -> None:
    plan = yaml.safe_load(PLAN.read_text(encoding="utf-8"))
    digest = re.compile(r"@sha256:[0-9a-f]{64}$")
    pins = (ROOT / "docs" / "pins.md").read_text(encoding="utf-8")
    for side in ("before", "after", "tried"):
        image = plan[side]["image"]
        assert digest.search(image), image
        assert image.split("@")[1] in pins
    dockerfile = (ROOT / plan["dockerfile"]).read_text(encoding="utf-8")
    assert dockerfile.splitlines()[0] == f"FROM {plan['after']['image']}"


def test_fix_state_counts_an_id_fixed_only_when_every_package_is() -> None:
    result = compare(read_report(OLD, "old"), read_report(NEW, "new"))
    assert result["before"]["by_fix_state"] == {"fixed": 2, "not-fixed": 1}
    assert result["after"]["by_fix_state"] == {"fixed": 1, "wont-fix": 1}
