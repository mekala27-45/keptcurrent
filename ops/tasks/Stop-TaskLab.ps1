# Undo Start-TaskLab.ps1: remove the lab tasks, the lab account, the small disk, and restore the policy.
[CmdletBinding(SupportsShouldProcess)]
param([string] $Root = 'C:\kc-lab')
$ErrorActionPreference = 'Stop'
if ($PSCmdlet.ShouldProcess('\Keptcurrent\ tasks', 'unregister')) {
    Get-ScheduledTask -TaskPath '\Keptcurrent\' -ErrorAction SilentlyContinue | ForEach-Object {
        Stop-ScheduledTask -InputObject $_ -ErrorAction SilentlyContinue
        Unregister-ScheduledTask -InputObject $_ -Confirm:$false
    }
}
if ((Get-LocalUser -Name 'kc_nopriv' -ErrorAction SilentlyContinue) -and $PSCmdlet.ShouldProcess('kc_nopriv', 'remove local user')) {
    Remove-LocalUser -Name 'kc_nopriv'
}
$vhd = Join-Path $Root 'small.vhdx'
if ((Test-Path $vhd) -and $PSCmdlet.ShouldProcess($vhd, 'detach')) {
    $script = Join-Path $Root 'diskpart-detach.txt'
    Set-Content -Path $script -Encoding ascii -Value "select vdisk file=`"$vhd`"`ndetach vdisk"
    diskpart /s $script | Out-Null
}
$previousFile = Join-Path $Root 'previous-policy.txt'
$policyKey = 'HKLM:\SOFTWARE\Microsoft\PowerShell\1\ShellIds\Microsoft.PowerShell'
if ((Test-Path $previousFile) -and $PSCmdlet.ShouldProcess($policyKey, 'restore execution policy')) {
    $previous = (Get-Content $previousFile -Raw).Trim()
    if ($previous) { Set-ItemProperty -Path $policyKey -Name ExecutionPolicy -Value $previous }
    else { Remove-ItemProperty -Path $policyKey -Name ExecutionPolicy -ErrorAction SilentlyContinue }
}
Write-Output "lab removed; the folder $Root is left for you to delete"
