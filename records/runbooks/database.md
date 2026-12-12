# Database

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

A query or a procedure is slow, returns the wrong rows, or holds locks. Measure before you change anything, and keep the result the same.

## The walk

| Order | Check | How | What to look for |
| --- | --- | --- | --- |
| 1 | Is something blocking it? | `sys.dm_exec_requests` where `blocking_session_id` is not zero | A session holding locks. Check `sys.dm_tran_session_transactions` for a transaction left open after an error. |
| 2 | Is it the same query as yesterday? | the plan cache and the change log | A new release, a new index, a dropped index. |
| 3 | How much does it read? | `SET STATISTICS IO, TIME ON` and the actual plan | Logical reads and CPU. Record both before you change anything. |
| 4 | What does the plan do? | the actual plan, operator by operator | A scan where a seek was expected, a lookup for every row, an implicit conversion warning, estimated rows far from actual rows. |
| 5 | Are the statistics current? | `STATS_DATE` and `sys.dm_db_stats_properties` | Rows loaded since the statistics were built. A new day of data the optimizer has never seen. |
| 6 | Does the plan fit this parameter? | run with two different parameters, compare plans | One cached plan built for a small value and reused for a large one. |
| 7 | Does the code assume one row? | read triggers and procedures | `SELECT @x = col FROM inserted` in a trigger. A batch update loses all but one row. |

## How a change is accepted

`ops/sqltools/measure.py` runs each side once to warm the cache, then five more times. It takes the reads of the last run and the median times. A change counts only when:

- the result has the same SHA-256 before and after, and
- the reads, or the CPU where that is the measure, fall.

Write the change in the house style in `ops/sql/HOUSE-STYLE.md`: no row counts back to the caller, `XACT_ABORT` on, errors caught, rolled back and thrown again, no transaction left open.

## The worked examples

Measured on SQL Server 2022 Developer with 400,000 generated claims and 350,000 payments, from `evidence/sql/tunings.json`. Each kept its result.

| Id | Pattern | Reads before | Reads after |
| --- | --- | --- | --- |
| S01 | a predicate that cannot use an index | 648 | 21 |
| S02 | a hidden type conversion | 1071 | 27 |
| S03 | a missing index | 1261 | 3 |

S04 to S10 are practice. Their patterns are named in the header of each file in `ops/sql/slow`. The fixes are not written here.

```
uv run python -m ops.sqltools.measure build
uv run python -m ops.sqltools.measure run S01 S02 S03
uv run python -m ops.sqltools.measure side S04 after
```

The connection comes from `KC_SQL_CONN`. Never put the password in a file.
