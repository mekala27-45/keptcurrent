"""The text gates that run on every commit.

dashes      no em dash, en dash or horizontal bar in any authored file
statement   the statement on the README (first lines) and on every page and document
company     a company is named only inside the statement and the filed-as title
identifiers no real identifier of any kind: SSN, card, NPI, MBI, phone, email
pins        every action by commit hash, every image by digest, every listed in docs/pins.md

Each gate refuses to report a pass when it found nothing to scan.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path

from core.files import authored_files
from core.statement import COMPANY_NAMES, FILED_AS, STATEMENT, company_named, contains_statement


class GateError(AssertionError):
    pass


@dataclass(frozen=True)
class Hit:
    path: str
    line: int
    what: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.what}"


def _read(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


# ---------------------------------------------------------------- dashes

DASHES = {chr(0x2014): "em dash", chr(0x2013): "en dash", chr(0x2015): "horizontal bar"}


def find_dashes(text: str) -> list[tuple[int, str]]:
    hits: list[tuple[int, str]] = []
    for number, line in enumerate(text.splitlines(), start=1):
        for char, name in DASHES.items():
            if char in line:
                hits.append((number, name))
    return hits


def check_dashes(root: Path, files: list[Path] | None = None) -> int:
    targets = files if files is not None else authored_files(root, include_data=True)
    if not targets:
        raise GateError("the dash gate found no files to scan")
    problems = []
    for path in targets:
        text = _read(path)
        if text is None:
            continue
        problems += [str(Hit(str(path.relative_to(root)), n, name)) for n, name in find_dashes(text)]
    if problems:
        raise GateError("dash gate failed:\n" + "\n".join(problems[:50]))
    return len(targets)


# ---------------------------------------------------------------- statement

STATEMENT_EXEMPT_PREFIXES = (".claude/", ".github/", "tests/fixtures/", "node_modules/")
README_LEAD_LINES = 6


def statement_surfaces(root: Path) -> list[Path]:
    found: list[Path] = []
    for path in authored_files(root, include_data=True):
        rel = path.relative_to(root).as_posix()
        if path.suffix not in {".md", ".html"}:
            continue
        if rel.startswith(STATEMENT_EXEMPT_PREFIXES):
            continue
        found.append(path)
    for page in sorted((root / "site").rglob("*.html")) if (root / "site").exists() else []:
        if page not in found:
            found.append(page)
    return found


def visible_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".html":
        text = re.sub(r"<script.*?</script>", " ", text, flags=re.S)
        text = re.sub(r"<style.*?</style>", " ", text, flags=re.S)
        text = re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(text)
    return text


def check_statement(root: Path, files: list[Path] | None = None) -> int:
    targets = files if files is not None else statement_surfaces(root)
    if not targets:
        raise GateError("the statement gate found no surfaces to check")
    missing = [str(p.relative_to(root)) for p in targets if not contains_statement(visible_text(p))]
    readme = root / "README.md"
    if files is None:
        if not readme.exists():
            missing.append("README.md (missing)")
        else:
            lead = "\n".join(readme.read_text(encoding="utf-8").splitlines()[:README_LEAD_LINES])
            if not contains_statement(lead):
                missing.append("README.md (the statement is not in its first lines)")
    if missing:
        raise GateError("these surfaces are missing the statement:\n" + "\n".join(missing))
    return len(targets)


# ---------------------------------------------------------------- company

COMPANY_EXEMPT = {"docs/SPEC.md", "core/statement.py"}


def check_company(root: Path, files: list[Path] | None = None) -> int:
    """A company name may appear only inside the statement or the filed-as title line.

    When the statement no longer names the company, no file may name it at all,
    the build prompt copy in docs/SPEC.md included.
    """
    targets = files if files is not None else authored_files(root, include_data=True)
    if not targets:
        raise GateError("the company gate found no files to scan")
    named = company_named()
    problems: list[str] = []
    for path in targets:
        rel = path.relative_to(root).as_posix()
        text = _read(path)
        if text is None:
            continue
        if named and rel in COMPANY_EXEMPT:
            continue
        stripped = text.replace(STATEMENT, " ") if named else text
        for number, line in enumerate(stripped.splitlines(), start=1):
            if named and line.lstrip("# ").startswith(FILED_AS):
                continue
            for name in COMPANY_NAMES:
                if name in line:
                    problems.append(str(Hit(rel, number, f"names {name} outside the statement")))
    if problems:
        raise GateError("company gate failed:\n" + "\n".join(problems[:50]))
    return len(targets)


# ---------------------------------------------------------------- identifiers

SSN = re.compile(r"(?<![\w-])(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}(?![\w-])")
PAN = re.compile(r"(?<![\w.:/-])(?:\d[ -]?){13,19}(?![\w-])")
NPI = re.compile(r"(?<![\w.:/-])[12]\d{9}(?![\w.-])")
MBI = re.compile(
    r"(?<![A-Z0-9])[1-9][AC-HJKMNP-RT-Y][AC-HJKMNP-RT-Y0-9]\d-?[AC-HJKMNP-RT-Y][AC-HJKMNP-RT-Y0-9]\d-?"
    r"[AC-HJKMNP-RT-Y]{2}\d{2}(?![A-Z0-9])"
)
PHONE = re.compile(r"(?<![\w.])\(?\b\d{3}\)?[ .-]\d{3}[ .-]\d{4}\b(?![\w.-])")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ALLOWED_EMAIL_DOMAINS = ("example.com", "example.org", "example.net", "keptcurrent.example", "users.noreply.github.com")
ALLOWED_EMAILS = {"mekalaajayk@gmail.com", "noreply@anthropic.com", "noreply@github.com"}
# SSH protocol extension names are written like addresses (RFC 4251 section 6). They name a feature, not a person.
ALLOWED_EMAILS |= {"statvfs@openssh.com"}
IDENTIFIER_EXEMPT = {"docs/SPEC.md"}
# SBOMs carry the public mailing list addresses that open source projects publish in their
# package metadata. They identify projects, not people, so only the email check skips them.
EMAIL_EXEMPT_PREFIXES = ("evidence/sbom/",)
# Run metadata that GitHub writes (runner names end in a ten digit counter) is full of
# counters, so the NPI and phone checks skip it; the other checks still run.
COUNTER_EXEMPT_PREFIXES = ("evidence/ci/",)


def luhn_valid(digits: str) -> bool:
    total = 0
    for position, char in enumerate(reversed(digits)):
        n = int(char)
        if position % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def npi_valid(digits: str) -> bool:
    """An NPI passes the Luhn check with the 80840 prefix the standard defines."""
    return len(digits) == 10 and luhn_valid("80840" + digits)


def find_identifiers(text: str, *, emails: bool = True, counters: bool = True) -> list[tuple[int, str]]:
    hits: list[tuple[int, str]] = []
    for number, line in enumerate(text.splitlines(), start=1):
        if SSN.search(line):
            hits.append((number, "social security number pattern"))
        for m in PAN.finditer(line):
            digits = re.sub(r"[ -]", "", m.group(0))
            if 13 <= len(digits) <= 19 and len(set(digits)) > 1 and luhn_valid(digits):
                hits.append((number, "card number that passes the Luhn check"))
        for m in NPI.finditer(line) if counters else []:
            if npi_valid(m.group(0)):
                hits.append((number, "ten digit number that passes the NPI check"))
        if MBI.search(line):
            hits.append((number, "Medicare beneficiary identifier pattern"))
        if counters and PHONE.search(line):
            hits.append((number, "phone number pattern"))
        for m in EMAIL.finditer(line) if emails else []:
            address = m.group(0).lower()
            if address in ALLOWED_EMAILS or address.endswith(ALLOWED_EMAIL_DOMAINS):
                continue
            if address.split("@", 1)[1].split(".", 1)[0].isdigit():
                continue  # a package and version, such as name@1.2.3.jre, not an address
            hits.append((number, f"email address {address}"))
    return hits


def check_identifiers(root: Path, files: list[Path] | None = None) -> int:
    targets = files if files is not None else authored_files(root, include_data=True)
    if not targets:
        raise GateError("the identifier scan found no files to scan")
    problems: list[str] = []
    for path in targets:
        rel = path.relative_to(root).as_posix()
        if rel in IDENTIFIER_EXEMPT:
            continue
        text = _read(path)
        if text is None:
            continue
        emails = not rel.startswith(EMAIL_EXEMPT_PREFIXES)
        counters = not rel.startswith(COUNTER_EXEMPT_PREFIXES)
        found = find_identifiers(text, emails=emails, counters=counters)
        problems += [str(Hit(rel, n, what)) for n, what in found]
    if problems:
        raise GateError("identifier scan failed:\n" + "\n".join(problems[:50]))
    return len(targets)


# ---------------------------------------------------------------- pins

USES = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)", re.M)
FULL_SHA = re.compile(r"@[0-9a-f]{40}$")
IMAGE_LINE = re.compile(r"^\s*(?:-\s*)?(?:image|container):\s*['\"]?([^\s'\"#]+)", re.M)
FROM_LINE = re.compile(r"^\s*FROM\s+(?:--platform=\S+\s+)?(\S+)", re.M | re.I)
DIGEST = re.compile(r"@sha256:[0-9a-f]{64}$")
# Images built from this repository and never pushed are named keptcurrent/<unit>.
BUILT_HERE = "keptcurrent/"


def find_unpinned(root: Path) -> tuple[list[str], set[str]]:
    problems: list[str] = []
    pins: set[str] = set()
    for wf in sorted((root / ".github" / "workflows").glob("*.y*ml")):
        text = wf.read_text(encoding="utf-8")
        rel = wf.relative_to(root).as_posix()
        for m in USES.finditer(text):
            ref = m.group(1)
            if ref.startswith("./"):
                continue
            if not FULL_SHA.search(ref):
                problems.append(f"{rel}: action not pinned to a full commit hash: {ref}")
            else:
                pins.add(ref.split("@")[1])
        for m in IMAGE_LINE.finditer(text):
            image = m.group(1)
            if image.startswith("${{"):
                continue
            if not DIGEST.search(image):
                problems.append(f"{rel}: image not pinned by digest: {image}")
            else:
                pins.add(image.split("@")[1])
    for path in authored_files(root):
        rel = path.relative_to(root).as_posix()
        body = _read(path)
        if body is None:
            continue
        text = body
        if path.name == "Dockerfile" or path.name.startswith("Dockerfile."):
            for m in FROM_LINE.finditer(text):
                image = m.group(1)
                if image.lower() == "scratch" or image.startswith("$"):
                    continue
                if not DIGEST.search(image):
                    problems.append(f"{rel}: FROM not pinned by digest: {image}")
                else:
                    pins.add(image.split("@")[1])
        elif (
            rel.startswith(("deploy/", "estate/deploy/", "ops/", "owner-labs/")) and path.suffix in {".yaml", ".yml"}
        ) or rel == "bitbucket-pipelines.yml":
            for m in IMAGE_LINE.finditer(text):
                image = m.group(1)
                if image.startswith(BUILT_HERE):
                    continue
                if not DIGEST.search(image):
                    problems.append(f"{rel}: image not pinned by digest: {image}")
                else:
                    pins.add(image.split("@")[1])
    return problems, pins


def check_pins(root: Path) -> int:
    problems, pins = find_unpinned(root)
    if not pins and not problems:
        raise GateError("the pin gate found no actions or images to check")
    listed = (root / "docs" / "pins.md").read_text(encoding="utf-8") if (root / "docs" / "pins.md").exists() else ""
    for pin in sorted(pins):
        if pin not in listed:
            problems.append(f"docs/pins.md does not list {pin}")
    if problems:
        raise GateError("pin gate failed:\n" + "\n".join(problems[:50]))
    return len(pins)
