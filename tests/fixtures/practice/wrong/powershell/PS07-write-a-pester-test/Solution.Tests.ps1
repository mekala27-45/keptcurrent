param([Parameter(Mandatory)] [string] $Target)

BeforeAll { . $Target }

Describe 'Format-ClaimRef' {
    It 'starts with CLM' { Format-ClaimRef -Number 42 | Should -BeLike 'CLM-*' }
}
