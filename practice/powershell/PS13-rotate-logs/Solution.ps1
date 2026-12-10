# PS13 reference answer
function Invoke-LogRotation {
    [CmdletBinding(SupportsShouldProcess)]
    param([Parameter(Mandatory)] [string] $Path, [int] $Keep = 5)
    $old = Get-ChildItem -LiteralPath $Path -Filter '*.log' -File | Sort-Object LastWriteTime -Descending | Select-Object -Skip $Keep
    $deleted = foreach ($f in $old) {
        if ($PSCmdlet.ShouldProcess($f.FullName, 'delete')) { Remove-Item -LiteralPath $f.FullName; $f.Name }
    }
    $deleted | Sort-Object
}
