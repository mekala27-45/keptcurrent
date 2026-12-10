# PS10: Validate a parameter

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 10 minutes.

Write `Get-PartnerFolder -Root <folder> -Partner <code>` that returns `Root\<code>`. The partner code must be `PARTNER` and two digits; anything else, such as a path, must be refused by parameter validation before the function body runs.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS10
```

The checker says pass or fail and why. It never shows an answer.
