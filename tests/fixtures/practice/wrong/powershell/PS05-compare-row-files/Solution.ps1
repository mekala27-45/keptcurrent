# PS05 a plausible wrong answer, kept to prove the checker fails it
function Compare-RowFile {
    param([string] $Left, [string] $Right, [string] $Key)
    Compare-Object (Import-Csv $Left).$Key (Import-Csv $Right).$Key | ForEach-Object { [pscustomobject]@{ Key = $_.InputObject; Side = 'changed' } }
}
