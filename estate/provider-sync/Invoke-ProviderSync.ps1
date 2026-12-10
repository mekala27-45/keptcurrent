# Entry point the scheduled task runs.
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $Partner,
    [string] $SftpExe = 'sftp'
)
Import-Module (Join-Path $PSScriptRoot 'ProviderSync.psm1') -Force
$moved = Invoke-ProviderSync -Partner $Partner -SftpExe $SftpExe
Write-Output "moved $moved files for $Partner"
