# PS08 a plausible wrong answer, kept to prove the checker fails it
function Measure-PaidByProvider {
    param([string] $Path)
    Import-Csv $Path | Group-Object provider_id | ForEach-Object { [pscustomobject]@{ Provider = $_.Name; Total = $_.Count } }
}
