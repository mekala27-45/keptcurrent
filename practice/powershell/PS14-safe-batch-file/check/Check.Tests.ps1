# Checker for PS14. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
}

Describe 'PS14 Build an SFTP batch file safely' {
    It 'quotes every path' {
        $out = Join-Path $TestDrive 'b.txt'
        New-BatchFile -Files 'C:\out\a file.csv', 'C:\out\b.csv' -RemoteDir '/inbound/P01' -Path $out
        (Get-Content $out) -join '|' | Should -Be 'cd /inbound/P01|put "C:\out\a file.csv"|put "C:\out\b.csv"|bye'
    }
    It 'refuses a remote folder with a command in it' {
        { New-BatchFile -Files 'a.csv' -RemoteDir '/in; rm -rf x' -Path (Join-Path $TestDrive 'c.txt') } | Should -Throw
    }
}
