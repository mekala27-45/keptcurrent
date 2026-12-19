# Not built

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

What the spec asks for and this repository does not have yet, and what each one would need. The ledger in `evidence/ledger.yaml` holds the same list; this page says why.

| Item | Spec | Why not yet | What it needs |
| --- | --- | --- | --- |
| Live model calls for assisted fixes, with a daily budget | 14 | No API key in the repository, and a key is the owner's to create and pay for | A repository secret set by Ajay, then a workflow that reads it, caps calls per day and records cassettes |
| Assist measured on twenty practice findings | 14 | Needs live calls; a measurement on recorded answers would measure nothing | The live calls above, then a run against the answers branch truth |
| claims-intake to a supported Java and Spring Boot with OpenRewrite | 13 | Time; the report job migration came first because it proves parity and rollback end to end | A branch, the OpenRewrite recipe run, a compatibility checklist and the unit tests before and after |
| One base image off an end of life release | 13 | First in the Phase 2 cut order | Two scans of the image and the difference as id sets |
| Transfers server in a container | 12 | The build session has no Docker daemon | A Dockerfile pinned by digest; the server config is already in `ops/transfers/lab.py` |
| Nightly scan job that opens one issue per changed unit | 15 | Not started | A scheduled workflow over the existing scan and policy code |
| Owner lab guides | 16 | Not started | Guides for Integration Services, Access, Kafka and PySpark, and Bitbucket |
| Runbooks beyond transfers, the term map, the skills map | 18, 21 | Not started | Written pages; the transfers runbook is the pattern |
| Dashboard | 19 | Cut order | A static export from `results/manifest.json` |
| CodeQL | 7 | Cut in Phase 1 | A CodeQL workflow on the Java units |
| Reference answers for practice findings outside the Java units | 17 | Time | Answers on the `answers` branch with the same proof as the Java ones |
| Demo video | 23 | Last in the cut order | A recording of `scripts/demo.sh` |
| Tag v0.1.0 on GitHub | 23 | The session git proxy refused tag pushes | Ajay runs `git tag v0.1.0 c75b61f && git push origin v0.1.0` |
