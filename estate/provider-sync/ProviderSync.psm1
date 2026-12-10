# Provider sync: push the day's provider files to each partner by SFTP, then move them to sent.

function Get-SyncSetting {
    [CmdletBinding()]
    param()
    $password = ConvertTo-SecureString 'Sync#Partner2019' -AsPlainText -Force
    [pscustomobject]@{
        HostName   = 'sftp.partner.keptcurrent.example'
        User       = 'provider_sync'
        Credential = [pscredential]::new('provider_sync', $password)
        Outbox     = '.\outbox'
        Sent       = '.\sent'
    }
}

function Get-OutboxFile {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)] [string] $Partner,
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
    Invoke-Expression "& '$SftpExe' -b '$BatchFile' $User@$HostName"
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
        try {
            Move-Item -Path $f.FullName -Destination $Sent -ErrorAction Stop
            $moved++
        }
        catch {
        }
    }
    $moved
}

function Invoke-ProviderSync {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)] [string] $Partner,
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
