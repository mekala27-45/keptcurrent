# PS03 reference answer
function Test-FreshFile {
    [CmdletBinding()]
    [OutputType([bool])]
    param([Parameter(Mandatory)] [string] $Path, [int] $MaxAgeHours = 24)
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $false }
    $item = Get-Item -LiteralPath $Path
    $item.Length -gt 0 -and ((Get-Date) - $item.LastWriteTime).TotalHours -lt $MaxAgeHours
}
