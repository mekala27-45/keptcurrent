# PY10: Validate an argument

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 10 minutes.

Write `partner_folder(root, partner)` that returns `Path(root) / partner` only when partner is `PARTNER` and two digits; otherwise raise ValueError before touching the file system.

Write your answer in `solution.py`. Check it with:

```
uv run python practice/check.py PY10
```

The checker says pass or fail and why. It never shows an answer.
