"""The runbooks, the term map and the skills map name files and commands. Check they exist."""

from __future__ import annotations

import importlib.util
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PAGES = [
    *sorted((ROOT / "records" / "runbooks").glob("*.md")),
    ROOT / "docs" / "skills-map.md",
    ROOT / "docs" / "veracode-map.md",
]
TICKED = re.compile(r"`([^`\n]+)`")
MODULE = re.compile(r"python -m ([A-Za-z_][\w.]*)")
RUNBOOKS = ("scheduled-tasks", "transfers", "database", "scans", "nightly", "bring-up-tear-down")


def ignored(rel: str) -> bool:
    """True when git ignores the path. A folder pattern only matches a path that ends in a slash
    when the folder does not exist, so both forms are tried."""
    for form in (rel, rel + "/"):
        if subprocess.run(["git", "check-ignore", "-q", "--no-index", form], cwd=ROOT, check=False).returncode == 0:
            return True
    return False


def paths(text: str) -> list[str]:
    found = []
    for token in TICKED.findall(text):
        if " " in token or "/" not in token or token.startswith(("/", "http")):
            continue
        if any(c in token for c in "*<>$\\{}"):
            continue
        found.append(token.rstrip("/"))
    return found


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_every_named_path_exists(page: Path) -> None:
    text = page.read_text(encoding="utf-8")
    missing = [p for p in paths(text) if not (ROOT / p).exists() and not ignored(p)]
    assert not missing, f"{page.name} names paths that do not exist: {missing}"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_every_named_module_exists(page: Path) -> None:
    text = page.read_text(encoding="utf-8")
    missing = [m for m in MODULE.findall(text) if importlib.util.find_spec(m) is None]
    assert not missing, f"{page.name} names modules that do not exist: {missing}"


def test_the_spec_runbooks_are_all_there() -> None:
    have = {p.stem for p in (ROOT / "records" / "runbooks").glob("*.md")}
    assert set(RUNBOOKS) <= have


def test_every_skill_row_has_evidence() -> None:
    rows = [r for r in (ROOT / "docs" / "skills-map.md").read_text(encoding="utf-8").splitlines() if r.startswith("| ")]
    body = rows[2:]
    assert len(body) == 11
    for row in body:
        evidence = row.rstrip(" |").rsplit("|", 1)[1]
        assert paths(evidence), f"no evidence path in: {row[:60]}"
