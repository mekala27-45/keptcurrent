# PS12 a plausible wrong answer, kept to prove the checker fails it
function Get-LogLineSince {
    param([string] $Path, [datetime] $Since, [string] $Pattern = '.')
    Get-Content $Path | Select-String $Pattern | ForEach-Object Line
}
