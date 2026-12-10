@{
    # Planted failure: runs as a local account that lacks the log on as a batch job right.
    Name              = 'KC-F04-NoBatchRight'
    Script            = 'jobs/Sync-ProviderList.ps1'
    Shell             = 'pwsh'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'kc_nopriv'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\sync-nopriv\providers-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'failed'
        CauseLike = '*account*'
    }
}
