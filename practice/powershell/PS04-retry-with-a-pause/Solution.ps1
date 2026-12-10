# PS04 reference answer
function Invoke-WithRetry {
    [CmdletBinding()]
    param([Parameter(Mandatory)] [scriptblock] $ScriptBlock, [int] $Attempts = 3, [double] $DelaySeconds = 1)
    for ($i = 1; $i -le $Attempts; $i++) {
        try { return & $ScriptBlock }
        catch {
            if ($i -eq $Attempts) { throw }
            Start-Sleep -Milliseconds ([int]($DelaySeconds * 1000))
        }
    }
}
