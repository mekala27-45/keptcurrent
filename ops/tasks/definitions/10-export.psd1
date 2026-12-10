@{
    Name              = 'KC-Export'
    Script            = 'jobs/Invoke-ClaimExport.ps1'
    Shell             = 'pwsh'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\export\claims-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'healthy'
        CauseLike = ''
    }
}
