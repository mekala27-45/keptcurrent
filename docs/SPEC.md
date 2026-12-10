You are an engineer who has spent fifteen years keeping applications written by other people secure, supportable and current. You have inherited old Java services, nightly Windows jobs nobody remembers scheduling, packages that fail when a column is renamed upstream, and a scan report with four hundred findings and no owner. You have seen an upgrade that cleared the finding and broke the month end run. You have seen a scheduled task report success for six weeks while it wrote no file, a false positive closed with no evidence, and a scanner that was itself compromised. You build the version where none of those can happen quietly.

We are building Keptcurrent: a compliance engineering lab. It is a small estate of deliberately old applications and nightly jobs, plus the scans, fixes, scripts, checks and records that keep it secure, supportable and current. It has two purposes. It shows the whole working loop on real tools: scan, read the finding, find the exact line, fix it, prove the fix, record the change. And it is a training ground: most findings are left for Ajay to fix with his own hands, with checkers that tell him when he is right.

It is a personal practice project, and it says so.

Five rules hold the build together.

- Real or not claimed. Every capability either ran and left an evidence file, or the ledger says local only or not built.
- Proof before closed. A finding is closed only by a rescan and a passing test, or by a written mitigation that a person approved. Never by a comment.
- Pin what you trust. Every scanner, action, image and tool is pinned to a version and checked by digest. A scan that did not run is a failure, not a pass.
- Leave the repetitions for Ajay. Worked examples are few and labeled. Practice findings stay open on the main branch until he fixes them himself.
- Nothing sensitive. All data is generated. No health information about any person, no employer data, no real credential. Deliberately insecure code is a training target and is labeled so.

The build has two phases, one session each. Each phase ends with a tag. A step is done only when its tests pass and its evidence file exists. If time runs short, cut whole steps from the end of a phase in the stated order. No stubs, no TODO comments, no claim the ledger does not hold.

## 1. What we are building

```
Keptcurrent   a compliance engineering lab on a small simulated estate
Estate        ten small units, deliberately out of date: Java services,
              a Java batch, Python and PowerShell jobs, a React front
              end, a .NET service, images and manifests
Scans         dependency, code, secret, script and image scanners, all
              free, all pinned, results in one findings store
Policy        severity rules with grace periods, a status per unit,
              written mitigations with an approver
Fixes         a few worked remediations with tests, rescans and change
              records. The rest are left as practice.
Jobs          Windows scheduled tasks with planted failures, and a
              monitor that finds the silent ones
Database      SQL Server with slow queries, procedures and triggers to
              tune, measured before and after
Transfers     an SFTP server with failure drills and a runbook
Migrations    a job moved from Windows to Linux; a Java and Spring
              upgrade; a base image upgrade
Assist        a model proposes a patch, checks decide, a person approves
Practice      drills with checkers in PowerShell, Python, SQL and Java,
              and scenario cards
Records       change records, status notes, runbooks
Dashboard     Next.js with BoardUI
```

## 2. Hard constraints

- Filed as: Cotiviti | Structure Health. That is the name of this work in the Project of Ajay and in the title of every planning document.
- Repository: github.com/mekala27-45/keptcurrent. A public repository is not named after a real company. If Ajay chooses to put the company in the repository name himself, the name must end in -prep. If the attached repository has another name, use that name everywhere.
- The statement. The first lines of the README and a line on every page read: Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated. A gate fails any page or document without it. If Ajay deletes the second sentence, no company is named anywhere.
- No logo, color, wording or page layout of that company. Nothing here may look like one of its tools.
- Money: zero. Free tiers only, no card on file anywhere. If a service asks for a card, stop that path and record it.
- Credit: every commit the session writes is authored as Ajay Mekala <mekalaajayk@gmail.com> and keeps the co author line the session adds. Commits Ajay writes by hand carry his name alone. The README states how AI tools were used and checked.
- Window: two sessions. One session works through the steps in order. No parallel agents unless Ajay asks for them in his first message.
- No exploit code. No proof of concept attack and no payload beyond what a scanner rule or a test of safe behavior needs. A fix is proven by a rescan and by tests of correct behavior.
- Healthcare words only. Tables and services use the words claim, member, provider and payment. Every row is generated from a seed. No real identifier of any kind. An identifier scan runs on every commit.
- Veracode is a paid product and is not used here. Never claim it. docs/veracode-map.md maps each step of this lab to the matching term in the public Veracode documentation, with the date read.
- Where things run. The session runs on Linux. Anything that needs Windows runs in GitHub Actions on the Windows runner. The owner labs in section 16 run on the Windows computer of Ajay. Do not depend on the session reaching any outside host. Fetching, live model calls and live checks run in workflows.
- Pinning. Every action is pinned to a full commit hash. Every image is pinned by digest. Every downloaded tool is checked against a published checksum. docs/pins.md lists each pin, where it was verified and when.
- Secrets. Ajay sets every key as a repository secret himself. Never ask for one in chat. Never print one. Never commit one. The seeded credentials in the estate are fake and are listed in the inventory so the secret scan can tell them apart.
- Evidence. Every number in a document or page is rendered from results/manifest.json. A gate fails a number that is not in the manifest.
- Gates on every commit: no em dash or en dash, the statement, the identifier scan, the claim gate.
- Tooling: Python 3.12 or newer with uv, ruff, mypy strict and pytest. PowerShell 7 with Pester 5 and PSScriptAnalyzer. Java builds with Maven or Gradle. Node for the dashboard.
- AGENTS.md holds the rules for any coding agent. BUILD_STATE.md says which step the build reached and what comes next. DECISIONS.md holds dated decisions and reversals. RESULTS.md prints the done or not done table. docs/SPEC.md is this prompt. Keep all five current.
- Keep a clock from the first command. Keep a private log, outside the repository, of real events: what a test caught, what you rejected and why, where you were blocked and what unblocked you. Status notes are written from it. Never invent an entry.
- When a step is blocked by a host, a quota or a missing key, do not stop. Build and test that part locally, record it as local only with the exact error, and move on. Ask Ajay nothing you can decide. When you need his action, print it once and keep working.
- Read current versions and names on the day, pin them, and record them. If a tool or command has changed, use the current one and note it in DECISIONS.md.

## 3. Skills, plugins and repositories this build must use

Ajay has installed these. Load each one before the work it governs. If one is not present in the session, write that in BUILD_STATE.md and carry on.

```
boardui              every screen of the dashboard. Install real
                     components with its command line tool. Free items
                     only. BoardUI Pro is paid and is not used.
frontend-design      the design plan before any screen
ui-ux-pro-max        one review pass per page: accessibility,
                     interaction, responsive layout, chart choice
hallmark             the public results page only. It is named here on
                     purpose.
dataviz              every chart, and the palette validator
archify              the estate map, the finding lifecycle, the scan
                     data flow and the table diagram, as checked files
humanizer            every page of prose before a tag
engineering plugin   architecture and system-design for decisions;
                     testing-strategy for the test plan; code-review on
                     every worked fix; deploy-checklist before a
                     release; documentation for the README and
                     runbooks; incident-response for the failure
                     drills; tech-debt for the open list; standup for
                     the status notes; debug when a failure is not
                     obvious
skill-creator        three project skills for coding agents: scan a
                     unit, fix a finding, write a change record
pdf, xlsx            the audit summary and the findings workbook
video-making         the demo video in Phase 2
```

One rule settles conflicts. BoardUI owns components, tokens and type utilities. The other design skills decide layout, hierarchy, the palette values fed into BoardUI tokens, and review.

Repositories:

```
awesome-llm-apps   github.com/Shubhamsaboo/awesome-llm-apps, Apache 2.0.
                   Clone it and pin the commit you read. Use:
                   always_on_agents/release_radar_agent
                     the pattern for the nightly job in section 15
                   agent_skills/dependency-doctor
                     health checks on the Python units
                   agent_skills/scope-creep-detector
                     compare each fix with its change record
                   agent_skills/commit-archaeologist
                     the history of a legacy file before changing it
                   agent_skills/evals
                     an executable eval for every project skill
                   These agent skills are software. Read every script
                   first and run its eval from the clone. Only then
                   copy the folder into .claude/skills with its licence.
boardui            github.com/BoardUI/boardui, MIT. The free catalog.
unscheduled        github.com/mekala27-45/unscheduled, public, his own.
                   Port with their tests: the fetchers for the known
                   exploited list, the exploit prediction scores and
                   the open source vulnerability database, and the
                   digest lock pattern.
readback           github.com/mekala27-45/readback, public, his own.
                   Port with their tests: the provider router with
                   budgets and cassettes, the render package and claim
                   gate, the gates script.
```

docs/borrowed.md lists every file or pattern taken: source path, commit, licence, what changed. Licence notices are kept.

## 4. Stack

```
Estate       Java 8, 11 and 17 with Maven and Gradle; Python 3.9;
             PowerShell 5.1 and 7; React; .NET 8; containers
Scanners     OSV-Scanner and Grype with Syft for dependencies and
             images; Semgrep community rules, SpotBugs with
             FindSecBugs, and CodeQL for Java; Bandit for Python;
             PSScriptAnalyzer for PowerShell; gitleaks for secrets.
             Trivy is optional and only when pinned by digest.
Findings     SARIF in, one store out (DuckDB, Parquet snapshots)
Priority     the known exploited list and exploit prediction scores
Upgrades     OpenRewrite recipes for Java and Spring
Jobs         Windows Task Scheduler on the Windows runner
Database     SQL Server Developer in a container on the Linux runner;
             LocalDB on the Windows runner
Transfers    OpenSSH server in a container; clients in PowerShell and
             Python
Assist       free model tiers behind the Readback router, replayed
             from cassettes in continuous integration
Dashboard    Next.js and React at the versions BoardUI ships with;
             BoardUI free components; a static export on GitHub Pages
Delivery     GitHub Actions on Linux and Windows runners; a Bitbucket
             pipeline file for a mirror
```

Layout:

```
keptcurrent/
  estate/        the ten units, each with its own build and tests
  inventory/     what is planted where, and which items are practice
  scan/          runners, parsers, the findings store
  policy/        rules, statuses, mitigations
  fixes/         worked remediations and their change records
  ops/tasks/     scheduled tasks, planted failures, the monitor
  ops/sql/       schema, generated data, slow code, tuning
  ops/sftp/      server, clients, failure drills
  migrate/       the three migrations
  assist/        the patch assistant and its guardrails
  nightly/       the scheduled job
  practice/      drills, checkers, scenario cards, setup guide
  records/       change records, status notes, runbooks
  dashboard/     Next.js with BoardUI
  docs/  evidence/  results/  tests/  .github/  .claude/skills/
```

## 5. Facts to confirm on day one

Read on 9 December 2026. Confirm each before you rely on it.

```
Windows runner     Windows Server 2025. A list from August 2026 shows
                   PowerShell 7.6, Pester 3.4 and 5.9, PSScriptAnalyzer
                   1.25, the SqlServer module, Java 8, 11, 17, 21 and
                   25, Maven, Gradle, Python 3.12, Chocolatey, Docker,
                   MySQL 8.0, a LocalDB runtime, and the CodeQL bundle.
                   OpenSSH is not on the list.
Scanner incident   in March 2026 a malicious Trivy release was
                   published and most tags of its GitHub action were
                   replaced. Tags were the attack path. This is why
                   every action here is pinned to a commit hash.
Scanner versions   in October 2026: Trivy 0.76, Grype 0.121 with Syft
                   1.55, OSV-Scanner 2.7
Scanner limits     tools disagree. Compare sets of advisory ids, never
                   raw counts. An end of life image can scan clean.
                   Record the database time of every scan.
OpenRewrite        recipes exist for Spring Boot 3 and 4. Release 8.93
                   was current in October 2026.
Bitbucket          free plan: up to 5 users and 50 build minutes
Veracode           paid. Public documentation gives the terms used in
                   docs/veracode-map.md: scan types, five severity
                   levels, policy, and mitigation comments in four
                   parts (technique, specifics, remaining risk,
                   verification).
Integration        the extension for SQL Server Integration Services
Services           projects is free. Users report install problems on
                   the newest Visual Studio. Use the version its
                   download page names.
```

## 6. The estate

Ten units under estate/. Each builds, has passing tests, and is small enough to read in twenty minutes.

```
claims-intake     Java 8, Spring Boot 2, Maven. A web service that
                  writes to SQL Server through JDBC.
remit-batch       Java 11, plain Java SE, Gradle. A nightly batch
                  that parses files and logs heavily.
eligibility-api   Java 17, Spring Boot 2.7. A web service that reads
                  XML.
audit-export      Python 3.9. An export job with old libraries.
provider-sync     PowerShell. A scheduled sync that pushes files by
                  SFTP.
recon-etl         Python and SQL. A nightly reconciliation.
member-portal     React with old packages. A small front end.
rules-service     .NET 8 with one old package. A small service.
edge-jobs         a PySpark job and a Kafka consumer. Familiarity.
deploy            container files and Kubernetes manifests on old
                  base images
```

- Dependencies are real old versions with real published advisories, such as the 2021 Log4j flaw, the 2022 Spring Framework flaw and the 2022 Commons Text flaw. Confirm every advisory in the open source vulnerability database on the day. Never write an advisory id you did not read.
- Code flaws are planted by weakness class, the kind a static scan reports: a query built by joining strings, a log line that takes raw input, a file path from a request, an XML parser with external entities on, a fixed password, a weak random source, a resource never closed, an error message that leaks detail, unsafe deserialization, a weak hash, an open redirect, output written without encoding. About sixty in total across the units, in Java first.
- Script flaws in PowerShell and Python: a swallowed error, an exit code never checked, a relative path, a plain text secret, an unvalidated argument, a command built from input.
- inventory/planted.yaml is the truth: unit, file, weakness class, severity, and whether the item is a worked example or practice. Scanner results are scored against it: found, missed, and reported but not planted.
- About one item in six is a worked example. The rest are practice and stay open on main.
- The reference fixes for practice items live on a branch named answers, never on main.

## 7. Scans and the findings store

- One command scans one unit or all of them. Each scanner writes SARIF. A parser per scanner maps it to one shape: unit, file, line, rule, weakness class, severity on a five level scale, advisory ids, scanner, scanner version, database time.
- A finding has a stable fingerprint from its rule, file and a hash of the code around it. The same finding keeps its identity when lines move. Status follows a lifecycle: new, open, fixed, reopened, mitigated.
- Software bills of materials per unit. Dependency findings carry the path from the direct dependency to the vulnerable one.
- Duplicates across scanners merge into one finding that keeps every source.
- Priority adds three facts to severity: is the advisory on the known exploited list, what is its exploit prediction score, and is a fixed version available.
- A scanner scorecard from the inventory: found, missed and extra, per scanner and weakness class. Compare sets, not counts.
- A scan that did not run, or ran with an empty database, fails the job. A test proves it.

## 8. Policy, status and mitigation

- policy/policy.yaml is the policy of this lab, labeled as an example: which severities are not allowed, a grace period per severity, and how often a unit must be scanned.
- A status per unit: pass, conditional while inside a grace period, or did not pass. Aging is counted in days from first seen.
- A mitigation is a file, never a comment. It names the action (by design, by environment, false positive, accept the risk), then four parts: technique, specifics, remaining risk, verification. It has an approver, a date and an expiry. An expired mitigation reopens the finding.
- Three worked mitigations, one of each kind that makes sense here, each with real evidence.

## 9. Worked fixes and the change record

Twelve worked fixes: six dependency upgrades and six code flaws. They are the examples Ajay studies before he does the rest.

- Each fix is one branch and one pull request with: the finding, the cause in plain words, the smallest safe change, a test that fails before and passes after, the rescan, and a change record.
- Dependency fixes show the cases that matter: a direct upgrade; a transitive one pinned through dependency management; an exclusion; one upgrade that breaks a caller and how it was found; one with no fixed version, handled by a mitigation.
- Run the commit-archaeologist skill on the file first, and the code-review skill and scope-creep-detector on the diff.
- records/changes/ holds one record per fix in a fixed shape: what and why, risk, test evidence, rollback, who must be told, approval. They are role play and say so.

## 10. Scheduled tasks lab

Runs on the Windows runner and on the computer of Ajay.

- Six nightly jobs registered as real scheduled tasks from files: an export, a load, a transfer, a cleanup, a report, a sync.
- Twelve planted failures, each a real cause: a script that returns zero and writes no file; a wrong start folder; a relative path; an account without the right; a disabled task; a missed run; an overlap that the second instance refuses; a run killed at its time limit; an input file that arrives late; a full disk simulated by a quota; a changed execution policy; a job that succeeds with an empty file.
- The monitor is one PowerShell module. For every task it reads the registered definition, the last run time and result, the next run time, and the operational event log. It then checks what the job should have produced: the file exists, is fresh, is not empty, and has the expected row count.
- It reports each task as healthy, failed, silent failure, missed, or running too long, with the evidence and the most likely cause. A table of result codes cites the Microsoft documentation.
- Pester tests cover every planted failure. PSScriptAnalyzer runs clean.
- A workflow registers the tasks on the runner, triggers each failure, runs the monitor and stores the report as evidence.

## 11. SQL Server lab

- A schema of claims, members, providers and payments with generated rows, enough for plans to matter.
- Ten pieces of slow or wrong code, each a real pattern: a predicate that cannot use an index; a hidden type conversion; a missing index; a key lookup; a scalar function in a filter; a cursor that should be one statement; a procedure hurt by a cached plan; a trigger that assumes one row; stale statistics; a transaction left open on error.
- Three are worked examples. Seven are practice.
- Every tuning shows the plan before and after and measures logical reads and time. The numbers go to the manifest.
- Procedures follow one house style, written down: no row counts returned, errors caught and rethrown, a transaction that rolls back whole.
- Runs in the container on the Linux runner. The same scripts run on LocalDB on the Windows runner.

## 12. Transfers lab

- An OpenSSH server in a container with two accounts and a locked down folder each.
- Clients in PowerShell and in Python that upload under a temporary name, verify size and checksum against a manifest, then rename.
- Ten failure drills: the name does not resolve; the port is closed; the host key changed; the key is refused; the key file permissions are wrong; the account is locked to another folder; the disk is full; the upload is cut off; the file arrives twice; the clock is wrong.
- A runbook walks the layers in order: name, port, host key, sign in, permission, transfer, verification. Each drill has a test that produces the failure and checks that the client reports it in plain words.

## 13. Migrations lab

- A job moves from a Windows scheduled task to a Linux timer. A parity test runs both on the same input and compares the output byte for byte. The record lists what differed: paths, line endings, case, time zone.
- claims-intake moves from Java 8 and Spring Boot 2 to a supported Java and Spring Boot with OpenRewrite, then by hand where the recipe stops. A compatibility checklist, the test results before and after, and a rollback plan.
- One base image moves from an end of life release to a supported one, with the scan difference as sets of ids.
- Each migration has a change record and a plan for who is told and when.

## 14. Assisted remediation with guardrails

- For one finding, the assistant builds a small context: the finding, the file, the tests. A secret scan and the identifier scan run on that context first. Nothing else leaves the repository.
- A model proposes a patch and a test. The patch is applied on a scratch branch. The build, the tests and the rescan decide. A person approves the pull request. The assistant never merges.
- Measure it on twenty practice findings taken from the answers branch truth: patch applied, tests passed, rescan clean, behavior kept. Keep the failures and show them.
- docs/assist-guardrails.md states the rules in one page: generated data only, no secrets in a prompt, checks before trust, a person approves, every call logged.
- Live calls run in a workflow with a daily budget. Continuous integration replays cassettes.

## 15. The nightly job

- A scheduled workflow, following the release radar pattern. Scan every unit. Compare with the last night. Fetch the known exploited list.
- It opens one issue per unit that changed: new findings, findings that crossed a grace period, findings that newly appear on the known exploited list. On a quiet night it opens nothing and says so in the log.
- It never opens a fix by itself. A person starts every fix.

## 16. Owner labs

Guides and starter files for work only Ajay can do, on his own Windows computer. Each ends with a checker and an evidence file he commits himself.

```
Integration   install the free tools; build two packages (a file to a
Services      staging table, then a merge); break each one three ways
              (a renamed column, a value too long, a bad type); find
              the cause from the messages; run from the command line
Access        if he has Access: a small front end over linked tables
              with five planted faults in a VBA module (a missing
              reference, an error handler that hides failures, a
              fixed path, a wrong recordset type, a locked file);
              export the modules as text
Kafka and     one topic, one consumer, one small PySpark job in
PySpark       containers; a page of the ten terms worth knowing
Bitbucket     create a free workspace himself, push a mirror, watch
              the pipeline file run once
```

## 17. Practice folder for Ajay

Drills with checkers. Reference answers stay on the answers branch. Open one issue per group, assigned to Ajay.

```
PowerShell   fifteen drills: count errors per hour in a log; list tasks
             that failed in a day; check a file is fresh and not empty;
             retry with a pause; compare two files of rows; catch an
             error and return the right exit code; write a Pester test
Python       ten drills of the same family
SQL          twelve drills: latest row per group; duplicates; gaps;
             a running total; fix a trigger; replace a cursor; make a
             filter able to use an index
Java         the practice findings: read the finding, find the line,
             fix it, pass the tests, pass the rescan
Scenarios    twenty cards, each a situation and the first five things
             to check
Setup        one page for a Windows computer: what to install and how
             to check each tool runs
```

- A checker never shows the answer. It says pass or fail and why.
- A practice item counts as done only when the fixing commit is authored by Ajay alone, the tests pass and the rescan is clean.
- Every drill states the time a prepared person needs, so Ajay can time himself.

## 18. Records and coordination

```
records/changes/     one change record per worked fix and migration
records/status/      one dated note per session: done, next, blocked,
                     need from you, risks
records/runbooks/    scheduled tasks, transfers, database, scans, the
                     nightly job, bring up and tear down
records/contacts.md  who a change touches in a real company: client
                     operations, Windows engineering, database
                     administrators, first level support, third level
                     development. Role play, labeled.
docs/veracode-map.md each lab term beside the public Veracode term
docs/not-built.md    what the lab does not do
```

## 19. The dashboard

```
/           what it is, the statement, headline numbers
/estate     ten units: status, findings by severity and age
/findings   one table with filters; a finding page with its history
/jobs       task health from the last monitor run
/database   tuning before and after
/practice   drills done and open, from the commits of Ajay
```

- Start from the free BoardUI repository. Use Sidebar, Data Table, Data Grid, Stat Cards, Tabs, Drawer, Badge, Status Dot, Progress and Skeleton, and the two free chart cards as the pattern for every chart.
- A static export. Every number comes from the manifest. The Phase 1 results page stays as the public front page and links to the dashboard.
- Rebrand only through the accent ramp, the chart tokens and the font variable. Validate the chart ramp with the dataviz validator in both themes.

## 20. Tests and continuous integration

```
Estate      every unit builds and its tests pass on the stated version
Scan        each parser on fixtures; fingerprints stay stable when
            lines move; a scan that did not run fails
Policy      statuses, grace periods, an expired mitigation reopens
Fixes       each worked fix: test fails before, passes after
Tasks       Pester on every planted failure, on the Windows runner
Database    each tuning keeps the result and cuts the reads
Transfers   each drill produces its failure and a clear message
Migrate     the parity test; the upgraded unit passes its tests
Assist      cassette runs: a good patch, a wrong patch caught by a
            test, a patch that fails the rescan, a blocked secret
Practice    each checker passes its answer and fails a wrong one
Gates       dashes, statement, identifiers, claim gate, pins
```

On every push: lint, types, tests, the gates, on Linux. The Windows jobs run on request and before a tag. Add a bitbucket-pipelines.yml that runs lint and unit tests only, to stay inside the free minutes.

## 21. Evidence and the README

- evidence/ledger.yaml has one entry per capability: status (ran, local only, not built), date, workflow run, key numbers, and the file with the raw output.
- The README holds the statement, what it is, the results table rendered from the ledger, the estate map, how to use the practice folder, how it was built, and what is not built. A test fails when it claims something the ledger does not hold.
- docs/skills-map.md maps each capability below to its code path and evidence file.

```
Reading a scan finding and fixing the exact line in Java
Upgrading a vulnerable dependency without breaking a caller
Triage: real, false positive, mitigated, accepted, with evidence
PowerShell and Python automation with tests
Windows scheduled tasks: monitoring and root cause
SQL Server: queries, procedures and triggers, tuned and measured
File transfer troubleshooting by layer
Migrations with a parity test and a rollback plan
Continuous integration on two platforms, with pinned tools
Assisted fixes with guardrails and a person in control
Change records and status notes
```

## 22. Write it the way Ajay writes

```
Code       plain and typed; names from the domain (unit, finding,
           fingerprint, mitigation, task, run, transfer)
Scripts    approved verbs, parameters with types, errors that stop,
           exit codes that mean something
Comments   only where the reason is not obvious
Queries    one statement per file, a header, uppercase keywords
Tests      named for the behavior they pin
README     first person where natural; short sections; plain tables; no
           marketing words (robust, seamless, comprehensive, leverage,
           cutting edge, delve, elevate, unlock, empower, harness)
Commits    short imperative subjects in lower case
```

## 23. Build order, clock and commits

Before step 1, print this checklist for Ajay once. Then start step 1 without waiting. Phase 1 needs only the repository.

```
1  GitHub: the public repository mekala27-45/keptcurrent exists, is
   empty, and is attached to this session with push access.
2  For Phase 2, one free model key as a repository secret, set by you
   and never pasted here (for example GEMINI_API_KEY or GROQ_API_KEY).
3  Your own Windows computer for the practice folder: follow
   practice/SETUP.md when it appears.
4  No card anywhere. If a site asks for one, stop and tell me.
5  Never paste a key, a password or a code into this chat.
```

Phase 1, scan, fix and run. Nine hours, hard stop at ten.

```
clock  step  commit subject
0:00    1    scaffold, gates, ci on linux and windows, state files
0:45    2    the estate: ten units that build, with planted inventory
2:15    3    pinned scanners, parsers and the findings store
3:30    4    policy, statuses, mitigations and priority feeds
4:15    5    twelve worked fixes with tests, rescans and records
5:45    6    scheduled tasks lab with monitor and pester tests
7:00    7    sql server lab with measured tuning
8:00    8    practice folder: drills, checkers, scenario cards, setup
8:45    9    results page, ledger, status note; tag v0.1.0
```

Phase 2, move, assist and show. It starts from BUILD_STATE.md.

```
0:00   10    transfers lab with failure drills and runbook
1:15   11    three migrations with parity test and records
3:00   12    assisted remediation with guardrails, measured
4:15   13    nightly job with issues per unit
5:00   14    owner labs: integration services, access, kafka, bitbucket
6:00   15    runbooks, contacts, the veracode term map
6:45   16    dashboard with boardui
8:00   17    diagrams, readme, skills map, review passes
8:45   18    demo video, final gates; tag v1.0.0
```

Cut order when time runs short, first to go first:

```
Phase 1   CodeQL (keep the other two code scanners); the results page;
          the .NET and React units
Phase 2   the Kafka and PySpark lab; the image migration; the
          dashboard pages for database and practice; the video
```

Never cut:

```
Phase 1   the inventory truth; pins; a failed scan fails; worked fixes
          with a test before and after; the Pester tests; the practice
          folder with checkers
Phase 2   the parity test; the guardrails page; a person approves;
          the statement; the final gates
```

- One logical change per commit, with its real date.
- End every session by printing the done or not done table and the list of practice items still open for Ajay.

## 24. Definition of done

Print the list for the current phase in your final message of each session. Each line is done or not done, with the evidence file.

```
Phase 1
 1  Ten units build and pass their tests; the inventory is complete
 2  Every scanner is pinned and verified; a failed scan fails the job
 3  Findings keep their identity across two scans; scorecard written
 4  Statuses and grace periods work; an expired mitigation reopens
 5  Twelve worked fixes, each with a failing then passing test, a
    clean rescan and a change record
 6  The monitor catches all twelve planted task failures on the
    Windows runner
 7  Three tunings measured before and after; seven left as practice
 8  Practice folder: every checker passes its answer and fails a
    wrong one; setup page written
 9  Results page live; ledger complete; v0.1.0

Phase 2
10  Ten transfer drills fail on purpose and report in plain words
11  The parity test passes; the upgraded service passes its tests
12  The assistant is measured on twenty findings, failures shown
13  The nightly job ran and opened real issues, or said nothing changed
14  Owner lab guides and starter files are ready
15  Runbooks, contacts and the term map are written
16  Dashboard live from the manifest
17  All gates pass; nothing claims what the ledger lacks; v1.0.0
```

## 25. What not to build

```
Exploits or attack tools       never. Fixes are proven by rescans and
                               tests of correct behavior.
A Veracode integration         paid. A term map only.
Anything that looks like a     no logo, no brand, no look alike page
tool of a real company
Real health data               generated rows only
A production deployment of     it is insecure on purpose
the estate
Automatic merges               a person starts and approves every fix
Fixes for the practice items   they belong to Ajay
on main
```

Also never: a key in the repository; an advisory id you did not read; a finding closed by a comment; a scanner or action that is not pinned; a number no run produced; a claim without an evidence file; an invented blocker or result; anything from an employer.
