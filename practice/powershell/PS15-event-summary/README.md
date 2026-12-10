# PS15: Summarise task events

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 15 minutes.

Write `Get-TaskEventSummary -Path <json>` for an export of Task Scheduler operational events (Id, TaskName). Return one object per task: `Task` (the name without its folder), `Started` (count of event 100), `Failed` (events 101, 103 and 111) and `Refused` (event 322), sorted by task.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS15
```

The checker says pass or fail and why. It never shows an answer.
