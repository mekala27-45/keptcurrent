"""One shape for every finding, whatever scanner reported it."""

from __future__ import annotations

from dataclasses import dataclass, field

SEVERITIES = ("very high", "high", "medium", "low", "very low")


@dataclass
class Finding:
    unit: str
    file: str
    line: int
    rule: str
    weakness_class: str
    cwe: str
    severity: str
    scanner: str
    scanner_version: str
    database_time: str
    message: str
    fingerprint: str = ""
    advisories: list[str] = field(default_factory=list)
    package: str = ""
    version: str = ""
    dependency_path: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.severity not in SEVERITIES:
            raise ValueError(f"severity {self.severity!r} is not on the five level scale")
        if not self.sources:
            self.sources = [self.scanner]


@dataclass(frozen=True)
class ScanRecord:
    """What ran: the scanner, its version, the time of its database, and where the SARIF is."""

    unit: str
    scanner: str
    scanner_version: str
    database_time: str
    sarif: str
    results: int
    started: str


class ScanFailed(RuntimeError):
    """A scan that did not run, or ran without a database, is a failure and never a pass."""
