# PS08: Parse a CSV and sum per group

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 10 minutes.

Write `Measure-PaidByProvider -Path <csv>` that returns one object per provider: `Provider` and `Total` (the sum of amount as a decimal), sorted by provider.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS08
```

The checker says pass or fail and why. It never shows an answer.
