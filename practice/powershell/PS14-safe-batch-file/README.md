# PS14: Build an SFTP batch file safely

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Time a prepared person needs: about 10 minutes.

Write `New-BatchFile -Files <paths> -RemoteDir <dir> -Path <out>` that writes an sftp batch file: `cd <RemoteDir>`, then one `put "<file>"` per file with the path in double quotes, then `bye`. Refuse a remote folder that is not an absolute path of letters, digits, slashes, dashes and underscores.

Write your answer in `Solution.ps1`. Check it with:

```
uv run python practice/check.py PS14
```

The checker says pass or fail and why. It never shows an answer.
