"""Cut the nightly report over from the Windows task to the Linux timer, and roll it back.

The lab models the two schedulers as files: the Windows task definition (Enabled) and the systemd unit
folder. On real hosts the same steps are the commands printed with --show-commands. Every step writes an
event to a journal, and a step that already happened is skipped, so running either command twice is safe.

Before it changes anything, cutover copies the original bytes of the task definition and of both unit
files into a backup folder beside the journal, and records their hashes. A unit file that did not exist is
recorded as absent. Rollback writes those exact bytes back, removes what was absent, and checks every hash.
A cutover that stopped half way reuses its first backup when run again, so the backup never captures a
half changed state.

Cutover refuses to start without a passing parity file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

UNITS = ("kc-report.service", "kc-report.timer")
SOURCE = Path(__file__).resolve().parent / "systemd"
ENABLED, DISABLED = b"    Enabled           = $true", b"    Enabled           = $false"
COMMANDS = {
    "cutover": [
        "Export-ScheduledTask -TaskName KC-Report > backup/KC-Report.xml",
        "cp -p /etc/systemd/system/kc-report.* backup/  (each unit file that exists)",
        "Disable-ScheduledTask -TaskName KC-Report",
        "install -m 644 kc-report.service kc-report.timer /etc/systemd/system/",
        "systemctl daemon-reload && systemctl enable --now kc-report.timer",
        "systemctl list-timers kc-report.timer",
    ],
    "rollback": [
        "systemctl disable --now kc-report.timer",
        "cp -p backup/kc-report.service backup/kc-report.timer /etc/systemd/system/  (rm each one that was absent)",
        "systemctl daemon-reload",
        "Register-ScheduledTask -TaskName KC-Report -Xml (Get-Content backup/KC-Report.xml -Raw) -Force",
        "Get-ScheduledTask -TaskName KC-Report | Select-Object State",
    ],
}


class CutoverError(Exception):
    pass


def _sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha(path: Path) -> str | None:
    return _sha_bytes(path.read_bytes()) if path.exists() else None


def _targets(definition: Path, unit_dir: Path) -> dict[str, Path]:
    return {"definition": definition, **{u: unit_dir / u for u in UNITS}}


def snapshot(definition: Path, unit_dir: Path) -> dict[str, str | None]:
    return {name: _sha(path) for name, path in _targets(definition, unit_dir).items()}


def _write(path: Path, data: bytes) -> None:
    """Write bytes through a temporary file and a rename, so a reader never sees half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.kc-tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def _event(journal: Path, step: str, outcome: str, **extra: Any) -> None:
    record = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "step": step, "outcome": outcome, **extra}
    journal.parent.mkdir(parents=True, exist_ok=True)
    with journal.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")


def _events(journal: Path) -> list[dict[str, Any]]:
    if not journal.exists():
        return []
    return [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines() if line.strip()]


def _snapshots(journal: Path) -> list[tuple[int, dict[str, Any]]]:
    return [(i, e) for i, e in enumerate(_events(journal)) if (e["step"], e["outcome"]) == ("snapshot", "taken")]


def _open_snapshot(journal: Path) -> dict[str, Any] | None:
    """The last snapshot that no finished rollback has closed."""
    taken = _snapshots(journal)
    if not taken:
        return None
    index, event = taken[-1]
    closed = any((e["step"], e["outcome"]) == ("rollback", "done") for e in _events(journal)[index + 1 :])
    return None if closed else event


def _backup_dir(journal: Path, number: int) -> Path:
    return journal.parent / f"{journal.stem}-backup" / f"{number:03d}"


def _take_snapshot(definition: Path, unit_dir: Path, journal: Path) -> dict[str, Any]:
    folder = _backup_dir(journal, len(_snapshots(journal)) + 1)
    before: dict[str, str | None] = {}
    for name, path in _targets(definition, unit_dir).items():
        if path.exists():
            data = path.read_bytes()
            _write(folder / name, data)
            if _sha(folder / name) != _sha_bytes(data):
                raise CutoverError(f"The backup of {path} does not match the original. Nothing changed.")
            before[name] = _sha_bytes(data)
        else:
            before[name] = None
    _event(journal, "snapshot", "taken", before=before, backup=str(folder))
    return {"before": before, "backup": str(folder)}


def _cut_over_bytes(original: bytes) -> bytes:
    return original.replace(ENABLED, DISABLED)


def cutover(definition: Path, unit_dir: Path, parity: Path, journal: Path) -> str:
    results = json.loads(parity.read_text(encoding="utf-8")) if parity.exists() else []
    if not results or not all(r["same"] for r in results):
        _event(journal, "cutover", "refused", reason="parity file missing or not all same")
        raise CutoverError(f"Parity has not passed ({parity}). Run the parity test first. Nothing changed.")
    snap = _open_snapshot(journal)
    if snap is None:
        if ENABLED not in definition.read_bytes():
            _event(journal, "cutover", "refused", reason="definition has no Enabled true line")
            raise CutoverError(f"{definition} does not hold the Enabled line this script expects. Nothing changed.")
        snap = _take_snapshot(definition, unit_dir, journal)
        resumed = False
    else:
        resumed = True
    original = (Path(snap["backup"]) / "definition").read_bytes()
    wanted = {"definition": _cut_over_bytes(original), **{u: (SOURCE / u).read_bytes() for u in UNITS}}
    targets = _targets(definition, unit_dir)
    if resumed and all(targets[n].exists() and targets[n].read_bytes() == b for n, b in wanted.items()):
        _event(journal, "cutover", "already done")
        return "already done"
    if resumed:
        _event(journal, "cutover", "resumed", backup=snap["backup"])
    for unit in UNITS:
        if not targets[unit].exists() or targets[unit].read_bytes() != wanted[unit]:
            _write(targets[unit], wanted[unit])
    _event(journal, "linux timer", "installed", units=list(UNITS))
    if definition.read_bytes() != wanted["definition"]:
        _write(definition, wanted["definition"])
    _event(journal, "windows task", "disabled")
    _event(journal, "cutover", "done", after=snapshot(definition, unit_dir))
    return "done"


def rollback(definition: Path, unit_dir: Path, journal: Path) -> str:
    taken = _snapshots(journal)
    if not taken:
        raise CutoverError("No snapshot in the journal, so there is nothing to roll back to.")
    snap = _open_snapshot(journal)
    if snap is None:
        if snapshot(definition, unit_dir) == taken[-1][1]["before"]:
            _event(journal, "rollback", "already done")
            return "already done"
        raise CutoverError("The last rollback finished, but the files have changed since. Check the journal.")
    before: dict[str, str | None] = snap["before"]
    folder = Path(snap["backup"])
    restored = []
    for name, path in _targets(definition, unit_dir).items():
        if before[name] is None:
            if path.exists():
                path.unlink()
                restored.append(f"{name} removed")
            continue
        if _sha(path) == before[name]:
            continue
        data = (folder / name).read_bytes()
        if _sha_bytes(data) != before[name]:
            _event(journal, "rollback", "stopped", reason=f"backup of {name} is damaged")
            raise CutoverError(f"The backup of {name} in {folder} does not match its hash. Nothing more changed.")
        _write(path, data)
        restored.append(f"{name} restored")
    _event(journal, "files", "restored", files=restored)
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
