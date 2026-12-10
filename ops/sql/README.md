# SQL Server lab

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

| Folder | What |
| --- | --- |
| `schema/` | the tables and the generated rows |
| `slow/` | ten slow or wrong pieces, one statement per file, each with its pattern and kind in the header |
| `tuning/` | how each piece is measured, and the three worked tunings |
| `HOUSE-STYLE.md` | the rules every procedure follows |

```
export KC_SQL_CONN="DRIVER={ODBC Driver 18 for SQL Server};SERVER=127.0.0.1,1433;UID=sa;PWD=...;TrustServerCertificate=yes"
uv run python -m ops.sqltools.measure build     # create kclab and load the rows
uv run python -m ops.sqltools.measure run       # measure S01 to S03, write evidence/sql
uv run python -m ops.sqltools.measure side S04  # check your practice answer for S04
```

The same scripts run in a SQL Server 2022 Developer container on Linux and on LocalDB on Windows; the `sql` workflow runs both.
