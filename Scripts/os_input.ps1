param(
  [int]$X = -1,
  [int]$Y = -1,
  [string]$TypeText = "",
  [string]$Key = "",
  [int]$ClickCount = 1,
  [switch]$Double
)
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$signature = @'
[DllImport("user32.dll")]
public static extern bool SetCursorPos(int X, int Y);
[DllImport("user32.dll")]
public static extern void mouse_event(uint dwFlags, uint dx, uint dy, uint dwData, int dwExtraInfo);
[DllImport("user32.dll")]
public static extern bool GetCursorPos(out POINT lpPoint);
public struct POINT { public int X; public int Y; }
'@
Add-Type -MemberDefinition $signature -Name Win32 -Namespace Native
$MOUSEEVENTF_LEFTDOWN = 0x0002
$MOUSEEVENTF_LEFTUP = 0x0004
if ($X -ge 0 -and $Y -ge 0) {
  [Native.Win32]::SetCursorPos($X, $Y) | Out-Null
  Start-Sleep -Milliseconds 120
  $n = 1
  if ($Double) { $n = 2 }
  for ($i = 0; $i -lt $n; $i++) {
    [Native.Win32]::mouse_event($MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
    Start-Sleep -Milliseconds 60
    [Native.Win32]::mouse_event($MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
    Start-Sleep -Milliseconds 120
  }
}
if ($TypeText -ne "") {
  [System.Windows.Forms.SendKeys]::SendWait($TypeText)
  Start-Sleep -Milliseconds 200
}
if ($Key -ne "") {
  [System.Windows.Forms.SendKeys]::SendWait($Key)
  Start-Sleep -Milliseconds 200
}
$pt = New-Object Native.Win32+POINT
[Native.Win32]::GetCursorPos([ref]$pt) | Out-Null
Write-Output ("cursor=" + $pt.X + "," + $pt.Y)
