# TaskMonitor: is each nightly task healthy, and if not, why.
#
# For every task it reads the registered definition, the last run time and result, the next
# run time and the operational event log, then checks what the job should have produced: the
# file exists, is fresh, is not empty, and has the expected row count. Resolve-TaskHealth is
# a pure function of those facts, so every rule is tested without a Windows machine.

Set-StrictMode -Version Latest

$script:Code = @{
    Success         = [long]0
    HasNotRun       = [Convert]::ToInt64('41303', 16)
    Terminated      = [Convert]::ToInt64('41306', 16)
    AlreadyRunning  = [Convert]::ToInt64('8004131F', 16)
    AccessDenied    = [Convert]::ToInt64('80070005', 16)
    BadDirectory    = [Convert]::ToInt64('8007010B', 16)
    LogonTypeDenied = [Convert]::ToInt64('80070569', 16)
    ScriptFailed    = [long]1
    DiskFull        = [long]112
}

function ConvertTo-ResultCode {
    [CmdletBinding()]
    [OutputType([long])]
    param([Parameter(Mandatory)] [AllowNull()] $Value)
    if ($null -eq $Value) { return [long]-1 }
    $n = [long]$Value
    if ($n -lt 0) { $n = $n + 4294967296 }
    $n
}

function Format-ResultCode {
    [CmdletBinding()]
    [OutputType([string])]
    param([Parameter(Mandatory)] [long] $Code)
    '0x{0:X}' -f $Code
}

function Resolve-TaskHealth {
    <#
    .SYNOPSIS
    Classify one task as healthy, failed, silent failure, missed, or running too long, with the most likely cause.
    .PARAMETER Definition
    The lab definition: Name, ExpectedMinutes, Output.MaxAgeHours, Output.MinRows.
    .PARAMETER Facts
    What Task Scheduler says: State, LastRunTime, LastTaskResult, RunningMinutes, EventIds, Principal,
    UsesWindowsPowerShell, ExecutionPolicy, WorkingDirectory, WorkingDirectoryExists.
    .PARAMETER Output
    What the job left: Exists, Path, AgeHours, Bytes, Rows, FoundElsewhere, InputArrivedAfterRun, WritableByPrincipal.
    #>
    [CmdletBinding()]
    [OutputType([pscustomobject])]
    param(
        [Parameter(Mandatory)] [hashtable] $Definition,
        [Parameter(Mandatory)] [pscustomobject] $Facts,
        [Parameter(Mandatory)] [pscustomobject] $Output
    )
    $code = ConvertTo-ResultCode $Facts.LastTaskResult
    $hex = Format-ResultCode $code
    $events = @($Facts.EventIds)
    $evidence = [System.Collections.Generic.List[string]]::new()
    $evidence.Add("state $($Facts.State), last result $hex, last run $($Facts.LastRunTime)")
    if ($events.Count) { $evidence.Add("events $(($events | Sort-Object -Unique) -join ',')") }

    $result = {
        param([string] $Status, [string] $Cause)
        [pscustomobject]@{ Name = $Definition.Name; Status = $Status; Cause = $Cause; Code = $hex; Evidence = @($evidence) }
    }

    if ($Facts.State -eq 'Running' -and $Facts.RunningMinutes -gt $Definition.ExpectedMinutes) {
        if ($events -contains 322) {
            return & $result 'running too long' 'a new run was refused because the last one is still running (event 322)'
        }
        return & $result 'running too long' "the run has gone past its expected $($Definition.ExpectedMinutes) minutes"
    }
    if ($Facts.State -eq 'Disabled') {
        return & $result 'missed' 'the task is disabled, so it does not run at its scheduled time'
    }
    if ($events -contains 104 -or ($events -contains 101 -and $null -eq $Facts.LastRunTime)) {
        return & $result 'failed' "the account $($Facts.Principal) could not log on to run the task (events 101 and 104); most likely it lacks the log on as a batch job right"
    }
    if ($null -eq $Facts.LastRunTime -or $code -eq $script:Code.HasNotRun) {
        return & $result 'missed' 'the task has not run since it was registered; a run missed while the machine was off is not made up'
    }
    if ($code -eq $script:Code.Terminated -or $events -contains 111) {
        return & $result 'failed' 'the run was stopped at its time limit'
    }
    if ($code -eq $script:Code.BadDirectory -or ($Facts.WorkingDirectory -and -not $Facts.WorkingDirectoryExists)) {
        return & $result 'failed' "the start folder $($Facts.WorkingDirectory) does not exist"
    }
    if ($code -eq $script:Code.LogonTypeDenied) {
        return & $result 'failed' "the account $($Facts.Principal) lacks the right to log on as a batch job"
    }
    if ($code -eq $script:Code.AccessDenied -or ($code -ne 0 -and $Output.WritableByPrincipal -eq $false)) {
        return & $result 'failed' "the account $($Facts.Principal) cannot write to the output folder"
    }
    if ($code -eq $script:Code.DiskFull) {
        return & $result 'failed' 'the volume that holds the output is full'
    }
    if ($code -eq $script:Code.ScriptFailed -and $Facts.UsesWindowsPowerShell -and $Facts.ExecutionPolicy -in @('AllSigned', 'Restricted')) {
        return & $result 'failed' "the execution policy $($Facts.ExecutionPolicy) refused the unsigned script"
    }
    if ($code -ne 0) {
        return & $result 'failed' "the action exited with $hex"
    }
    if (-not $Output.Exists) {
        if ($Output.FoundElsewhere) {
            return & $result 'silent failure' "a relative path sent the output to $($Output.FoundElsewhere)"
        }
        if ($Output.InputArrivedAfterRun) {
            return & $result 'silent failure' 'the input file arrived after the run started, and the job exited zero without it'
        }
        return & $result 'silent failure' 'the script returned zero and wrote no file'
    }
    if ($Output.Bytes -eq 0 -or $Output.Rows -lt $Definition.Output.MinRows) {
        return & $result 'silent failure' "the file has $($Output.Rows) rows, fewer than the $($Definition.Output.MinRows) expected"
    }
    if ($Output.AgeHours -gt $Definition.Output.MaxAgeHours) {
        return & $result 'missed' "the output is $([int]$Output.AgeHours) hours old"
    }
    & $result 'healthy' ''
}

function Expand-LabPath {
    [CmdletBinding()]
    [OutputType([string])]
    param([Parameter(Mandatory)] [AllowEmptyString()] [string] $Path, [Parameter(Mandatory)] [string] $Root)
    $Path.Replace('{root}', $Root).Replace('{date}', (Get-Date -Format 'yyyyMMdd'))
}

function Get-LabTaskDefinition {
    [CmdletBinding()]
    [OutputType([hashtable])]
    param([Parameter(Mandatory)] [string[]] $Path)
    foreach ($file in Get-ChildItem -Path $Path -Filter '*.psd1' -File | Sort-Object Name) {
        $definition = Import-PowerShellDataFile -Path $file.FullName
        $definition.File = $file.FullName
        $definition
    }
}

function Test-TaskOutput {
    [CmdletBinding()]
    [OutputType([pscustomobject])]
    param(
        [Parameter(Mandatory)] [hashtable] $Definition,
        [Parameter(Mandatory)] [string] $Root,
        [AllowNull()] [Nullable[datetime]] $LastRunTime,
        [string] $WorkingDirectory = ''
    )
    $path = Expand-LabPath $Definition.Output.Path $Root
    $out = [ordered]@{
        Exists = $false; Path = $path; AgeHours = $null; Bytes = 0; Rows = 0
        FoundElsewhere = $null; InputArrivedAfterRun = $false; WritableByPrincipal = $null
    }
    if (Test-Path -LiteralPath $path -PathType Leaf) {
        $item = Get-Item -LiteralPath $path
        $out.Exists = $true
        $out.AgeHours = ((Get-Date) - $item.LastWriteTime).TotalHours
        $out.Bytes = $item.Length
        $lines = @(Get-Content -LiteralPath $path)
        $out.Rows = [Math]::Max(0, $lines.Count - 1)
    }
    else {
        $name = Split-Path $path -Leaf
        $start = if ($WorkingDirectory) { $WorkingDirectory } else { Join-Path $env:SystemRoot 'System32' }
        $stray = Get-ChildItem -Path $start -Filter $name -File -Recurse -Depth 2 -ErrorAction SilentlyContinue |
            Select-Object -First 1
        if ($stray) { $out.FoundElsewhere = $stray.FullName }
    }
    if ($Definition.ContainsKey('Input') -and $LastRunTime) {
        $inputPath = Expand-LabPath $Definition.Input $Root
        if (Test-Path -LiteralPath $inputPath) {
            $out.InputArrivedAfterRun = (Get-Item -LiteralPath $inputPath).LastWriteTime -gt $LastRunTime
        }
    }
    [pscustomobject]$out
}

function Test-PrincipalCanWrite {
    [CmdletBinding()]
    [OutputType([bool])]
    param([Parameter(Mandatory)] [string] $Folder, [Parameter(Mandatory)] [string] $Principal)
    if (-not (Test-Path -LiteralPath $Folder)) { return $false }
    $writeRights = [System.Security.AccessControl.FileSystemRights]'Write, Modify, FullControl'
    $acl = Get-Acl -LiteralPath $Folder
    foreach ($rule in $acl.Access) {
        $who = $rule.IdentityReference.Value
        if ($who -like "*\$Principal" -or $who -eq $Principal -or $who -in @('Everyone', 'BUILTIN\Users', 'NT AUTHORITY\Authenticated Users')) {
            if ($rule.AccessControlType -eq 'Allow' -and ($rule.FileSystemRights -band $writeRights)) { return $true }
        }
    }
    $false
}

function Get-WindowsPowerShellPolicy {
    [CmdletBinding()]
    [OutputType([string])]
    param()
    $key = 'HKLM:\SOFTWARE\Microsoft\PowerShell\1\ShellIds\Microsoft.PowerShell'
    $value = (Get-ItemProperty -Path $key -Name ExecutionPolicy -ErrorAction SilentlyContinue).ExecutionPolicy
    if ($value) { $value } else { 'Restricted' }
}

function Get-TaskFact {
    <#
    .SYNOPSIS
    Read one registered task: definition, last and next run, result, and its operational log events of the last day.
    #>
    [CmdletBinding()]
    [OutputType([pscustomobject])]
    param([Parameter(Mandatory)] [string] $TaskName, [string] $TaskPath = '\Keptcurrent\')
    $task = Get-ScheduledTask -TaskName $TaskName -TaskPath $TaskPath -ErrorAction Stop
    $info = $task | Get-ScheduledTaskInfo
    $action = @($task.Actions)[0]
    $events = @()
    $filter = @{ LogName = 'Microsoft-Windows-TaskScheduler/Operational'; StartTime = (Get-Date).AddDays(-1) }
    try {
        $events = @(Get-WinEvent -FilterHashtable $filter -ErrorAction Stop |
            Where-Object { $_.Message -like "*$TaskPath$TaskName*" -or $_.Message -like "*$TaskName*" } |
            Select-Object -ExpandProperty Id)
    }
    catch {
        Write-Verbose "no operational log events for ${TaskName}: $($_.Exception.Message)"
    }
    $lastRun = if ($info.LastRunTime -and $info.LastRunTime.Year -gt 2000) { $info.LastRunTime } else { $null }
    $running = $task.State -eq 'Running'
    [pscustomobject]@{
        State                  = [string]$task.State
        LastRunTime            = $lastRun
        LastTaskResult         = $info.LastTaskResult
        NextRunTime            = $info.NextRunTime
        MissedRuns             = $info.NumberOfMissedRuns
        RunningMinutes         = if ($running -and $lastRun) { ((Get-Date) - $lastRun).TotalMinutes } else { 0 }
        EventIds               = $events
        Principal              = $task.Principal.UserId
        UsesWindowsPowerShell  = $action.Execute -like '*powershell.exe'
        ExecutionPolicy        = Get-WindowsPowerShellPolicy
        WorkingDirectory       = $action.WorkingDirectory
        WorkingDirectoryExists = if ($action.WorkingDirectory) { Test-Path -LiteralPath $action.WorkingDirectory } else { $true }
    }
}

function Register-LabTask {
    <#
    .SYNOPSIS
    Register one lab task from its definition file, under the \Keptcurrent\ folder.
    #>
    [CmdletBinding(SupportsShouldProcess)]
    param(
        [Parameter(Mandatory)] [hashtable] $Definition,
        [Parameter(Mandatory)] [string] $Root,
        [Parameter(Mandatory)] [string] $ScriptRoot,
        [pscredential] $Credential
    )
    $shell = if ($Definition.Shell -eq 'powershell') { 'powershell.exe' } else { (Get-Command pwsh).Source }
    $script = Join-Path $ScriptRoot $Definition.Script
    $arguments = "-NoProfile -NonInteractive -File `"$script`" -Root `"$Root`""
    if ($Definition.ContainsKey('Arguments') -and $Definition.Arguments) {
        $arguments += ' ' + (Expand-LabPath $Definition.Arguments $Root)
    }
    $actionArgs = @{ Execute = $shell; Argument = $arguments }
    if ($Definition.ContainsKey('WorkingDirectory') -and $Definition.WorkingDirectory) {
        $actionArgs.WorkingDirectory = Expand-LabPath $Definition.WorkingDirectory $Root
    }
    $action = New-ScheduledTaskAction @actionArgs
    $at = [datetime]::Today.Add([timespan]::Parse($Definition.Daily))
    if ($Definition.ContainsKey('DailyFrom') -and $Definition.DailyFrom -eq 'yesterday') { $at = $at.AddDays(-1) }
    $trigger = New-ScheduledTaskTrigger -Daily -At $at
    $settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes $Definition.TimeLimitMinutes) `
        -MultipleInstances $Definition.MultipleInstances -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
    $settings.StartWhenAvailable = $false
    if ($PSCmdlet.ShouldProcess($Definition.Name, 'register scheduled task')) {
        $common = @{ TaskName = $Definition.Name; TaskPath = '\Keptcurrent\'; Action = $action; Trigger = $trigger
                     Settings = $settings; Force = $true }
        if ($Credential) {
            $null = Register-ScheduledTask @common -User $Credential.UserName -Password $Credential.GetNetworkCredential().Password
        }
        else {
            $null = Register-ScheduledTask @common -User 'SYSTEM' -RunLevel Highest
        }
        if ($Definition.ContainsKey('Enabled') -and -not $Definition.Enabled) {
            $null = Disable-ScheduledTask -TaskName $Definition.Name -TaskPath '\Keptcurrent\'
        }
    }
}

function Invoke-TaskMonitor {
    <#
    .SYNOPSIS
    Check every lab task and write one report: status, most likely cause, and the evidence for it.
    #>
    [CmdletBinding()]
    [OutputType([pscustomobject])]
    param(
        [Parameter(Mandatory)] [string[]] $DefinitionPath,
        [Parameter(Mandatory)] [string] $Root,
        [string] $ReportPath
    )
    $report = foreach ($definition in Get-LabTaskDefinition -Path $DefinitionPath) {
        $facts = Get-TaskFact -TaskName $definition.Name
        $output = Test-TaskOutput -Definition $definition -Root $Root -LastRunTime $facts.LastRunTime -WorkingDirectory $facts.WorkingDirectory
        if ($facts.Principal -and $facts.Principal -notin @('SYSTEM', 'NT AUTHORITY\SYSTEM')) {
            $output.WritableByPrincipal = Test-PrincipalCanWrite -Folder (Split-Path $output.Path -Parent) -Principal $facts.Principal
        }
        $health = Resolve-TaskHealth -Definition $definition -Facts $facts -Output $output
        $health | Add-Member -NotePropertyName Expected -NotePropertyValue $definition.Expect
        $health
    }
    if ($ReportPath) {
        $report | ConvertTo-Json -Depth 6 | Set-Content -Path $ReportPath -Encoding utf8
    }
    $report
}

Export-ModuleMember -Function Resolve-TaskHealth, Register-LabTask, ConvertTo-ResultCode, Format-ResultCode, Expand-LabPath,
    Get-LabTaskDefinition, Test-TaskOutput, Test-PrincipalCanWrite, Get-WindowsPowerShellPolicy, Get-TaskFact,
    Invoke-TaskMonitor
