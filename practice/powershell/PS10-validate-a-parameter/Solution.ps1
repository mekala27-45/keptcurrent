# PS10 reference answer
function Get-PartnerFolder {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)] [string] $Root,
        [Parameter(Mandatory)] [ValidatePattern('^PARTNER\d{2}$')] [string] $Partner
    )
    Join-Path $Root $Partner
}
