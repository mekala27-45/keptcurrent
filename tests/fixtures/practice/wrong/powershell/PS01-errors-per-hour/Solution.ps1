# PS01 a plausible wrong answer, kept to prove the checker fails it
function Get-ErrorCountByHour {
    param([string] $Path)
    Get-Content $Path | Where-Object { $_ -like '*ERROR*' } | Group-Object { ($_ -split 'T')[0] } |
        ForEach-Object { [pscustomobject]@{ Hour = $_.Name; Count = $_.Count } }
}
