# PS02 a plausible wrong answer, kept to prove the checker fails it
function Get-FailedTask {
    param([string] $Path, [string] $Date)
    Get-Content -Raw $Path | ConvertFrom-Json | Where-Object { $_.LastTaskResult -eq 1 } | ForEach-Object TaskName
}
