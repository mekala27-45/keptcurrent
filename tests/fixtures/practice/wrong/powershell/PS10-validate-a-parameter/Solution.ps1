# PS10 a plausible wrong answer, kept to prove the checker fails it
function Get-PartnerFolder {
    param([string] $Root, [string] $Partner)
    Join-Path $Root $Partner
}
