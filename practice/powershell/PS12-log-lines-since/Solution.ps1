# PS12 reference answer
function Get-LogLineSince {
    [CmdletBinding()]
    param([Parameter(Mandatory)] [string] $Path, [Parameter(Mandatory)] [datetime] $Since, [string] $Pattern = '.')
    Get-Content -LiteralPath $Path | Where-Object { [datetime](($_ -split ' ')[0]) -ge $Since -and $_ -match $Pattern }
}
