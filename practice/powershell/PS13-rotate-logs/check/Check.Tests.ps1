# Checker for PS13. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
}

Describe 'PS13 Rotate logs and keep the newest' {
    BeforeEach {
        $script:dir = Join-Path $TestDrive ([guid]::NewGuid()); New-Item -ItemType Directory $script:dir | Out-Null
        1..4 | ForEach-Object { $f = Join-Path $script:dir "job$_.log"; 'x' | Set-Content $f; (Get-Item $f).LastWriteTime = (Get-Date).AddDays(-$_) }
        'keep' | Set-Content (Join-Path $script:dir 'notes.txt')
    }
    It 'keeps the newest logs and deletes the rest' {
        (@(Invoke-LogRotation -Path $script:dir -Keep 2) -join ',') | Should -Be 'job3.log,job4.log'
        (Get-ChildItem $script:dir -Filter *.log).Name -join ',' | Should -Be 'job1.log,job2.log'
        Test-Path (Join-Path $script:dir 'notes.txt') | Should -BeTrue
    }
    It 'deletes nothing with WhatIf' {
        Invoke-LogRotation -Path $script:dir -Keep 1 -WhatIf | Out-Null
        @(Get-ChildItem $script:dir -Filter *.log).Count | Should -Be 4
    }
}
