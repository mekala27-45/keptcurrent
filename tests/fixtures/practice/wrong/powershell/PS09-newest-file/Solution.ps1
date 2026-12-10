# PS09 a plausible wrong answer, kept to prove the checker fails it
function Get-NewestFile {
    param([string] $Path, [string] $Filter = '*')
    (Get-ChildItem $Path -Filter $Filter | Sort-Object Name | Select-Object -Last 1).FullName
}
