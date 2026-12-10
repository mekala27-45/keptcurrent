# Cotiviti | Structure Health: decisions

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Dated decisions and reversals. Newest last.

## 2026-12-10

- The repository did not exist when the session started. I created `mekala27-45/keptcurrent` as a public, empty repository from Ajay signed in browser, as his request allowed, and attached it with push access.
- Python code lives in top level packages (`core`, `scan`, `policy`, and later ones) in one uv project, so the folders match the layout in the spec and every package is checked by mypy strict.
- Licence: MIT for code written here. Borrowed files keep their own licence (`docs/borrowed.md`).
- The claim gate covers every document rendered from `docs/templates`: README, RESULTS and the status notes. Those are the only documents that state results. Runbooks and guides state ports, versions and steps, not results, and are not rendered.
- The statement gate covers every Markdown and HTML file outside `.claude/`, `.github/` and test fixtures. Skills keep their own front matter.
- The company gate allows a company name only inside the statement, in the filed-as title line of a planning document, and in `docs/SPEC.md` (the prompt itself). If the statement loses its second sentence, every one of those is refused too.
- The identifier tests build their sample identifiers from parts, so the scan of the test file itself stays clean without an exemption.
- Commit messages carry `Co-Authored-By: Claude <noreply@anthropic.com>` as the session co author line.
- Actions are pinned to the v4 and v5 lines that were current on the day. Newer major lines exist for some; moving to them is a separate change with its own test run.
- The Windows runner read on 2026-12-10 (run 48463257703): Windows Server 2025 Datacenter, PowerShell 7.6.10, Pester 5.9.0, PSScriptAnalyzer 1.25.0, and an sshd service present. The spec facts list said OpenSSH was not on the runner list; the service exists on the image. The transfers lab still runs its own server in a container on Linux.
- Practice checks live beside each unit, tagged or marked practice, and are excluded from the default test run. On main every one must fail; the estate workflow fails if any practice check passes on main, because a check that passes before the fix proves nothing.
- Worked items keep their failing check on main until their fix lands in step 5. The fix moves the check into the unit tests.
- The official openjdk Docker images are gone, so claims-intake uses the eclipse-temurin 8 JRE base. It is the only base image that is old but still patched; the other four are past end of life.
- Images built from this repository are named keptcurrent/<unit> and are never pushed, so the pin gate does not ask for their digest. Every third party image is pinned.
- Dependency items whose version comes from a Spring Boot parent say so in their path, and the inventory test checks a literal version only for items declared with a version.
- The estate Python units use Python 3.9 through uv. The Ubuntu archive no longer carries 3.9.
