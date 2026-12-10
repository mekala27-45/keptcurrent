# PS11 reference answer
function Get-TaskSummary {
    [CmdletBinding()]
    param([Parameter(Mandatory)] [string] $Path)
    [xml] $x = Get-Content -Raw -LiteralPath $Path
    $ns = [System.Xml.XmlNamespaceManager]::new($x.NameTable)
    $ns.AddNamespace('t', 'http://schemas.microsoft.com/windows/2004/02/mit/task')
    $pick = { param($q) $x.SelectSingleNode($q, $ns).InnerText }
    [pscustomobject]@{
        Command          = & $pick '//t:Exec/t:Command'
        Arguments        = & $pick '//t:Exec/t:Arguments'
        WorkingDirectory = & $pick '//t:Exec/t:WorkingDirectory'
        Start            = [datetime](& $pick '//t:Triggers/*/t:StartBoundary')
        TimeLimit        = [System.Xml.XmlConvert]::ToTimeSpan((& $pick '//t:Settings/t:ExecutionTimeLimit'))
        Instances        = & $pick '//t:Settings/t:MultipleInstancesPolicy'
    }
}
