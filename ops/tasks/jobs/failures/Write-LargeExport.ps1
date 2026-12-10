# Planted failure F10: writes a large export to a volume too small for it; a full disk exits 112.
[CmdletBinding()]
param([Parameter(Mandatory)] [string] $Root, [Parameter(Mandatory)] [string] $OutDir, [int] $Megabytes = 64)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\LabJob.psm1') -Force
$path = Join-Path $OutDir ('large-export-{0}.csv' -f (Get-Date -Format 'yyyyMMdd'))
$line = 'CLM-0000000001,M100001,PRV0001,' + ('9' * 990)
try {
    $writer = [System.IO.StreamWriter]::new($path)
    try {
        $writer.WriteLine('claim_ref,member_id,provider_id,amount')
        for ($i = 0; $i -lt $Megabytes * 1024; $i++) { $writer.WriteLine($line) }
    }
    finally { $writer.Dispose() }
}
catch [System.IO.IOException] {
    if (($_.Exception.HResult -band 0xFFFF) -eq 112) {
        Write-JobLog -Root $Root -Job 'large-export' -Message "the volume holding $OutDir is full"
        Remove-Item -LiteralPath $path -ErrorAction SilentlyContinue
        exit 112
    }
    throw
}
exit 0
