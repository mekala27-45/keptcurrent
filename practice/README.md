# Practice

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Drills with checkers, the Java practice findings from the estate, twenty scenario cards and a setup page. Reference answers live on the `answers` branch, never on main. Work on main, or on a branch of your own.

## How a checker works

```
uv run python practice/check.py --list      every item
uv run python practice/check.py PS01        check your answer
```

A checker says PASS or FAIL and why. It never prints an answer or an expected value. CANNOT RUN means a tool or the database is missing; [SETUP.md](SETUP.md) says what to install on Windows.

Each drill states the time a prepared person needs. Time yourself.

## Drills

| Drill | Task | Minutes |
| --- | --- | --- |
| [PS01](powershell/PS01-errors-per-hour/README.md) | Count errors per hour in a log | 15 |
| [PS02](powershell/PS02-failed-tasks-in-a-day/README.md) | List tasks that failed in a day | 15 |
| [PS03](powershell/PS03-fresh-and-not-empty/README.md) | Check a file is fresh and not empty | 10 |
| [PS04](powershell/PS04-retry-with-a-pause/README.md) | Retry with a pause | 15 |
| [PS05](powershell/PS05-compare-row-files/README.md) | Compare two files of rows | 20 |
| [PS06](powershell/PS06-exit-codes/README.md) | Catch an error and return the right exit code | 15 |
| [PS07](powershell/PS07-write-a-pester-test/README.md) | Write a Pester test | 20 |
| [PS08](powershell/PS08-sum-per-group/README.md) | Parse a CSV and sum per group | 10 |
| [PS09](powershell/PS09-newest-file/README.md) | Find the newest file matching a pattern | 10 |
| [PS10](powershell/PS10-validate-a-parameter/README.md) | Validate a parameter | 10 |
| [PS11](powershell/PS11-read-a-task-export/README.md) | Read a scheduled task export | 15 |
| [PS12](powershell/PS12-log-lines-since/README.md) | Read log lines since a time | 10 |
| [PS13](powershell/PS13-rotate-logs/README.md) | Rotate logs and keep the newest | 15 |
| [PS14](powershell/PS14-safe-batch-file/README.md) | Build an SFTP batch file safely | 10 |
| [PS15](powershell/PS15-event-summary/README.md) | Summarise task events | 15 |
| [PY01](python/PY01-errors-per-hour/README.md) | Count errors per hour in a log | 15 |
| [PY02](python/PY02-failed-tasks-in-a-day/README.md) | List tasks that failed in a day | 15 |
| [PY03](python/PY03-fresh-and-not-empty/README.md) | Check a file is fresh and not empty | 10 |
| [PY04](python/PY04-retry-with-a-pause/README.md) | Retry with a pause | 15 |
| [PY05](python/PY05-compare-row-files/README.md) | Compare two files of rows | 20 |
| [PY06](python/PY06-exit-codes/README.md) | Catch an error and return the right exit code | 15 |
| [PY07](python/PY07-write-a-pytest-test/README.md) | Write a pytest test | 20 |
| [PY08](python/PY08-sum-per-group/README.md) | Parse a CSV and sum per group | 10 |
| [PY09](python/PY09-newest-file/README.md) | Find the newest file matching a pattern | 10 |
| [PY10](python/PY10-validate-an-argument/README.md) | Validate an argument | 10 |
| [SQL01](sql/SQL01-latest-per-group/README.md) | Latest row per group | 15 |
| [SQL02](sql/SQL02-duplicates/README.md) | Find duplicates | 10 |
| [SQL03](sql/SQL03-gaps/README.md) | Find gaps in a sequence | 15 |
| [SQL04](sql/SQL04-running-total/README.md) | A running total | 10 |
| [SQL05](sql/SQL05-fix-a-trigger/README.md) | Fix a trigger | 20 |
| [SQL06](sql/SQL06-replace-a-cursor/README.md) | Replace a cursor | 20 |
| [SQL07](sql/SQL07-use-the-index/README.md) | Make a filter able to use an index | 15 |
| [SQL08](sql/SQL08-top-n-per-group/README.md) | Top N per group | 15 |
| [SQL09](sql/SQL09-counts-by-status-and-year/README.md) | Pivot counts | 15 |
| [SQL10](sql/SQL10-claims-without-payment/README.md) | Rows with no match | 10 |
| [SQL11](sql/SQL11-above-average-members/README.md) | Compare with an average | 15 |
| [SQL12](sql/SQL12-dedupe-keep-latest/README.md) | Remove duplicates and keep the latest | 15 |

## Java practice findings

The planted findings in claims-intake, eligibility-api and remit-batch that are not worked examples. For each one: read the finding in `inventory/planted.yaml`, find the line, fix it, pass its practice check, pass the rescan.

```
uv run python practice/check.py CI-07              the check, then the rescan (Linux, scanners installed)
uv run python practice/check.py CI-07 --no-rescan  the check alone (any computer)
```

A finding counts as done only when the fixing commit is authored by Ajay alone, the check passes and the rescan is clean.

## Scenario cards

[Twenty situations](scenarios/README.md), each with the first five things to check.

## How the checkers are proven

`scripts/prove_practice.py` runs every checker three ways: on the starter (must fail), on a plausible wrong answer kept under `tests/fixtures/practice/wrong` (must fail), and on the reference answer from the `answers` branch (must pass). For a Java finding the wrong answer is main itself, and the answer is the fixed tree on the `answers` branch.
