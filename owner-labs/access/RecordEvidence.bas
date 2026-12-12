Attribute VB_Name = "RecordEvidence"
' Owner lab: Access. Writes the evidence the checker reads. Do not change this module.
' Run RecordAccessEvidence from the Immediate window once ClaimTools is fixed:
'   RecordAccessEvidence "C:\path\to\keptcurrent\evidence\owner-labs\access"
Option Compare Database
Option Explicit

Public Sub RecordAccessEvidence(ByVal folder As String)
    Dim f As Integer, ref As Object, line As String
    If Right$(folder, 1) <> "\" Then folder = folder & "\"
    MkDirAll folder
    Application.SaveAsText acModule, "ClaimTools", folder & "ClaimTools.bas"

    f = FreeFile
    Open folder & "references.txt" For Output As #f
    For Each ref In Application.References
        line = ref.Name & vbTab & ref.Major & "." & ref.Minor & vbTab & IIf(ref.IsBroken, "BROKEN", "ok")
        Print #f, line
    Next ref
    Close #f

    f = FreeFile
    Open folder & "runs.txt" For Output As #f
    Print #f, "access" & vbTab & Application.Version
    Print #f, RunOne("MarkPaid")
    Print #f, RunOne("MarkPaid again")
    Print #f, RunOne("ExportPended")
    Print #f, RunOne("ExportPended again")
    Close #f
    Debug.Print "evidence written to " & folder
End Sub

Private Function RunOne(ByVal what As String) As String
    Dim result As Variant, claimId As Long
    On Error GoTo Failed
    Select Case what
        Case "MarkPaid", "MarkPaid again"
            claimId = DMin("claim_id", "dbo_claim", "status = 'PENDED'")
            result = Application.Run("MarkPaid", claimId)
            RunOne = what & vbTab & CStr(result) & vbTab & DLookup("status", "dbo_claim", "claim_id = " & claimId)
        Case Else
            result = Application.Run("ExportPended")
            RunOne = what & vbTab & CStr(result) & vbTab & DCount("*", "dbo_claim", "status = 'PENDED'")
    End Select
    Exit Function
Failed:
    RunOne = what & vbTab & "ERROR " & Err.Number & vbTab & Err.Description
End Function

Private Sub MkDirAll(ByVal folder As String)
    Dim parts() As String, i As Long, path As String
    parts = Split(folder, "\")
    For i = 0 To UBound(parts)
        If Len(parts(i)) Then
            path = path & parts(i) & "\"
            If Len(Dir(path, vbDirectory)) = 0 Then MkDir path
        End If
    Next i
End Sub
