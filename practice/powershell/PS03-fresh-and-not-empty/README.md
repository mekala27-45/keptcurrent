# PS03: Check a file is fresh and not empty

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 10 minutes.

Write `Test-FreshFile -Path <file> -MaxAgeHours <n>` that returns `$true` only when the file exists, is not empty, and was written less than n hours ago.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS03
```

The checker says pass or fail and why. It never shows an answer.
