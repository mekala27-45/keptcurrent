# Checker for PS15. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
    $script:Data = Join-Path $PSScriptRoot '..' 'data' 'events.json'
}

Describe 'PS15 Summarise task events' {
    It 'counts starts, failures and refusals per task' {
        $r = @(Get-TaskEventSummary -Path $Data)
        ($r | ForEach-Object { "$($_.Task):$($_.Started)/$($_.Failed)/$($_.Refused)" }) -join ';' | Should -Be 'KC-Export:1/0/0;KC-Load:1/1/0;KC-Report:1/1/1'
    }
}
