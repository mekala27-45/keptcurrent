# Cotiviti | Structure Health: build state

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Updated at the end of every step.

## Where the build is

Phase 1, steps 1 to 4 done: scaffold and gates; the estate with its planted inventory; pinned scanners, parsers, the findings store and the scorecard; policy, statuses, mitigations and priority feeds.

## Next

Step 5: twelve worked fixes, each on its own branch with a pull request, a test that fails before and passes after, a rescan, and a change record. The pull requests wait for Ajay to review and merge.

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
