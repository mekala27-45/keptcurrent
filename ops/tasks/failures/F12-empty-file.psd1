@{
    # Planted failure: succeeds with a header and no rows.
    Name              = 'KC-F12-EmptyFile'
    Script            = 'jobs/New-DailyReport.ps1'
    Shell             = 'pwsh'
    Arguments         = '-InputFile inbox\empty-claims.csv -OutputName empty'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\report\empty-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'silent failure'
        CauseLike = '*rows, fewer than*'
    }
}
