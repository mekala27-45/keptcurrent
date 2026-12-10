# SC16: Disk full on the reporting server

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

Jobs on the reporting server started failing with write errors.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Find which volume is full and what grew on it today.
2. Check log folders and temporary folders for files that are never rotated.
3. Free space in a way that can be undone first: move, do not delete, until you know what the files are.
4. Restart the failed jobs in order and confirm their outputs.
5. Add rotation and a free space check to the monitor so it is caught before the jobs fail.

</details>
