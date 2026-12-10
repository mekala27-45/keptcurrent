# Rules for coding agents

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Read this before you change anything. These rules hold for any agent and any person.

## The five rules

1. Real or not claimed. A capability either ran and left an evidence file named in `evidence/ledger.yaml`, or the ledger says local only or not built.
2. Proof before closed. A finding closes only by a rescan and a passing test, or by a mitigation file under `policy/mitigations/` with an approver. Never by a comment.
3. Pin what you trust. Actions by full commit hash, images by digest, tools by version with a checksum. List each pin in `docs/pins.md`. A scan that did not run fails the job.
4. Leave the repetitions for Ajay. Practice items in `inventory/planted.yaml` stay open on `main`. Reference fixes live on the `answers` branch only. Never fix a practice item on `main`.
5. Nothing sensitive. Generated data only. No real identifier, no real credential, no employer data. The fake credentials in the estate are listed in `inventory/fake-credentials.yaml`.

## Commits

- Commits an agent writes are authored as `Ajay Mekala <mekalaajayk@gmail.com>` and keep the co author line the session adds.
- Short imperative subjects in lower case. One logical change per commit.

## Gates

Run before every commit:

```
uv run ruff check . && uv run mypy && uv run pytest && uv run python scripts/gates.py
```

The gates fail on an em dash or en dash, a page or document without the statement, a company name outside the statement, a real identifier, an action or image that is not pinned, a number that is not in `results/manifest.json`, and a ledger entry without its evidence file.

## Never

Exploit code or a payload. A Veracode claim (it is paid and not used). A key in the repository. An advisory id you did not read in the open source vulnerability database. A finding closed by a comment. A number no run produced. An automatic merge.

## State files

`BUILD_STATE.md` where the build is and what comes next. `DECISIONS.md` dated decisions and reversals. `RESULTS.md` the done or not done table (rendered). `docs/SPEC.md` the build prompt. Keep all of them current.
