# SC19: A server clock is off by ten minutes

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

Token checks fail and a transfer reports a time error on one server.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Compare the server time with a trusted source.
2. Check the time service and the source it syncs from.
3. Check the logs for when the drift started.
4. Fix the sync and confirm the time holds after a restart of the time service.
5. Rerun the jobs that failed during the drift.

</details>
