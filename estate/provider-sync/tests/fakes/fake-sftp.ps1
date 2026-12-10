# Stands in for sftp.exe in tests. Records its arguments, exits with FAKE_SFTP_EXIT (default 0).
$log = $env:FAKE_SFTP_LOG
if ($log) { ($args -join "`n") | Set-Content -Path $log }
exit [int]($env:FAKE_SFTP_EXIT ?? 0)
