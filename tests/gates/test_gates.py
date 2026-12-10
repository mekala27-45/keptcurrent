"""Each commit gate catches what it is for and passes clean text."""

from __future__ import annotations

from pathlib import Path

import pytest

from core import gates
from core.statement import COMPANY_NAMES, STATEMENT, contains_statement

EM = chr(0x2014)
EN = chr(0x2013)


def write(tmp_path: Path, name: str, text: str) -> Path:
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_dash_gate_finds_em_and_en_dashes(tmp_path: Path) -> None:
    bad = write(tmp_path, "a.md", f"one {EM} two\nthree {EN} four\n")
    with pytest.raises(gates.GateError, match="em dash"):
        gates.check_dashes(tmp_path, [bad])


def test_dash_gate_passes_plain_hyphens(tmp_path: Path) -> None:
    ok = write(tmp_path, "a.md", "a well-known fix, then a list - item\n")
    assert gates.check_dashes(tmp_path, [ok]) == 1


def test_dash_gate_refuses_nothing_to_scan(tmp_path: Path) -> None:
    with pytest.raises(gates.GateError, match="no files"):
        gates.check_dashes(tmp_path, [])


def test_statement_found_across_line_breaks() -> None:
    wrapped = STATEMENT.replace(". ", ".\n> ")
    assert contains_statement("# Title\n\n> " + wrapped)


def test_statement_gate_fails_a_page_without_it(tmp_path: Path) -> None:
    page = write(tmp_path, "page.html", "<html><body><p>No statement here.</p></body></html>")
    with pytest.raises(gates.GateError, match=r"page\.html"):
        gates.check_statement(tmp_path, [page])


def test_statement_gate_reads_visible_html_text(tmp_path: Path) -> None:
    page = write(tmp_path, "page.html", f"<html><body><p>{STATEMENT}</p></body></html>")
    assert gates.check_statement(tmp_path, [page]) == 1


def test_company_named_outside_statement_fails(tmp_path: Path) -> None:
    doc = write(tmp_path, "notes.md", f"We copied the layout of {COMPANY_NAMES[0]} tools.\n")
    with pytest.raises(gates.GateError, match="outside the statement"):
        gates.check_company(tmp_path, [doc])


def test_company_inside_statement_passes(tmp_path: Path) -> None:
    doc = write(tmp_path, "notes.md", f"> {STATEMENT}\n\nBody text.\n")
    assert gates.check_company(tmp_path, [doc]) == 1


@pytest.mark.parametrize(
    ("text", "what"),
    [
        # Built from parts so the scan of this file does not find literal identifiers.
        ("member ssn " + "219-09-" + "9999", "social security"),
        ("card " + "4111 1111" + " 1111 1111 on file", "Luhn"),
        ("provider npi " + "12345" + "67893", "NPI"),
        ("mbi " + "1EG4-" + "TE5-MK73", "Medicare"),
        ("call (555) " + "201-" + "3344 today", "phone"),
        ("mail jane.doe" + "@" + "hospital-mail.com", "email"),
    ],
)
def test_identifier_scan_catches_each_kind(text: str, what: str) -> None:
    found = [w for _, w in gates.find_identifiers(text)]
    assert any(what.lower() in w.lower() for w in found), found


@pytest.mark.parametrize(
    "text",
    [
        "member M000123 claim C0000045 provider PRV00042",
        "commit 11d5960a326750d5838078e36cf38b85af677262",
        "author mekalaajayk@gmail.com and test@example.com",
        "version 2.17.1 at 2026-12-10T03:09:18Z",
        "logical reads 104512",
    ],
)
def test_identifier_scan_passes_generated_ids(text: str) -> None:
    assert gates.find_identifiers(text) == []


def test_pin_gate_refuses_a_tag(tmp_path: Path) -> None:
    write(tmp_path, ".github/workflows/x.yml", "jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v4\n")
    write(tmp_path, "docs/pins.md", "")
    with pytest.raises(gates.GateError, match="not pinned"):
        gates.check_pins(tmp_path)


def test_pin_gate_requires_the_pin_to_be_listed(tmp_path: Path) -> None:
    sha = "11d5960a326750d5838078e36cf38b85af677262"
    write(tmp_path, ".github/workflows/x.yml", f"jobs:\n  a:\n    steps:\n      - uses: actions/checkout@{sha}\n")
    write(tmp_path, "docs/pins.md", "nothing listed\n")
    with pytest.raises(gates.GateError, match="does not list"):
        gates.check_pins(tmp_path)
    write(tmp_path, "docs/pins.md", f"| actions/checkout | {sha} |\n")
    assert gates.check_pins(tmp_path) == 1


def test_pin_gate_refuses_an_image_by_tag(tmp_path: Path) -> None:
    image = "mcr.microsoft.com/mssql/server:2022-latest"
    write(tmp_path, ".github/workflows/x.yml", f"jobs:\n  a:\n    services:\n      db:\n        image: {image}\n")
    write(tmp_path, "docs/pins.md", "")
    with pytest.raises(gates.GateError, match="digest"):
        gates.check_pins(tmp_path)


def test_repository_passes_every_text_gate() -> None:
    root = Path(__file__).resolve().parents[2]
    assert gates.check_dashes(root) > 0
    assert gates.check_statement(root) > 0
    assert gates.check_company(root) > 0
    assert gates.check_identifiers(root) > 0
    assert gates.check_pins(root) > 0
