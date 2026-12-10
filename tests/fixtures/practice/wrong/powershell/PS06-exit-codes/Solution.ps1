# PS06 a plausible wrong answer, kept to prove the checker fails it
param([string] $InputPath)
if (Test-Path $InputPath) { exit 0 }
exit 1
