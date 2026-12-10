# PS09: Find the newest file matching a pattern

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 10 minutes.

Write `Get-NewestFile -Path <folder> -Filter <pattern>` that returns the full path of the most recently written file that matches, or `$null` when none does. Folders never count.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS09
```

The checker says pass or fail and why. It never shows an answer.
