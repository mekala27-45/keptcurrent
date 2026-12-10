# PS15 a plausible wrong answer, kept to prove the checker fails it
function Get-TaskEventSummary {
    param([string] $Path)
    Get-Content -Raw $Path | ConvertFrom-Json | Group-Object TaskName | ForEach-Object { [pscustomobject]@{ Task = $_.Name; Started = $_.Count; Failed = 0; Refused = 0 } }
}
