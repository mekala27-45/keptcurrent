# PS04 a plausible wrong answer, kept to prove the checker fails it
function Invoke-WithRetry {
    param([scriptblock] $ScriptBlock, [int] $Attempts = 3, [double] $DelaySeconds = 1)
    try { & $ScriptBlock } catch { & $ScriptBlock }
}
