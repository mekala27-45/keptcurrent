"""The claim gate: documents render from the manifest and the ledger, drift is caught."""

from __future__ import annotations

from pathlib import Path

import pytest

from core.ledger import Entry, Ledger
from core.manifest import ManifestBuilder
from core.render import ClaimGateError, Renderer, Target, discover, hand_typed_numbers


def manifest():  # type: ignore[no-untyped-def]
    b = ManifestBuilder("2026-12-10")
    b.value("scan.findings", 61, "int", source="evidence/scan.json")
    b.value("fix.share", 0.1667, "pct1", source="evidence/fixes.json")
    return b.build()


def ledger() -> Ledger:
    return Ledger([Entry("a", "A thing", "ran", "2026-12-10", "local", None, "evidence/a.txt")])


def repo(tmp_path: Path) -> Path:
    t = tmp_path / "docs" / "templates"
    t.mkdir(parents=True)
    (t / "README.md.j2").write_text("Findings {{ v('scan.findings') }}, worked {{ v('fix.share') }}.\n")
    (t / "_partial.md.j2").write_text("partial\n")
    return tmp_path


def test_renders_then_matches(tmp_path: Path) -> None:
    root = repo(tmp_path)
    r = Renderer(root, manifest(), ledger(), discover(root))
    r.write_all()
    assert (root / "README.md").read_text() == "Findings 61, worked 16.7%.\n"
    assert r.check_all() == []


def test_a_hand_edit_is_drift(tmp_path: Path) -> None:
    root = repo(tmp_path)
    r = Renderer(root, manifest(), ledger(), discover(root))
    r.write_all()
    (root / "README.md").write_text("Findings 62, worked 16.7%.\n")
    drifts = r.check_all()
    assert len(drifts) == 1 and "62" in drifts[0].diff


def test_partials_do_not_render(tmp_path: Path) -> None:
    assert [t.output for t in discover(repo(tmp_path))] == ["README.md"]


def test_typed_numbers_are_found_outside_expressions() -> None:
    assert hand_typed_numbers("We fixed 12 findings {{ v('x') }}", []) == ["12"]
    assert hand_typed_numbers("Since v0.1.0 {{ v('x') }}", ["v0.1.0"]) == []


def test_a_missing_key_fails_the_render(tmp_path: Path) -> None:
    root = repo(tmp_path)
    (root / "docs/templates/README.md.j2").write_text("{{ v('not.there') }}\n")
    r = Renderer(root, manifest(), ledger(), discover(root))
    with pytest.raises(KeyError):
        r.write_all()


def test_refuses_an_empty_manifest(tmp_path: Path) -> None:
    with pytest.raises(ClaimGateError, match="empty manifest"):
        Renderer(tmp_path, ManifestBuilder("2026-12-10").build(), ledger(), [Target("a.j2", "a")])


def test_ledger_refuses_a_claim_without_its_file(tmp_path: Path) -> None:
    led = Ledger([Entry("a", "A thing", "ran", "2026-12-10", "local", None, "evidence/missing.txt")])
    assert any("does not exist" in p for p in led.problems(tmp_path))


def test_ledger_requires_a_workflow_run_for_actions(tmp_path: Path) -> None:
    (tmp_path / "e.txt").write_text("x")
    led = Ledger([Entry("a", "A thing", "ran", "2026-12-10", "github actions", None, "e.txt")])
    assert any("workflow run" in p for p in led.problems(tmp_path))
