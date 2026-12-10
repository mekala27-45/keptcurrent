# Checker for PS09. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
}

Describe 'PS09 Find the newest file matching a pattern' {
    It 'returns the newest match' {
        foreach ($n in 'a.csv', 'b.csv', 'c.txt') { 'x' | Set-Content (Join-Path $TestDrive $n) }
        (Get-Item (Join-Path $TestDrive 'b.csv')).LastWriteTime = (Get-Date).AddHours(-1)
        (Get-Item (Join-Path $TestDrive 'c.txt')).LastWriteTime = (Get-Date).AddHours(1)
        Split-Path (Get-NewestFile -Path $TestDrive -Filter '*.csv') -Leaf | Should -Be 'a.csv'
    }
    It 'returns null when nothing matches' {
        Get-NewestFile -Path $TestDrive -Filter '*.none' | Should -BeNullOrEmpty
    }
}
