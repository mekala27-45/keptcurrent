# Contacts

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Role play. These are the roles a change to the estate would touch in a real company, written so each change record can say who hears about it and when. No person, team or company here is real.

| Role | What they own | When a change record names them |
| --- | --- | --- |
| Client operations | the partner files, the schedules partners depend on, what a partner is told | a change alters a file, a transfer, a schedule or anything a partner sees |
| Windows engineering | the servers, Task Scheduler, service accounts, PowerShell policy, patching windows | a change touches a scheduled task, an account right, a server setting or needs a restart |
| Database administrators | SQL Server instances, indexes, statistics, maintenance jobs, restores | a change adds an index, alters a table, a trigger or a job, or changes how a query reads |
| First level support | the help desk queue and the first answer to a user | a change alters what a user sees or how a failure is reported |
| Third level development | the code of each unit, its tests, its dependencies | a change touches the code, a dependency or a build file |

How a change record uses this page: it names the roles above that the change touches, says what each needs to do or know, and when. A fix that only changes a dependency inside one unit usually names third level development alone; a fix that changes a scheduled job names Windows engineering and client operations as well.
