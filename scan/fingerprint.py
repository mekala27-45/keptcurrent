"""A finding keeps its identity when lines move.

The fingerprint is a hash of the rule, the file and the code around the reported line,
with whitespace squeezed out. Moving the code up or down the file keeps the same text
around it, so the fingerprint stays. Changing the line itself makes a new fingerprint.
"""

from __future__ import annotations

import hashlib
import re

CONTEXT = 1


def window(lines: list[str], line: int, context: int = CONTEXT) -> str:
    if not lines or line < 1:
        return ""
    lo = max(0, line - 1 - context)
    hi = min(len(lines), line + context)
    return "\n".join(re.sub(r"\s+", "", s) for s in lines[lo:hi])


def fingerprint(rule: str, file: str, lines: list[str], line: int, extra: str = "") -> str:
    material = "\x1f".join([rule, file, window(lines, line), extra])
    return hashlib.sha256(material.encode("utf-8")).hexdigest()[:24]
