"""Cut the nightly report over from the Windows task to the Linux timer, and roll it back.

The lab models the two schedulers as files: the Windows task definition (Enabled) and the systemd unit
folder. On real hosts the same steps are the commands printed with --show-commands. Every step writes an
event to a journal, and a step that already happened is skipped, so running either command twice is safe.

Cutover refuses to start without a passing parity file. Rollback puts both sides back to the exact bytes
recorded before the cutover and checks it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

UNITS = ("kc-report.service", "kc-report.timer")
SOURCE = Path(__file__).resolve().parent / "systemd"
ENABLED, DISABLED = "    Enabled           = $true", "    Enabled           = $false"
COMMANDS = {
    "cutover": [
        "Disable-ScheduledTask -TaskName KC-Report",
        "install -m 644 kc-report.service kc-report.timer /etc/systemd/system/",
        "systemctl daemon-reload && systemctl enable --now kc-report.timer",
        "systemctl list-timers kc-report.timer",
    ],
    "rollback": [
        "systemctl disable --now kc-report.timer",
        "rm /etc/systemd/system/kc-report.service /etc/systemd/system/kc-report.timer && systemctl daemon-reload",
        "Enable-ScheduledTask -TaskName KC-Report",
        "Get-ScheduledTask -TaskName KC-Report | Select-Object State",
    ],
}


class CutoverError(Exception):
    pass


def _sha(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def snapshot(definition: Path, unit_dir: Path) -> dict[str, str | None]:
    return {"definition": _sha(definition), **{u: _sha(unit_dir / u) for u in UNITS}}


def _event(journal: Path, step: str, outcome: str, **extra: Any) -> None:
    record = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "step": step, "outcome": outcome, **extra}
    with journal.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")


def _events(journal: Path) -> list[dict[str, Any]]:
    if not journal.exists():
        return []
    return [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines() if line.strip()]


def cutover(definition: Path, unit_dir: Path, parity: Path, journal: Path) -> str:
    results = json.loads(parity.read_text(encoding="utf-8")) if parity.exists() else []
    if not results or not all(r["same"] for r in results):
        _event(journal, "cutover", "refused", reason="parity file missing or not all same")
        raise CutoverError(f"Parity has not passed ({parity}). Run the parity test first. Nothing changed.")
    text = definition.read_text(encoding="utf-8")
    if DISABLED in text and all((unit_dir / u).exists() for u in UNITS):
        _event(journal, "cutover", "already done")
        return "already done"
    before = snapshot(definition, unit_dir)
    _event(journal, "snapshot", "taken", before=before)
    if ENABLED not in text:
        raise CutoverError(f"{definition} does not hold the Enabled line this script expects. Nothing changed.")
    unit_dir.mkdir(parents=True, exist_ok=True)
    for unit in UNITS:
        shutil.copyfile(SOURCE / unit, unit_dir / unit)
    _event(journal, "linux timer", "installed", units=list(UNITS))
    definition.write_text(text.replace(ENABLED, DISABLED), encoding="utf-8")
    _event(journal, "windows task", "disabled")
    _event(journal, "cutover", "done", after=snapshot(definition, unit_dir))
    return "done"


def rollback(definition: Path, unit_dir: Path, journal: Path) -> str:
    taken = [e for e in _events(journal) if e["step"] == "snapshot"]
    if not taken:
        raise CutoverError("No snapshot in the journal, so there is nothing to roll back to.")
    before = taken[-1]["before"]
    if snapshot(definition, unit_dir) == before:
        _event(journal, "rollback", "already done")
        return "already done"
    text = definition.read_text(encoding="utf-8")
    definition.write_text(text.replace(DISABLED, ENABLED), encoding="utf-8")
    _event(journal, "windows task", "enabled")
    for unit in UNITS:
        if before[unit] is None:
            (unit_dir / unit).unlink(missing_ok=True)
    _event(journal, "linux timer", "removed")
    after = snapshot(definition, unit_dir)
    if after != before:
        _event(journal, "rollback", "mismatch", before=before, after=after)
        raise CutoverError("Rollback finished but the files do not match the snapshot. Check the journal.")
    _event(journal, "rollback", "done", after=after)
    return "done"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["cutover", "rollback"])
    parser.add_argument("--definition", type=Path, required=True)
    parser.add_argument("--unit-dir", type=Path, required=True)
    parser.add_argument("--parity", type=Path, default=Path("results/migrate/parity.json"))
    parser.add_argument("--journal", type=Path, required=True)
    parser.add_argument("--show-commands", action="store_true")
    args = parser.parse_args(argv)
    if args.show_commands:
        print("\n".join(COMMANDS[args.action]))
        return 0
    try:
        if args.action == "cutover":
            outcome = cutover(args.definition, args.unit_dir, args.parity, args.journal)
        else:
            outcome = rollback(args.definition, args.unit_dir, args.journal)
    except CutoverError as err:
        print(f"stopped: {err}")
        return 1
    print(f"{args.action}: {outcome}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
