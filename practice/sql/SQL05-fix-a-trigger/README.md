# SQL05: Fix a trigger

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 20 minutes.

The setup creates `dbo.trg_drill_payment` on `dbo.payment`: after an insert it marks the claim PAID, but it assumes one row. Write a `CREATE OR ALTER TRIGGER dbo.trg_drill_payment` that marks every claim of a multi row insert PAID.

Write your answer in `solution.sql`. It runs against the lab database `kclab` (see `ops/sql/README.md` to build it). Check it with:

```
uv run python practice/check.py SQL05
```

The checker runs any setup, your answer and any check inside a transaction it rolls back, then compares the result with a recorded hash. It says pass or fail and why. It never shows an answer.
