# PS06 reference answer
param([Parameter(Mandatory)] [string] $InputPath)
$ErrorActionPreference = 'Stop'
try {
    if (-not (Test-Path -LiteralPath $InputPath)) { exit 2 }
    $lines = @(Get-Content -LiteralPath $InputPath)
    if ($lines.Count -le 1) { exit 3 }
    exit 0
}
catch {
    Write-Error $_
    exit 1
}
