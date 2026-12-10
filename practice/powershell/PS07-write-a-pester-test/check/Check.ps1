# Checker for PS07. Do not edit.
param([Parameter(Mandatory)] [string] $Solution)
$broken = @(
    'function Format-ClaimRef { param([int] $Number) ''CLM-{0:D8}'' -f $Number }',
    'function Format-ClaimRef { param([int] $Number) ''CLM-{0:D10}'' -f $Number }'
)
function Invoke-Suite([string] $TargetPath) {
    $c = New-PesterConfiguration
    $c.Run.Container = New-PesterContainer -Path $Solution -Data @{ Target = $TargetPath }
    $c.Output.Verbosity = 'None'; $c.Run.PassThru = $true
    $r = Invoke-Pester -Configuration $c
    @{ Passed = $r.PassedCount; Failed = $r.FailedCount + $r.FailedBlocksCount + $r.FailedContainersCount }
}
$real = Invoke-Suite (Join-Path (Split-Path $PSScriptRoot) 'Target.ps1')
$fails = @()
if ($real.Passed -lt 2) { $fails += "your tests must hold at least two passing cases on the real function; $($real.Passed) passed" }
if ($real.Failed -gt 0) { $fails += "$($real.Failed) of your tests fail on the real function" }
$i = 0
foreach ($b in $broken) {
    $i++
    $f = Join-Path ([System.IO.Path]::GetTempPath()) "kc-ps07-broken-$i.ps1"
    Set-Content -Path $f -Value $b
    $r = Invoke-Suite $f
    if ($r.Failed -eq 0) { $fails += "broken version $i passed all your tests; a test should catch it" }
}
if ($fails) { $fails | ForEach-Object { Write-Output "FAIL $_" }; exit 1 }
Write-Output 'PASS your tests pass on the real function and catch both broken versions'
exit 0
