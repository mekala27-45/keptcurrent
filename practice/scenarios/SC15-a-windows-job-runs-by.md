# SC15: A Windows job runs by hand but not from the scheduler

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

The script works when an operator runs it, and fails every night from Task Scheduler.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Compare the account: the scheduler runs as a different user with different rights and drives.
2. Check the start folder and every relative path in the script.
3. Check the execution policy for that account and whether the script is signed.
4. Check network drives; mapped letters do not exist in a scheduled session.
5. Run it once as the task's account and read the error it writes.

</details>
