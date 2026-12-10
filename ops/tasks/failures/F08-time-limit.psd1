@{
    # Planted failure: runs past its one minute limit.
    Name              = 'KC-F08-TimeLimit'
    Script            = 'jobs/failures/Wait-LongRun.ps1'
    Shell             = 'pwsh'
    Arguments         = '-Seconds 600 -Name timelimit'
    Daily             = '02:00'
    TimeLimitMinutes  = 1
    ExpectedMinutes   = 1
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\timelimit\timelimit-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'failed'
        CauseLike = '*time limit*'
    }
}
