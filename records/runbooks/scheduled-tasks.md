# Scheduled tasks

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

A nightly job did not run, failed, or ran and left nothing useful. The monitor in `ops/tasks/TaskMonitor` makes the same walk for every task and prints the status, the most likely cause and the evidence. Run it first and start where it points:

```
Import-Module ./ops/tasks/TaskMonitor/TaskMonitor.psm1
Invoke-TaskMonitor -DefinitionPath ./ops/tasks/definitions/*.psd1 -Root C:\kc-lab -ReportPath C:\kc-lab\report.json
```

## The walk

Stop at the first check that fails.

| Order | Check | By hand | What it means when it fails |
| --- | --- | --- | --- |
| 1 | Is a run still going? | `Get-ScheduledTask -TaskName X \| Select State`, then event 322 in the log | Running too long. A second start was refused. Find out why the first run hangs before you end it. |
| 2 | Is the task enabled? | `State` is `Disabled` | Missed. Someone turned it off. Ask why before you turn it on again. |
| 3 | Could the account log on? | Events 101 and 104 in Microsoft-Windows-TaskScheduler/Operational | Failed. The account most likely lacks the log on as a batch job right. |
| 4 | Did it run at all? | `Get-ScheduledTaskInfo X`: `LastRunTime`, result 0x41303 | Missed. A run missed while the machine was off is not made up unless the task says so. |
| 5 | Was it stopped at its limit? | result 0x41306, event 111 | Failed. Raise the limit only once you know why it got slower. |
| 6 | What did the action return? | `LastTaskResult` against `ops/tasks/result-codes.md` | Failed. 0x8007010B is a start folder that does not exist. 0x80070005 is a right the account lacks. 0x1 under Windows PowerShell with AllSigned is the signing policy. |
| 7 | Is the output there? | the path in the definition | Silent failure. Look for the file under C:\Windows\System32 (a relative path), compare the input time with the run time (late input), or read the script for a swallowed error. |
| 8 | Is the output complete? | size and row count against `Output.MinRows` | Silent failure. A header with no rows exits zero. |
| 9 | Is the output fresh? | file time against `Output.MaxAgeHours` | Missed. Yesterday's file is still there and today's run did not replace it. |

A result of 0x0 only says the action exited zero. It never says the job did its work. That is why checks 7 to 9 exist.

## Before you rerun

- Read the event log for the run first. A rerun replaces the evidence.
- Check what the job writes downstream. A load or a transfer that runs twice can double rows or send a file twice.
- Rerun with `Start-ScheduledTask -TaskPath \Keptcurrent\ -TaskName X`, never by starting the script by hand as yourself. Your account is not the task account, so a manual run can pass where the task fails.

## Where it is tested

The twelve planted failures are in `ops/tasks/failures`. `ops/tasks/tests/TaskMonitor.Tests.ps1` checks that the monitor names each one, and the `tasks` workflow registers them on the Windows runner. Evidence: `evidence/ci/tasks-48476493048`.
