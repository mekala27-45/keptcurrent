# Nightly job

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Every night the job scans every unit, fetches the known exploited list, and compares tonight with last night. It opens one issue per unit that changed. A unit changed when tonight shows a new finding, a finding that crossed its grace period, or a finding that is newly on the known exploited list. On a quiet night it opens nothing and says so in the log.

It never opens a fix. A person reads the issue and starts the fix on a branch.

```
uv run python -m ops.nightly --findings results/findings/findings.parquet --feeds evidence/feeds \
  --baseline results/findings/findings.parquet --as-of 2026-12-14 --write work/nightly/tonight.json
uv run pytest tests/nightly -v
```

- `night.py`: builds one night's snapshot of open findings after mitigations, and compares two nights per unit. A finding keeps the first seen date it had last night, so its age survives a scan from an empty store.
- `issues.py`: writes the issue and opens it once. When an open nightly issue for the unit exists, tonight's changes go on it as a comment. A second run on the same night adds nothing. It uses the issues and labels endpoints only.
- `.github/workflows/nightly.yml`: runs at 06:17 UTC. Last night's snapshot is kept in the Actions cache. With no snapshot from last night, the committed findings snapshot and the feeds committed with it are the baseline. On a pull request it is a dry run.

What it does not do: it does not close an issue when the finding is fixed. Closing stays with the person who proves the fix with a rescan and a test.
