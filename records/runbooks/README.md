# Runbooks

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

One page per lab that can break at night. Each one starts from the alert, walks the checks in order and stops at the first one that fails. The order matters: a later check only means something once the earlier ones pass.

| Runbook | When to open it |
| --- | --- |
| [scheduled-tasks.md](scheduled-tasks.md) | A nightly job did not run, failed, or ran and left nothing useful |
| [transfers.md](transfers.md) | A partner file did not arrive, or our send failed |
| [database.md](database.md) | A query or procedure is slow, wrong, or holds locks |
| [scans.md](scans.md) | The scan job failed, or a scanner result looks wrong |
| [nightly.md](nightly.md) | The nightly job opened an issue, or failed |
| [bring-up-tear-down.md](bring-up-tear-down.md) | Set the whole lab up on a new machine, or take it down |

Who to tell for each kind of change is in `records/contacts.md`. That page is role play and says so.
