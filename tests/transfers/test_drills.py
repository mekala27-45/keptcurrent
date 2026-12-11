"""Each transfer drill produces its failure against a real OpenSSH server and checks the client's words.

The lab needs sshd and root or passwordless sudo. Without them the tests skip, unless KC_REQUIRE_LAB=1,
which the transfers workflow sets so a lab that did not run fails the job.
"""

from __future__ import annotations

import shutil
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import paramiko
import pytest
import yaml

from ops.transfers import lab as lab_mod
from ops.transfers.client import Endpoint, TransferError, connect, load_manifest, send, upload, write_manifest
from tests.transfers.conftest import generated_file

DRILLS = {d["id"]: d for d in yaml.safe_load(Path("ops/transfers/drills.yaml").read_text())["drills"]}


def endpoint(lab: lab_mod.Lab, keys: dict[str, Path], account: str = "kc_partner_a", **over: Any) -> Endpoint:
    values: dict[str, Any] = {
        "host": "127.0.0.1",
        "port": lab.port,
        "account": account,
        "key_file": keys[account],
        "known_hosts": keys["known_hosts"],
    }
    values.update(over)
    return Endpoint(**values)


def package(
    tmp_path: Path, name: str = "claims-20261211.csv", size: int = 50_000, **kw: Any
) -> tuple[Path, dict[str, Any]]:
    f = generated_file(tmp_path, name, size)
    write_manifest(tmp_path / "manifest.json", [f], **kw)
    return f, load_manifest(tmp_path / "manifest.json")


def expect(drill: str, err: pytest.ExceptionInfo[TransferError]) -> None:
    d = DRILLS[drill]
    assert err.value.layer == d["layer"], f"{drill} stopped at {err.value.layer}: {err.value.message}"
    assert d["expect"] in err.value.message, err.value.message


def test_both_accounts_send_and_verify(lab: lab_mod.Lab, keys: dict[str, Path], tmp_path: Path) -> None:
    for account in lab_mod.ACCOUNTS:
        f, m = package(tmp_path, f"{account}.csv")
        result = send(endpoint(lab, keys, account), f, "/inbound", m)
        assert result.status == "sent"
        landed = lab.inbound(account) / f.name
        assert lab_mod._root("sha256sum", str(landed)).stdout.split()[0] == result.sha256
        assert not lab_mod._root("ls", "-A", str(lab.inbound(account))).stdout.count(".part")


def test_t01_name_does_not_resolve(lab: lab_mod.Lab, keys: dict[str, Path], tmp_path: Path) -> None:
    f, m = package(tmp_path)
    with pytest.raises(TransferError) as err:
        send(endpoint(lab, keys, host="sftp.kc-lab.invalid"), f, "/inbound", m)
    expect("T01", err)


def test_t02_port_closed(lab: lab_mod.Lab, keys: dict[str, Path], tmp_path: Path) -> None:
    f, m = package(tmp_path)
    with pytest.raises(TransferError) as err:
        send(endpoint(lab, keys, port=lab_mod.free_port()), f, "/inbound", m)
    expect("T02", err)


def test_t03_host_key_changed(lab: lab_mod.Lab, keys: dict[str, Path], tmp_path: Path) -> None:
    f, m = package(tmp_path)
    other = tmp_path / "other"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(other)], check=True)
    known = tmp_path / "known_hosts"
    known.write_text(
        f"[127.0.0.1]:{lab.port} {other.with_suffix('.pub').read_text().split(' ', 2)[0]} "
        f"{other.with_suffix('.pub').read_text().split(' ', 2)[1]}\n"
    )
    with pytest.raises(TransferError) as err:
        send(endpoint(lab, keys, known_hosts=known), f, "/inbound", m)
    expect("T03", err)
    assert "changed" in err.value.message


def test_t04_key_refused(lab: lab_mod.Lab, keys: dict[str, Path], tmp_path: Path) -> None:
    f, m = package(tmp_path)
    stranger = tmp_path / "stranger_ed25519"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(stranger)], check=True)
    with pytest.raises(TransferError) as err:
        send(endpoint(lab, keys, key_file=stranger), f, "/inbound", m)
    expect("T04", err)


def test_t05_key_file_permissions(lab: lab_mod.Lab, keys: dict[str, Path], tmp_path: Path) -> None:
    f, m = package(tmp_path)
    loose = tmp_path / "loose_ed25519"
    shutil.copy(keys["kc_partner_a"], loose)
    loose.chmod(0o644)
    with pytest.raises(TransferError) as err:
        send(endpoint(lab, keys, key_file=loose), f, "/inbound", m)
    expect("T05", err)
    loose.chmod(0o600)
    assert send(endpoint(lab, keys, key_file=loose), f, "/inbound", m).status in {"sent", "already there"}


def test_t06_locked_to_own_folder(lab: lab_mod.Lab, keys: dict[str, Path], tmp_path: Path) -> None:
    f, m = package(tmp_path)
    with pytest.raises(TransferError) as err:
        send(endpoint(lab, keys), f, "/kc_partner_b/inbound", m)
    expect("T06", err)


def test_t07_disk_full(lab: lab_mod.Lab, keys: dict[str, Path], tmp_path: Path) -> None:
    f, m = package(tmp_path, "big.csv", size=200_000)
    lab.fill_disk("kc_partner_b", size_kb=64)
    try:
        with pytest.raises(TransferError) as err:
            send(endpoint(lab, keys, "kc_partner_b"), f, "/inbound", m)
        expect("T07", err)
        assert lab_mod._root("ls", "-A", str(lab.inbound("kc_partner_b"))).stdout.strip() == ""
    finally:
        lab.clear_disk("kc_partner_b")
    assert send(endpoint(lab, keys, "kc_partner_b"), f, "/inbound", m).status == "sent"


def test_t08_upload_cut_off_then_rerun(lab: lab_mod.Lab, keys: dict[str, Path], tmp_path: Path) -> None:
    f, m = package(tmp_path, "cut.csv", size=300_000)
    ep = endpoint(lab, keys)

    with pytest.raises(TransferError) as err, connect(ep) as client:
        transport = client.get_channel().get_transport()  # type: ignore[union-attr]

        def cut(sent: int) -> None:
            if sent >= 64 * 1024:
                transport.close()

        upload(client, f, "/inbound", m, on_chunk=cut)
    expect("T08", err)
    listing = lab_mod._root("ls", "-A", str(lab.inbound("kc_partner_a"))).stdout.split()
    assert "cut.csv" not in listing, "a cut off upload must never appear under its final name"
    assert send(ep, f, "/inbound", m).status == "sent"
    assert ".cut.csv.part" not in lab_mod._root("ls", "-A", str(lab.inbound("kc_partner_a"))).stdout.split()


def test_t09_file_arrives_twice(lab: lab_mod.Lab, keys: dict[str, Path], tmp_path: Path) -> None:
    f, m = package(tmp_path, "twice.csv")
    ep = endpoint(lab, keys)
    assert send(ep, f, "/inbound", m).status == "sent"
    assert send(ep, f, "/inbound", m).status == "already there"
    other = tmp_path / "other"
    other.mkdir()
    g, m2 = package(other, "twice.csv", size=60_000)
    with pytest.raises(TransferError) as err:
        send(ep, g, "/inbound", m2)
    expect("T09", err)


def test_t10_clock_wrong(lab: lab_mod.Lab, keys: dict[str, Path], tmp_path: Path) -> None:
    f, m = package(tmp_path, created=datetime.now(UTC) + timedelta(hours=2))
    with pytest.raises(TransferError) as err:
        send(endpoint(lab, keys), f, "/inbound", m)
    expect("T10", err)


def test_every_drill_has_a_test() -> None:
    names = {n for n in globals() if n.startswith("test_t")}
    for drill in DRILLS:
        assert any(n.startswith(f"test_{drill.lower()}_") for n in names), drill


def test_paramiko_offers_no_password_fallback() -> None:
    # The client signs in with a key only. A password prompt would hide a refused key.
    assert "auth_password" not in Path("ops/transfers/client.py").read_text()
    assert paramiko.__version__
