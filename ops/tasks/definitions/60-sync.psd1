@{
    Name              = 'KC-Sync'
    Script            = 'jobs/Sync-ProviderList.ps1'
    Shell             = 'pwsh'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\sync\providers-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'healthy'
        CauseLike = ''
    }
}
