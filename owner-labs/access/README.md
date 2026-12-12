# Owner lab: Access

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Only if you have Access. A small front end over linked tables, with five planted faults in one VBA module. Find each one, fix it, then export the module as text so the checker can read it. About two hours.

## 1. Set up

1. Finish steps 1 and 2 of the Integration Services lab, so `kcowner.dbo.claim` holds rows. The merge loads 200 generated claims.
2. Make a blank desktop database `owner-labs/access/ClaimsFront.accdb`. Keep it out of git; `.accdb` files are ignored.
3. External Data > New Data Source > From Other Sources > ODBC Database > Link to the data source. Use ODBC Driver 18 for SQL Server, server `(localdb)\MSSQLLocalDB`, database `kcowner`. Link `dbo.claim`. Access names it `dbo_claim`.
4. In the VBA editor (Alt+F11), File > Import File, and import `ClaimTools.bas` and `RecordEvidence.bas`.

## 2. Find the five faults

Debug > Compile first. Then run each function from the Immediate window (Ctrl+G), for example `? MarkPaid(DMin("claim_id","dbo_claim","status='PENDED'"))` and `? ExportPended()`. Run each twice.

| Fault | What you will see |
| --- | --- |
| a missing reference | the module does not compile |
| an error handler that hides failures | a function says it worked and the row did not change |
| a fixed path | it works on one person's computer only |
| a wrong recordset type | an update that can never succeed |
| a locked file | the second run fails where the first one worked |

Fix them in `ClaimTools` only. Keep the function names and what they return. Do not change `RecordEvidence`.

## 3. Record and check

In the Immediate window, with the full path of your clone:

```
RecordAccessEvidence "C:\path\to\keptcurrent\evidence\owner-labs\access"
```

It writes three files: `ClaimTools.bas` exported as text with `SaveAsText`, `references.txt`, and `runs.txt` with two runs of each function. Then:

```
uv run python owner-labs/check.py access
```

The checker says pass or fail for each of the five faults and why, without the answer. Commit the three files yourself, with no co-author line.
