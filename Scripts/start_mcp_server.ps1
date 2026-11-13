Add-Type -AssemblyName System.Windows.Forms
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class U32 {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h, int x, int y, int w, int he, bool repaint);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, IntPtr e);
    public const uint DOWN = 0x02;
    public const uint UP = 0x04;
    public struct RECT { public int Left; public int Top; public int Right; public int Bottom; }
}
'@
$p = Get-Process -Id 13016 -ErrorAction SilentlyContinue
if (-not $p) { Write-Output 'no editor'; exit 1 }
[U32]::MoveWindow($p.MainWindowHandle, 0, 0, 1920, 1160, $true) | Out-Null
Start-Sleep -Milliseconds 800
[U32]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
Start-Sleep -Milliseconds 800
$r = New-Object U32+RECT
[U32]::GetWindowRect($p.MainWindowHandle, [ref]$r) | Out-Null
Write-Output ("rect: {0},{1} {2}x{3}" -f $r.Left, $r.Top, ($r.Right-$r.Left), ($r.Bottom-$r.Top))
# Cmd-текстбокс: клиентские координаты ~(470, 1145) при окне 1920x1160
$cx = $r.Left + 470
$cy = $r.Top + 1145
[U32]::SetCursorPos($cx, $cy) | Out-Null
Start-Sleep -Milliseconds 300
[U32]::mouse_event([U32]::DOWN, 0, 0, 0, [IntPtr]::Zero)
Start-Sleep -Milliseconds 60
[U32]::mouse_event([U32]::UP, 0, 0, 0, [IntPtr]::Zero)
Start-Sleep -Milliseconds 400
[System.Windows.Forms.SendKeys]::SendWait('ModelContextProtocol.StartServer')
Start-Sleep -Milliseconds 200
[System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
Write-Output 'command sent'
