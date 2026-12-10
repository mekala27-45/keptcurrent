# PS13: Rotate logs and keep the newest

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 15 minutes.

Write `Invoke-LogRotation -Path <folder> -Keep <n>` that deletes every `*.log` file in the folder except the n most recently written, and returns the names it deleted, sorted. It must support `-WhatIf`.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS13
```

The checker says pass or fail and why. It never shows an answer.
