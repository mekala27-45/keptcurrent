# Checker for PS08. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
    $script:Data = Join-Path $PSScriptRoot '..' 'data' 'claims.csv'
}

Describe 'PS08 Parse a CSV and sum per group' {
    It 'sums amounts per provider' {
        $r = @(Measure-PaidByProvider -Path $Data)
        ($r | ForEach-Object { "$($_.Provider)=$([decimal]$_.Total)" }) -join ';' | Should -Be 'PRV0001=10.75;PRV0002=10.00;PRV0003=100.00'
    }
}
