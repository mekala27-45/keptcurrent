# Checker for PS04. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
}

Describe 'PS04 Retry with a pause' {
    It 'returns the output once an attempt succeeds' {
        $script:n = 0
        Invoke-WithRetry -ScriptBlock { $script:n++; if ($script:n -lt 3) { throw 'busy' }; 'done' } -Attempts 3 -DelaySeconds 0 | Should -Be 'done'
        $script:n | Should -Be 3
    }
    It 'throws the last error after the last attempt' {
        $script:n = 0
        { Invoke-WithRetry -ScriptBlock { $script:n++; throw "busy $script:n" } -Attempts 2 -DelaySeconds 0 } | Should -Throw '*busy 2*'
        $script:n | Should -Be 2
    }
    It 'waits between attempts' {
        $sw = [System.Diagnostics.Stopwatch]::StartNew()
        { Invoke-WithRetry -ScriptBlock { throw 'x' } -Attempts 3 -DelaySeconds 0.2 } | Should -Throw
        $sw.Elapsed.TotalSeconds | Should -BeGreaterThan 0.35
    }
}
