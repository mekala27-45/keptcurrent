# Practice checks. Each fails on main until its finding is fixed.
# Run: Invoke-Pester -Path estate/provider-sync/tests/practice -TagFilter Practice
BeforeAll {
    Import-Module (Join-Path $PSScriptRoot '..' '..' 'ProviderSync.psm1') -Force
    $script:Fake = Join-Path $PSScriptRoot '..' 'fakes' 'fake-sftp.ps1'
    $script:Pwsh = (Get-Process -Id $PID).Path
    $script:Source = Get-Content -Raw (Join-Path $PSScriptRoot '..' '..' 'ProviderSync.psm1')
}

Describe 'provider sync practice' -Tag 'Practice' {
    BeforeEach {
        $root = Join-Path $TestDrive ([guid]::NewGuid().ToString('N'))
        $outbox = Join-Path $root 'outbox'
        New-Item -ItemType Directory -Force -Path (Join-Path $outbox 'PARTNER01') | Out-Null
        'claim_ref' | Set-Content (Join-Path $outbox 'PARTNER01' 'a.csv')
        $sftp = Join-Path $root 'sftp.cmd.ps1'
        "& '$script:Pwsh' -NoProfile -File '$script:Fake' @args; exit `$LASTEXITCODE" | Set-Content $sftp
    }

    It 'PS-01 a file that cannot be moved is reported, not ignored' {
        $file = Get-Item (Join-Path $outbox 'PARTNER01' 'a.csv')
        { Move-ToSent -File $file -Sent (Join-Path $root 'no' 'such' 'folder' 'x.csv') } | Should -Throw
    }

    It 'PS-02 a failed upload stops the sync and leaves the files in the outbox' {
        $env:FAKE_SFTP_EXIT = '4'
        try {
            { Invoke-ProviderSync -Partner 'PARTNER01' -SftpExe $sftp -Outbox $outbox -Sent (Join-Path $root 'sent') -WorkDir $root } | Should -Throw
        }
        finally { $env:FAKE_SFTP_EXIT = '0' }
        Test-Path (Join-Path $outbox 'PARTNER01' 'a.csv') | Should -BeTrue
    }

    It 'PS-03 default folders do not depend on the working folder' {
        $s = Get-SyncSetting
        [System.IO.Path]::IsPathRooted($s.Outbox) | Should -BeTrue
        [System.IO.Path]::IsPathRooted($s.Sent) | Should -BeTrue
    }

    It 'PS-04 the password is not written in the script' {
        $script:Source | Should -Not -Match 'AsPlainText'
    }

    It 'PS-05 a partner name that is not a partner code is refused' {
        { Get-OutboxFile -Partner '..\..\Windows' -Outbox $outbox } | Should -Throw
    }

    It 'PS-06 the upload command is not built from a string' {
        $script:Source | Should -Not -Match 'Invoke-Expression'
        $env:FAKE_SFTP_EXIT = '0'
        $env:FAKE_SFTP_LOG = Join-Path $root 'args.txt'
        try {
            Invoke-SftpUpload -SftpExe $sftp -BatchFile (Join-Path $root 'my batch.txt') -User 'u' -HostName 'h' | Out-Null
            (Get-Content $env:FAKE_SFTP_LOG) | Should -Contain (Join-Path $root 'my batch.txt')
        }
        finally { Remove-Item Env:\FAKE_SFTP_LOG }
    }
}
