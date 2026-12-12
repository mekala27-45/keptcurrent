# Skills map

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Each skill the spec names, the code that does it in this lab, the test that checks it, and the file that shows it ran. Every path on this page is checked by `tests/records/test_records.py`, so the page fails CI if a file moves or disappears. Status is in `evidence/ledger.yaml`.

| Skill | Code | Test | Evidence |
| --- | --- | --- | --- |
| Reading a scan finding and fixing the exact line in Java | `fixes/fixes.yaml`, `records/changes/F01.md` to `records/changes/F06.md` | `fixes/verify.py` | `evidence/fixes/F01.json`, `evidence/fixes/pull-requests.json` |
| Upgrading a vulnerable dependency without breaking a caller | `records/changes/D01.md` to `records/changes/D06.md`; `records/changes/D04.md` is the upgrade that broke a caller | `fixes/verify.py` | `evidence/fixes/D04-compile-break.txt`, `evidence/fixes/D04.json` |
| Triage: real, false positive, mitigated, accepted, with evidence | `policy/status.py`, `policy/mitigations/MIT-001.yaml` to `policy/mitigations/MIT-003.yaml` | `tests/policy` | `evidence/policy/status-2026-12-10.json`, `evidence/mitigations/MIT-001-h2-test-scope.txt` |
| PowerShell and Python automation with tests | `ops/tasks/TaskMonitor/TaskMonitor.psm1`, `ops/transfers/Send-LabFile.ps1`, `ops/transfers/client.py`, `practice/powershell`, `practice/python` | `ops/tasks/tests/TaskMonitor.Tests.ps1`, `tests/transfers`, `tests/test_practice.py` | `evidence/ci/practice-48485951546/run.json` |
| Windows scheduled tasks: monitoring and root cause | `ops/tasks/TaskMonitor/TaskMonitor.psm1`, `ops/tasks/failures`, `ops/tasks/result-codes.md` | `ops/tasks/tests/TaskMonitor.Tests.ps1` | `evidence/ci/tasks-48476493048/task-lab/task-report.json` |
| SQL Server: queries, procedures and triggers, tuned and measured | `ops/sql/slow`, `ops/sql/tuning/tunings.yaml`, `ops/sqltools/measure.py`, `ops/sql/HOUSE-STYLE.md` | `tests/sql` | `evidence/sql/tunings.json`, `evidence/ci/sql-48475935819/run.json` |
| File transfer troubleshooting by layer | `ops/transfers/client.py`, `ops/transfers/drills.yaml`, `ops/transfers/RUNBOOK.md` | `tests/transfers` | `evidence/ci/transfers-48848076115/run.json`, `evidence/ci/transfers-49011287220/container-lines.txt` |
| Migrations with a parity test and a rollback plan | `ops/migrate/report`, `ops/images/diff.py`, `ops/javamig/__main__.py`, `records/changes/M01.md` to `records/changes/M03.md` | `tests/migrate`, `tests/images`, `tests/javamig` | `evidence/ci/migrate-48867640358/parity-lines.txt`, `evidence/ci/images-49012240198/move-lines.txt`, `evidence/ci/javamig-49013212099/move-lines.txt` |
| Continuous integration on two platforms, with pinned tools | `.github/workflows/ci.yml`, `.github/workflows/windows.yml`, `scan/tools/install.sh`, `docs/pins.md`, `core/gates.py` | `tests/gates` | `evidence/ci/ci-48466030201/run.json`, `evidence/ci/windows-48463257703/windows-evidence/runner-facts.json` |
| Assisted fixes with guardrails and a person in control | `assist/guard.py`, `assist/flow.py`, `docs/assist-guardrails.md` | `tests/assist` | `evidence/ci/ci-48867640457/run.json` |
| Change records and status notes | `records/changes`, `records/status`, `records/runbooks`, `records/contacts.md` | `tests/records/test_records.py` | `records/changes/M03.md`, `records/status/2026-12-11.md` |

## What this map does not show

- Live model calls for assisted fixes. The assist flow runs on recorded answers. Live calls need an API key that only Ajay can create.
- The owner labs: Integration Services, Access, Kafka and PySpark, Bitbucket. Those run on Ajay's own computer.
- Dynamic scanning of a running service. The estate never runs as a live service.
