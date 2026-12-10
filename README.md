# Keptcurrent

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

A compliance engineering lab. A small estate of deliberately old applications and nightly jobs, plus the scans, fixes, scripts, checks and records that keep it secure, supportable and current.

## What it is

I built this to practice the whole working loop on real tools: scan, read the finding, find the exact line, fix it, prove the fix, record the change. Most findings are left open on purpose. They are mine to fix by hand, and the checkers in `practice/` tell me when I am right.

Five rules hold it together:

- Real or not claimed. Every capability either ran and left an evidence file, or the ledger below says local only or not built.
- Proof before closed. A finding closes only by a rescan and a passing test, or by a written mitigation a person approved.
- Pin what you trust. Every scanner, action, image and tool is pinned and checked. A scan that did not run is a failure.
- Leave the repetitions. Worked examples are few and labeled. Practice findings stay open on `main`.
- Nothing sensitive. All data is generated. The insecure code is a training target and is labeled so.

## Results

Rendered from `evidence/ledger.yaml` and `results/manifest.json` on 2026-12-10. 0 capabilities ran, 6 ran here only, 19 are not built yet, out of 25.

| Step | Capability | Status | Where | Evidence |
| ---: | --- | --- | --- | --- |
| 1 | Commit gates (dashes, statement, company, identifiers, pins, claims) | local only | session linux machine | `evidence/gates/local-step1.txt` |
| 1 | Continuous integration on the Linux runner | not built |  |  |
| 1 | Continuous integration on the Windows runner | not built |  |  |
| 2 | Ten estate units that build and pass their tests | local only | session linux machine | `evidence/estate` |
| 2 | Planted inventory, the truth scans are scored against | local only | session linux machine | `evidence/advisories/osv-2026-12-10.json` |
| 3 | Scanners pinned to versions and verified by checksum | local only | session linux machine | `docs/pins.md` |
| 3 | A scan that did not run fails the job | not built |  |  |
| 3 | One findings store from SARIF, with stable fingerprints | local only | session linux machine | `evidence/scans/20261210-b.json` |
| 3 | Scanner scorecard against the inventory, as sets | local only | session linux machine | `evidence/scorecard/20261210-b.json` |
| 4 | Policy, statuses per unit and grace periods | not built |  |  |
| 4 | Written mitigations with approver and expiry | not built |  |  |
| 4 | Known exploited list and exploit prediction scores | not built |  |  |
| 5 | Twelve worked fixes with tests, rescans and change records | not built |  |  |
| 6 | Scheduled task monitor catching planted failures | not built |  |  |
| 7 | SQL Server tuning measured before and after | not built |  |  |
| 8 | Practice folder with checkers and setup page | not built |  |  |
| 9 | Public results page | not built |  |  |
| 10 | SFTP failure drills and runbook | not built |  |  |
| 11 | Three migrations with parity test and records | not built |  |  |
| 12 | Assisted remediation with guardrails, measured | not built |  |  |
| 13 | Nightly scan job with one issue per changed unit | not built |  |  |
| 14 | Owner lab guides and starter files | not built |  |  |
| 15 | Runbooks, contacts and the term map | not built |  |  |
| 16 | Dashboard from the manifest | not built |  |  |
| 18 | Demo video | not built |  |  |

## The estate

| Unit | Stack | Runtime that ran the tests | Unit tests | Practice checks | Planted items |
| --- | --- | --- | ---: | ---: | ---: |
| claims-intake | Java 8, Spring Boot 2.5, Maven | openjdk version 1.8.0_514 | 8 | 11 | 17 |
| eligibility-api | Java 17, Spring Boot 2.7, Maven | openjdk version 17.0.21.1 2026-11-17 | 10 | 12 | 14 |
| remit-batch | Java 11, Gradle | openjdk version 11.0.33.1 2026-11-17 | 13 | 10 | 14 |
| audit-export | Python 3.9 | Python 3.9.25 | 7 | 10 | 15 |
| recon-etl | Python 3.9 and SQL | Python 3.9.25 | 5 | 6 | 6 |
| edge-jobs | PySpark and Kafka, Python 3.9 | Python 3.9.25 | 2 | 2 | 4 |
| provider-sync | PowerShell 7 | PowerShell 7.7.1 | 4 | 6 | 6 |
| member-portal | React 16, Node | v22.23.5 | 4 | 3 | 6 |
| rules-service | .NET 8 | dotnet 8.0.134 | 3 | 3 | 4 |
| deploy | Dockerfiles and manifests | Python 3.13.18 | 3 | 0 | 7 |

## Scans

Every unit is scanned by pinned tools; each scan records the scanner version and the time of its database or rules.

| Scanner | Version | Database or rules |
| --- | --- | --- |
| bandit | 1.9.4 | rules in bandit 1.9.4 |
| gitleaks | v8.30.1 | rules in gitleaks v8.30.1 |
| grype | v0.122.1 | grype database built 2026-12-09T06:24:53Z |
| osv-scanner | v2.7.1 | osv.dev live database queried at 2026-12-10T04:01:40Z |
| psscriptanalyzer | 1.25.0 | rules in PSScriptAnalyzer 1.25.0 |
| semgrep | 1.189.0 | rule packs read 2026-12-10: java 7d0e2b65102a |
| spotbugs | 4.10.5 with findsecbugs 1.14.0 | rules in spotbugs 4.10.5, findsecbugs 1.14.0 |

Scored against `inventory/planted.yaml` as sets of item ids. 73 of 93 planted items were found by at least one scanner. 20 were missed by every scanner: AE-06, CI-06, CI-11, DP-03, EA-03, MP-02, MP-03, PS-03, PS-05, RB-06, RB-08, RB-09, RB-10, RE-03, RE-04, RE-05, RE-06, RS-01, RS-02, RS-03.

| Scanner | Planted in scope | Found | Missed | Reported but not planted |
| --- | ---: | ---: | ---: | ---: |
| bandit | 18 | 12 | 6 | 7 |
| gitleaks | 8 | 2 | 6 | 2 |
| grype | 25 | 25 | 0 | 85 |
| osv-scanner | 21 | 21 | 0 | 40 |
| psscriptanalyzer | 6 | 4 | 2 | 21 |
| semgrep | 62 | 18 | 44 | 8 |
| spotbugs | 35 | 26 | 9 | 43 |

A second scan of the same code kept every finding: 441 new in the first scan, 441 open and 0 new in the second.

## Using the practice folder

Start with `practice/SETUP.md` on a Windows computer. Each drill states the time a prepared person needs. Run its checker; it says pass or fail and why, never the answer. A practice item counts as done only when the fixing commit is mine alone, the tests pass and the rescan is clean.

## How it was built

I wrote the build prompt (`docs/SPEC.md`) and an AI coding agent (Claude) did most of the typing in two sessions. Every commit it wrote names it as co author. What I checked and how:

- Every number on a page is rendered from the manifest, and the claim gate fails a document that drifts from its template.
- Every capability marked ran names its evidence file, and the ledger gate fails a missing file.
- Every advisory id in the estate was read in the open source vulnerability database on the day it was used.
- Worked fixes carry a test that fails before and passes after, and a rescan.

Decisions and reversals are in `DECISIONS.md`. Where the build stands is in `BUILD_STATE.md`.

## What is not built

- Continuous integration on the Linux runner
- Continuous integration on the Windows runner
- A scan that did not run fails the job
- Policy, statuses per unit and grace periods
- Written mitigations with approver and expiry
- Known exploited list and exploit prediction scores
- Twelve worked fixes with tests, rescans and change records
- Scheduled task monitor catching planted failures
- SQL Server tuning measured before and after
- Practice folder with checkers and setup page
- Public results page
- SFTP failure drills and runbook
- Three migrations with parity test and records
- Assisted remediation with guardrails, measured
- Nightly scan job with one issue per changed unit
- Owner lab guides and starter files
- Runbooks, contacts and the term map
- Dashboard from the manifest
- Demo video

## Licence

MIT for my code. Borrowed files keep their own licence; see `docs/borrowed.md`.
