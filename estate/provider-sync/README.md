# provider-sync

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

PowerShell 7 module and entry script. A scheduled sync that pushes provider files to each partner by SFTP and moves them to sent.

```
Invoke-Pester -Path estate/provider-sync/tests -ExcludeTagFilter Practice
Invoke-Pester -Path estate/provider-sync/tests/practice -TagFilter Practice
Invoke-ScriptAnalyzer -Path estate/provider-sync -Recurse
```
