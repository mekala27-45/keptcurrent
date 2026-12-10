# Scheduled tasks lab

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Six nightly jobs and twelve planted failures, registered as real Windows scheduled tasks from definition files, and a monitor that says which ones are healthy and why the others are not.

| Folder | What |
| --- | --- |
| `definitions/` | the six nightly jobs: export, load, transfer, cleanup, report, sync |
| `failures/` | the twelve planted failures, each a real cause, with what the monitor should say |
| `jobs/` | the job scripts; `jobs/failures/` holds the variants that carry a fault |
| `TaskMonitor/` | the monitor module |
| `tests/` | Pester tests: every failure from its facts, and the lab run on Windows |
| `result-codes.md` | the result codes the monitor knows, with the Microsoft source |

The monitor reads, for every task, the registered definition, the last run time and result, the next run time and the Task Scheduler operational log. Then it checks what the job should have left behind: the file exists, is fresh, is not empty and has at least the expected rows. It reports healthy, failed, silent failure, missed, or running too long, with the most likely cause and the evidence.

| Failure | What goes wrong | What the monitor should say |
| --- | --- | --- |
| F01 | the export swallows its error and exits zero | silent failure: returned zero and wrote no file |
| F02 | the action's start folder does not exist | failed: the start folder does not exist |
| F03 | the script writes to a relative path, no start folder | silent failure: the output landed under System32 |
| F04 | the task runs as an account without the batch logon right | failed: the account lacks the right |
| F05 | the task is disabled | missed: disabled |
| F06 | the trigger time passed and nothing ran it | missed: not run since registered |
| F07 | a long run is started again while it still runs | running too long: the new run was refused (event 322) |
| F08 | the job runs past its one minute limit | failed: stopped at its time limit |
| F09 | the input file arrives after the run | silent failure: input arrived after the run |
| F10 | the output volume is a 16 MB virtual disk | failed: the volume is full |
| F11 | Windows PowerShell with an AllSigned machine policy | failed: the policy refused the unsigned script |
| F12 | the report finds no rows and writes a header only | silent failure: fewer rows than expected |

## Run it

On the GitHub Windows runner: the `tasks` workflow. On your own Windows computer, from an elevated PowerShell 7:

```
./ops/tasks/Start-TaskLab.ps1 -Root C:\kc-lab
Invoke-Pester ./ops/tasks/tests
./ops/tasks/Stop-TaskLab.ps1 -Root C:\kc-lab
```

Start-TaskLab creates a local account with a random password it never shows, attaches a 16 MB virtual disk as K:, and sets the Windows PowerShell machine policy to AllSigned. Stop-TaskLab removes the tasks, the account and the disk, and restores the policy.
