# PY05: Compare two files of rows

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 20 minutes.

Write `compare_rows(left, right, key)` for two CSV files. Return a sorted list of `(key, side)` where side is `left only`, `right only`, or `changed` when any other column differs.

Write your answer in `solution.py`. Check it with:

```
uv run python practice/check.py PY05
```

The checker says pass or fail and why. It never shows an answer.
