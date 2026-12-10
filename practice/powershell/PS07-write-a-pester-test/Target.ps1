function Format-ClaimRef {
    [CmdletBinding()]
    param([Parameter(Mandatory)] [int] $Number)
    if ($Number -lt 1) { throw 'a claim number starts at 1' }
    'CLM-{0:D10}' -f $Number
}
