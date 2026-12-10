# PS14 reference answer
function New-BatchFile {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)] [string[]] $Files,
        [Parameter(Mandatory)] [ValidatePattern('^/[A-Za-z0-9/_-]*$')] [string] $RemoteDir,
        [Parameter(Mandatory)] [string] $Path
    )
    $lines = @("cd $RemoteDir") + ($Files | ForEach-Object { 'put "' + $_ + '"' }) + @('bye')
    Set-Content -LiteralPath $Path -Value $lines -Encoding ascii
}
