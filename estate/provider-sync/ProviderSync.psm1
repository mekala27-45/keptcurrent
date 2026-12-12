# Provider sync: push the day's provider files to each partner by SFTP, then move them to sent.

# PS-05: a partner code is two to twenty upper case letters and digits. Anything else is refused
# by ValidatePattern before it can reach a path.

function Get-SyncSetting {
    [CmdletBinding()]
    param()
    # PS-04: no password in the script. sftp -b runs in batch mode, which signs in with the key
    # of the account that runs the task, so the job needs no password at all.
    # PS-03: rooted folders, beside the module unless the environment names others.
    $outbox = if ($env:PROVIDER_SYNC_OUTBOX) { $env:PROVIDER_SYNC_OUTBOX } else { Join-Path $PSScriptRoot 'outbox' }
    $sent = if ($env:PROVIDER_SYNC_SENT) { $env:PROVIDER_SYNC_SENT } else { Join-Path $PSScriptRoot 'sent' }
    [pscustomobject]@{
        HostName = 'sftp.partner.keptcurrent.example'
        User     = 'provider_sync'
        Outbox   = [System.IO.Path]::GetFullPath($outbox)
        Sent     = [System.IO.Path]::GetFullPath($sent)
    }
}

function Get-OutboxFile {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)] [ValidatePattern('^[A-Z0-9]{2,20}$')] [string] $Partner,
        [string] $Outbox = (Get-SyncSetting).Outbox
    )
    $folder = Join-Path $Outbox $Partner
    Get-ChildItem -Path $folder -File -Filter '*.csv' | Sort-Object Name
}

function New-SftpBatchFile {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)] [System.IO.FileInfo[]] $File,
        [Parameter(Mandatory)] [string] $RemoteDir,
        [Parameter(Mandatory)] [string] $Path
    )
    $lines = @("cd $RemoteDir") + ($File | ForEach-Object { "put `"$($_.FullName)`"" }) + @('bye')
    Set-Content -Path $Path -Value $lines -Encoding ascii
    Get-Item $Path
}

function Invoke-SftpUpload {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)] [string] $SftpExe,
        [Parameter(Mandatory)] [string] $BatchFile,
        [Parameter(Mandatory)] [string] $User,
        [Parameter(Mandatory)] [string] $HostName
    )
    # PS-06: the call operator with each value as its own argument. Nothing is built into a
    # string and run, so a space or a quote in a path or a name stays part of that value.
    & $SftpExe -b $BatchFile "$User@$HostName"
    # PS-02: a failed upload stops the sync here, before any file moves to sent.
    if ($LASTEXITCODE -ne 0) {
        throw "sftp exited with code $LASTEXITCODE; the files stay in the outbox"
    }
    $true
}

function Move-ToSent {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)] [System.IO.FileInfo[]] $File,
        [Parameter(Mandatory)] [string] $Sent
    )
    $moved = 0
    foreach ($f in $File) {
        # PS-01: a file that cannot be moved stops the run with the reason, instead of being skipped.
        try {
            Move-Item -Path $f.FullName -Destination $Sent -ErrorAction Stop
        }
        catch {
            throw "could not move $($f.FullName) to ${Sent}: $($_.Exception.Message)"
        }
        $moved++
    }
    $moved
}

function Invoke-ProviderSync {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)] [ValidatePattern('^[A-Z0-9]{2,20}$')] [string] $Partner,
        [Parameter(Mandatory)] [string] $SftpExe,
        [string] $Outbox = (Get-SyncSetting).Outbox,
        [string] $Sent = (Get-SyncSetting).Sent,
        [string] $WorkDir = [System.IO.Path]::GetTempPath()
    )
    $settings = Get-SyncSetting
    $files = @(Get-OutboxFile -Partner $Partner -Outbox $Outbox)
    if ($files.Count -eq 0) { return 0 }
    $batch = New-SftpBatchFile -File $files -RemoteDir "/inbound/$Partner" -Path (Join-Path $WorkDir "sync-$Partner.batch")
    $null = Invoke-SftpUpload -SftpExe $SftpExe -BatchFile $batch.FullName -User $settings.User -HostName $settings.HostName
    New-Item -ItemType Directory -Force -Path $Sent | Out-Null
    Move-ToSent -File $files -Sent $Sent
}

Export-ModuleMember -Function Get-SyncSetting, Get-OutboxFile, New-SftpBatchFile, Invoke-SftpUpload, Move-ToSent, Invoke-ProviderSync
