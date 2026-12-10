# PS05 reference answer
function Compare-RowFile {
    [CmdletBinding()]
    param([Parameter(Mandatory)] [string] $Left, [Parameter(Mandatory)] [string] $Right, [Parameter(Mandatory)] [string] $Key)
    $l = @{}; Import-Csv -LiteralPath $Left | ForEach-Object { $l[$_.$Key] = ($_ | ConvertTo-Json -Compress) }
    $r = @{}; Import-Csv -LiteralPath $Right | ForEach-Object { $r[$_.$Key] = ($_ | ConvertTo-Json -Compress) }
    $keys = @($l.Keys) + @($r.Keys) | Sort-Object -Unique
    foreach ($k in $keys) {
        if (-not $r.ContainsKey($k)) { [pscustomobject]@{ Key = $k; Side = 'left only' } }
        elseif (-not $l.ContainsKey($k)) { [pscustomobject]@{ Key = $k; Side = 'right only' } }
        elseif ($l[$k] -ne $r[$k]) { [pscustomobject]@{ Key = $k; Side = 'changed' } }
    }
}
