# PY04: Retry with a pause

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 15 minutes.

Write `with_retry(fn, attempts=3, delay=1.0, sleep=time.sleep)` that calls fn, and on an exception sleeps delay seconds and tries again, up to attempts calls in all. Return fn's result on success; raise the last exception when every attempt failed. Use the sleep argument so a test can watch the pauses.

Write your answer in `solution.py`. Check it with:

```
uv run python practice/check.py PY04
```

The checker says pass or fail and why. It never shows an answer.
