"""The claim gate, written as a document renderer.

Ported from readback (packages/render, see docs/borrowed.md). Every published document
is a Jinja template under docs/templates rendered against results/manifest.json and
evidence/ledger.yaml. In check mode each template is rendered again and compared with
the file on disk, so a number cannot be typed into a document by hand. A second check
reads the templates and refuses digits typed outside a template expression, apart from
a short committed list of literals.
"""

from __future__ import annotations

import difflib
import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from core.ledger import Ledger
from core.manifest import Manifest, format_value
from core.statement import FILED_AS, STATEMENT, statement_markdown

TEMPLATE_ROOT = Path("docs/templates")
ALLOWED_LITERALS = TEMPLATE_ROOT / "_allowed_literals.txt"

_EXPRESSION = re.compile(r"\{\{.*?\}\}|\{%.*?%\}|\{#.*?#\}", re.S)
_DIGIT_RUN = re.compile(r"\d[\d,.]*")


@dataclass(frozen=True)
class Target:
    template: str
    output: str


@dataclass(frozen=True)
class Drift:
    output: str
    diff: str


class ClaimGateError(AssertionError):
    pass


def discover(root: Path) -> list[Target]:
    folder = root / TEMPLATE_ROOT
    targets: list[Target] = []
    if not folder.exists():
        return targets
    for template in sorted(folder.rglob("*.j2")):
        rel = template.relative_to(folder)
        if any(part.startswith("_") for part in rel.parts):
            continue
        targets.append(Target(template=rel.as_posix(), output=rel.with_suffix("").as_posix()))
    return targets


def environment(root: Path, manifest: Manifest, ledger: Ledger) -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(root / TEMPLATE_ROOT)),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
        trim_blocks=True,
        lstrip_blocks=True,
        autoescape=False,
    )
    env.globals.update(
        v=manifest.text,
        raw=manifest.raw,
        table=manifest.table_markdown,
        rows=lambda key: manifest.tables[key].rows,
        tab=lambda key: manifest.tables[key],
        fmt=format_value,
        has=lambda key: key in manifest.values or key in manifest.tables,
        statement=statement_markdown,
        statement_text=STATEMENT,
        filed_as=FILED_AS,
        ledger=ledger,
        generated=manifest.generated,
    )
    return env


class Renderer:
    def __init__(self, root: Path, manifest: Manifest, ledger: Ledger, targets: Sequence[Target]) -> None:
        if not targets:
            raise ClaimGateError("the claim gate was given no documents to render")
        if not (manifest.values or manifest.tables):
            raise ClaimGateError("the claim gate was given an empty manifest")
        self.root = root
        self.targets = list(targets)
        self.env = environment(root, manifest, ledger)

    def render(self, target: Target) -> str:
        return self.env.get_template(target.template).render()

    def write_all(self) -> list[Path]:
        written: list[Path] = []
        for target in self.targets:
            out = self.root / target.output
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(self.render(target), encoding="utf-8")
            written.append(out)
        return written

    def check_all(self) -> list[Drift]:
        drifts: list[Drift] = []
        for target in self.targets:
            out = self.root / target.output
            expected = self.render(target)
            actual = out.read_text(encoding="utf-8") if out.exists() else ""
            if expected != actual:
                diff = "".join(
                    difflib.unified_diff(
                        actual.splitlines(keepends=True),
                        expected.splitlines(keepends=True),
                        fromfile=f"{target.output} (on disk)",
                        tofile=f"{target.output} (rendered)",
                        n=1,
                    )
                )
                drifts.append(Drift(target.output, diff or "file missing"))
        return drifts


def hand_typed_numbers(template_text: str, allowed: Iterable[str]) -> list[str]:
    """Digit runs outside template expressions that are not on the allow list."""
    prose = _EXPRESSION.sub(" ", template_text)
    for literal in sorted(allowed, key=len, reverse=True):
        prose = prose.replace(literal, " ")
    return [m.group(0) for m in _DIGIT_RUN.finditer(prose)]


def load_allowed_literals(path: Path) -> list[str]:
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]


def check_templates(root: Path) -> list[str]:
    allowed = load_allowed_literals(root / ALLOWED_LITERALS)
    problems: list[str] = []
    for template in sorted((root / TEMPLATE_ROOT).rglob("*.j2")):
        typed = hand_typed_numbers(template.read_text(encoding="utf-8"), allowed)
        if typed:
            problems.append(f"{template.relative_to(root)}: typed numbers {sorted(set(typed))}")
    return problems
