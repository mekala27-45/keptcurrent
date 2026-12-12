# Transfers lab

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

A real OpenSSH server with two generated partner accounts, each locked to its own folder and to SFTP only. Two clients, one in Python (`client.py`) and one in PowerShell (`Send-LabFile.ps1`), send a file under a temporary name, verify size and checksum against a manifest, then rename it.

Run the drills:

```
uv run pytest tests/transfers -v
```

The lab needs `sshd` and root or passwordless sudo, because it creates two local accounts and chrooted folders under `/srv/kc-transfers-lab`. It removes the folders when the tests end. The accounts stay, locked to SFTP with no password. Run it on a throwaway machine or a CI runner.

Send one file by hand once the lab is up:

```
uv run python -m ops.transfers.client claims.csv --manifest manifest.json --account kc_partner_a \
  --key partner_a_ed25519 --known-hosts known_hosts --port 2222
```

The spec asks for the server in a container. The build session has no Docker daemon, so the server runs as a process with its own config, port and host key. It is the same OpenSSH and the same config a container would hold. See DECISIONS.md, 2026-12-11.

Files: `lab.py` starts and stops the server. `drills.yaml` lists the ten failures. `RUNBOOK.md` walks the layers.

## The server in a container

The same server runs from `ops/transfers/container/Dockerfile`, on the slim Python image pinned by digest in `docs/pins.md`. `ops/transfers/serve.py` reads each partner's public key from `/keys`, starts sshd, writes the host key for the client to pin, and stays up. The transfers workflow builds it on the Linux runner and runs `tests/transfers/test_container.py` against it: both accounts send and verify, and the host key, refused key, own folder, cut off and arrives twice drills fail the same way. The disk full drill needs a mount inside the container and stays with the process lab.

```
docker build -f ops/transfers/container/Dockerfile -t keptcurrent/transfers-lab .
docker run -d -p 127.0.0.1:2222:2222 -v "$PWD/keys:/keys" keptcurrent/transfers-lab
```
