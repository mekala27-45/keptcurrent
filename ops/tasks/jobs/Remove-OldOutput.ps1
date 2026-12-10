# Nightly cleanup: remove scratch files older than the retention, and record what was removed.
[CmdletBinding(SupportsShouldProcess)]
param([Parameter(Mandatory)] [string] $Root, [int] $RetentionDays = 7)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'LabJob.psm1') -Force
$scratch = New-OutputFolder (Join-Path $Root 'out\scratch')
$cutoff = (Get-Date).AddDays(-$RetentionDays)
$removed = @(Get-ChildItem -LiteralPath $scratch -File | Where-Object LastWriteTime -lt $cutoff | ForEach-Object {
    if ($PSCmdlet.ShouldProcess($_.FullName, 'remove')) { Remove-Item -LiteralPath $_.FullName }
    [pscustomobject]@{ file = $_.Name; last_write = $_.LastWriteTime.ToString('s') }
})
$folder = New-OutputFolder (Join-Path $Root 'out\cleanup')
Write-CsvFile -Rows $removed -Path (Join-Path $folder ('cleanup-{0}.csv' -f (Get-Date -Format 'yyyyMMdd'))) -Header 'file', 'last_write'
Write-JobLog -Root $Root -Job 'cleanup' -Message "removed $($removed.Count) files older than $RetentionDays days"
exit 0
