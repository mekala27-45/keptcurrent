# Checker for PS11. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
    $script:Data = Join-Path $PSScriptRoot '..' 'data' 'task.xml'
}

Describe 'PS11 Read a scheduled task export' {
    It 'reads the action, the trigger and the settings' {
        $s = Get-TaskSummary -Path $Data
        $s.Command | Should -Be 'pwsh.exe'
        $s.WorkingDirectory | Should -Be 'C:\jobs'
        $s.Start | Should -Be ([datetime]'2026-12-01T02:00:00')
        $s.TimeLimit | Should -Be ([timespan]::FromMinutes(30))
        $s.Instances | Should -Be 'IgnoreNew'
    }
}
