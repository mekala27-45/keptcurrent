@{
    # Planted failure: the output volume is a small virtual disk that fills up.
    Name              = 'KC-F10-FullDisk'
    Script            = 'jobs/failures/Write-LargeExport.ps1'
    Shell             = 'pwsh'
    Arguments         = '-OutDir K:\export -Megabytes 64'
    Daily             = '02:00'
    TimeLimitMinutes  = 30
    ExpectedMinutes   = 5
    MultipleInstances = 'IgnoreNew'
    Account           = 'SYSTEM'
    Enabled           = $true
    Output            = @{
        Path        = 'K:\export\large-export-{date}.csv'
        MaxAgeHours = 26
        MinRows     = 1
    }
    Expect            = @{
        Status    = 'failed'
        CauseLike = '*full*'
    }
}
