# PS01: Count errors per hour in a log

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 15 minutes.

Write `Get-ErrorCountByHour -Path <log>` that reads a job log (one line per event: timestamp, level, job, message) and returns one object per hour that had at least one ERROR line, with properties `Hour` (the hour as `yyyy-MM-dd HH:00`) and `Count`, oldest hour first.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS01
```

The checker says pass or fail and why. It never shows an answer.
