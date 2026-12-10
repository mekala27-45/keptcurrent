# Checker for PS05. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
}

Describe 'PS05 Compare two files of rows' {
    It 'finds rows only on one side and rows that changed' {
        $l = Join-Path $TestDrive 'l.csv'; $r = Join-Path $TestDrive 'r.csv'
        "claim_ref,amount`nC1,10`nC2,20`nC3,30" | Set-Content $l
        "claim_ref,amount`nC2,20`nC3,31`nC4,40" | Set-Content $r
        $d = @(Compare-RowFile -Left $l -Right $r -Key claim_ref)
        ($d | ForEach-Object { "$($_.Key):$($_.Side)" }) -join ';' | Should -Be 'C1:left only;C3:changed;C4:right only'
    }
    It 'returns nothing for equal files' {
        $l = Join-Path $TestDrive 'e.csv'; "k,v`n1,a" | Set-Content $l
        @(Compare-RowFile -Left $l -Right $l -Key k).Count | Should -Be 0
    }
}
