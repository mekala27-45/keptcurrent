# PS02: List tasks that failed in a day

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 15 minutes.

Write `Get-FailedTask -Path <json> -Date <yyyy-MM-dd>` that reads an export of `Get-ScheduledTaskInfo` (TaskName, LastRunTime, LastTaskResult) and returns the names of the tasks whose last run was on that date and whose result was not 0, sorted by name.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS02
```

The checker says pass or fail and why. It never shows an answer.
