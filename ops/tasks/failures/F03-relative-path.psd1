@{
    # Planted failure: writes to a relative path and the task sets no start folder.
    Name              = 'KC-F03-RelativePath'
    Script            = 'jobs/failures/New-RelativeReport.ps1'
    Shell             = 'pwsh'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\report\relative-report-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'silent failure'
        CauseLike = '*relative path*'
    }
}
