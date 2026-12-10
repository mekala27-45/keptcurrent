# PS15 reference answer
function Get-TaskEventSummary {
    [CmdletBinding()]
    param([Parameter(Mandatory)] [string] $Path)
    Get-Content -Raw -LiteralPath $Path | ConvertFrom-Json | Group-Object { Split-Path $_.TaskName -Leaf } | Sort-Object Name |
        ForEach-Object {
            $ids = @($_.Group.Id)
            [pscustomobject]@{
                Task    = $_.Name
                Started = @($ids | Where-Object { $_ -eq 100 }).Count
                Failed  = @($ids | Where-Object { $_ -in 101, 103, 111 }).Count
                Refused = @($ids | Where-Object { $_ -eq 322 }).Count
            }
        }
}
