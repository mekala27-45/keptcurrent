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
- Scanner versions read on the day are newer than the October list in the spec: OSV-Scanner v2.7.1, Grype v0.122.1, Syft v1.57.2. I pinned what was current on 2026-12-10.
- GitHub release downloads are refused in this session, so the Go scanners are built from their Go modules with a tool go.mod each. The go.sum entries are verified against sum.golang.org, which is the published checksum. `go version -m` reads the version back from each binary, and every scan records it.
- OSV-Scanner reads a Maven pom without resolving the Spring Boot parent, so it saw no versions and reported nothing for the Maven units. Each Maven unit now writes a CycloneDX SBOM with the CycloneDX Maven plugin (test scope included), and OSV-Scanner and Grype read the SBOM. Gradle, npm, NuGet and Python units are read from their lockfiles or requirements. The first scan that reported nothing was not trusted.
- Semgrep community packs are fetched from semgrep.dev and pinned by sha256 in `scan/rules.yaml`, not committed, because they carry their own licence. A changed pack fails the scan until it is re-pinned on purpose.
- Findings from different scanners merge when they name the same file, the same weakness class and lines within three of each other; dependency findings merge on package and version. The scorecard accepts a small set of neighbouring classes (for example Bandit files a weak hash under CWE-327), listed in `scan/scorecard.py`.
- The identifier scan skips the email check inside `evidence/sbom/`: those files carry the public mailing list addresses that projects publish in their package metadata. Every other identifier check still runs there.
- Raw SARIF of each recorded scan is kept as a compressed archive under `evidence/scans/`.
- Priority adds three facts to severity: whether any CVE of the finding is on the CISA known exploited list, the highest FIRST exploit prediction score among its CVEs, and whether OSV lists a fixed version. CVEs come from the advisory ids the scanners report and the aliases in each OSV record. The raw answers are kept gzip compressed and locked by digest in `evidence/feeds/feeds.lock.json`; a changed file stops the evaluation.
- A finding on the known exploited list is held to the shorter of its severity grace and three days, and counts against the unit even at medium severity.
- MIT-002 covers only the Minerva advisory on ecdsa. Until the ecdsa upgrade (worked fix D06) removes the other advisory, the finding stays open, by design of the covers rule.
- The identifier scan skips its NPI and phone checks in `evidence/ci/`, where GitHub writes runner names that end in ten digit counters.
- The README lists only the CVEs that are on the known exploited list for each finding, with a count of the rest, because a full CVE list of an old Tomcat is unreadable.
- Worked fixes are pull requests that I, the session, open and never merge. Ajay reviews and merges them. Until then main keeps the planted state, and the ledger marks the fixes as verified in the session.
- Each fix is proved by `fixes/verify.py` in throwaway git worktrees, so the checkout the build works in never changes branch while a job writes to it. Two evidence files were lost earlier when I switched branches under a running job.
- F05 first used an ObjectInputFilter. The test and the unit tests passed, but SpotBugs and Semgrep still reported the readObject call, so the rescan was not clean. I replaced Java serialization with a plain text checkpoint, which the scanners no longer report.
- D04 shows the upgrade that breaks a caller. A plain `mvn compile` after the version bump reported success from stale classes; `mvn clean compile` showed the break. The harness and CI build from clean trees.
- D05 stops at requests 2.32.5 because 2.33 needs Python 3.10. The one advisory left on 2.32.5 waits for the Phase 2 image migration that moves audit-export to a supported Python.
- The snakeyaml 2.7 upgrade (D04) also closes EA-03, the uploaded YAML load, because the 2.x default loader refuses global tags. EA-03 is marked worked and fixed by D04 in the inventory on that branch.
