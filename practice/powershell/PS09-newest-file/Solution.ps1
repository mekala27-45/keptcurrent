# PS09 reference answer
function Get-NewestFile {
    [CmdletBinding()]
    param([Parameter(Mandatory)] [string] $Path, [string] $Filter = '*')
    $f = Get-ChildItem -LiteralPath $Path -Filter $Filter -File | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($f) { $f.FullName } else { $null }
}
