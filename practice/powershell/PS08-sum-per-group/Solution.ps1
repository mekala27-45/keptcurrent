# PS08 reference answer
function Measure-PaidByProvider {
    [CmdletBinding()]
    param([Parameter(Mandatory)] [string] $Path)
    Import-Csv -LiteralPath $Path | Group-Object provider_id | Sort-Object Name | ForEach-Object {
        $total = [decimal]0
        foreach ($row in $_.Group) { $total += [decimal]::Parse($row.amount, [cultureinfo]::InvariantCulture) }
        [pscustomobject]@{ Provider = $_.Name; Total = $total }
    }
}
