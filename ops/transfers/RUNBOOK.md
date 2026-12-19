# Transfers runbook

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

A partner says a file did not arrive, or our job says it could not send. Walk the layers in this order and stop at the first one that fails. Each layer only makes sense once the one before it works. The client does the same walk and names the layer in its last line, so start where it says.

| Order | Layer | Check by hand | What the client says | Fix |
| --- | --- | --- | --- | --- |
| 0 | Key file | `ls -l` or `icacls` on the private key | can be read by other users | Owner read only (0600). OpenSSH refuses a loose key. |
| 0 | Clock | `timedatectl` or `w32tm /query /status` | minutes ahead of this machine | Fix time sync, remake the manifest. |
| 1 | Name | `nslookup host` or `Resolve-DnsName host` | does not resolve | Check the name in the partner sheet, then DNS. |
| 2 | Port | `nc -vz host port` or `Test-NetConnection host -Port port` | Nothing answers | Confirm the port. Check the server and any firewall in between. |
| 3 | Host key | `ssh-keyscan -p port host` against the pinned key | key changed / No pinned key | Stop. Confirm the fingerprint with the partner by phone. Never accept a changed key to get a file through. |
| 4 | Sign in | `sftp -v` and read the auth lines | refused key | Send the partner our public key fingerprint. Check the account is not locked. |
| 5 | Permission | `sftp` then `ls` the folder | locked to its own folder / may not write | Use the folder for this account. Accounts are chrooted on purpose. |
| 6 | Transfer | `df` on the server side, the client log | disk is full / stopped after N of M bytes | Free space or rerun. A cut off upload stays under its temporary name. |
| 7 | Verification | size and SHA-256 against the manifest | already on the server / wrong checksum | Same file: skipped. Different file: never overwritten, ask the partner. |

## How a send works

1. Check the local file against the manifest: size and SHA-256. A file not in the manifest is not sent.
2. Upload to `.name.part`. A job reading the folder ignores dot files.
3. Read the size and checksum back from the server.
4. Rename to the final name only when both match. A reader never sees half a file.
5. A second send of the same file finds it already there and does nothing. That makes a retry safe.

## The ten drills

Each drill is in `drills.yaml` with how it is produced, the words the client must print and the recovery. `tests/transfers/test_drills.py` produces every one against a real OpenSSH server and checks the words. `tests/transfers/test_powershell_client.py` runs the PowerShell client against the same server.

| Drill | Failure | Layer | Recovery |
| --- | --- | --- | --- |
| T01 | The name does not resolve | name | Check the host name in the partner sheet, then the DNS entry. nslookup the name from the same machine. |
| T02 | The port is closed | port | Confirm the port with the partner. Test with Test-NetConnection or nc -vz. Check the server and the firewall. |
| T03 | The host key changed | host key | Stop. Call the partner on a known number and confirm the new fingerprint. Only then replace the pinned key. |
| T04 | The key is refused | sign in | Send the partner the public key fingerprint and ask them to install it. Check the account is not locked. |
| T05 | The key file permissions are wrong | key file | chmod 600 the key, or icacls on Windows to the service account only. |
| T06 | The account is locked to another folder | permission | Use the folder named for this account. Each account is chrooted to its own folder by design. |
| T07 | The disk is full | transfer | Tell the partner. Nothing partial was left under the final name. Send again once space is freed. |
| T08 | The upload is cut off | transfer | Run the upload again. The client replaces the stale temporary copy and verifies before the rename. |
| T09 | The file arrives twice | verification | The same file is skipped as already there. A different file is never overwritten; ask the partner which is right. |
| T10 | The clock is wrong | clock | Fix time sync (w32tm /resync on Windows, timedatectl on Linux). Remake the manifest. |

## Before you call the partner

Have the layer, the exact last line from the client, the time with the time zone, our source address and the file name with its checksum. That turns a long call into a short one.
