# Results

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Done or not done, rendered from `evidence/ledger.yaml` on 2026-12-10.

| Step | Capability | Done | Date | Evidence |
| ---: | --- | --- | --- | --- |
| 1 | Commit gates on every push | done | 2026-12-10 | `evidence/ci/ci-48466030201/run.json` |
| 1 | Tests on the Linux runner | done | 2026-12-10 | `evidence/ci/ci-48466030201/run.json` |
| 1 | Tests on the Windows runner | done | 2026-12-10 | `evidence/ci/windows-48463257703/windows-evidence/runner-facts.json` |
| 2 | Ten estate units build and pass | done | 2026-12-10 | `evidence/ci/estate-48466029766/run.json` |
| 2 | Planted inventory, the truth scans are scored against | local only | 2026-12-10 | `evidence/advisories/osv-2026-12-10.json` |
| 3 | Scanners pinned and checksum verified | done | 2026-12-10 | `evidence/ci/scan-48469363306/scans.json` |
| 3 | A scan that did not run fails | done | 2026-12-10 | `tests/scan/test_scan.py` |
| 3 | One findings store with stable fingerprints | done | 2026-12-10 | `evidence/ci/scan-48469363306/scans.json` |
| 3 | Scorecard against the planted inventory | done | 2026-12-10 | `evidence/ci/scan-48469363306/scorecard.json` |
| 4 | Policy, statuses per unit and grace periods | local only | 2026-12-10 | `evidence/policy/status-2026-12-10.json` |
| 4 | Written mitigations with approver and expiry | local only | 2026-12-10 | `evidence/policy/status-2026-12-10.json` |
| 4 | Known exploited list and exploit prediction scores | local only | 2026-12-10 | `evidence/feeds/feeds.lock.json` |
| 5 | Twelve worked fixes with tests, rescans and change records | local only | 2026-12-10 | `evidence/fixes/pull-requests.json` |
| 6 | Scheduled task monitor catching planted failures | done | 2026-12-10 | `evidence/ci/tasks-48476493048/task-lab/task-report.json` |
| 7 | SQL Server tuning measured before and after | done | 2026-12-10 | `evidence/ci/sql-48475935819/run.json` |
| 8 | Practice folder with checkers and setup page | done | 2026-12-10 | `evidence/ci/practice-48485951546/run.json` |
| 8 | Reference fixes for practice findings outside the Java units | not done |  |  |
| 9 | Results page rendered from the manifest | local only | 2026-12-10 | `site/index.html` |
| 10 | SFTP failure drills and runbook | not done |  |  |
| 11 | Three migrations with parity test and records | not done |  |  |
| 12 | Assisted remediation with guardrails, measured | not done |  |  |
| 13 | Nightly scan job with one issue per changed unit | not done |  |  |
| 14 | Owner lab guides and starter files | not done |  |  |
| 15 | Runbooks, contacts and the term map | not done |  |  |
| 16 | Dashboard from the manifest | not done |  |  |
| 18 | Demo video | not done |  |  |

Notes:

- Ten estate units build and pass: Every unit built and passed at its stated runtime on the Linux runner, and every practice check failed on main. Local runs are in evidence/estate.
- Scanners pinned and checksum verified: The runner installed every scanner through scan/tools/install.sh with its checksum checks, then scanned all ten units. Pins are listed in docs/pins.md.
- A scan that did not run fails: Seven tests pin it: missing SARIF, SARIF with no runs, a missing scanner, an unexpected exit code, an empty Grype database, a changed rule pack, and the scan command exiting non zero. They run in the ci workflow on every push.
- One findings store with stable fingerprints: Two local scans kept every finding id (evidence/scans/20261210-a.json and 20261210-b.json); the runner ingested its own scan into a fresh store.
- Scorecard against the planted inventory: The runner and the session machine found the same 73 of 93 planted items and missed the same 20.
- Twelve worked fixes with tests, rescans and change records: Verified by fixes/verify.py; one JSON per fix in evidence/fixes. The pull requests are open and wait for Ajay to merge.
- Scheduled task monitor catching planted failures: Six healthy tasks and twelve planted failures registered on the Windows runner; all eighteen classified as planned. The first run (48475877558) classified the logon failure wrongly until an event rule was added.
- SQL Server tuning measured before and after: Three worked tunings measured with plans in a SQL Server 2022 container on the Linux runner and on LocalDB on the Windows runner, and in the session container (evidence/sql/tunings.json). The seven practice pieces were checked against reference answers that live only on the answers branch.
- Practice folder with checkers and setup page: On the Windows runner every drill checker failed its starter and a wrong answer and passed the reference answer from the answers branch. On the Linux runner every Java finding check failed on main and passed on the answers tree, and the rescan of the answers tree no longer reported the findings a scanner had found. The session ran the same proof first (evidence/practice).
