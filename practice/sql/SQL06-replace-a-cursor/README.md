# SQL06: Replace a cursor

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 20 minutes.

The setup fills `dbo.drill_provider_total` with a cursor, one provider at a time. Write one INSERT ... SELECT that fills it with the same rows: `provider_id`, `claims` and `billed` for providers 1 to 200. Your answer may not use a cursor or a loop.

Write your answer in `solution.sql`. It runs against the lab database `kclab` (see `ops/sql/README.md` to build it). Check it with:

```
uv run python practice/check.py SQL06
```

The checker runs any setup, your answer and any check inside a transaction it rolls back, then compares the result with a recorded hash. It says pass or fail and why. It never shows an answer.
