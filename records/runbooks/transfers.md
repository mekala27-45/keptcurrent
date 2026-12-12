# Transfers

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

The transfers runbook lives beside the lab, in `ops/transfers/RUNBOOK.md`, because the client prints the layer that failed and the runbook is ordered by the same layers. This page is here so every runbook is in one folder.

The short version, in order: key file and clock, name, port, host key, sign in, permission, transfer, verification. Stop at the first layer that fails. Never accept a changed host key to get a file through.
