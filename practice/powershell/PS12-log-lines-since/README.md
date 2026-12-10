# PS12: Read log lines since a time

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 10 minutes.

Write `Get-LogLineSince -Path <log> -Since <datetime> -Pattern <regex>` that returns the lines whose timestamp is at or after Since and that match the pattern, in file order.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS12
```

The checker says pass or fail and why. It never shows an answer.
