# SC05: A scheduled task shows success but the file is empty

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

The nightly export task shows last result 0x0, yet the partner says the file had no rows.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Open the task's output file and count its rows; a zero exit code says nothing about the content.
2. Check the input the job reads: did it exist and was it complete when the run started?
3. Read the job's own log for the run and the operational log events for the task.
4. Check the start folder and any relative paths in the action; a relative path can write somewhere else.
5. Make the job fail with a non-zero code when it writes no rows, and add the check to the monitor.

</details>
