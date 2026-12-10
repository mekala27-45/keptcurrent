# SC14: The scanner reports a finding the team says is wrong

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

A team says a path traversal finding is a false positive because the input is a test vector.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Read the code at the line and trace where the input comes from.
2. Check whether the code path is reachable outside tests.
3. If it is a false positive, write a mitigation that says why, with an approver and an expiry.
4. Never close it with a comment in the code alone.
5. Consider whether a narrow rule change belongs in the scanner configuration instead, and record it.

</details>
