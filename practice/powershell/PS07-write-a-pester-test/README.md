# PS07: Write a Pester test

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 20 minutes.

`Format-ClaimRef` (in `Target.ps1`) turns a number into a claim reference: `CLM-` and the number padded to ten digits, and it throws for a number below 1. Write `Solution.Tests.ps1` with Pester tests for it. The checker runs your tests against the real function, where they must pass, and against two broken versions, where they must fail.

Write your answer in `Solution.ps1` (and keep `Target.ps1` as it is). Check it with:

```
uv run python practice/check.py PS07
```

The checker says pass or fail and why. It never shows an answer.
