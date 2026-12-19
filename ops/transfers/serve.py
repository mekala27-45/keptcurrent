"""Run the transfers lab server in the foreground, for the container.

Usage: python -m ops.transfers.serve [--keys /keys] [--port 2222]

Reads each partner's public key from <keys>/<account>.pub, starts sshd listening on every
address inside the container, writes the server's public host key to <keys>/host_ed25519.pub
so the client can pin it, and stays up until it is stopped. It exits non zero when sshd dies.
"""

from __future__ import annotations

import argparse
import os
import signal
import sys
import time
from pathlib import Path
from types import FrameType

from ops.transfers import lab


def alive(pid_file: Path) -> bool:
    try:
        os.kill(int(pid_file.read_text().strip()), 0)
    except (OSError, ValueError):
        return False
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keys", default="/keys")
    parser.add_argument("--port", type=int, default=2222)
    args = parser.parse_args(argv)
    keys = Path(args.keys)
    missing = [a for a in lab.ACCOUNTS if not (keys / f"{a}.pub").is_file()]
    if missing:
        print(f"no public key for {', '.join(missing)} in {keys}", file=sys.stderr)
        return 2
    # Every address, because the port is published by the container runtime on the host side.
    running = lab.start(port=args.port, listen="0.0.0.0")
    for account in lab.ACCOUNTS:
        running.authorize(account, (keys / f"{account}.pub").read_text(encoding="utf-8").strip())
    (keys / "host_ed25519.pub").write_text(running.host_key_pub + "\n", encoding="utf-8")
    print(f"transfers lab listening on port {running.port}", flush=True)

    def stop(signum: int, frame: FrameType | None) -> None:
        running.stop()
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    pid_file = running.base / "server" / "sshd.pid"
    while alive(pid_file):
        time.sleep(1)
    print("sshd stopped", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
