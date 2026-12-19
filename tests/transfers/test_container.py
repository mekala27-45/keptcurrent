"""The same server in a container: the client sends to both accounts, and the drills that need no server change
fail the same way.

The transfers workflow builds ops/transfers/container/Dockerfile, starts it with the partner keys, and runs this
file with KC_CONTAINER_KEYS (the key folder) and KC_CONTAINER_PORT. Without them the tests skip, unless
KC_REQUIRE_CONTAINER=1, so a container that did not start fails the job.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml

from ops.transfers import lab as lab_mod
from ops.transfers.client import Endpoint, TransferError, connect, load_manifest, send, upload, write_manifest
from tests.transfers.conftest import generated_file

DRILLS = {d["id"]: d for d in yaml.safe_load(Path("ops/transfers/drills.yaml").read_text())["drills"]}
KEYS = os.environ.get("KC_CONTAINER_KEYS")
PORT = int(os.environ.get("KC_CONTAINER_PORT", "0"))

if not (KEYS and PORT):
    if os.environ.get("KC_REQUIRE_CONTAINER") == "1":
        raise RuntimeError("KC_REQUIRE_CONTAINER is set but KC_CONTAINER_KEYS or KC_CONTAINER_PORT is missing")
    pytest.skip("no transfers container to talk to", allow_module_level=True)


@pytest.fixture(scope="module")
def known_hosts(tmp_path_factory: pytest.TempPathFactory) -> Path:
    pub = (Path(str(KEYS)) / "host_ed25519.pub").read_text(encoding="utf-8").strip()
    path = tmp_path_factory.mktemp("known") / "known_hosts"
    path.write_text(f"[127.0.0.1]:{PORT} {pub}\n", encoding="utf-8")
    return path


def endpoint(pinned: Path, account: str = "kc_partner_a", **over: Any) -> Endpoint:
    values: dict[str, Any] = {
        "host": "127.0.0.1",
        "port": PORT,
        "account": account,
        "key_file": Path(str(KEYS)) / f"{account}_ed25519",
        "known_hosts": pinned,
    }
    values.update(over)
    return Endpoint(**values)


def package(tmp_path: Path, name: str, size: int = 50_000) -> tuple[Path, dict[str, Any]]:
    f = generated_file(tmp_path, name, size)
    write_manifest(tmp_path / "manifest.json", [f])
    return f, load_manifest(tmp_path / "manifest.json")


def expect(drill: str, err: pytest.ExceptionInfo[TransferError]) -> None:
    d = DRILLS[drill]
    assert err.value.layer == d["layer"], f"{drill} stopped at {err.value.layer}: {err.value.message}"
    assert d["expect"] in err.value.message, err.value.message


def test_both_accounts_send_and_verify(known_hosts: Path, tmp_path: Path) -> None:
    for account in lab_mod.ACCOUNTS:
        f, m = package(tmp_path, f"container-{account}.csv")
        assert send(endpoint(known_hosts, account), f, "/inbound", m).status == "sent"
        with connect(endpoint(known_hosts, account)) as client:
            assert f.name in client.listdir("/inbound")


def test_host_key_changed(known_hosts: Path, tmp_path: Path) -> None:
    f, m = package(tmp_path, "hostkey.csv")
    other = tmp_path / "other"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(other)], check=True)
    kind, key = other.with_suffix(".pub").read_text().split(" ", 2)[:2]
    wrong = tmp_path / "known_hosts"
    wrong.write_text(f"[127.0.0.1]:{PORT} {kind} {key}\n")
    with pytest.raises(TransferError) as err:
        send(endpoint(known_hosts, known_hosts=wrong), f, "/inbound", m)
    expect("T03", err)


def test_key_refused(known_hosts: Path, tmp_path: Path) -> None:
    f, m = package(tmp_path, "stranger.csv")
    stranger = tmp_path / "stranger_ed25519"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(stranger)], check=True)
    with pytest.raises(TransferError) as err:
        send(endpoint(known_hosts, key_file=stranger), f, "/inbound", m)
    expect("T04", err)


def test_locked_to_own_folder(known_hosts: Path, tmp_path: Path) -> None:
    f, m = package(tmp_path, "locked.csv")
    with pytest.raises(TransferError) as err:
        send(endpoint(known_hosts), f, "/kc_partner_b/inbound", m)
    expect("T06", err)


def test_cut_off_then_rerun(known_hosts: Path, tmp_path: Path) -> None:
    f, m = package(tmp_path, "container-cut.csv", size=300_000)
    ep = endpoint(known_hosts)
    with pytest.raises(TransferError) as err, connect(ep) as client:
        transport = client.get_channel().get_transport()  # type: ignore[union-attr]

        def cut(sent: int) -> None:
            if sent >= 64 * 1024:
                transport.close()

        upload(client, f, "/inbound", m, on_chunk=cut)
    expect("T08", err)
    with connect(ep) as client:
        assert f.name not in client.listdir("/inbound")
    assert send(ep, f, "/inbound", m).status == "sent"
    with connect(ep) as client:
        assert f".{f.name}.part" not in client.listdir("/inbound")


def test_file_arrives_twice(known_hosts: Path, tmp_path: Path) -> None:
    f, m = package(tmp_path, "container-twice.csv")
    ep = endpoint(known_hosts)
    assert send(ep, f, "/inbound", m).status == "sent"
    assert send(ep, f, "/inbound", m).status == "already there"
