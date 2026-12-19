Attribute VB_Name = "ClaimTools"
' Owner lab: Access. A small module over linked tables, with five planted faults.
' Generated data only. Find each fault, fix it, and record the evidence.
Option Compare Database
Option Explicit

Private Const EXPORT_PATH As String = "C:\Users\jsmith\Desktop\pended-claims.csv"

' Mark one claim as paid. Returns True when the row was updated.
Public Function MarkPaid(ByVal claimId As Long) As Boolean
    Dim rs As DAO.Recordset
    On Error Resume Next
    Set rs = CurrentDb.OpenRecordset( _
        "SELECT status FROM dbo_claim WHERE claim_id = " & claimId, dbOpenSnapshot)
    rs.Edit
    rs!status = "PAID"
    rs.Update
    rs.Close
    MarkPaid = True
End Function

' Write every pended claim to a CSV file and return how many rows were written.
Public Function ExportPended() As Long
    Dim fso As Scripting.FileSystemObject
    Dim rs As DAO.Recordset
    Dim n As Long
    On Error GoTo Failed
    Set fso = New Scripting.FileSystemObject
    If fso.FileExists(EXPORT_PATH) Then fso.DeleteFile EXPORT_PATH
    Open EXPORT_PATH For Output Lock Read Write As #1
    Print #1, "claim_id,member_id,amount"
    Set rs = CurrentDb.OpenRecordset( _
        "SELECT claim_id, member_id, amount FROM dbo_claim WHERE status = 'PENDED'", dbOpenSnapshot)
    Do Until rs.EOF
        Print #1, rs!claim_id & "," & rs!member_id & "," & rs!amount
        n = n + 1
        rs.MoveNext
    Loop
    rs.Close
    ExportPended = n
    Exit Function
Failed:
    ExportPended = -1
End Function
