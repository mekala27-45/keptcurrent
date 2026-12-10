@{
    Name              = 'KC-Report'
    Script            = 'jobs/New-DailyReport.ps1'
    Shell             = 'pwsh'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\report\report-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'healthy'
        CauseLike = ''
    }
}
