# Migrations lab

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

One job moved from a Windows scheduled task to a Linux timer, proven equal before the switch and reversible after it. The record with every difference found is `records/changes/M01.md`.

```
uv run python -m ops.migrate.report.parity results/migrate/parity-Linux.json   # needs PowerShell 7
uv run pytest tests/migrate -v
uv run python -m ops.migrate.report.cutover cutover --show-commands
```

- `report/daily_report.py`: the port. Same output bytes, same exit codes.
- `report/parity.py`: runs the PowerShell job and the port on the same input and compares bytes.
- `report/cutover.py`: cutover and rollback with a snapshot, a journal and a refusal when parity has not passed.
- `report/systemd/`: the service and the timer, 02:00 America/New_York.
