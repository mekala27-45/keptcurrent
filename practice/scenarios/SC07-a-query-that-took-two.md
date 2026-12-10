# SC07: A query that took two seconds now takes two minutes

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

The month end report query slowed down after a data load. Nothing in the code changed.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Capture the actual plan and the logical reads for the slow run.
2. Compare row estimates with actual rows on the first operators; a large gap points at statistics.
3. Check for a scan where a seek is expected, and for a function or a type mismatch on the filtered column.
4. Check whether the plan was compiled for an unusual parameter value and reused.
5. Change one thing, measure reads and time again, and confirm the result is the same.

</details>
