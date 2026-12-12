<#
.SYNOPSIS
Record that the Bitbucket mirror matches GitHub and that its pipeline ran once.

.DESCRIPTION
Compares the branch heads on origin and on the Bitbucket remote with git ls-remote, and keeps
the pipeline address and result you read on the Bitbucket page. Writes
evidence/owner-labs/bitbucket.json. It sends nothing to either remote.
#>
[CmdletBinding()]
param(
    [string] $Remote = 'bitbucket',
    [Parameter(Mandatory)] [string] $PipelineUrl,
    [Parameter(Mandatory)] [ValidateSet('SUCCESSFUL', 'FAILED', 'ERROR', 'STOPPED')] [string] $Result
)
$ErrorActionPreference = 'Stop'
$root = (git rev-parse --show-toplevel).Trim()
$out = Join-Path $root 'evidence/owner-labs/bitbucket.json'
New-Item -ItemType Directory -Force -Path (Split-Path $out) | Out-Null

function Get-Heads([string] $Name) {
    $heads = [ordered]@{}
    git ls-remote --heads $Name | ForEach-Object {
        $sha, $ref = $_ -split '\s+'
        $heads[$ref -replace '^refs/heads/', ''] = $sha
    }
    $heads
}

[ordered]@{
    lab          = 'bitbucket'
    github       = Get-Heads 'origin'
    bitbucket    = Get-Heads $Remote
    pipeline_url = $PipelineUrl
    result       = $Result
    pipeline_file = (git rev-parse HEAD:bitbucket-pipelines.yml).Trim()
    recorded     = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
} | ConvertTo-Json -Depth 4 | Set-Content -Path $out -Encoding utf8
Write-Host "recorded in $out"
