# The answers branch

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

This branch is main plus the reference answers for every practice item. It never merges into main. Main keeps the practice items open so I can work them myself.

What is here:

- `practice/powershell`, `practice/python`, `practice/sql`: a reference answer for each of the 37 drills.
- `practice/sql-tuning/S04` to `S10`: the tuned versions of the seven practice pieces in `ops/sql/slow`.
- `estate/claims-intake`, `estate/eligibility-api`, `estate/remit-batch`: reference fixes for the 30 Java practice findings. The worked findings (CI-01, CI-04, EA-01 and the log4j and snakeyaml upgrades) are not fixed here; their fixes are on their own branches with pull requests.
- `estate/audit-export`, `estate/recon-etl`, `estate/edge-jobs`, `estate/provider-sync`, `estate/member-portal`, `estate/rules-service`: reference fixes for their 29 practice code findings (AE, RE, EJ, PS, MP and RS). Each fix carries a comment with its item id.
- `estate/deploy`: reference fixes for DP-01 to DP-03, the image that runs as root, the privileged container and the password in the manifest. These have no practice test; the proof is a rescan.
- Two unit tests changed. `sftpSettingsAreComplete` in remit-batch now supplies the SFTP password as the runtime would, because the password no longer sits in the source. In recon-etl, the duplicate row test now expects the load to report the duplicate, because RE-03 is that a row that does not load must be reported; the duplicate is still not loaded twice.
- provider-sync no longer builds a credential. `sftp -b` runs in batch mode and signs in with the key of the account that runs the task, so the job needs no password.

- The 14 practice dependencies are upgraded in place, each with its item id beside it: commons-text 1.14.0 in remit-batch (DEP-07), Spring Framework 5.3.39 and jackson 2.23.0 in claims-intake (DEP-08, DEP-20, DEP-21), jackson 2.23.0 in eligibility-api (DEP-10), PyYAML 6.0.3, Jinja2 3.1.6 and urllib3 2.6.3 in audit-export (DEP-11 to DEP-13), axios 1.22.0, lodash 4.18.1 and React 16.14.0 in member-portal (DEP-14 to DEP-16), Newtonsoft.Json 13.0.1 in rules-service (DEP-17), the release that fixed its advisory and the one the test platform already resolves, and pyspark 3.5.10 and kafka-python 2.3.3 in edge-jobs (DEP-18, DEP-19). Each unit keeps its runtime. The proof is a rescan that no longer reports the package, and the unit's own tests still passing.
- DEP-21 moves to spring-web 5.3.39, the last open source 5.3 release. The pinned scanners no longer report it. Spring 5.3 is past its open source support all the same, so the lasting answer is Spring 6 on Java 17, which is the claims-intake migration in change record M03.

- The three practice base images move to supported releases, each pinned by digest with its item id beside it: eclipse-temurin 17-jre-noble for eligibility-api (IMG-01, same Java 17 on Ubuntu 24.04), node 24-alpine for member-portal (IMG-03), and aspnet 10.0 for rules-service (IMG-04). .NET 8 ended on 2026-11-10, so rules-service runs on .NET 10 and rolls forward from its net8.0 build; the lasting answer is to retarget it to net10.0. A newer image still has some scanner findings, so the proof here is the end of life check in `policy/eol.py` on main: the image on main has ended, the image here is supported on the day of the check, and the deploy unit tests still pass.

How the answers are proven: `scripts/prove_practice.py` on main runs every checker against the starter, a wrong answer and the answer from this branch, and writes the result under `evidence/practice`.
