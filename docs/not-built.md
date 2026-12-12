# Not built

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

What the spec asks for and this repository does not have yet, and what each one would need. The ledger in `evidence/ledger.yaml` holds the same list; this page says why.

| Item | Spec | Why not yet | What it needs |
| --- | --- | --- | --- |
| Live model calls for assisted fixes, with a daily budget | 14 | No API key in the repository, and a key is the owner's to create and pay for | A repository secret set by Ajay, then a workflow that reads it, caps calls per day and records cassettes |
| Assist measured on twenty practice findings | 14 | Needs live calls; a measurement on recorded answers would measure nothing | The live calls above, then a run against the answers branch truth |
| Owner lab runs | 16 | The labs need SQL Server Integration Services, Access, Docker and a Bitbucket account, which only Ajay has | Ajay runs each lab from `owner-labs/` and commits the evidence; `owner-labs/check.py` then checks it |
| Dashboard parts beyond the static page | 19 | The BoardUI website was out of reach from the build session, and the manifest has no per finding history or age | BoardUI components, a page per finding with its history from `results/findings/history.parquet`, filters, finding age, and practice progress read from the commits of Ajay |
| Reference answers for the three practice base images | 17 | A newer base image still has some scanner findings, so a clean rescan cannot prove the answer | An end of life check on each base image, then the newer images on the `answers` branch |
| Demo video | 23 | Last in the cut order | A recording of `scripts/demo.sh` |
| Tag v0.1.0 on GitHub | 23 | The session git proxy refused tag pushes | Ajay runs `git tag v0.1.0 c75b61f && git push origin v0.1.0` |
