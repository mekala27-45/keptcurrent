"""Fixtures for the transfers lab: one OpenSSH server per test session, keys for both partner accounts."""

from __future__ import annotations

import os
import random
import subprocess
from collections.abc import Iterator
from pathlib import Path

import pytest

from ops.transfers import lab as lab_mod


@pytest.fixture(scope="session")
def lab() -> Iterator[lab_mod.Lab]:
    ok, why = lab_mod.can_run()
    if not ok:
        if os.environ.get("KC_REQUIRE_LAB") == "1":
            pytest.fail(f"transfers lab required but cannot run: {why}")
        pytest.skip(why)
    running = lab_mod.start()
    yield running
    running.stop()


@pytest.fixture(scope="session")
def keys(lab: lab_mod.Lab, tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    folder = tmp_path_factory.mktemp("client")
    out = {}
    for account in lab_mod.ACCOUNTS:
        key = folder / f"{account}_ed25519"
        subprocess.run(
            ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", f"lab-{account}", "-f", str(key)], check=True
        )
        lab.authorize(account, (key.with_suffix(".pub")).read_text().strip())
        out[account] = key
    known = folder / "known_hosts"
    known.write_text(f"[127.0.0.1]:{lab.port} {lab.host_key_pub}\n")
    out["known_hosts"] = known
    return out


def generated_file(folder: Path, name: str, size: int, seed: int = 20261211) -> Path:
    """A generated claims extract. No real data."""
    rng = random.Random(seed + size)
    lines = ["claim_ref,provider_id,amount"]
    while sum(len(x) + 1 for x in lines) < size:
        lines.append(f"CLM-{rng.randint(1, 10**10):010d},PRV{rng.randint(1, 40):04d},{rng.uniform(20, 500):.2f}")
    path = folder / name
    path.write_text("\n".join(lines) + "\n")
    return path
