# SC20: An old service must move to a supported runtime

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

A Java 8 service runs on a runtime that is out of support. You are asked to plan the move.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. List what the service depends on and which of those need a new major version too.
2. Write a parity test that records today's behavior on real looking inputs before changing anything.
3. Upgrade in steps: build tool, runtime, framework, and run the tests after each one.
4. Rescan after each step and compare findings with the start.
5. Write the change record with the rollback plan before the change goes live.

</details>
