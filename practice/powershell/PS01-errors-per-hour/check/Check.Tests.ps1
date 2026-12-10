# Checker for PS01. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
    $script:Data = Join-Path $PSScriptRoot '..' 'data' 'jobs.log'
}

Describe 'PS01 Count errors per hour in a log' {
    It 'counts errors in each hour that had any' {
        $r = @(Get-ErrorCountByHour -Path $Data)
        $r.Count | Should -Be 3 -Because 'three hours have at least one ERROR line'
        ($r | ForEach-Object { "$($_.Hour)=$($_.Count)" }) -join ';' | Should -Be '2026-12-09 01:00=2;2026-12-09 02:00=1;2026-12-09 03:00=3'
    }
    It 'returns nothing for a log without errors' {
        $f = Join-Path $TestDrive 'clean.log'
        '2026-12-09T01:00:00 INFO job=x ok' | Set-Content $f
        @(Get-ErrorCountByHour -Path $f).Count | Should -Be 0
    }
}
