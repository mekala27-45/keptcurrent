@{
    Name              = 'KC-Cleanup'
    Script            = 'jobs/Remove-OldOutput.ps1'
    Shell             = 'pwsh'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\cleanup\cleanup-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 0
    }
    Expect            = @{
        Status    = 'healthy'
        CauseLike = ''
    }
}
