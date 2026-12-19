"""The dashboard page: rendered from the manifest, well formed, and its tabs and bars hold together."""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "site" / "dashboard.html"
VOID = {"meta", "link", "br", "img", "input", "hr"}


class Tree(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.ids: list[str] = []
        self.controls: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(str(a["id"]))
        if a.get("role") == "tab":
            self.controls.append(str(a.get("aria-controls")))
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"close {tag} with {self.stack[-1:]} open at line {self.getpos()[0]}")
            return
        self.stack.pop()


def parsed() -> Tree:
    tree = Tree()
    tree.feed(PAGE.read_text(encoding="utf-8"))
    return tree


def test_the_page_is_well_formed() -> None:
    tree = parsed()
    assert tree.errors == []
    assert tree.stack == []


def test_every_tab_opens_a_panel_and_ids_are_unique() -> None:
    tree = parsed()
    assert len(tree.controls) == 5
    assert set(tree.controls) <= set(tree.ids)
    assert len(tree.ids) == len(set(tree.ids))


def test_bar_widths_are_shares() -> None:
    widths = [float(w) for w in re.findall(r"width: ([\d.]+)%", PAGE.read_text(encoding="utf-8"))]
    assert widths
    assert all(0 <= w <= 100 for w in widths)


def test_every_unit_and_scanner_in_the_manifest_is_on_the_page() -> None:
    text = PAGE.read_text(encoding="utf-8")
    tables = json.loads((ROOT / "results" / "manifest.json").read_text(encoding="utf-8"))["tables"]
    for key in ("policy.units", "scorecard.by_scanner", "tasks.table"):
        for row in tables[key]["rows"]:
            assert f"<td>{row[0]}</td>" in text, (key, row[0])


def test_both_pages_link_to_each_other() -> None:
    assert 'href="dashboard.html"' in (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    assert 'href="index.html"' in PAGE.read_text(encoding="utf-8")
