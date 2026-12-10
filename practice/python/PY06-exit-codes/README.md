# PY06: Catch an error and return the right exit code

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 15 minutes.

Write `main(argv)` for a job that takes one input path: return 0 when the file has at least one data row after the header, 2 when it is missing, 3 when it has a header only, and 1 for any other error. It must never return 0 after an error.

Write your answer in `solution.py`. Check it with:

```
uv run python practice/check.py PY06
```

The checker says pass or fail and why. It never shows an answer.
