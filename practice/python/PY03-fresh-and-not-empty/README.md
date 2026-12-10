# PY03: Check a file is fresh and not empty

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 10 minutes.

Write `is_fresh(path, max_age_hours)` that returns True only when the file exists, is not empty, and was modified less than max_age_hours ago. A missing file returns False without raising.

Write your answer in `solution.py`. Check it with:

```
uv run python practice/check.py PY03
```

The checker says pass or fail and why. It never shows an answer.
