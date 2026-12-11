"""An SFTP client that checks each layer in order and reports a failure in plain words.

Layers, in the order the runbook walks them: name, port, host key, sign in, permission, transfer,
verification. Two more checks sit in front: the key file must be private, and the manifest must not
come from the future (a wrong clock).

An upload goes to a temporary name, is checked for size and checksum against the manifest, and only
then renamed. A reader downstream never sees a half written file. Sending the same file twice is a
no op, and a different file with the same name is never overwritten.
"""

from __future__ import annotations

import base64
import contextlib
import hashlib
import json
import os
import socket
import stat
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import paramiko
from paramiko import sftp as sftp_codes

CHUNK = 32 * 1024
CLOCK_TOLERANCE = timedelta(minutes=5)
LAYERS = ("key file", "clock", "name", "port", "host key", "sign in", "permission", "transfer", "verification")


class TransferError(Exception):
    """A failure at one layer, with a message a person can act on."""

    def __init__(self, layer: str, message: str) -> None:
        super().__init__(f"{layer}: {message}")
        self.layer = layer
        self.message = message


@dataclass(frozen=True)
class Endpoint:
    host: str
    port: int
    account: str
    key_file: Path
    known_hosts: Path


@dataclass(frozen=True)
class Result:
    status: str  # "sent" or "already there"
    name: str
    size: int
    sha256: str


def fingerprint(key: paramiko.PKey) -> str:
    digest = hashlib.sha256(key.asbytes()).digest()
    return "SHA256:" + base64.b64encode(digest).decode().rstrip("=")


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def load_manifest(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def write_manifest(path: Path, files: list[Path], created: datetime | None = None) -> None:
    created = created or datetime.now(UTC)
    entries = {f.name: {"size": f.stat().st_size, "sha256": sha256_of(f)} for f in files}
    path.write_text(json.dumps({"created": created.isoformat(), "files": entries}, indent=2) + "\n", encoding="utf-8")


def check_key_file(key_file: Path) -> None:
    mode = stat.S_IMODE(key_file.stat().st_mode)
    if mode & 0o077:
        raise TransferError(
            "key file",
            f"{key_file} can be read by other users (mode {mode:04o}). Set it to 0600. OpenSSH refuses this key too.",
        )


def check_clock(manifest: dict[str, Any], now: datetime | None = None) -> None:
    now = now or datetime.now(UTC)
    created = datetime.fromisoformat(manifest["created"])
    if created - now > CLOCK_TOLERANCE:
        ahead = created - now
        raise TransferError(
            "clock",
            f"The manifest was made at {created:%Y-%m-%d %H:%M} UTC, "
            f"{int(ahead.total_seconds() // 60)} minutes ahead of "
            "this machine. One of the two clocks is wrong. Fix the time sync before sending, or file dates and "
            "any time based check will be wrong.",
        )


@contextlib.contextmanager
def connect(ep: Endpoint, timeout: float = 5.0) -> Iterator[paramiko.SFTPClient]:
    """Open an SFTP session, checking name, port, host key and sign in, in that order."""
    check_key_file(ep.key_file)
    try:
        socket.getaddrinfo(ep.host, ep.port)
    except socket.gaierror:
        raise TransferError("name", f"{ep.host} does not resolve. Check the host name and the DNS entry.") from None
    try:
        sock = socket.create_connection((ep.host, ep.port), timeout=timeout)
    except OSError:
        raise TransferError(
            "port",
            f"Nothing answers on {ep.host} port {ep.port}. Check the server runs and a firewall allows the port.",
        ) from None
    transport = paramiko.Transport(sock)
    try:
        transport.start_client(timeout=timeout)
        offered = transport.get_remote_server_key()
        _check_host_key(ep, offered)
        pkey = paramiko.Ed25519Key.from_private_key_file(str(ep.key_file))
        try:
            transport.auth_publickey(ep.account, pkey)
        except paramiko.AuthenticationException:
            raise TransferError(
                "sign in",
                f"The server refused key {fingerprint(pkey)} for account {ep.account}. Check the public key is in the "
                "account's authorized keys and the account is not locked.",
            ) from None
        client = paramiko.SFTPClient.from_transport(transport)
        if client is None:
            raise TransferError("sign in", f"Signed in as {ep.account} but the server offered no SFTP session.")
        yield client
    finally:
        transport.close()


def _check_host_key(ep: Endpoint, offered: paramiko.PKey) -> None:
    known = paramiko.HostKeys(str(ep.known_hosts)) if ep.known_hosts.exists() else paramiko.HostKeys()
    label = ep.host if ep.port == 22 else f"[{ep.host}]:{ep.port}"
    entry = known.lookup(label)
    pinned = entry.get(offered.get_name()) if entry else None
    if pinned is None:
        raise TransferError(
            "host key",
            f"No pinned key for {label}. Get the server key from the partner by another channel and pin it. "
            f"The server offers {fingerprint(offered)}.",
        )
    if pinned.asbytes() != offered.asbytes():
        raise TransferError(
            "host key",
            f"The server key for {label} changed. Pinned {fingerprint(pinned)}, offered {fingerprint(offered)}. "
            "Stop. Confirm the new key with the partner by phone before you trust it.",
        )


def _free_bytes(client: paramiko.SFTPClient, folder: str) -> int | None:
    """Free space in the remote folder, through the OpenSSH statvfs extension. None when not offered."""
    try:
        kind, msg = client._request(sftp_codes.CMD_EXTENDED, "statvfs@openssh.com", folder)
    except (OSError, paramiko.SSHException):
        return None
    if kind != sftp_codes.CMD_EXTENDED_REPLY:
        return None
    _bsize, frsize, _blocks, _bfree, bavail = (msg.get_int64() for _ in range(5))
    return int(frsize * bavail)


def _remote_sha256(client: paramiko.SFTPClient, path: str) -> str:
    h = hashlib.sha256()
    with client.open(path, "rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def upload(
    client: paramiko.SFTPClient,
    local: Path,
    folder: str,
    manifest: dict[str, Any],
    account: str = "",
    on_chunk: Callable[[int], None] | None = None,
) -> Result:
    """Upload one file under a temporary name, verify it, then rename it to the final name."""
    entry = manifest["files"].get(local.name)
    if entry is None:
        raise TransferError("verification", f"{local.name} is not in the manifest. Nothing was sent.")
    size, digest = int(entry["size"]), str(entry["sha256"])
    if local.stat().st_size != size or sha256_of(local) != digest:
        raise TransferError("verification", f"The local {local.name} does not match the manifest. Nothing was sent.")
    check_clock(manifest)

    who = f"account {account}" if account else "this account"
    try:
        client.stat(folder)
    except FileNotFoundError:
        raise TransferError(
            "permission",
            f"Folder {folder} does not exist for {who}. Each account is locked to its own folder; "
            "check the path the partner gave you.",
        ) from None
    except PermissionError:
        raise TransferError("permission", f"{who} may not open {folder}.") from None

    final, temp = f"{folder}/{local.name}", f"{folder}/.{local.name}.part"
    try:
        client.stat(final)
    except FileNotFoundError:
        pass
    else:
        if _remote_sha256(client, final) == digest:
            return Result("already there", local.name, size, digest)
        raise TransferError(
            "verification",
            f"A different {local.name} is already on the server. It was not overwritten. "
            "Ask the partner which copy is right.",
        )

    free = _free_bytes(client, folder)
    if free is not None and free < size:
        raise TransferError(
            "transfer",
            f"The server folder {folder} has {free} bytes free and {local.name} needs {size}. The disk is full.",
        )

    with contextlib.suppress(FileNotFoundError):
        client.remove(temp)  # a stale copy from an upload that was cut off
    sent = 0
    try:
        with client.open(temp, "wb") as out, local.open("rb") as src:
            out.set_pipelined(True)
            for block in iter(lambda: src.read(CHUNK), b""):
                out.write(block)
                sent += len(block)
                if on_chunk:
                    on_chunk(sent)
    except PermissionError:
        raise TransferError("permission", f"{who} may not write in {folder}.") from None
    except (OSError, EOFError, paramiko.SSHException) as exc:
        if free is not None or "Failure" not in str(exc):
            raise TransferError(
                "transfer",
                f"The upload of {local.name} stopped after {sent} of {size} bytes. The partial copy keeps its "
                "temporary name, so nothing downstream reads it. Run the upload again.",
            ) from None
        raise TransferError(
            "transfer", f"The server failed to write {local.name}. Check the disk is not full."
        ) from None

    remote_size = client.stat(temp).st_size
    if remote_size != size or _remote_sha256(client, temp) != digest:
        client.remove(temp)
        raise TransferError(
            "verification",
            f"{local.name} arrived with {remote_size} bytes or a wrong checksum. "
            "The bad copy was removed. Send it again.",
        )
    client.posix_rename(temp, final)
    return Result("sent", local.name, size, digest)


def send(ep: Endpoint, local: Path, folder: str, manifest: dict[str, Any]) -> Result:
    """Connect and upload one file. Raises TransferError at the first layer that fails."""
    with connect(ep) as client:
        return upload(client, local, folder, manifest, account=ep.account)


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Send one file to the transfers lab and verify it.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=22)
    parser.add_argument("--account", required=True)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--known-hosts", type=Path, default=Path(os.path.expanduser("~/.ssh/known_hosts")))
    parser.add_argument("--folder", default="/inbound")
    args = parser.parse_args(argv)
    ep = Endpoint(args.host, args.port, args.account, args.key, args.known_hosts)
    try:
        result = send(ep, args.file, args.folder, load_manifest(args.manifest))
    except TransferError as err:
        print(f"FAILED at {err.layer}: {err.message}")
        return 1
    print(f"{result.status}: {result.name}, {result.size} bytes, sha256 {result.sha256}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
