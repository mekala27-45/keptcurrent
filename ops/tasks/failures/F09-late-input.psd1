@{
    # Planted failure: the input file arrives after the run.
    Name              = 'KC-F09-LateInput'
    Script            = 'jobs/failures/Import-ClaimLoadLenient.ps1'
    Shell             = 'pwsh'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Input             = '{root}\inbox\late-payments.csv'
    Output            = @{
        Path        = '{root}\out\late-load\late-loaded-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'silent failure'
        CauseLike = '*arrived after the run*'
    }
}
