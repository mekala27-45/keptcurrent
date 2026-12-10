# PS11 a plausible wrong answer, kept to prove the checker fails it
function Get-TaskSummary {
    param([string] $Path)
    [xml] $x = Get-Content -Raw $Path
    [pscustomobject]@{ Command = $x.Task.Actions.Exec.Command; Arguments = ''; WorkingDirectory = ''; Start = Get-Date; TimeLimit = [timespan]::Zero; Instances = '' }
}
