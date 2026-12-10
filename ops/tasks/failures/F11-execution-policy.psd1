@{
    # Planted failure: Windows PowerShell with a machine policy of AllSigned and an unsigned script.
    Name              = 'KC-F11-ExecutionPolicy'
    Script            = 'jobs/Invoke-ClaimExport.ps1'
    Shell             = 'powershell'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = '{root}\out\export-ps51\claims-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'failed'
        CauseLike = '*execution policy*'
    }
}
