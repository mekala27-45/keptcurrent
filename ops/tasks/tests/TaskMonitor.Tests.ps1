# Every planted failure, and a healthy run, classified by the monitor from its facts.
# Runs on any machine with PowerShell 7 and Pester 5.

BeforeDiscovery {
    Import-Module (Join-Path $PSScriptRoot '..' 'TaskMonitor' 'TaskMonitor.psm1') -Force
}

BeforeAll {
    Import-Module (Join-Path $PSScriptRoot '..' 'TaskMonitor' 'TaskMonitor.psm1') -Force
    $script:Definition = @{ Name = 'KC-Test'; ExpectedMinutes = 5; Output = @{ MaxAgeHours = 26; MinRows = 1 } }

    function Get-FactFixture {
        param([hashtable] $Over = @{})
        $base = [ordered]@{
            State = 'Ready'; LastRunTime = (Get-Date).AddMinutes(-10); LastTaskResult = 0; RunningMinutes = 0
            EventIds = @(100, 102); Principal = 'SYSTEM'; UsesWindowsPowerShell = $false; ExecutionPolicy = 'RemoteSigned'
            WorkingDirectory = ''; WorkingDirectoryExists = $true
        }
        foreach ($k in $Over.Keys) { $base[$k] = $Over[$k] }
        [pscustomobject]$base
    }

    function Get-OutputFixture {
        param([hashtable] $Over = @{})
        $base = [ordered]@{
            Exists = $true; Path = 'C:\kc-lab\out\x.csv'; AgeHours = 0.1; Bytes = 2048; Rows = 50
            FoundElsewhere = $null; InputArrivedAfterRun = $false; WritableByPrincipal = $null
        }
        foreach ($k in $Over.Keys) { $base[$k] = $Over[$k] }
        [pscustomobject]$base
    }

    function Get-Health {
        param([hashtable] $Facts = @{}, [hashtable] $Output = @{})
        Resolve-TaskHealth -Definition $script:Definition -Facts (Get-FactFixture $Facts) -Output (Get-OutputFixture $Output)
    }
}

Describe 'Resolve-TaskHealth' {
    It 'calls a run that wrote a fresh, full file healthy' {
        (Get-Health).Status | Should -Be 'healthy'
    }

    It 'F01 finds a run that returned zero and wrote no file' {
        $h = Get-Health -Output @{ Exists = $false }
        $h.Status | Should -Be 'silent failure'
        $h.Cause | Should -BeLike '*returned zero and wrote no file*'
    }

    It 'F02 finds a start folder that does not exist' {
        $h = Get-Health -Facts @{ LastTaskResult = 0x8007010B; WorkingDirectory = 'C:\kc-lab\jobs-retired'; WorkingDirectoryExists = $false }
        $h.Status | Should -Be 'failed'
        $h.Cause | Should -BeLike '*start folder*'
    }

    It 'F03 finds output that a relative path sent elsewhere' {
        $h = Get-Health -Output @{ Exists = $false; FoundElsewhere = 'C:\Windows\System32\kc-out\relative-report.csv' }
        $h.Status | Should -Be 'silent failure'
        $h.Cause | Should -BeLike '*relative path*System32*'
    }

    It 'F04 finds an account that could not log on, as the Windows runner reports it' {
        $h = Get-Health -Facts @{ LastRunTime = $null; LastTaskResult = 0x41303; EventIds = @(106, 110, 101, 104); Principal = 'kc_nopriv' } -Output @{ Exists = $false }
        $h.Status | Should -Be 'failed'
        $h.Cause | Should -BeLike '*kc_nopriv*log on*'
    }

    It 'F04 finds an account without the batch logon right from the result code' {
        $h = Get-Health -Facts @{ LastTaskResult = 0x80070569; Principal = 'kc_nopriv' }
        $h.Status | Should -Be 'failed'
        $h.Cause | Should -BeLike '*kc_nopriv*batch*'
    }

    It 'F04 also finds an account that cannot write to the output folder' {
        $h = Get-Health -Facts @{ LastTaskResult = 1; Principal = 'kc_nopriv' } -Output @{ Exists = $false; WritableByPrincipal = $false }
        $h.Cause | Should -BeLike '*cannot write*'
    }

    It 'F05 finds a disabled task' {
        $h = Get-Health -Facts @{ State = 'Disabled' }
        $h.Status | Should -Be 'missed'
        $h.Cause | Should -BeLike '*disabled*'
    }

    It 'F06 finds a run that never happened' {
        $h = Get-Health -Facts @{ LastRunTime = $null; LastTaskResult = 0x41303 } -Output @{ Exists = $false }
        $h.Status | Should -Be 'missed'
        $h.Cause | Should -BeLike '*not run since it was registered*'
    }

    It 'F07 finds a second instance refused while the first runs on' {
        $h = Get-Health -Facts @{ State = 'Running'; RunningMinutes = 9; EventIds = @(100, 322) }
        $h.Status | Should -Be 'running too long'
        $h.Cause | Should -BeLike '*refused*322*'
    }

    It 'F07 calls a run past its window running too long even without a refusal' {
        (Get-Health -Facts @{ State = 'Running'; RunningMinutes = 9 }).Status | Should -Be 'running too long'
    }

    It 'F08 finds a run stopped at its time limit' {
        $h = Get-Health -Facts @{ LastTaskResult = 0x41306; EventIds = @(100, 111) } -Output @{ Exists = $false }
        $h.Status | Should -Be 'failed'
        $h.Cause | Should -BeLike '*time limit*'
    }

    It 'F09 finds an input file that arrived after the run' {
        $h = Get-Health -Output @{ Exists = $false; InputArrivedAfterRun = $true }
        $h.Status | Should -Be 'silent failure'
        $h.Cause | Should -BeLike '*arrived after the run*'
    }

    It 'F10 finds a full output volume' {
        $h = Get-Health -Facts @{ LastTaskResult = 112 } -Output @{ Exists = $false }
        $h.Status | Should -Be 'failed'
        $h.Cause | Should -BeLike '*full*'
    }

    It 'F11 finds an execution policy that refused the script' {
        $h = Get-Health -Facts @{ LastTaskResult = 1; UsesWindowsPowerShell = $true; ExecutionPolicy = 'AllSigned' } -Output @{ Exists = $false }
        $h.Status | Should -Be 'failed'
        $h.Cause | Should -BeLike '*execution policy AllSigned*'
    }

    It 'F12 finds a run that succeeded with an empty file' {
        $h = Get-Health -Output @{ Bytes = 40; Rows = 0 }
        $h.Status | Should -Be 'silent failure'
        $h.Cause | Should -BeLike '*0 rows, fewer than*'
    }

    It 'reports any other non zero result with its code' {
        $h = Get-Health -Facts @{ LastTaskResult = 2 }
        $h.Status | Should -Be 'failed'
        $h.Code | Should -Be '0x2'
    }

    It 'turns a negative result code into its unsigned form' {
        Format-ResultCode (ConvertTo-ResultCode (-2147216609)) | Should -Be '0x8004131F'
    }
}

Describe 'lab definitions' {
    BeforeAll {
        $script:All = @(Get-LabTaskDefinition -Path (Join-Path $PSScriptRoot '..' 'definitions'), (Join-Path $PSScriptRoot '..' 'failures'))
    }

    It 'has six jobs and twelve planted failures' {
        @($script:All | Where-Object { $_.Expect.Status -eq 'healthy' }).Count | Should -Be 6
        @($script:All | Where-Object { $_.Expect.Status -ne 'healthy' }).Count | Should -Be 12
    }

    It 'names a script that exists for every task' {
        foreach ($d in $script:All) {
            Test-Path (Join-Path $PSScriptRoot '..' $d.Script) | Should -BeTrue -Because $d.Name
        }
    }
}

Describe 'task lab on Windows' -Tag 'WindowsLab' {
    BeforeAll {
        $script:Report = Get-Content -Raw $env:KC_TASK_REPORT | ConvertFrom-Json
    }

    It 'the monitor classifies <_.Name> as the lab expects' -ForEach @(
        Get-LabTaskDefinition -Path (Join-Path $PSScriptRoot '..' 'definitions'), (Join-Path $PSScriptRoot '..' 'failures') |
            ForEach-Object { @{ Name = $_.Name; Status = $_.Expect.Status; CauseLike = $_.Expect.CauseLike } }
    ) {
        $row = $script:Report | Where-Object Name -EQ $_.Name
        $row | Should -Not -BeNullOrEmpty
        $row.Status | Should -Be $_.Status -Because $row.Cause
        if ($_.CauseLike) { $row.Cause | Should -BeLike $_.CauseLike }
    }
}
