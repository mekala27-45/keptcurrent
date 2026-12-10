# Planted failures F07 and F08: a job that runs far longer than its window.
[CmdletBinding()]
param([Parameter(Mandatory)] [string] $Root, [int] $Seconds = 300, [string] $Name = 'long')
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\LabJob.psm1') -Force
Write-JobLog -Root $Root -Job $Name -Message "started, will run $Seconds seconds"
Start-Sleep -Seconds $Seconds
$folder = New-OutputFolder (Join-Path $Root "out\$Name")
Write-CsvFile -Rows @(Get-GeneratedClaim -Count 3) -Path (Join-Path $folder ('{0}-{1}.csv' -f $Name, (Get-Date -Format 'yyyyMMdd'))) -Header 'claim_ref', 'amount'
exit 0
