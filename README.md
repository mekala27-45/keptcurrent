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

Rendered from `evidence/ledger.yaml` and `results/manifest.json` on 2026-12-12. 25 capabilities ran, 6 ran here only, 2 are not built yet, out of 33.

| Step | Capability | Status | Where | Evidence |
| ---: | --- | --- | --- | --- |
| 1 | Commit gates on every push | ran | github actions | `evidence/ci/ci-48466030201/run.json` |
| 1 | Tests on the Linux runner | ran | github actions | `evidence/ci/ci-48466030201/run.json` |
| 1 | Tests on the Windows runner | ran | github actions | `evidence/ci/windows-48463257703/windows-evidence/runner-facts.json` |
| 2 | Ten estate units build and pass | ran | github actions | `evidence/ci/estate-48466029766/run.json` |
| 2 | Planted inventory, the truth scans are scored against | local only | session linux machine | `evidence/advisories/osv-2026-12-10.json` |
| 3 | Scanners pinned and checksum verified | ran | github actions | `evidence/ci/scan-48469363306/scans.json` |
| 3 | A scan that did not run fails | ran | github actions | `tests/scan/test_scan.py` |
| 3 | One findings store with stable fingerprints | ran | github actions | `evidence/ci/scan-48469363306/scans.json` |
| 3 | Scorecard against the planted inventory | ran | github actions | `evidence/ci/scan-48469363306/scorecard.json` |
| 7 | CodeQL on the Java units, scored against the planted inventory | ran | github actions | `evidence/ci/codeql-49011283488/score-lines.txt` |
| 4 | Policy, statuses per unit and grace periods | local only | session linux machine | `evidence/policy/status-2026-12-10.json` |
| 4 | Written mitigations with approver and expiry | local only | session linux machine | `evidence/policy/status-2026-12-10.json` |
| 4 | Known exploited list and exploit prediction scores | local only | session linux machine | `evidence/feeds/feeds.lock.json` |
| 5 | Twelve worked fixes with tests, rescans and change records | local only | session linux machine, throwaway worktrees | `evidence/fixes/pull-requests.json` |
| 6 | Scheduled task monitor catching planted failures | ran | github actions | `evidence/ci/tasks-48476493048/task-lab/task-report.json` |
| 7 | SQL Server tuning measured before and after | ran | github actions | `evidence/ci/sql-48475935819/run.json` |
| 8 | Practice folder with checkers and setup page | ran | github actions | `evidence/ci/practice-48485951546/run.json` |
| 8 | Reference fixes for the practice code findings outside the Java units, the practice dependencies and the practice base images | ran | github actions | `evidence/ci/practice-49024771714/practice-units-linux/units-linux.json` |
| 9 | Results page rendered from the manifest | ran | github actions | `evidence/ci/pages-48655180222/run.json` |
| 10 | SFTP failure drills and runbook | ran | github actions | `evidence/ci/transfers-48848076115/run.json` |
| 10 | SFTP server in a container, base image pinned by digest | ran | github actions | `evidence/ci/transfers-49011287220/container-lines.txt` |
| 11 | Report job moved to a Linux timer, parity and rollback | ran | github actions | `evidence/ci/migrate-48867640358/parity-lines.txt` |
| 11 | claims-intake to a supported Java and Spring Boot | ran | github actions | `evidence/ci/javamig-49013212099/move-lines.txt` |
| 11 | One base image moved off an end of life release | ran | github actions | `evidence/ci/images-49012240198/move-lines.txt` |
| 12 | Assist flow with guardrails, on recorded answers | ran | github actions | `evidence/ci/ci-48867640457/run.json` |
| 12 | Assist measured on twenty practice findings with live calls | not built |  |  |
| 18 | Clean checkout demo of the slice | ran | github actions | `evidence/ci/demo-48867640299/demo-log.txt` |
| 13 | Nightly scan job with one issue per changed unit | ran | github actions | `evidence/ci/nightly-49011138296/nightly-lines.txt` |
| 14 | Owner lab guides and starter files | ran | github actions | `evidence/ci/ci-49015005507/ci-lines.txt` |
| 15 | Runbooks, the term map and the skills map | ran | github actions | `evidence/ci/ci-49015005507/ci-lines.txt` |
| 16 | Dashboard from the manifest | ran | github actions | `evidence/ci/ci-49015641565/ci-lines.txt` |
| 18 | Terminal recording of the clean checkout demo | local only | session linux machine | `docs/demo/demo.cast` |
| 18 | Narrated demo video | not built |  |  |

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

## Worked fixes

12 worked fixes, six in code and six in dependencies, each on its own branch with a pull request. Each branch has a test commit that fails, a fix commit that makes it pass, and a change record. `fixes/verify.py` checked both commits out in throwaway worktrees, ran the test at each, ran the unit's own tests and rescanned the unit with every scanner; 12 of 12 passed all four. I reviewed and merged the pull requests on main; nothing merges itself.

| Fix | Items | Case | Test fails before | Passes after | Unit tests after | Rescan clean | Pull request |
| --- | --- | --- | --- | --- | ---: | --- | --- |
| F01 | CI-01 | code | yes | yes | 9 | yes | #1 |
| F02 | CI-04 | code | yes | yes | 9 | yes | #2 |
| F03 | EA-01 | code | yes | yes | 11 | yes | #3 |
| F04 | RB-01 | code | yes | yes | 14 | yes | #4 |
| F05 | RB-02 | code | yes | yes | 14 | yes | #5 |
| F06 | AE-02 | code | yes | yes | 8 | yes | #6 |
| D01 | DEP-01 | direct upgrade | yes | yes | 14 | yes | #7 |
| D02 | DEP-02 | transitive pinned through dependency management | yes | yes | 9 | yes | #8 |
| D03 | DEP-03 | exclusion | yes | yes | 9 | yes | #9 |
| D04 | DEP-04, EA-03 | upgrade that breaks a caller | yes | yes | 11 | yes | #10 |
| D05 | DEP-05 | direct upgrade, newest release the runtime allows | yes | yes | 8 | yes | #11 |
| D06 | DEP-06 | no fixed version for one advisory, handled by a mitigation | yes | yes | 8 | yes | #12 |

## Policy and status

The lab policy is `policy/policy.yaml`, an example written for practice: very high and high findings may not stay open past their grace period, a finding on the known exploited list gets the shortest grace, and a unit must be scanned at least weekly. Status is pass, conditional while every such finding is inside its grace period, or did not pass. The second status column shows the same findings a month on, with no fix and no rescan.

| Unit | Status on 2026-12-10 | Status on 2027-01-10 if nothing changes | Open | Very high | High | Medium | Mitigated |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| audit-export | conditional | did not pass | 22 | 2 | 10 | 7 | 0 |
| claims-intake | conditional | did not pass | 40 | 7 | 11 | 13 | 1 |
| deploy | conditional | did not pass | 272 | 47 | 137 | 73 | 0 |
| edge-jobs | conditional | did not pass | 5 | 1 | 1 | 2 | 0 |
| eligibility-api | conditional | did not pass | 42 | 4 | 15 | 11 | 0 |
| member-portal | conditional | did not pass | 7 | 1 | 3 | 3 | 0 |
| provider-sync | conditional | did not pass | 16 | 0 | 1 | 3 | 0 |
| recon-etl | pass | did not pass | 5 | 0 | 0 | 2 | 0 |
| remit-batch | conditional | did not pass | 29 | 2 | 1 | 13 | 1 |
| rules-service | conditional | did not pass | 1 | 0 | 1 | 0 | 0 |

10 dependency findings carry an advisory on the CISA known exploited list:

| Unit | Package | Version | On the known exploited list | Other CVEs | Highest exploit prediction score |
| --- | --- | --- | --- | ---: | ---: |
| claims-intake | org.apache.logging.log4j:log4j-core | 2.14.1 | CVE-2021-44228, CVE-2021-45046 | 6 | 1.00 |
| claims-intake | org.apache.tomcat.embed:tomcat-embed-core | 9.0.54 | CVE-2023-44487, CVE-2025-24813 | 71 | 1.00 |
| claims-intake | org.springframework.boot:spring-boot-starter-web | 2.5.6 | CVE-2022-22965 | 0 | 1.00 |
| claims-intake | org.springframework:spring-beans | 5.3.12 | CVE-2022-22965 | 1 | 1.00 |
| claims-intake | org.springframework:spring-webmvc | 5.3.12 | CVE-2022-22965 | 17 | 1.00 |
| deploy | libbrotli1 | 1.0.7-6ubuntu0.1 | CVE-2026-111497 | 0 | 1.00 |
| deploy | node | 14.21.3 | CVE-2023-44487, CVE-2026-111497 | 57 | 1.00 |
| edge-jobs | pyspark | 3.1.1 | CVE-2022-33891 | 6 | 0.93 |
| eligibility-api | org.apache.tomcat.embed:tomcat-embed-core | 9.0.63 | CVE-2023-44487, CVE-2025-24813 | 71 | 1.00 |
| remit-batch | org.apache.logging.log4j:log4j-core | 2.14.1 | CVE-2021-44228, CVE-2021-45046 | 6 | 1.00 |

Mitigations are files under `policy/mitigations/`, each with technique, specifics, remaining risk, verification, an approver and an expiry. A mitigation for a package covers only the advisories it lists.

| Mitigation | Unit | Covers | Action | Expires | Findings covered today |
| --- | --- | --- | --- | --- | ---: |
| MIT-001 | claims-intake | com.h2database:h2 | by environment | 2027-03-10 | 1 |
| MIT-002 | audit-export | ecdsa | accept the risk | 2027-03-10 | 0 |
| MIT-003 | remit-batch | RemitBatchTest.java | false positive | 2027-03-10 | 1 |

The feeds behind the priority, locked by digest:

| Feed file | Source | Rows | Fetched | SHA-256 |
| --- | --- | ---: | --- | --- |
| epss.json.gz | https://api.first.org/data/v1/epss?cve=<list> | 1,016 | 2026-12-10T04:27:46Z | 964b6a9dd3b9b60a |
| kev.json.gz | https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json | 1,821 | 2026-12-10T04:27:44Z | 7228122a57127d8b |
| osv-records.json.gz | https://api.osv.dev/v1/vulns/<id> | 1,270 | 2026-12-10T04:27:44Z | 011f5c5e5f169e1a |

## Scheduled task monitor

`ops/tasks` registers 18 tasks on a Windows runner: six healthy jobs and 12 with a planted failure (zero exit with no file, a missing start folder, a relative path, an account without the batch logon right, a disabled task, a missed run, an overlap, a time limit, late input, a full disk, an unsigned script under AllSigned, an empty file). The monitor reads each task's state, its last result, the operational log events and the output it promised, and names a status and a cause. It caught 12 of 12 planted failures and classified 18 of 18 tasks as planned.

| Task | Planned | Monitor said | Cause it named | Match |
| --- | --- | --- | --- | --- |
| KC-Export | healthy | healthy | none | yes |
| KC-Load | healthy | healthy | none | yes |
| KC-Transfer | healthy | healthy | none | yes |
| KC-Cleanup | healthy | healthy | none | yes |
| KC-Report | healthy | healthy | none | yes |
| KC-Sync | healthy | healthy | none | yes |
| KC-F01-ZeroNoFile | silent failure | silent failure | the script returned zero and wrote no file | yes |
| KC-F02-WrongStartFolder | failed | failed | the start folder C:\kc-lab\jobs-retired does not exist | yes |
| KC-F03-RelativePath | silent failure | silent failure | a relative path sent the output to C:\Windows\System32\kc-out\relative-report-20261210.csv | yes |
| KC-F04-NoBatchRight | failed | failed | the account kc_nopriv could not log on to run the task (events 101 and 104); most likely it lacks the log on as a batch job right | yes |
| KC-F05-Disabled | missed | missed | the task is disabled, so it does not run at its scheduled time | yes |
| KC-F06-MissedRun | missed | missed | the task has not run since it was registered; a run missed while the machine was off is not made up | yes |
| KC-F07-Overlap | running too long | running too long | a new run was refused because the last one is still running (event 322) | yes |
| KC-F08-TimeLimit | failed | failed | the run was stopped at its time limit | yes |
| KC-F09-LateInput | silent failure | silent failure | the input file arrived after the run started, and the job exited zero without it | yes |
| KC-F10-FullDisk | failed | failed | the volume that holds the output is full | yes |
| KC-F11-ExecutionPolicy | failed | failed | the execution policy AllSigned refused the unsigned script | yes |
| KC-F12-EmptyFile | silent failure | silent failure | the file has 0 rows, fewer than the 1 expected | yes |

## SQL Server tuning

A schema of claims, members, providers and payments with 400,000 generated claims and 350,000 payments, on Microsoft SQL Server 2022 (RTM-CU28-GDR) (KB5133578) - 16.0.4335.5 (X64) . Ten slow or wrong pieces sit in `ops/sql/slow/`; 3 are tuned here and the rest are practice. Each tuning runs once to warm the cache and five times measured; reads are from the last run, times are medians, and the result must be the same before and after. Plans are kept as `.sqlplan` files beside the numbers.

| Piece | Pattern | Where | Reads before | Reads after | Cut | Elapsed ms before | Elapsed ms after | Same result | Plan |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| S01 | a predicate that cannot use an index | session container | 648 | 21 | 96.8% | 54.0 | 1.0 | yes | Compute Scalar, Index Scan, Stream Aggregate to Compute Scalar, Index Seek, Stream Aggregate |
| S02 | a hidden type conversion | session container | 1,071 | 27 | 97.5% | 100.0 | 0.0 | yes | Clustered Index Seek, Index Scan, Nested Loops, Sort to Clustered Index Seek, Index Seek, Nested Loops, Sort |
| S03 | a missing index | session container | 1,261 | 3 | 99.8% | 19.0 | 0.0 | yes | Clustered Index Scan, Compute Scalar, Stream Aggregate to Compute Scalar, Index Seek, Stream Aggregate |
| S01 | a predicate that cannot use an index | Linux runner container | 648 | 21 | 96.8% | 39.0 | 1.0 | yes | Compute Scalar, Index Scan, Stream Aggregate to Compute Scalar, Index Seek, Stream Aggregate |
| S02 | a hidden type conversion | Linux runner container | 1,071 | 27 | 97.5% | 68.0 | 0.0 | yes | Clustered Index Seek, Index Scan, Nested Loops, Sort to Clustered Index Seek, Index Seek, Nested Loops, Sort |
| S03 | a missing index | Linux runner container | 1,261 | 3 | 99.8% | 14.0 | 0.0 | yes | Clustered Index Scan, Compute Scalar, Stream Aggregate to Compute Scalar, Index Seek, Stream Aggregate |
| S01 | a predicate that cannot use an index | Windows runner LocalDB | 648 | 21 | 96.8% | 45.0 | 1.0 | yes | Compute Scalar, Index Scan, Stream Aggregate to Compute Scalar, Index Seek, Stream Aggregate |
| S02 | a hidden type conversion | Windows runner LocalDB | 1,071 | 27 | 97.5% | 90.0 | 0.0 | yes | Clustered Index Seek, Index Scan, Nested Loops, Sort to Clustered Index Seek, Index Seek, Nested Loops, Sort |
| S03 | a missing index | Windows runner LocalDB | 1,261 | 3 | 99.8% | 15.0 | 0.0 | yes | Clustered Index Scan, Compute Scalar, Stream Aggregate to Compute Scalar, Index Seek, Stream Aggregate |

## Transfers, a migration and assisted fixes

The first slice of the second phase, built to run end to end from a clean clone:

- **Transfers** (`ops/transfers`): a real OpenSSH server with two partner accounts, each locked to its own folder. A Python client and a PowerShell client upload under a temporary name, check size and checksum against a manifest, then rename. Ten failure drills, from a name that does not resolve to a wrong clock, each produced by a test that checks the client stops at the right layer with plain words. `ops/transfers/RUNBOOK.md` walks the layers in order.
- **Migration** (`ops/migrate`, change record in `records/changes`): the nightly report moves from a Windows scheduled task to a Linux timer. The port matches the PowerShell job byte for byte on the same input, on Linux and on Windows. The record lists what differed: case folding, number text, line endings and the time zone. Cutover refuses to start without passing parity and backs up the original files first. Rollback writes those bytes back, including unit files that were already there, and checks every hash. A cutover that stopped half way resumes from its first backup.
- **Assisted fixes** (`assist`, `docs/assist-guardrails.md`): propose, dry run, approve and apply are four separate steps. Secrets and identifiers are scanned out before anything leaves, a named person approves one passing dry run of one patch on one base commit, a later dry run withdraws that approval, apply makes a local branch and never merges, and every step writes to a hash chained audit log. The chain cannot see a change to its own last line, so a checkpoint kept outside the log covers that. It runs on recorded answers; live model calls are not built.
- **Demo** (`scripts/demo.sh`): clone, install from the lock file, run the gates, one transfer failure and its recovery, the parity and rollback, the assist flow, and every test.

## Using the practice folder

Start with `practice/SETUP.md` on a Windows computer, then `practice/README.md`. There are fifteen PowerShell drills, ten Python drills, twelve SQL drills, the Java practice findings in three units, and twenty scenario cards. Each drill states the time a prepared person needs. Run its checker with `uv run python practice/check.py <id>`; it says pass or fail and why, never the answer. A practice item counts as done only when the fixing commit is mine alone, the tests pass and the rescan is clean.

The reference answers are on the `answers` branch and never on main. Every checker was run three ways: on the starter, on a plausible wrong answer, and on the reference answer. A checker counts as proven when it fails the first two and passes the third; for a Java finding the wrong answer is main itself, and the answers tree is rescanned afterwards.

| Group | Where | Checkers | Proven | Check of the answers | Answers commit |
| --- | --- | ---: | ---: | --- | --- |
| powershell | session | 15 | 15 | not part of this check | 9b35bc6 |
| python | session | 10 | 10 | not part of this check | 9b35bc6 |
| sql | session | 12 | 12 | not part of this check | 9b35bc6 |
| java | session | 30 | 30 | 23 of 23 found on main, gone after | 25fbdb8 |
| powershell | Windows runner | 15 | 15 | not part of this check | 7001440 |
| python | Windows runner | 10 | 10 | not part of this check | 7001440 |
| sql | Windows runner | 12 | 12 | not part of this check | 7001440 |
| java | Linux runner | 30 | 30 | 23 of 23 found on main, gone after | 7001440 |
| units | Linux runner | 31 | 31 | 19 of 19 found on main, gone after | 5da3611 |
| deps | Linux runner | 14 | 14 | 14 of 14 found on main, gone after | 5da3611 |
| images | Linux runner | 3 | 3 | 3 of 3 ended on main, supported after | 5da3611 |

## How it was built

I wrote the build prompt (`docs/SPEC.md`) and an AI coding agent (Claude) did most of the typing in two sessions. Every commit it wrote names it as co author. What I checked and how:

- Every number on a page is rendered from the manifest, and the claim gate fails a document that drifts from its template.
- Every capability marked ran names its evidence file, and the ledger gate fails a missing file.
- Every advisory id in the estate was read in the open source vulnerability database on the day it was used.
- Worked fixes carry a test that fails before and passes after, and a rescan.

Decisions and reversals are in `DECISIONS.md`. Where the build stands is in `BUILD_STATE.md`.

## What is not built

- Assist measured on twenty practice findings with live calls
- Narrated demo video

## Licence

MIT for my code. Borrowed files keep their own licence; see `docs/borrowed.md`.
