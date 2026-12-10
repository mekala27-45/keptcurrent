# PS14 a plausible wrong answer, kept to prove the checker fails it
function New-BatchFile {
    param([string[]] $Files, [string] $RemoteDir, [string] $Path)
    $lines = @("cd $RemoteDir") + ($Files | ForEach-Object { "put $_" }) + @('bye')
    Set-Content $Path $lines
}
