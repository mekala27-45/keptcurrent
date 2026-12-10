# Planted failure F09: the load finds no input, logs it, and still exits zero.
[CmdletBinding()]
param([Parameter(Mandatory)] [string] $Root, [string] $InboxFile = 'inbox\late-payments.csv')
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\LabJob.psm1') -Force
$inputPath = Join-Path $Root $InboxFile
if (-not (Test-Path -LiteralPath $inputPath)) {
    Write-JobLog -Root $Root -Job 'late-load' -Message "input not found yet: $inputPath, nothing to load"
    exit 0
}
$folder = New-OutputFolder (Join-Path $Root 'out\late-load')
$rows = @(Import-Csv -LiteralPath $inputPath)
Write-CsvFile -Rows $rows -Path (Join-Path $folder ('late-loaded-{0}.csv' -f (Get-Date -Format 'yyyyMMdd'))) -Header 'payment_id', 'claim_ref', 'paid'
exit 0
