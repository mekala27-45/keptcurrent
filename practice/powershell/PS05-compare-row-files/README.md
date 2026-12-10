# PS05: Compare two files of rows

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 20 minutes.

Write `Compare-RowFile -Left <csv> -Right <csv> -Key <column>` that returns one object per key that differs: `Key`, and `Side` set to `left only`, `right only`, or `changed` when the key is in both and any other column differs. Sort by key.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS05
```

The checker says pass or fail and why. It never shows an answer.
