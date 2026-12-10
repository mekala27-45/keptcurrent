# SC18: The nightly feed arrived twice

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

The partner sent the same payment file twice and both copies were loaded.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Check the job's record of processed files and whether it keys on name or on content.
2. Find the duplicate rows and how far they went downstream.
3. Reverse the second load in a transaction with a count before and after.
4. Make the load idempotent: a checksum or a batch id that is refused the second time.
5. Tell the partner what happened and ask whether a resend was intended.

</details>
