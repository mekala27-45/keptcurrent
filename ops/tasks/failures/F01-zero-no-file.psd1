@{
    # Planted failure: returns zero and writes no file.
    Name              = 'KC-F01-ZeroNoFile'
    Script            = 'jobs/failures/Invoke-ClaimExportSwallowed.ps1'
    Shell             = 'pwsh'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\export-swallowed\claims-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'silent failure'
        CauseLike = '*returned zero and wrote no file*'
    }
}
