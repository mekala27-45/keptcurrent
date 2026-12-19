# Results

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Done or not done, rendered from `evidence/ledger.yaml` on 2026-12-12.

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
| 7 | CodeQL on the Java units, scored against the planted inventory | done | 2026-12-12 | `evidence/ci/codeql-49011283488/score-lines.txt` |
| 4 | Policy, statuses per unit and grace periods | local only | 2026-12-10 | `evidence/policy/status-2026-12-10.json` |
| 4 | Written mitigations with approver and expiry | local only | 2026-12-10 | `evidence/policy/status-2026-12-10.json` |
| 4 | Known exploited list and exploit prediction scores | local only | 2026-12-10 | `evidence/feeds/feeds.lock.json` |
| 5 | Twelve worked fixes with tests, rescans and change records | local only | 2026-12-10 | `evidence/fixes/pull-requests.json` |
| 6 | Scheduled task monitor catching planted failures | done | 2026-12-10 | `evidence/ci/tasks-48476493048/task-lab/task-report.json` |
| 7 | SQL Server tuning measured before and after | done | 2026-12-10 | `evidence/ci/sql-48475935819/run.json` |
| 8 | Practice folder with checkers and setup page | done | 2026-12-10 | `evidence/ci/practice-48485951546/run.json` |
| 8 | Reference fixes for the practice code findings outside the Java units, the practice dependencies and the practice base images | done | 2026-12-12 | `evidence/ci/practice-49024771714/practice-units-linux/units-linux.json` |
| 9 | Results page rendered from the manifest | done | 2026-12-10 | `evidence/ci/pages-48655180222/run.json` |
| 10 | SFTP failure drills and runbook | done | 2026-12-11 | `evidence/ci/transfers-48848076115/run.json` |
| 10 | SFTP server in a container, base image pinned by digest | done | 2026-12-12 | `evidence/ci/transfers-49011287220/container-lines.txt` |
| 11 | Report job moved to a Linux timer, parity and rollback | done | 2026-12-11 | `evidence/ci/migrate-48867640358/parity-lines.txt` |
| 11 | claims-intake to a supported Java and Spring Boot | done | 2026-12-12 | `evidence/ci/javamig-49013212099/move-lines.txt` |
| 11 | One base image moved off an end of life release | done | 2026-12-12 | `evidence/ci/images-49012240198/move-lines.txt` |
| 12 | Assist flow with guardrails, on recorded answers | done | 2026-12-11 | `evidence/ci/ci-48867640457/run.json` |
| 12 | Assist measured on twenty practice findings with live calls | not done |  |  |
| 18 | Clean checkout demo of the slice | done | 2026-12-11 | `evidence/ci/demo-48867640299/demo-log.txt` |
| 13 | Nightly scan job with one issue per changed unit | done | 2026-12-12 | `evidence/ci/nightly-49011138296/nightly-lines.txt` |
| 14 | Owner lab guides and starter files | done | 2026-12-12 | `evidence/ci/ci-49015005507/ci-lines.txt` |
| 15 | Runbooks, the term map and the skills map | done | 2026-12-12 | `evidence/ci/ci-49015005507/ci-lines.txt` |
| 16 | Dashboard from the manifest | done | 2026-12-12 | `evidence/ci/ci-49015641565/ci-lines.txt` |
| 18 | Terminal recording of the clean checkout demo | local only | 2026-12-12 | `docs/demo/demo.cast` |
| 18 | Narrated demo video | not done |  |  |

Notes:

- Ten estate units build and pass: Every unit built and passed at its stated runtime on the Linux runner, and every practice check failed on main. Local runs are in evidence/estate.
- Scanners pinned and checksum verified: The runner installed every scanner through scan/tools/install.sh with its checksum checks, then scanned all ten units. Pins are listed in docs/pins.md.
- A scan that did not run fails: Seven tests pin it: missing SARIF, SARIF with no runs, a missing scanner, an unexpected exit code, an empty Grype database, a changed rule pack, and the scan command exiting non zero. They run in the ci workflow on every push.
- One findings store with stable fingerprints: Two local scans kept every finding id (evidence/scans/20261210-a.json and 20261210-b.json); the runner ingested its own scan into a fresh store.
- Scorecard against the planted inventory: The runner and the session machine found the same 73 of 93 planted items and missed the same 20.
- CodeQL on the Java units, scored against the planted inventory: CodeQL CLI 2.27.6, security-extended queries, all three Java units built. It found 11 of the 31 planted Java code items still in the tree and nothing the other scanners missed; the other scanners found 13 items it missed. Run on push only: on a pull request the action limits results to the changed lines, which scored 3 of 31.
- Twelve worked fixes with tests, rescans and change records: Verified by fixes/verify.py; one JSON per fix in evidence/fixes. Ajay reviewed and merged pull requests 1 to 12 on 2026-12-10. CI and the estate passed on the merged main (runs 48655109962 and 48655110526, evidence/ci).
- Scheduled task monitor catching planted failures: Six healthy tasks and twelve planted failures registered on the Windows runner; all eighteen classified as planned. The first run (48475877558) classified the logon failure wrongly until an event rule was added.
- SQL Server tuning measured before and after: Three worked tunings measured with plans in a SQL Server 2022 container on the Linux runner and on LocalDB on the Windows runner, and in the session container (evidence/sql/tunings.json). The seven practice pieces were checked against reference answers that live only on the answers branch.
- Practice folder with checkers and setup page: On the Windows runner every drill checker failed its starter and a wrong answer and passed the reference answer from the answers branch. On the Linux runner every Java finding check failed on main and passed on the answers tree, and the rescan of the answers tree no longer reported the findings a scanner had found. The session ran the same proof first (evidence/practice).
- Reference fixes for the practice code findings outside the Java units, the practice dependencies and the practice base images: On the Linux runner each of the 29 practice code items with a test failed it on main and passed it on the answers tree, across audit-export, recon-etl, edge-jobs, provider-sync with Pester, member-portal and rules-service. The rescan of the answers tree with the pinned scanners no longer reported DP-01 and DP-02. DP-03 is recorded as unproven: no scanner found it on main, so a clean rescan proves nothing. All 14 practice dependencies were found on main, were gone from the rescan of the answers tree, and each of the seven units still passed its own tests there (deps-linux.json beside it). The three practice base images (IMG-01, IMG-03, IMG-04) were checked against the end of life table in policy/eol.yaml, read from sources pinned by commit: each image on main had ended on the day of the run, each image on the answers tree was supported, and the deploy unit tests passed there (images-linux.json beside it). A newer image still has scanner findings, so the end of life check is the proof, not a clean rescan. The proof files were read from the job log, because the artifact host was out of reach from the session (log-lines.txt beside them).
- Results page rendered from the manifest: The pages workflow deployed site/index.html from main after the merges. The session cannot open github.io to look at the live page.
- SFTP failure drills and runbook: A real OpenSSH server with two chrooted accounts; ten drills plus the PowerShell client, 19 tests, required to run (KC_REQUIRE_LAB). The server runs as a process here; the container is the entry below.
- SFTP server in a container, base image pinned by digest: Built on the Linux runner from python 3.12 slim bookworm by digest, OpenSSH 9.2 on Debian 12. Both accounts sent and verified, and the host key, refused key, own folder, cut off and arrives twice drills failed the same way as on the process lab: 6 tests, required to run (KC_REQUIRE_CONTAINER). The disk full drill stays with the process lab.
- Report job moved to a Linux timer, parity and rollback: Byte for byte on four inputs on Linux (LF) and Windows (CRLF). Cutover refuses without parity and backs up the original files first; rollback restores those bytes, including unit files that were already there and after a cutover that stopped half way. Record M01.
- claims-intake to a supported Java and Spring Boot: OpenRewrite UpgradeSpringBoot_4_0 on a copy: Spring Boot 2.5.6 to 4.0.10, Java 8 to 17. The recipe alone left all 12 tests failing (H2 2 rejects the test schema); two hand fixes later 12 of 12 pass on JDK 17 and 21. The moved copy is rebuilt each run and never committed, because it would close practice items. Record M03.
- One base image moved off an end of life release: audit-export from python 3.9 on Debian 10 to python 3.11 on Debian 12. Unit tests pass inside both images; on 3.12 the practice item urllib3 1.26.4 cannot be imported. Grype ids as sets: 150 gone, 141 new, 50 kept, so the total barely moves; ids with a published fix missing from the image went from 106 to 38. Record M02.
- Assist flow with guardrails, on recorded answers: Propose, dry run, approve and apply as separate steps, with secret scans, a named approver bound to the patch, the base commit and the passing dry run, an approval withdrawn by any later dry run, idempotent steps, and a hash chained audit log with a checkpoint kept elsewhere for the last line. Fifteen cassette tests. No live model call.
- Clean checkout demo of the slice: Clones into an empty folder, installs from uv.lock, runs the gates, one transfer failure and recovery, the parity and rollback, the assist flow, and the full suite.
- Nightly scan job with one issue per changed unit: Dry run from a pull request: it scanned every unit, compared 430 open findings with the committed snapshot of 2026-12-10, and wrote the issue for each of the 5 units that changed. It opens real issues only on the schedule or by hand, which GitHub runs from the default branch, so that waits for the merge.
- Owner lab guides and starter files: Guides, generated starter data, recorders and a checker for Integration Services, Access, Kafka with PySpark, and Bitbucket. CI ran the 26 owner lab tests: the data is rebuilt the same from its seed and the checker passes, fails and refuses on sample evidence. The labs themselves need software only Ajay has, so no lab run is claimed; the checker says CANNOT CHECK until his evidence is in.
- Runbooks, the term map and the skills map: Six runbooks, the lab to Veracode term map checked against docs.veracode.com on 2026-12-12, and the skills map with code, test and evidence for each of 11 skills. CI ran the 20 records tests: every path and module the pages name exists. No contacts page, since the lab has no real people to list.
- Dashboard from the manifest: One static page, site/dashboard.html, with estate, findings, jobs, database and practice tabs, every cell rendered from the manifest by the claim gate. CI checked it matches the manifest and ran its five tests. Not as the build prompt asks: no BoardUI, which the build session could not reach, and no finding pages, filters or finding age. It goes live with the pages workflow after the merge.
- Terminal recording of the clean checkout demo: scripts/demo.sh at commit 06519ab recorded with script and turned into asciicast v2 by scripts/cast.py: clean clone, install from uv.lock, gates, the narrated slice and the full test suite, exit code 0, about 42 seconds. Three tests check the converter and that the recording reaches the test suite.
