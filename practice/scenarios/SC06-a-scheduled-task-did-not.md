# SC06: A scheduled task did not run at all

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

The 02:00 task has no run for last night and no error in the history.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Check whether the task is enabled and whether its trigger is still active.
2. Look at the operational log for events 101, 104 and 322 around the scheduled time.
3. Check whether the machine was off or asleep and whether the task is set to start when available.
4. Confirm the run as account still exists, has its password, and holds the log on as a batch job right.
5. Check whether a previous run was still going and the task refuses a second instance.

</details>
