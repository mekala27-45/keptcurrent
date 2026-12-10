param([Parameter(Mandatory)] [string] $Target)

BeforeAll { . $Target }

Describe 'Format-ClaimRef' {
    It 'pads to ten digits' { Format-ClaimRef -Number 42 | Should -Be 'CLM-0000000042' }
    It 'keeps a ten digit number' { Format-ClaimRef -Number 1234567890 | Should -Be 'CLM-1234567890' }
    It 'refuses zero' { { Format-ClaimRef -Number 0 } | Should -Throw }
}
