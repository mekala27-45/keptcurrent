# The answers branch

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

This branch is main plus the reference answers for every practice item. It never merges into main. Main keeps the practice items open so I can work them myself.

What is here:

- `practice/powershell`, `practice/python`, `practice/sql`: a reference answer for each of the 37 drills.
- `practice/sql-tuning/S04` to `S10`: the tuned versions of the seven practice pieces in `ops/sql/slow`.
- `estate/claims-intake`, `estate/eligibility-api`, `estate/remit-batch`: reference fixes for the 30 Java practice findings. The worked findings (CI-01, CI-04, EA-01 and the log4j and snakeyaml upgrades) are not fixed here; their fixes are on their own branches with pull requests.
- One unit test changed: `sftpSettingsAreComplete` in remit-batch now supplies the SFTP password as the runtime would, because the password no longer sits in the source.

Not here yet: reference fixes for the practice findings in the Python, PowerShell, React, .NET and deploy units, and for the practice dependency and image findings. Those are recorded as not built.

How the answers are proven: `scripts/prove_practice.py` on main runs every checker against the starter, a wrong answer and the answer from this branch, and writes the result under `evidence/practice`.
