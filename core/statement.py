"""The statement that opens the README and appears on every page and document.

The second sentence is the only place a company is named. If it is removed, the
company gate requires that no company name appears anywhere in the repository.
"""

from __future__ import annotations

import re

SENTENCES: tuple[str, ...] = (
    "Keptcurrent is a personal practice project.",
    "I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti.",
    "It is not affiliated with or endorsed by that company and holds none of its data or code.",
    "The estate is deliberately out of date and insecure.",
    "Do not deploy it.",
    "All data is generated.",
)

STATEMENT: str = " ".join(SENTENCES)

COMPANY_NAMES: tuple[str, ...] = ("Cotiviti", "Structure Health")

FILED_AS: str = "Cotiviti | Structure Health"


def company_named() -> bool:
    """True while the statement still carries the sentence that names the company."""
    return any(name in STATEMENT for name in COMPANY_NAMES)


def _squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def contains_statement(text: str) -> bool:
    """True when the full statement appears in the text, ignoring line breaks and markup emphasis."""
    flat = _squash(text.replace("*", "").replace("_", " ").replace("> ", " "))
    return _squash(STATEMENT.replace("_", " ")) in flat


def statement_markdown() -> str:
    return "> " + STATEMENT
