# SC03: A developer asks for an exception

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

A team lead asks to accept a high finding for six months because the fix needs a major upgrade.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Read the finding and confirm it is real for this unit, not a scanner mistake.
2. Ask which of the four parts the request covers: the reason, the compensating control, the owner and the expiry.
3. Check the policy limit for that severity; a request longer than the policy allows goes to the approver named there.
4. Check whether the finding is on the known exploited list; those are not accepted on a long expiry.
5. Write the mitigation file with an approver and an expiry, and confirm the status page shows it as mitigated, not fixed.

</details>
