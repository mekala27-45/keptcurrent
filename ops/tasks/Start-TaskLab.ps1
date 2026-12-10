# Build the scheduled task lab on a Windows machine, run it, and write the monitor report.
# Runs on the GitHub Windows runner, or on your own Windows computer from an elevated PowerShell 7.
# Undo everything with Stop-TaskLab.ps1.
[CmdletBinding(SupportsShouldProcess)]
param(
    [string] $Root = 'C:\kc-lab',
    [string] $ReportPath = (Join-Path $PSScriptRoot 'task-report.json'),
    [int] $SettleSeconds = 150
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'TaskMonitor\TaskMonitor.psm1') -Force

foreach ($sub in 'inbox', 'out', 'logs', 'out\scratch') { $null = New-Item -ItemType Directory -Force -Path (Join-Path $Root $sub) }

# The operational log is off by default on Windows; the monitor reads it.
wevtutil set-log Microsoft-Windows-TaskScheduler/Operational /enabled:true
if ($LASTEXITCODE) { throw "could not enable the Task Scheduler operational log ($LASTEXITCODE)" }

# Inputs the healthy jobs need, and the header only input for F12.
'payment_id,claim_ref,paid' | Set-Content (Join-Path $Root 'inbox\payments.csv')
1..20 | ForEach-Object { 'PAY-{0:D10},CLM-{0:D10},{1}.00' -f $_, (10 + $_) } | Add-Content (Join-Path $Root 'inbox\payments.csv')
'claim_ref,member_id,provider_id,amount' | Set-Content (Join-Path $Root 'inbox\empty-claims.csv')
Remove-Item (Join-Path $Root 'inbox\late-payments.csv') -ErrorAction SilentlyContinue

# F04: a local account with no batch logon right. The password is generated here and never shown.
$account = 'kc_nopriv'
$secure = [securestring]::new()
foreach ($c in ((48..57) + (65..90) + (97..122) | Get-Random -Count 20) + @(33, 55, 97, 65)) { $secure.AppendChar([char]$c) }
if (-not (Get-LocalUser -Name $account -ErrorAction SilentlyContinue)) {
    $null = New-LocalUser -Name $account -Password $secure -Description 'keptcurrent lab F04' -PasswordNeverExpires
}
else {
    Set-LocalUser -Name $account -Password $secure
}
$credential = [pscredential]::new($account, $secure)

# F10: a 16 MB virtual disk mounted as K:, which a 64 MB export cannot fit.
$vhd = Join-Path $Root 'small.vhdx'
if (-not (Test-Path 'K:\')) {
    $script = @"
create vdisk file="$vhd" maximum=16 type=expandable
select vdisk file="$vhd"
attach vdisk
create partition primary
format fs=ntfs quick label=KCSMALL
assign letter=K
"@
    $scriptFile = Join-Path $Root 'diskpart.txt'
    Set-Content -Path $scriptFile -Value $script -Encoding ascii
    diskpart /s $scriptFile | Out-Null
    if ($LASTEXITCODE) { throw "diskpart failed ($LASTEXITCODE)" }
}
$null = New-Item -ItemType Directory -Force -Path 'K:\export'

# F11: Windows PowerShell refuses unsigned scripts when the machine policy is AllSigned.
$policyKey = 'HKLM:\SOFTWARE\Microsoft\PowerShell\1\ShellIds\Microsoft.PowerShell'
$previous = (Get-ItemProperty -Path $policyKey -Name ExecutionPolicy -ErrorAction SilentlyContinue).ExecutionPolicy
$previousFile = Join-Path $Root 'previous-policy.txt'
if (-not (Test-Path $previousFile)) { Set-Content -Path $previousFile -Value ([string]$previous) }
Set-ItemProperty -Path $policyKey -Name ExecutionPolicy -Value 'AllSigned'

# Register the six jobs and the twelve planted failures.
$definitions = @(Get-LabTaskDefinition -Path (Join-Path $PSScriptRoot 'definitions'), (Join-Path $PSScriptRoot 'failures'))
foreach ($d in $definitions) {
    $params = @{ Definition = $d; Root = $Root; ScriptRoot = $PSScriptRoot }
    if ($d.Account -eq $account) { $params.Credential = $credential }
    Register-LabTask @params
}

function Invoke-LabTaskAndWait {
    param([string] $Name, [int] $TimeoutSeconds = 120)
    Start-ScheduledTask -TaskName $Name -TaskPath '\Keptcurrent\'
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    do {
        Start-Sleep -Seconds 2
        $state = (Get-ScheduledTask -TaskName $Name -TaskPath '\Keptcurrent\').State
    } while ($state -in 'Running', 'Queued' -and (Get-Date) -lt $deadline)
}

# Healthy jobs in dependency order, then the failures. F05 is disabled and F06 is left to miss its run.
foreach ($name in 'KC-Sync', 'KC-Export', 'KC-Load', 'KC-Transfer', 'KC-Report', 'KC-Cleanup') { Invoke-LabTaskAndWait $name }
foreach ($name in 'KC-F01-ZeroNoFile', 'KC-F02-WrongStartFolder', 'KC-F03-RelativePath', 'KC-F04-NoBatchRight',
                  'KC-F09-LateInput', 'KC-F10-FullDisk', 'KC-F11-ExecutionPolicy', 'KC-F12-EmptyFile') {
    try { Invoke-LabTaskAndWait $name -TimeoutSeconds 90 } catch { Write-Warning "start of $name raised: $($_.Exception.Message)" }
}
Start-ScheduledTask -TaskName 'KC-F08-TimeLimit' -TaskPath '\Keptcurrent\'
Start-ScheduledTask -TaskName 'KC-F07-Overlap' -TaskPath '\Keptcurrent\'
Start-Sleep -Seconds 20
Start-ScheduledTask -TaskName 'KC-F07-Overlap' -TaskPath '\Keptcurrent\'

# F09: the input file arrives after its run.
'payment_id,claim_ref,paid' | Set-Content (Join-Path $Root 'inbox\late-payments.csv')

Start-Sleep -Seconds $SettleSeconds
$report = Invoke-TaskMonitor -DefinitionPath (Join-Path $PSScriptRoot 'definitions'), (Join-Path $PSScriptRoot 'failures') -Root $Root -ReportPath $ReportPath
$report | Format-Table Name, Status, Cause -AutoSize | Out-String -Width 220 | Write-Output
