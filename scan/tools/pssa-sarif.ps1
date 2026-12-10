# Runs PSScriptAnalyzer on a folder and writes SARIF 2.1.0, one result per diagnostic.
param(
    [Parameter(Mandatory)] [string] $Path,
    [Parameter(Mandatory)] [string] $OutFile
)
$ErrorActionPreference = 'Stop'
Import-Module PSScriptAnalyzer
$module = Get-Module PSScriptAnalyzer
$diagnostics = @(Invoke-ScriptAnalyzer -Path $Path -Recurse -Severity Error, Warning, Information)
$rules = @{}
$results = foreach ($d in $diagnostics) {
    $rules[$d.RuleName] = @{ id = $d.RuleName; shortDescription = @{ text = $d.RuleName } }
    @{
        ruleId     = $d.RuleName
        level      = switch ($d.Severity.ToString()) { 'Error' { 'error' } 'Warning' { 'warning' } default { 'note' } }
        message    = @{ text = $d.Message }
        properties = @{ severity = $d.Severity.ToString() }
        locations  = @(@{ physicalLocation = @{
            artifactLocation = @{ uri = $d.ScriptPath }
            region           = @{ startLine = [int]$d.Line }
        } })
    }
}
$sarif = @{
    version = '2.1.0'
    '$schema' = 'https://json.schemastore.org/sarif-2.1.0.json'
    runs = @(@{
        tool    = @{ driver = @{ name = 'PSScriptAnalyzer'; version = $module.Version.ToString(); rules = @($rules.Values) } }
        results = @($results)
    })
}
$sarif | ConvertTo-Json -Depth 12 | Set-Content -Path $OutFile -Encoding utf8
