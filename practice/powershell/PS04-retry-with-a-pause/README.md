# PS04: Retry with a pause

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 15 minutes.

Write `Invoke-WithRetry -ScriptBlock <sb> -Attempts <n> -DelaySeconds <s>` that runs the script block, and on an error waits s seconds and tries again, up to n attempts in all. It returns the script block's output on success, and throws the last error when every attempt failed.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS04
```

The checker says pass or fail and why. It never shows an answer.
