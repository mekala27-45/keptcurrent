# Nightly export: the day's claims as CSV.
[CmdletBinding()]
param([Parameter(Mandatory)] [string] $Root, [int] $Count = 50)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'LabJob.psm1') -Force
$folder = New-OutputFolder (Join-Path $Root 'out\export')
$path = Join-Path $folder ('claims-{0}.csv' -f (Get-Date -Format 'yyyyMMdd'))
$rows = @(Get-GeneratedClaim -Count $Count)
Write-CsvFile -Rows $rows -Path $path -Header 'claim_ref', 'member_id', 'provider_id', 'amount'
Write-JobLog -Root $Root -Job 'export' -Message "wrote $($rows.Count) rows to $path"
exit 0
