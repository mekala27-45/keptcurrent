# Nightly load: read the payment file from the inbox and write what was loaded.
[CmdletBinding()]
param([Parameter(Mandatory)] [string] $Root, [string] $InboxFile = 'inbox\payments.csv')
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'LabJob.psm1') -Force
$inputPath = Join-Path $Root $InboxFile
if (-not (Test-Path -LiteralPath $inputPath)) {
    Write-JobLog -Root $Root -Job 'load' -Message "input not found: $inputPath"
    exit 2
}
$rows = @(Import-Csv -LiteralPath $inputPath)
if ($rows.Count -eq 0) {
    Write-JobLog -Root $Root -Job 'load' -Message "input has no rows: $inputPath"
    exit 3
}
$folder = New-OutputFolder (Join-Path $Root 'out\load')
$path = Join-Path $folder ('loaded-{0}.csv' -f (Get-Date -Format 'yyyyMMdd'))
Write-CsvFile -Rows $rows -Path $path -Header 'payment_id', 'claim_ref', 'paid'
Write-JobLog -Root $Root -Job 'load' -Message "loaded $($rows.Count) rows into $path"
exit 0
