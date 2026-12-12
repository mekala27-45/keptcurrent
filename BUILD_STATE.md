# Cotiviti | Structure Health: build state

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Updated at the end of every step.

## Where the build is

Phase 1, steps 1 to 9 done or recorded as not done, on 2026-12-10:

1. Scaffold, gates, CI on Linux and Windows.
2. The estate of ten units and the planted inventory.
3. Pinned scanners, the findings store and the scorecard.
4. Policy, statuses, mitigations, the known exploited list and exploit scores.
5. Twelve worked fixes on their own branches, pull requests 1 to 12, all verified. Ajay merged all twelve on 2026-12-10.
6. The Task Scheduler lab and monitor on the Windows runner.
7. The SQL Server lab, three worked tunings measured on three servers, seven left as practice.
8. The practice folder: 15 PowerShell, 10 Python and 12 SQL drills, checks for the 30 Java practice findings, 20 scenario cards, a Windows setup page. Reference answers on the `answers` branch.
9. The results page rendered to `site/index.html`, the ledger and the status note `records/status/2026-12-10.md`. The tag v0.1.0 exists in the session on commit c75b61f, but the session git proxy refused the tag push (HTTP 403); Ajay creates it on that commit.

Not built in Phase 1, by the cut order or by time: CodeQL (built in Phase 2); reference fixes for the practice findings outside the Java units. The practice issues are open (13 to 18). The results page deployed through the pages workflow on 2026-12-10 (run 48655180222).

Phase 2, first slice, on 2026-12-11, in draft pull request 19 (branch `phase-2-slice`):

10. Transfers lab: OpenSSH server with two chrooted accounts, Python and PowerShell clients, ten drills, runbook.
11. Migration of the nightly report to a Linux timer with byte for byte parity and rollback (record M01). The Java and image migrations followed in Phase 2 (records M03 and M02).
12. Assist flow with guardrails on recorded answers. Live calls and the measurement are not built.
18 (part). Clean checkout demo, `scripts/demo.sh`, run by the demo workflow.

Phase 2, stacked on pull request 19, on 2026-12-12, each a draft pull request:

13. The nightly job (pull request 20): scan, compare with last night, one issue per changed unit. Ran as a dry run from the pull request.
7 (late). CodeQL on the three Java units (pull request 21), scored against the planted inventory.
10 (more). The transfers server in a container on the runner (pull request 22).
13 (migration). The audit-export base image move to python 3.11 on Debian 12 (pull request 23).
11 (more). claims-intake to Java 17 and Spring Boot 4 with OpenRewrite, on a copy rebuilt each run (pull request 24, record M03).
15. Six runbooks, the term map to Veracode and the skills map (pull request 25).
14. Owner lab guides, starter data, recorders and a checker for Integration Services, Access, Kafka with PySpark, and Bitbucket, plus `bitbucket-pipelines.yml` (pull request 26). The lab runs are Ajay's, on his own machines.
16. The dashboard page from the manifest, without BoardUI (pull request 27).
17. Reference fixes for the 32 practice code items outside the Java units, proven on the Linux runner: 31 proven, DP-03 unproven because no scanner found it on main (pull request 28). The 14 practice dependencies are upgraded on the answers branch and proven the same way, with every unit still passing its tests. The three practice base images move to supported releases on the answers branch, proven by an end of life check from pinned sources (policy/eol.yaml).
18. A terminal recording of the clean checkout demo in `docs/demo`, made with `script` and turned into asciicast v2 by `scripts/cast.py` (pull request 29). A narrated video stays not built.

## Next

Ajay reviews and merges pull requests 19 to 29 in order. Left: the narrated demo video, live assist calls and the owner lab runs. `docs/not-built.md` lists every open item and what it needs. The answers branch must be kept current with main when Phase 2 changes a practice item.

## Skills and plugins

| Skill | Present in session |
| --- | --- |
| boardui | yes |
| frontend-design | yes |
| ui-ux-pro-max | yes |
| hallmark | yes |
| dataviz | yes |
| archify | yes |
| humanizer | yes |
| engineering plugin | yes (architecture, system-design, testing-strategy, code-review, deploy-checklist, documentation, incident-response, tech-debt, standup, debug) |
| skill-creator | yes |
| pdf, xlsx | yes |
| video-making | yes |

## Environment facts read on the day

- Session machine: Ubuntu 24.04, two cores. JDK 8, 11, 17 and 21, Maven, Gradle, Python 3.12 and 3.9 (through uv), Go 1.24, Node 22, PowerShell 7 and .NET 8 installed from the Ubuntu and Microsoft package feeds.
- Docker client present, no daemon. Containers run on the GitHub Linux runner.
- 2026-12-11 session: Ubuntu 24.04 as root. JDK 8, 11, 17 and 21 and .NET 8 from the Ubuntu archive; PowerShell 7.4.6 as a .NET global tool; OpenSSH server 9.6 from the Ubuntu archive. JDK 8 needs `-XX:-UseBASE64Intrinsics` removed from JAVA_TOOL_OPTIONS. The session cannot download workflow artifacts (blob storage is refused), so CI evidence is the run metadata and the job log lines.
- GitHub release downloads and the API for repositories not attached to the session are refused by the session proxy. Scanners are installed from Go modules, PyPI and Maven Central instead, each with its own checksum check.
