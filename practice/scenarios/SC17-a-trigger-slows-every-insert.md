# SC17: A trigger slows every insert

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

Inserts into the payment table got slower after a trigger was added.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Read the trigger and check whether it handles many rows at once or loops one row at a time.
2. Measure an insert of one row and of a thousand rows with and without the trigger.
3. Check whether the trigger's update finds its rows with an index.
4. Rewrite it to join the inserted rows once, and test a multi row insert.
5. Confirm the business result is the same before and after.

</details>
