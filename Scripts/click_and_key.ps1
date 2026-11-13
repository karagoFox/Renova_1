Add-Type -AssemblyName System.Windows.Forms
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class Win32 {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint flags, uint dx, uint dy, uint data, IntPtr extra);
    public const uint LEFTDOWN = 0x02;
    public const uint LEFTUP = 0x04;
}
'@
$p = Get-Process -Id 8376 -ErrorAction SilentlyContinue
if ($p) {
    [Win32]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
    Start-Sleep -Milliseconds 800
    [Win32]::SetCursorPos(770, 600) | Out-Null
    Start-Sleep -Milliseconds 300
    [Win32]::mouse_event([Win32]::LEFTDOWN, 0, 0, 0, [IntPtr]::Zero)
    Start-Sleep -Milliseconds 80
    [Win32]::mouse_event([Win32]::LEFTUP, 0, 0, 0, [IntPtr]::Zero)
    Start-Sleep -Milliseconds 500
    [System.Windows.Forms.SendKeys]::SendWait('e')
    Write-Output 'clicked + sent e'
} else {
    Write-Output 'no process 8376'
}
