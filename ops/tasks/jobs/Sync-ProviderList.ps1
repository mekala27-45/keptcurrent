# Nightly sync: refresh the generated provider list the other jobs read.
[CmdletBinding()]
param([Parameter(Mandatory)] [string] $Root)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'LabJob.psm1') -Force
$rows = 1..40 | ForEach-Object { [pscustomobject]@{ provider_id = 'PRV{0:D4}' -f $_; name = "Provider $_"; active = ($_ % 7 -ne 0) } }
$folder = New-OutputFolder (Join-Path $Root 'out\sync')
$path = Join-Path $folder ('providers-{0}.csv' -f (Get-Date -Format 'yyyyMMdd'))
Write-CsvFile -Rows $rows -Path $path -Header 'provider_id', 'name', 'active'
Write-JobLog -Root $Root -Job 'sync' -Message "synced $($rows.Count) providers"
exit 0
