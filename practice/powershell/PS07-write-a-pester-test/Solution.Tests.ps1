# Write your Pester tests for Format-ClaimRef here. The checker passes the path of the function under test as $Target.
param([Parameter(Mandatory)] [string] $Target)

BeforeAll { . $Target }

Describe 'Format-ClaimRef' {
    It 'is not tested yet' { 'not done yet' | Should -Be 'done' }
}
