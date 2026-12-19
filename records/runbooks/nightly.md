# The nightly job

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

The `nightly` workflow runs every day at 06:17 UTC. It scans every unit, compares with the night before, fetches the known exploited list, and opens or updates one issue per unit that changed. It never opens a fix. A person starts every fix.

## An issue opened

The issue has the label `nightly` and one marker per unit, so a unit has at most one open issue. A later night adds a comment to it, once per night.

1. Read which of the three changes it is: a new finding, a finding past its grace period, or a finding newly on the known exploited list.
2. A known exploited finding comes first. Its grace is 3 days.
3. For a new finding, check whether the code changed or the rules changed. A new rule pack or a newer advisory database can find old code.
4. Assign the finding to a person and link the issue from the fix pull request. Close the issue when the rescan is clean.
5. If the finding is a false positive or accepted, write a mitigation file in `policy/mitigations` with an approver and an expiry. Then close the issue.

## The job failed

The job fails if any scan did not run. That is on purpose. Open the run log and find the first `FAILED` line, then follow `scans.md`. A night that fails opens no issues and does not replace last night's snapshot, so tomorrow still compares with the last good night.

## A quiet night

No changes means no issues. The log says so in its `--- changes` section. That is the normal result.

## Where it is tested

`tests/nightly` covers the comparison and the issue logic with a fake client. On a pull request the workflow is a dry run and prints the issues it would open. Evidence of a dry run in CI: `evidence/ci/nightly-49011138296/nightly-lines.txt`.
