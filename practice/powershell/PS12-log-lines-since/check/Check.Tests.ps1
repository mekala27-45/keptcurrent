# Checker for PS12. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
    $script:Data = Join-Path $PSScriptRoot '..' 'data' 'jobs.log'
}

Describe 'PS12 Read log lines since a time' {
    It 'returns matching lines from the time on' {
        $r = @(Get-LogLineSince -Path $Data -Since ([datetime]'2026-12-09T02:00:00') -Pattern 'ERROR')
        $r.Count | Should -Be 4
        $r[0] | Should -BeLike '2026-12-09T02:15:00*'
    }
}
