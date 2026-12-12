# Scans

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

The scan job failed, a scanner result looks wrong, or someone asks why a finding is still open.

```
scan/tools/install.sh                                   # build the pinned scanners once
uv run python -m scan.runner [unit ...] --scan-id ID    # scan every unit, or the ones named
uv run python -m scan.ingest ID --snapshot scan/work/snapshot
uv run python -m scan.scorecard ID --out scan/work/scorecard
```

## The job failed

A scan that did not run is a failure, never a pass. The runner stops with `FAILED unit: reason` and the job exits non zero. Read the reason first.

| What it says | Most likely cause | What to do |
| --- | --- | --- |
| is not installed: the scan did not run | the scanner binary is missing | Run `scan/tools/install.sh`. It builds each Go scanner from `scan/tools/go` at the pinned version. |
| ran with no usable database | the grype database did not download or is stale | Check the network to the database host, then `grype db status`. Never scan with an empty database. |
| semgrep pack ... changed upstream | a rule pack no longer matches its pinned checksum | Read what changed upstream. Pin the new checksum in `scan/rules.yaml` only after you know. Record it in DECISIONS.md. |
| no JDK N to compile the unit for SpotBugs | the runner lacks the unit's Java version | Install that JDK. SpotBugs reads compiled classes, so the unit must build first. |
| SpotBugs jars are missing | the SpotBugs tool folder was not prepared | `mvn -C dependency:copy-dependencies` in `scan/tools/spotbugs` |
| wrote no SARIF / does not parse / has no runs | the scanner crashed or wrote somewhere else | Run that one scanner by hand with `--only name` and read its own output. |

## A result looks wrong

| Question | Where to look |
| --- | --- |
| Is it the same finding as last week? | The fingerprint is the rule, the file and a hash of the code around the line. Moving lines keeps it. Changing the code around it makes a new one. `scan/fingerprint.py` |
| Why is a dependency finding here at all? | The path from the direct dependency to the vulnerable one is on the finding. `scan/deppath.py` |
| Two scanners, one problem? | Duplicates merge into one finding that keeps every source. |
| Why this severity? | Every scanner maps to one five level scale. `scan/model.py` |
| Why is it still open? | Status is new, open, fixed, reopened or mitigated. A mitigation past its expiry reopens the finding. `policy/mitigations` |
| Did the scanner miss something planted? | `scan.scorecard` compares sets of planted ids per scanner and weakness class: found, missed, extra. |

## Policy

From `policy/policy.yaml`, an example policy for this lab:

| Severity | Days to fix | Allowed at all? |
| --- | --- | --- |
| very high | 7 | no |
| high | 30 | no |
| medium | 90 | yes |
| low | 180 | yes |
| very low | 365 | yes |

An advisory on the known exploited list gets 3 days whatever its severity. A unit must be scanned at least every 7 days.

## Before you close a finding

Proof before closed: a test that failed before the fix and passes after, and a rescan where the finding is gone. A mitigation is a file with an approver and an expiry, never a comment. See `records/changes` for the twelve worked fixes.
