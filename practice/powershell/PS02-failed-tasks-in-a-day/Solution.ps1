# PS02 reference answer
function Get-FailedTask {
    [CmdletBinding()]
    param([Parameter(Mandatory)] [string] $Path, [Parameter(Mandatory)] [string] $Date)
    $day = [datetime]::ParseExact($Date, 'yyyy-MM-dd', $null).Date
    Get-Content -Raw -LiteralPath $Path | ConvertFrom-Json |
        Where-Object { ([datetime]$_.LastRunTime).Date -eq $day -and $_.LastTaskResult -ne 0 } |
        Sort-Object TaskName | ForEach-Object TaskName
}
