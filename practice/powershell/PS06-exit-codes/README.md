# PS06: Catch an error and return the right exit code

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 15 minutes.

Complete `Solution.ps1` as a script (not a function) with a `-InputPath` parameter. It exits 0 when the file exists and has at least one data row after the header, 2 when the file is missing, and 3 when it has a header only. Any other error must exit 1, never 0.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS06
```

The checker says pass or fail and why. It never shows an answer.
