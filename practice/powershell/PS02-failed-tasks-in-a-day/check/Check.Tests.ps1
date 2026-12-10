# Checker for PS02. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
    $script:Data = Join-Path $PSScriptRoot '..' 'data' 'task-info.json'
}

Describe 'PS02 List tasks that failed in a day' {
    It 'lists the tasks that failed on the day' {
        (@(Get-FailedTask -Path $Data -Date '2026-12-09') -join ',') | Should -Be 'KC-Load,KC-Sync'
    }
    It 'ignores failures on other days' {
        (@(Get-FailedTask -Path $Data -Date '2026-12-08') -join ',') | Should -Be 'KC-Report'
    }
}
