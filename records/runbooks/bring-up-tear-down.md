# Bring up and tear down

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Set the lab up on a new machine, check it, and take it down. Use a throwaway machine or a CI runner. The estate is out of date and insecure on purpose.

## Linux

| Step | Command | Check |
| --- | --- | --- |
| Tools | Python 3.12, uv, Go, JDK 8, 11, 17 and 21, Maven, Node, PowerShell 7 | `uv --version`, `go version`, `mvn -v` |
| Repository | `uv sync --frozen` | installs from the lock file only |
| Gates | `uv run ruff check . && uv run mypy && uv run pytest && uv run python scripts/gates.py` | all pass |
| Scanners | `scan/tools/install.sh` | prints `scanners installed` |
| Estate | `uv run python scripts/estate.py claims-intake` | each unit builds and its tests pass |
| Database | start SQL Server 2022 Developer in a container, set `KC_SQL_CONN`, then `uv run python -m ops.sqltools.measure build` | the build loads the generated rows |
| Transfers | needs sshd and root; `uv run pytest tests/transfers` starts and stops the lab | every drill test passes |
| Demo | `scripts/demo.sh` | clean clone, gates, the slice, all tests |

The database password is made at start up and never written to a file. The sql workflow shows the pattern: a random password, masked in the log.

## Windows

From an elevated PowerShell 7:

```
./ops/tasks/Start-TaskLab.ps1 -Root C:\kc-lab
Invoke-Pester ./ops/tasks/tests
```

Start-TaskLab creates a local account with a random password it never shows, attaches a 16 MB virtual disk as K:, and sets the Windows PowerShell machine policy to AllSigned.

## Tear down

| What | How |
| --- | --- |
| Scheduled tasks | `./ops/tasks/Stop-TaskLab.ps1 -Root C:\kc-lab`. It removes the tasks, the account and the disk, and restores the policy. |
| Database | stop and remove the container. Nothing is kept outside it. |
| Transfers | the tests remove `/srv/kc-transfers-lab`. The two accounts stay, locked to SFTP with no password. Remove them with `userdel` on a machine you keep. |
| Work folders | `scan/work` and the work folder at the top. Git ignores both. Delete them. |

## Check it is gone

- `Get-ScheduledTask -TaskPath \Keptcurrent\` returns nothing.
- `docker ps -a` shows no lab container.
- `ls /srv/kc-transfers-lab` fails.
