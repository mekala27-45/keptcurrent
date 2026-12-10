# SC02: A new critical advisory lands for a library in three units

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

A critical advisory is published for a logging library. The feed shows it in remit-batch, claims-intake and edge-jobs.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Read the advisory itself: affected versions, fixed version, and whether the vulnerable code path needs a setting the units use.
2. Check the known exploited list and the EPSS score; known exploited means the three day grace, not the normal one.
3. For each unit, find whether the library is direct or comes through a parent or another package (the dependency path).
4. Confirm the fixed version exists for each build tool and runtime the units use, including the old Java 8 unit.
5. Open the status page for the three units and record the due date before anyone starts changing versions.

</details>
