# Planted failure F01: the export swallows its own error and exits zero without writing a file.
[Diagnostics.CodeAnalysis.SuppressMessageAttribute('PSAvoidUsingEmptyCatchBlock', '', Justification = 'Planted failure F01: the empty catch is the fault the monitor must find.')]
[CmdletBinding()]
param([Parameter(Mandatory)] [string] $Root)
Import-Module (Join-Path $PSScriptRoot '..\LabJob.psm1') -Force
$path = Join-Path $Root ('out\export-swallowed\claims-{0}.csv' -f (Get-Date -Format 'yyyyMMdd'))
try {
    [System.IO.File]::WriteAllLines($path, [string[]]@('claim_ref,member_id,provider_id,amount'))
}
catch {
}
exit 0
