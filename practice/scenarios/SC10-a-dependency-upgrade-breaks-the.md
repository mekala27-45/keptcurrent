# SC10: A dependency upgrade breaks the build

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

Bumping a library to the fixed version compiles nowhere: a method the unit calls is gone.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Read the release notes between the two versions for the removed or changed method.
2. Run a clean build; a stale build can hide the break or show one that is not there.
3. Check whether a smaller step, a patch release in the old line, also carries the fix.
4. Change the calling code with a test that shows the old behavior is kept.
5. Rescan the unit and confirm the advisory is gone and no new one came with the upgrade.

</details>
