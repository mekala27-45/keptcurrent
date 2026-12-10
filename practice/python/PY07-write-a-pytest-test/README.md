# PY07: Write a pytest test

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 20 minutes.

`format_claim_ref(number)` in `target.py` returns `CLM-` and the number padded to ten digits, and raises ValueError below 1. Write `test_solution.py` with pytest tests for it. The checker runs your tests against the real function, where they must pass, and against two broken versions, where they must fail.

Write your answer in `test_solution.py` and keep `target.py` as it is. Check it with:

```
uv run python practice/check.py PY07
```

The checker says pass or fail and why. It never shows an answer.
