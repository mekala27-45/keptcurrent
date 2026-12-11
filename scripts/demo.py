"""The slice end to end, narrated: one transfer failure and its recovery, the migration parity and rollback,
and the assist flow through all four steps. Run by scripts/demo.sh from a clean clone. Generated data only."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assist.__main__ import main as assist_cli  # noqa: E402
from ops.migrate.report import cutover, parity  # noqa: E402
from ops.transfers import lab as lab_mod  # noqa: E402
from ops.transfers.client import Endpoint, TransferError, connect, load_manifest, send, upload, write_manifest  # noqa: E402


def say(text: str) -> None:
    print(f"\n== {text}", flush=True)


def transfers(work: Path) -> bool:
    say("Transfers: one failure and its recovery, on a real OpenSSH server")
    ok, why = lab_mod.can_run()
    if not ok:
        print(f"skipped: {why}")
        return False
    lab = lab_mod.start()
    try:
        key = work / "partner_a_ed25519"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
        lab.authorize("kc_partner_a", key.with_suffix(".pub").read_text().strip())
        known = work / "known_hosts"
        known.write_text(f"[127.0.0.1]:{lab.port} {lab.host_key_pub}\n")
        data = work / "claims-20261211.csv"
        data.write_text(
            "claim_ref,provider_id,amount\n" + "".join(f"CLM-{i:010d},PRV0001,10.00\n" for i in range(9000))
        )
        write_manifest(work / "manifest.json", [data])
        manifest = load_manifest(work / "manifest.json")
        ep = Endpoint("127.0.0.1", lab.port, "kc_partner_a", key, known)
        try:
            with connect(ep) as client:
                transport = client.get_channel().get_transport()
                upload(
                    client,
                    data,
                    "/inbound",
                    manifest,
                    on_chunk=lambda sent: transport.close() if sent > 65536 else None,
                )
        except TransferError as err:
            print(f"client says   FAILED at {err.layer}: {err.message}")
        listing = lab_mod._root("ls", "-A", str(lab.inbound("kc_partner_a"))).stdout.split()
        print(f"server folder {listing}  (final name absent, partial copy under its temporary name)")
        result = send(ep, data, "/inbound", manifest)
        print(f"rerun         {result.status}: {result.name}, {result.size} bytes, sha256 {result.sha256[:16]}")
        again = send(ep, data, "/inbound", manifest)
        print(f"rerun again   {again.status}  (safe to repeat)")
        listing = lab_mod._root("ls", "-A", str(lab.inbound("kc_partner_a"))).stdout.split()
        print(f"server folder {listing}")
        return result.status == "sent" and again.status == "already there" and listing == [data.name]
    finally:
        lab.stop()


def migration(work: Path) -> bool:
    say("Migration: Windows job and Linux port, same input, byte for byte; then cutover and rollback")
    if parity.pwsh() is None:
        print("skipped: PowerShell 7 is not installed")
        return False
    results = parity.run_all(work / "parity.json")
    for r in results:
        print(f"{'same' if r.same else 'DIFFERENT':<9} {r.case}  sha256 {r.python_port_sha256[:16]}")
    definition = work / "50-report.psd1"
    shutil.copy(ROOT / "ops/tasks/definitions/50-report.psd1", definition)
    units, journal = work / "systemd", work / "cutover.jsonl"
    before = cutover.snapshot(definition, units)
    print("cutover      ", cutover.cutover(definition, units, work / "parity.json", journal))
    print("rollback     ", cutover.rollback(definition, units, journal))
    restored = cutover.snapshot(definition, units) == before
    print(f"restored to the exact bytes: {restored}")
    return all(r.same for r in results) and restored


def assist(work: Path) -> bool:
    say("Assist: propose, dry run, approve, apply; and a wrong patch stopped at the dry run")
    repo = work / "repo"
    shutil.copytree(ROOT / "tests/fixtures/assist/repo", repo)
    settings = repo / "settings.py"
    settings.write_text(settings.read_text().replace('"PLANTED"', '"not-a-secret"'))
    for cmd in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-qm", "generated lab repo"]):
        subprocess.run(
            ["git", "-C", str(repo), "-c", "user.name=Lab", "-c", "user.email=lab@example.com", *cmd], check=True
        )
    for key, value in (("user.name", "Lab"), ("user.email", "lab@example.com")):
        subprocess.run(["git", "-C", str(repo), "config", key, value], check=True)
    finding = work / "finding.json"
    finding.write_text(
        json.dumps(
            {
                "id": "AS-01",
                "rule": "python.lang.security.unsafe-yaml-load",
                "file": "loader.py",
                "line": 7,
                "message": "yaml.load with the full Loader builds any object a tag names.",
                "tests": f"{sys.executable} -m pytest -q -p no:cacheprovider test_loader.py",
                "rescan": f"{sys.executable} rescan.py",
            }
        )
    )
    cassettes = ROOT / "tests/fixtures/assist/cassettes"
    base = ["--repo", str(repo), "--work", str(work / "assist")]
    codes = []
    for name in ("wrong", "good"):
        print(f"-- cassette {name}")
        codes.append(
            assist_cli(["propose", *base, "--finding", str(finding), "--cassette", str(cassettes / f"{name}.json")])
        )
        pid = json.loads((work / "assist" / "audit.jsonl").read_text().splitlines()[-1])["proposal"]
        codes.append(assist_cli(["dry-run", *base, "--proposal", pid]))
        codes.append(assist_cli(["approve", *base, "--proposal", pid, "--by", "Ajay Mekala"]))
        if codes[-1] == 0:
            codes.append(assist_cli(["apply", *base, "--proposal", pid]))
            codes.append(assist_cli(["apply", *base, "--proposal", pid]))
    print("-- checkpoint, kept outside the work folder")
    point = work / "kept-elsewhere" / "audit-checkpoint.json"
    point.parent.mkdir()
    assist_cli(["checkpoint", "--work", str(work / "assist"), "--checkpoint", str(point)])
    print("-- audit log")
    chain = assist_cli(["audit", "--work", str(work / "assist"), "--checkpoint", str(point)])
    return codes == [0, 1, 1, 0, 0, 0, 0, 0] and chain == 0


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="kc-demo-") as tmp:
        work = Path(tmp)
        outcome = {}
        for name, step in (("transfers", transfers), ("migration", migration), ("assist", assist)):
            folder = work / name
            folder.mkdir()
            outcome[name] = step(folder)
    say("Summary")
    for name, passed in outcome.items():
        print(f"{name:<10} {'ok' if passed else 'FAILED or skipped'}")
    return 0 if all(outcome.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
