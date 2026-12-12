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

Not here yet: the practice dependency and image findings (DEP and IMG items outside the worked ones). An upgrade answer would show the version to move to, and the dependency checks on main would then need a test per item first.

How the answers are proven: `scripts/prove_practice.py` on main runs every checker against the starter, a wrong answer and the answer from this branch, and writes the result under `evidence/practice`.
