@{
    # Planted failure: the start folder in the action does not exist.
    Name              = 'KC-F02-WrongStartFolder'
    Script            = 'jobs/Invoke-ClaimExport.ps1'
    Shell             = 'pwsh'
    WorkingDirectory  = '{root}\jobs-retired'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\export\claims-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'failed'
        CauseLike = '*start folder*'
    }
}
