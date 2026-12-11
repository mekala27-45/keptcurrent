# Send one file to the transfers lab with the OpenSSH sftp client and verify it before the rename.
# Lab only: generated accounts, keys and files. Windows PowerShell 5.1 and PowerShell 7.
# Exit 0 sent or already there, 1 failed. The last line names the layer and says what to do.
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $File,
    [Parameter(Mandatory)] [string] $Manifest,
    [Parameter(Mandatory)] [string] $Account,
    [Parameter(Mandatory)] [string] $KeyFile,
    [Parameter(Mandatory)] [string] $KnownHosts,
    [string] $HostName = '127.0.0.1',
    [int] $Port = 22,
    [string] $Folder = '/inbound'
)
$ErrorActionPreference = 'Stop'

function Stop-Layer([string] $Layer, [string] $Message) {
    Write-Output "FAILED at ${Layer}: $Message"
    exit 1
}

function Invoke-Sftp([string[]] $Commands) {
    $batch = New-TemporaryFile
    Set-Content -LiteralPath $batch -Value $Commands
    $sftpArgs = @('-b', $batch, '-P', $Port, '-i', $KeyFile, '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=yes',
        '-o', "UserKnownHostsFile=$KnownHosts", '-o', 'IdentitiesOnly=yes', "$Account@$HostName")
    $out = & sftp @sftpArgs 2>&1 | Out-String
    $code = $LASTEXITCODE
    Remove-Item -LiteralPath $batch -Force
    [pscustomobject]@{ Code = $code; Text = $out }
}

$name = Split-Path -Leaf $File
$entry = (Get-Content -Raw -LiteralPath $Manifest | ConvertFrom-Json).files.$name
if (-not $entry) { Stop-Layer 'verification' "$name is not in the manifest. Nothing was sent." }
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $File).Hash.ToLowerInvariant()
if ((Get-Item -LiteralPath $File).Length -ne $entry.size -or $hash -ne $entry.sha256) {
    Stop-Layer 'verification' "The local $name does not match the manifest. Nothing was sent."
}

if ($IsLinux -or $IsMacOS) {
    $mode = (& stat -c '%a' $KeyFile).Trim()
    if ($mode -notmatch '00$') { Stop-Layer 'key file' "$KeyFile can be read by other users (mode $mode). Set it to 0600." }
}

try { $null = [System.Net.Dns]::GetHostAddresses($HostName) }
catch { Stop-Layer 'name' "$HostName does not resolve. Check the host name and the DNS entry." }

$tcp = [System.Net.Sockets.TcpClient]::new()
try { if (-not $tcp.ConnectAsync($HostName, $Port).Wait(5000)) { throw 'timeout' } }
catch { Stop-Layer 'port' "Nothing answers on $HostName port $Port. Check the server runs and a firewall allows the port." }
finally { $tcp.Dispose() }

$probe = Invoke-Sftp @("ls -1a $Folder")
if ($probe.Text -match 'IDENTIFICATION HAS CHANGED|Host key verification failed') {
    Stop-Layer 'host key' "The server key for ${HostName}:$Port changed or is not pinned. Stop. Confirm the new key with the partner before you trust it."
}
if ($probe.Text -match 'Permission denied \(publickey') {
    Stop-Layer 'sign in' "The server refused the key for account $Account. Check the public key is installed and the account is not locked."
}
if ($probe.Text -match 'No such file|not found') {
    Stop-Layer 'permission' "Folder $Folder does not exist for account $Account. Each account is locked to its own folder."
}
if ($probe.Code -ne 0) { Stop-Layer 'transfer' "sftp failed: $($probe.Text.Trim())" }

$temp = ".$name.part"
$existing = @($probe.Text -split "`r?`n" | Where-Object { $_.Trim() } | ForEach-Object { ($_.Trim() -split "/")[-1] })
$check = Join-Path ([System.IO.Path]::GetTempPath()) ("kc-verify-" + [guid]::NewGuid())
if ($existing -contains $name) {
    $null = Invoke-Sftp @("get $Folder/$name $check")
    $same = (Get-FileHash -Algorithm SHA256 -LiteralPath $check).Hash.ToLowerInvariant() -eq $entry.sha256
    Remove-Item -LiteralPath $check -Force
    if ($same) { Write-Output "already there: $name"; exit 0 }
    Stop-Layer 'verification' "A different $name is already on the server. It was not overwritten. Ask the partner which copy is right."
}

$put = Invoke-Sftp @("-rm $Folder/$temp", "put $File $Folder/$temp", "get $Folder/$temp $check")
if ($put.Code -ne 0) { Stop-Layer 'transfer' "The upload of $name did not finish. The partial copy keeps its temporary name. Run it again." }
$got = (Get-FileHash -Algorithm SHA256 -LiteralPath $check).Hash.ToLowerInvariant()
Remove-Item -LiteralPath $check -Force
if ($got -ne $entry.sha256) {
    $null = Invoke-Sftp @("rm $Folder/$temp")
    Stop-Layer 'verification' "$name arrived with a wrong checksum. The bad copy was removed. Send it again."
}
$done = Invoke-Sftp @("rename $Folder/$temp $Folder/$name")
if ($done.Code -ne 0) { Stop-Layer 'transfer' "The rename to $name failed: $($done.Text.Trim())" }
Write-Output "sent: $name, $($entry.size) bytes, sha256 $($entry.sha256)"
exit 0
