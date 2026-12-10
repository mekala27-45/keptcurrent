BeforeAll {
    Import-Module (Join-Path $PSScriptRoot '..' 'ProviderSync.psm1') -Force
    $script:Fake = Join-Path $PSScriptRoot 'fakes' 'fake-sftp.ps1'
    $script:Pwsh = (Get-Process -Id $PID).Path
}

Describe 'provider sync' {
    BeforeEach {
        $root = Join-Path $TestDrive ([guid]::NewGuid().ToString('N'))
        $outbox = Join-Path $root 'outbox'
        New-Item -ItemType Directory -Force -Path (Join-Path $outbox 'PARTNER01') | Out-Null
        'claim_ref' | Set-Content (Join-Path $outbox 'PARTNER01' 'a.csv')
        'claim_ref' | Set-Content (Join-Path $outbox 'PARTNER01' 'b.csv')
        $sftp = Join-Path $root 'sftp.cmd.ps1'
        "& '$script:Pwsh' -NoProfile -File '$script:Fake' @args; exit `$LASTEXITCODE" | Set-Content $sftp
    }

    It 'lists the csv files waiting for a partner' {
        (Get-OutboxFile -Partner 'PARTNER01' -Outbox $outbox).Name | Should -Be @('a.csv', 'b.csv')
    }

    It 'writes a batch file with one put per file' {
        $files = Get-OutboxFile -Partner 'PARTNER01' -Outbox $outbox
        $batch = New-SftpBatchFile -File $files -RemoteDir '/inbound/PARTNER01' -Path (Join-Path $root 'b.batch')
        (Get-Content $batch.FullName) | Should -HaveCount 4
    }

    It 'moves every sent file' {
        $env:FAKE_SFTP_EXIT = '0'
        $sent = Join-Path $root 'sent'
        Invoke-ProviderSync -Partner 'PARTNER01' -SftpExe $sftp -Outbox $outbox -Sent $sent -WorkDir $root | Should -Be 2
        (Get-ChildItem $sent).Count | Should -Be 2
    }

    It 'reads its settings' {
        (Get-SyncSetting).User | Should -Be 'provider_sync'
    }
}
