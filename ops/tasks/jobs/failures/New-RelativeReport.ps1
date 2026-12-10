# Planted failure F03: writes to a relative path, so the file lands in whatever folder the task starts in.
[CmdletBinding()]
param([Parameter(Mandatory)] [string] $Root)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\LabJob.psm1') -Force
$name = 'relative-report-{0}.csv' -f (Get-Date -Format 'yyyyMMdd')
$folder = New-OutputFolder '.\kc-out'
Write-CsvFile -Rows @(Get-GeneratedClaim -Count 5) -Path (Join-Path $folder $name) -Header 'claim_ref', 'amount'
Write-JobLog -Root $Root -Job 'relative' -Message "wrote $name under $((Get-Location).Path)"
exit 0
