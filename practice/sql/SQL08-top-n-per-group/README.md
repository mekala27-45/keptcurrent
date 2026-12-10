# SQL08: Top N per group

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 15 minutes.

For providers 2 to 11, return the three claims with the highest billed per provider: `provider_id`, `claim_id`, `billed`. On a tie, the lower claim_id wins.

Write your answer in `solution.sql`. It runs against the lab database `kclab` (see `ops/sql/README.md` to build it). Check it with:

```
uv run python practice/check.py SQL08
```

The checker runs any setup, your answer and any check inside a transaction it rolls back, then compares the result with a recorded hash. It says pass or fail and why. It never shows an answer.
