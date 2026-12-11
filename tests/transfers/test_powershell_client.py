"""The PowerShell client against the same lab: a clean send, a repeat, and the layer drills it can produce."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from ops.transfers import lab as lab_mod
from ops.transfers.client import write_manifest
from tests.transfers.conftest import generated_file

PWSH = shutil.which("pwsh") or str(Path.home() / ".dotnet/tools/pwsh")
pytestmark = pytest.mark.skipif(not Path(PWSH).exists(), reason="PowerShell 7 is not installed")


def run(lab: lab_mod.Lab, keys: dict[str, Path], file: Path, **over: str) -> tuple[int, str]:
    args = {
        "File": str(file),
        "Manifest": str(file.parent / "manifest.json"),
        "Account": "kc_partner_a",
        "KeyFile": str(keys["kc_partner_a"]),
        "KnownHosts": str(keys["known_hosts"]),
        "Port": str(lab.port),
    }
    args.update(over)
    cmd = [PWSH, "-NoProfile", "-File", "ops/transfers/Send-LabFile.ps1"]
    for k, v in args.items():
        cmd += [f"-{k}", v]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=120, env={**os.environ, "NO_COLOR": "1"})
    return p.returncode, p.stdout.strip().splitlines()[-1] if p.stdout.strip() else "STDERR " + p.stderr[-600:]


@pytest.fixture
def package(tmp_path: Path) -> Path:
    f = generated_file(tmp_path, "ps-claims.csv", 40_000)
    write_manifest(tmp_path / "manifest.json", [f])
    return f


def test_send_then_repeat(lab: lab_mod.Lab, keys: dict[str, Path], package: Path) -> None:
    assert run(lab, keys, package) == (0, run_text("sent", package))
    code, text = run(lab, keys, package)
    assert (code, text) == (0, "already there: ps-claims.csv")


def run_text(status: str, f: Path) -> str:
    import json

    e = json.loads((f.parent / "manifest.json").read_text())["files"][f.name]
    return f"{status}: {f.name}, {e['size']} bytes, sha256 {e['sha256']}"


@pytest.mark.parametrize(
    ("over", "layer"),
    [
        ({"HostName": "sftp.kc-lab.invalid"}, "name"),
        ({"Port": "1"}, "port"),
        ({"Folder": "/kc_partner_b/inbound"}, "permission"),
    ],
)
def test_layers(lab: lab_mod.Lab, keys: dict[str, Path], package: Path, over: dict[str, str], layer: str) -> None:
    code, text = run(lab, keys, package, **over)
    assert code == 1
    assert text.startswith(f"FAILED at {layer}:"), text


def test_refused_key(lab: lab_mod.Lab, keys: dict[str, Path], package: Path, tmp_path: Path) -> None:
    stranger = tmp_path / "stranger"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(stranger)], check=True)
    code, text = run(lab, keys, package, KeyFile=str(stranger))
    assert (code, text.split(":")[0]) == (1, "FAILED at sign in")


def test_changed_host_key(lab: lab_mod.Lab, keys: dict[str, Path], package: Path, tmp_path: Path) -> None:
    other = tmp_path / "other"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(other)], check=True)
    kind, body = other.with_suffix(".pub").read_text().split()[:2]
    known = tmp_path / "known"
    known.write_text(f"[127.0.0.1]:{lab.port} {kind} {body}\n")
    code, text = run(lab, keys, package, KnownHosts=str(known))
    assert (code, text.split(":")[0]) == (1, "FAILED at host key")
