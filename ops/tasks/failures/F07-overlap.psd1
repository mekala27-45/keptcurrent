@{
    # Planted failure: a long run, started again while it still runs.
    Name              = 'KC-F07-Overlap'
    Script            = 'jobs/failures/Wait-LongRun.ps1'
    Shell             = 'pwsh'
    Arguments         = '-Seconds 240 -Name overlap'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 1
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\overlap\overlap-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'running too long'
        CauseLike = '*refused*'
    }
}
