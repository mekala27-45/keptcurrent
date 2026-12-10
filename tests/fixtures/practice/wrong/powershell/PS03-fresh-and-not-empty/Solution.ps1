# PS03 a plausible wrong answer, kept to prove the checker fails it
function Test-FreshFile {
    param([string] $Path, [int] $MaxAgeHours = 24)
    Test-Path $Path
}
