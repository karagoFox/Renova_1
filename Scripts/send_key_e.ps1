Add-Type -AssemblyName System.Windows.Forms
Add-Type '[System.Runtime.InteropServices.DllImport("user32.dll")] public static extern bool SetForegroundWindow(System.IntPtr h);' -Name W -Namespace U
$p = Get-Process -Id 8376 -ErrorAction SilentlyContinue
if ($p) {
    [U.W]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
    Start-Sleep -Milliseconds 700
    [System.Windows.Forms.SendKeys]::SendWait('e')
    Write-Output 'sent e'
} else {
    Write-Output 'no process 8376'
}
