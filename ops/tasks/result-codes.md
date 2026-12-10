# Task Scheduler result codes the monitor knows

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Source: Microsoft Learn, "Task Scheduler Error and Success Constants", learn.microsoft.com/en-us/windows/win32/taskschd/task-scheduler-error-and-success-constants, read 2026-12-10. Descriptions are in my words. The last four rows are Win32 and script exit codes, not Task Scheduler constants.

| Code | Constant | What it means for a nightly job |
| --- | --- | --- |
| 0x0 | (success) | The action exited zero. It says nothing about whether the job did its work. |
| 0x41300 | SCHED_S_TASK_READY | Ready for its next run. |
| 0x41301 | SCHED_S_TASK_RUNNING | Running now. |
| 0x41302 | SCHED_S_TASK_DISABLED | Disabled, so it will not run at its scheduled times. |
| 0x41303 | SCHED_S_TASK_HAS_NOT_RUN | Never ran since it was registered. |
| 0x41306 | SCHED_S_TASK_TERMINATED | The last run was ended before it finished, for example at its time limit. |
| 0x41325 | SCHED_S_TASK_QUEUED | Asked to run, not started yet. |
| 0x8004131F | SCHED_E_ALREADY_RUNNING | Refused because an instance is already running. |
| 0x80041324 | SCHED_E_TASK_ATTEMPTED | The service tried, but a condition in the definition stopped the run. |
| 0x80041326 | SCHED_E_TASK_DISABLED | The task is disabled. |
| 0x80070005 | E_ACCESSDENIED (Win32 5) | The account lacks a right the action needs. |
| 0x8007010B | ERROR_DIRECTORY (Win32 267) | The start folder in the action does not exist. |
| 0x1 | script exit 1 | The script failed. With Windows PowerShell and a signing policy, often the policy refused it. |
| 0x70 | script exit 112 | The job's own code for a full disk (Win32 ERROR_DISK_FULL is 112). |
