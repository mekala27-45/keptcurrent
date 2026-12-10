# PS13 a plausible wrong answer, kept to prove the checker fails it
function Invoke-LogRotation {
    [CmdletBinding(SupportsShouldProcess)]
    param([string] $Path, [int] $Keep = 5)
    Get-ChildItem $Path | Sort-Object Name | Select-Object -Skip $Keep | Remove-Item
}
