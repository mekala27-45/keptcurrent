# Nightly transfer: copy the export to the outbound drop with a manifest of size and SHA-256.
[CmdletBinding()]
param([Parameter(Mandatory)] [string] $Root)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'LabJob.psm1') -Force
$source = Join-Path $Root ('out\export\claims-{0}.csv' -f (Get-Date -Format 'yyyyMMdd'))
if (-not (Test-Path -LiteralPath $source)) {
    Write-JobLog -Root $Root -Job 'transfer' -Message "nothing to send: $source"
    exit 2
}
$folder = New-OutputFolder (Join-Path $Root 'out\transfer')
$target = Join-Path $folder (Split-Path $source -Leaf)
Copy-Item -LiteralPath $source -Destination "$target.part" -Force
Move-Item -LiteralPath "$target.part" -Destination $target -Force
$item = Get-Item -LiteralPath $target
$manifest = [pscustomobject]@{ file = $item.Name; bytes = $item.Length; sha256 = (Get-FileHash -LiteralPath $target).Hash }
Write-CsvFile -Rows @($manifest) -Path (Join-Path $folder 'manifest.csv') -Header 'file', 'bytes', 'sha256'
Write-JobLog -Root $Root -Job 'transfer' -Message "sent $($item.Name), $($item.Length) bytes"
exit 0
