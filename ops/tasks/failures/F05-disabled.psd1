@{
    # Planted failure: the task is disabled.
    Name              = 'KC-F05-Disabled'
    Script            = 'jobs/Remove-OldOutput.ps1'
    Shell             = 'pwsh'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $false
    Output            = @{
        Path        = '{root}\out\cleanup-disabled\cleanup-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 0
    }
    Expect            = @{
        Status    = 'missed'
        CauseLike = '*disabled*'
    }
}
