# Checker for PS03. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
}

Describe 'PS03 Check a file is fresh and not empty' {
    It 'accepts a fresh file with content' {
        $f = Join-Path $TestDrive 'a.csv'; 'x' | Set-Content $f
        Test-FreshFile -Path $f -MaxAgeHours 1 | Should -BeTrue
    }
    It 'refuses an empty file' {
        $f = Join-Path $TestDrive 'b.csv'; New-Item $f -ItemType File | Out-Null
        Test-FreshFile -Path $f -MaxAgeHours 1 | Should -BeFalse
    }
    It 'refuses an old file' {
        $f = Join-Path $TestDrive 'c.csv'; 'x' | Set-Content $f
        (Get-Item $f).LastWriteTime = (Get-Date).AddHours(-30)
        Test-FreshFile -Path $f -MaxAgeHours 24 | Should -BeFalse
    }
    It 'refuses a missing file without throwing' {
        Test-FreshFile -Path (Join-Path $TestDrive 'none.csv') -MaxAgeHours 1 | Should -BeFalse
    }
}
