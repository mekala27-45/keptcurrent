<#
.SYNOPSIS
Read what the Kafka and PySpark lab left behind and record it for the owner lab checker.

.DESCRIPTION
Run from this folder once you have created the topic, produced the events, consumed them with the
group kc-lab into out/consumed.jsonl, and run the job into out/totals.json. It changes nothing in
Kafka. It writes evidence/owner-labs/kafka-pyspark.json. Generated data only.
#>
[CmdletBinding()]
param([string] $Topic = 'claim-events', [string] $Group = 'kc-lab')
$ErrorActionPreference = 'Stop'
$root = (git rev-parse --show-toplevel).Trim()
$out = Join-Path $root 'evidence/owner-labs/kafka-pyspark.json'
New-Item -ItemType Directory -Force -Path (Split-Path $out) | Out-Null
$bin = '/opt/kafka/bin'
$server = '--bootstrap-server', 'localhost:9092'

$offsets = docker compose exec -T kafka "$bin/kafka-get-offsets.sh" @server --topic $Topic |
    Where-Object { $_ -match "^$Topic`:\d+:\d+$" } |
    ForEach-Object { $p = $_ -split ':'; [ordered]@{ partition = [int]$p[1]; end_offset = [long]$p[2] } }

$lag = docker compose exec -T kafka "$bin/kafka-consumer-groups.sh" @server --describe --group $Group |
    Where-Object { $_ -match "^\s*$Group\s+$Topic\s+\d+" } |
    ForEach-Object {
        $c = ($_.Trim() -split '\s+')
        [ordered]@{ partition = [int]$c[2]; current = $c[3]; end = $c[4]; lag = $c[5] }
    }

$version = (docker compose exec -T kafka "$bin/kafka-topics.sh" --version | Select-Object -First 1).Trim()
$consumed = @(Get-Content (Join-Path $PSScriptRoot 'out/consumed.jsonl') | Where-Object { $_.Trim() }).Count
$totals = Get-Content (Join-Path $PSScriptRoot 'out/totals.json') -Raw | ConvertFrom-Json

[ordered]@{
    lab        = 'kafka-pyspark'
    topic      = $Topic
    group      = $Group
    kafka      = $version
    partitions = @($offsets)
    consumers  = @($lag)
    consumed   = $consumed
    job        = $totals
    recorded   = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
} | ConvertTo-Json -Depth 6 | Set-Content -Path $out -Encoding utf8
Write-Host "recorded in $out"
