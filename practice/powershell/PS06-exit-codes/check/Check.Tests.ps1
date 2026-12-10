# Checker for PS06. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    $null = $Solution
}

Describe 'PS06 Catch an error and return the right exit code' {
    BeforeAll {
        $script:Run = { param($p) & (Get-Process -Id $PID).Path -NoProfile -File $Solution -InputPath $p | Out-Null; $LASTEXITCODE }
    }
    It 'exits 0 for a file with rows' {
        $f = Join-Path $TestDrive 'ok.csv'; "a,b`n1,2" | Set-Content $f
        & $script:Run $f | Should -Be 0
    }
    It 'exits 2 for a missing file' {
        & $script:Run (Join-Path $TestDrive 'none.csv') | Should -Be 2
    }
    It 'exits 3 for a header only' {
        $f = Join-Path $TestDrive 'h.csv'; 'a,b' | Set-Content $f
        & $script:Run $f | Should -Be 3
    }
    It 'exits 1 when the path is a folder' {
        & $script:Run $TestDrive | Should -Be 1
    }
}
