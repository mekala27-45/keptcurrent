# Shared helpers for the lab jobs. Windows PowerShell 5.1 and PowerShell 7 both load it.
# Exit codes: 0 done, 2 input missing, 3 input malformed, 112 output volume full.

Set-StrictMode -Version Latest

function Write-JobLog {
    [CmdletBinding()]
    param([Parameter(Mandatory)] [string] $Root, [Parameter(Mandatory)] [string] $Job, [Parameter(Mandatory)] [string] $Message)
    $folder = Join-Path $Root 'logs'
    if (-not (Test-Path -LiteralPath $folder)) { $null = New-Item -ItemType Directory -Path $folder -Force }
    $line = '{0} {1} {2}' -f (Get-Date -Format 's'), $Job, $Message
    Add-Content -LiteralPath (Join-Path $folder "$Job.log") -Value $line
}

function New-OutputFolder {
    [CmdletBinding(SupportsShouldProcess)]
    [OutputType([string])]
    param([Parameter(Mandatory)] [string] $Path)
    if (-not (Test-Path -LiteralPath $Path) -and $PSCmdlet.ShouldProcess($Path, 'create folder')) {
        $null = New-Item -ItemType Directory -Path $Path -Force
    }
    $Path
}

function Get-GeneratedClaim {
    <# Generated claim rows, the same rows for the same seed. No real identifier of any kind. #>
    [CmdletBinding()]
    [OutputType([pscustomobject])]
    param([int] $Count = 50, [int] $Seed = 20261210)
    $random = [System.Random]::new($Seed)
    for ($i = 1; $i -le $Count; $i++) {
        [pscustomobject]@{
            claim_ref   = 'CLM-{0:D10}' -f $i
            member_id   = 'M{0:D6}' -f (100000 + $random.Next(1, 900))
            provider_id = 'PRV{0:D4}' -f $random.Next(1, 40)
            amount      = [math]::Round(20 + $random.NextDouble() * 480, 2)
        }
    }
}

function Write-CsvFile {
    [CmdletBinding(SupportsShouldProcess)]
    param([Parameter(Mandatory)] [AllowEmptyCollection()] [object[]] $Rows, [Parameter(Mandatory)] [string] $Path,
          [Parameter(Mandatory)] [string[]] $Header)
    if (-not $PSCmdlet.ShouldProcess($Path, 'write csv')) { return }
    $lines = @($Header -join ',') + @($Rows | ForEach-Object { $r = $_; ($Header | ForEach-Object { $r.$_ }) -join ',' })
    [System.IO.File]::WriteAllLines($Path, [string[]]$lines)
}

Export-ModuleMember -Function Write-JobLog, New-OutputFolder, Get-GeneratedClaim, Write-CsvFile
