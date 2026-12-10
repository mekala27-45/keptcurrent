@{
    # Planted failure: the trigger time passed while nothing ran it.
    Name              = 'KC-F06-MissedRun'
    Script            = 'jobs/New-DailyReport.ps1'
    Shell             = 'pwsh'
    Arguments         = '-OutputName missed'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    DailyFrom         = 'yesterday'
    Output            = @{
        Path        = '{root}\out\report\missed-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'missed'
        CauseLike = '*not run since it was registered*'
    }
}
