# Checker for PS10. Do not edit. Run it through practice/check.py.
param([Parameter(Mandatory)] [string] $Solution)

BeforeAll {
    . $Solution
}

Describe 'PS10 Validate a parameter' {
    It 'joins a valid partner code' {
        Get-PartnerFolder -Root $TestDrive -Partner 'PARTNER07' | Should -Be (Join-Path $TestDrive 'PARTNER07')
    }
    It 'refuses a path' {
        { Get-PartnerFolder -Root $TestDrive -Partner '..\..\Windows' } | Should -Throw '*Partner*'
    }
    It 'refuses a code with extra characters' {
        { Get-PartnerFolder -Root $TestDrive -Partner 'PARTNER07x' } | Should -Throw
    }
    It 'validates in the parameter block' {
        (Get-Command Get-PartnerFolder).Parameters['Partner'].Attributes.TypeId.Name | Should -Contain 'ValidatePatternAttribute'
    }
}
