# SC11: A finding reopened after it was fixed

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

A SQL injection finding closed last month shows as reopened in today's scan.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Compare the fingerprint of today's finding with the fixed one: same file and class, near the same line?
2. Look at recent commits to that file; a merge or a revert may have brought the old code back.
3. Check whether the scanner or its rule pack changed version since the fix.
4. Run the fix's own test; if it fails, the fix is gone.
5. Restore the fix with its test and note the cause in the change record.

</details>
