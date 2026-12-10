# Cotiviti | Structure Health: build state

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Updated at the end of every step.

## Where the build is

Phase 1, steps 1 to 9 done or recorded as not done, on 2026-12-10:

1. Scaffold, gates, CI on Linux and Windows.
2. The estate of ten units and the planted inventory.
3. Pinned scanners, the findings store and the scorecard.
4. Policy, statuses, mitigations, the known exploited list and exploit scores.
5. Twelve worked fixes on their own branches, pull requests 1 to 12, all verified and none merged.
6. The Task Scheduler lab and monitor on the Windows runner.
7. The SQL Server lab, three worked tunings measured on three servers, seven left as practice.
8. The practice folder: 15 PowerShell, 10 Python and 12 SQL drills, checks for the 30 Java practice findings, 20 scenario cards, a Windows setup page. Reference answers on the `answers` branch.
9. The results page rendered to `site/index.html`, the ledger and the status note `records/status/2026-12-10.md`. The tag v0.1.0 exists in the session on commit c75b61f, but the session git proxy refused the tag push (HTTP 403); Ajay creates it on that commit.

Not built in Phase 1, by the cut order or by time: CodeQL; reference fixes for the practice findings outside the Java units; the practice issues, whose texts wait in `practice/ISSUES.md`. The results page is built but not live: GitHub Pages must be set to deploy from GitHub Actions in the repository settings, then the pages workflow run by hand.

## Next

Phase 2 starts at step 10, the transfers lab with ten failure drills and a runbook, in a separate session. Read this file, `DECISIONS.md` and `docs/SPEC.md` sections 10 onwards first. The answers branch must be kept current with main when Phase 2 changes a practice item.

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
- GitHub release downloads and the API for repositories not attached to the session are refused by the session proxy. Scanners are installed from Go modules, PyPI and Maven Central instead, each with its own checksum check.
