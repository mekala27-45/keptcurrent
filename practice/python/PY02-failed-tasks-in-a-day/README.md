# PY02: List tasks that failed in a day

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 15 minutes.

Write `failed_tasks(path, day)` that reads the task export (TaskName, LastRunTime, LastTaskResult) and returns the sorted names of tasks whose last run was on `day` (`YYYY-MM-DD`) with a result other than 0.

Write your answer in `solution.py`. Check it with:

```
uv run python practice/check.py PY02
```

The checker says pass or fail and why. It never shows an answer.
