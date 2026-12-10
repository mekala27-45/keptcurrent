# Nightly report: paid totals per provider from the day's export.
[CmdletBinding()]
param([Parameter(Mandatory)] [string] $Root, [string] $InputFile = '', [string] $OutputName = 'report')
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'LabJob.psm1') -Force
if (-not $InputFile) { $InputFile = 'out\export\claims-{0}.csv' -f (Get-Date -Format 'yyyyMMdd') }
$source = Join-Path $Root $InputFile
if (-not (Test-Path -LiteralPath $source)) {
    Write-JobLog -Root $Root -Job $OutputName -Message "input not found: $source"
    exit 2
}
$totals = @(Import-Csv -LiteralPath $source | Group-Object provider_id | Sort-Object Name | ForEach-Object {
    [pscustomobject]@{ provider_id = $_.Name; claims = $_.Count; amount = ($_.Group | Measure-Object -Property amount -Sum).Sum }
})
$folder = New-OutputFolder (Join-Path $Root 'out\report')
$path = Join-Path $folder ('{0}-{1}.csv' -f $OutputName, (Get-Date -Format 'yyyyMMdd'))
Write-CsvFile -Rows $totals -Path $path -Header 'provider_id', 'claims', 'amount'
Write-JobLog -Root $Root -Job $OutputName -Message "wrote $($totals.Count) provider rows to $path"
exit 0
