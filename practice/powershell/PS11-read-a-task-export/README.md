# PS11: Read a scheduled task export

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 15 minutes.

Write `Get-TaskSummary -Path <xml>` for a task exported from Task Scheduler. Return an object with `Command`, `Arguments`, `WorkingDirectory`, `Start` (the trigger start as a datetime), `TimeLimit` (a timespan) and `Instances` (the multiple instances policy). Mind the XML namespace.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS11
```

The checker says pass or fail and why. It never shows an answer.
