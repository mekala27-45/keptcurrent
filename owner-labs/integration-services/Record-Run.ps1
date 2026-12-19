<#
.SYNOPSIS
Run one Integration Services package with dtexec and record the result for the owner lab checker.

.DESCRIPTION
Runs the package, keeps the exit code and the error lines dtexec printed, counts the rows in the
staging and target tables, and adds one entry to evidence/owner-labs/integration-services.json.
For a break case, -Cause is your own sentence on what went wrong. Generated data only.

.EXAMPLE
./Record-Run.ps1 -Package .\FileToStaging.dtsx -Case good -Source .\data\claims.csv
./Record-Run.ps1 -Package .\MergeToTarget.dtsx -Case merge
./Record-Run.ps1 -Package .\FileToStaging.dtsx -Case renamed -Source .\data\break-renamed-column.csv -Cause "..."
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $Package,
    [Parameter(Mandatory)] [ValidateSet('good', 'merge', 'renamed', 'toolong', 'badtype')] [string] $Case,
    [string] $Source,
    [string] $Cause = '',
    [string] $Server = '(localdb)\MSSQLLocalDB'
)
$ErrorActionPreference = 'Stop'
$root = (git rev-parse --show-toplevel).Trim()
$out = Join-Path $root 'evidence/owner-labs/integration-services.json'
New-Item -ItemType Directory -Force -Path (Split-Path $out) | Out-Null

$arguments = @('/F', (Resolve-Path $Package).Path)
if ($Source) {
    $arguments += @('/Set', "\Package.Variables[User::SourceFile].Properties[Value];$((Resolve-Path $Source).Path)")
}
$started = Get-Date
$lines = & dtexec @arguments 2>&1 | ForEach-Object { "$_" }
$exit = $LASTEXITCODE
$errors = @($lines | Where-Object { $_ -match '^\s*(Error|Warning):' } | Select-Object -First 12)

function Get-Count([string] $Table) {
    $value = & sqlcmd -S $Server -d kcowner -h -1 -W -Q "SET NOCOUNT ON; SELECT COUNT(*) FROM $Table;"
    [int](($value | Where-Object { $_ -match '^\d+$' } | Select-Object -First 1))
}

$entry = [ordered]@{
    case        = $Case
    package     = Split-Path $Package -Leaf
    source      = if ($Source) { Split-Path $Source -Leaf } else { '' }
    exit_code   = $exit
    error_lines = $errors
    stage_rows  = Get-Count 'dbo.claim_stage'
    target_rows = Get-Count 'dbo.claim'
    cause       = $Cause
    started     = $started.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
    dtexec      = (($lines | Where-Object { $_ -match 'Version' } | Select-Object -First 1) -replace '\s+', ' ').Trim()
}
$runs = @()
if (Test-Path $out) { $runs = @((Get-Content $out -Raw | ConvertFrom-Json).runs) }
$runs += [pscustomobject]$entry
[ordered]@{ lab = 'integration-services'; runs = $runs } |
    ConvertTo-Json -Depth 5 | Set-Content -Path $out -Encoding utf8
Write-Host "recorded $Case (exit $exit) in $out"
