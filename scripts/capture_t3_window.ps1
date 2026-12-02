param(
    [Parameter(Mandatory = $true)][string]$OutFile,
    [string]$InstallDir = (Join-Path $env:LOCALAPPDATA 'Programs\t3code')
)
# Captures only the T3 Code desktop window (PrintWindow with PW_RENDERFULLCONTENT),
# even if other windows overlap it. Nothing else on screen is captured.
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class T3WinCap {
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT rect);
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hWnd, IntPtr hdc, uint flags);
    [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr hWnd);
}
"@

$proc = Get-Process | Where-Object { $_.MainWindowHandle -ne 0 -and $_.Path -like (Join-Path $InstallDir '*') } | Select-Object -First 1
if (-not $proc) { Write-Output 'T3 Code window not found'; exit 2 }
$h = $proc.MainWindowHandle
if ([T3WinCap]::IsIconic($h)) { Write-Output 'T3 Code window is minimized'; exit 3 }
$r = New-Object T3WinCap+RECT
[void][T3WinCap]::GetWindowRect($h, [ref]$r)
$w = $r.Right - $r.Left; $hgt = $r.Bottom - $r.Top
$bmp = New-Object System.Drawing.Bitmap $w, $hgt
$g = [System.Drawing.Graphics]::FromImage($bmp)
$hdc = $g.GetHdc()
$ok = [T3WinCap]::PrintWindow($h, $hdc, 2)
$g.ReleaseHdc($hdc); $g.Dispose()
if (-not $ok) {
    $bmp.Dispose()
    Write-Error 'PrintWindow failed to capture T3 Code window'
    exit 4
}
$bmp.Save($OutFile, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
Write-Output ("process={0} size={1}x{2} printOk={3}" -f $proc.ProcessName, $w, $hgt, $ok)

