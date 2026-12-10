# PS01 reference answer
function Get-ErrorCountByHour {
    [CmdletBinding()]
    param([Parameter(Mandatory)] [string] $Path)
    Get-Content -LiteralPath $Path | Where-Object { $_ -match '^\S+ ERROR ' } |
        Group-Object { ([datetime]($_ -split ' ')[0]).ToString('yyyy-MM-dd HH:00') } | Sort-Object Name |
        ForEach-Object { [pscustomobject]@{ Hour = $_.Name; Count = $_.Count } }
}
