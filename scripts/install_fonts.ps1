<#
.SYNOPSIS
  Install official Google Sans Flex & Google Sans Code (SIL OFL 1.1) for the current Windows user.
.DESCRIPTION
  T3 Code blocks external @import / url() rules in Custom CSS by design, so typography must be
  installed on the OS and selected in Settings -> Appearance -> Typography.
  This script downloads the variable TrueType fonts directly from github.com/google/fonts (OFL),
  installs them into %LOCALAPPDATA%\Microsoft\Windows\Fonts, registers them in HKCU, and notifies
  running Windows applications via WM_FONTCHANGE.
#>
[CmdletBinding()]
param(
    [switch]$Force
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$fontsDir = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
$regPath  = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'

if (-not (Test-Path -LiteralPath $fontsDir)) {
    New-Item -ItemType Directory -Path $fontsDir -Force | Out-Null
}
if (-not (Test-Path -LiteralPath $regPath)) {
    New-Item -Path $regPath -Force | Out-Null
}

$fontsCommit = '38f49ace70adb7c6cfa5953562eba3fd59a01cb7'
$fontSpecs = @(
    @{
        Name   = 'Google Sans Flex (TrueType)'
        File   = 'GoogleSansFlex.ttf'
        Url    = "https://raw.githubusercontent.com/google/fonts/$fontsCommit/ofl/googlesansflex/GoogleSansFlex%5BROND%2Copsz%2Cslnt%2Cwdth%2Cwght%5D.ttf"
        Sha256 = 'a9ac770798857d5e8ac593ced42b22e40a7c08cec98319f92b0eccc2783a77ba'
    },
    @{
        Name   = 'Google Sans Code (TrueType)'
        File   = 'GoogleSansCode.ttf'
        Url    = "https://raw.githubusercontent.com/google/fonts/$fontsCommit/ofl/googlesanscode/GoogleSansCode%5Bwght%5D.ttf"
        Sha256 = 'c9649573afcd966f61096b1e9c3c3115e7b54315ca2adf9839c6f8b17d5f8e1f'
    },
    @{
        Name   = 'Google Sans Code Italic (TrueType)'
        File   = 'GoogleSansCode-Italic.ttf'
        Url    = "https://raw.githubusercontent.com/google/fonts/$fontsCommit/ofl/googlesanscode/GoogleSansCode-Italic%5Bwght%5D.ttf"
        Sha256 = 'bdf116292f27aca16e2aefb5534042a25f244d3a9187a521ce97fc2117a4a844'
    }
)

Add-Type -Namespace Win32 -Name FontNotify -MemberDefinition @'
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)]
public static extern int AddFontResourceW(string lpFileName);

[DllImport("user32.dll", SetLastError = true, CharSet = CharSet.Auto)]
public static extern IntPtr SendMessageTimeoutW(
    IntPtr hWnd, uint Msg, UIntPtr wParam, IntPtr lParam,
    uint fuFlags, uint uTimeout, out UIntPtr lpdwResult);
'@

$installed = 0
foreach ($spec in $fontSpecs) {
    $dest = Join-Path $fontsDir $spec.File
    if ($Force -or -not (Test-Path -LiteralPath $dest)) {
        Write-Host "Downloading $($spec.File)..."
        $tmp = Join-Path $fontsDir (".{0}.{1}.tmp" -f $spec.File, [System.IO.Path]::GetRandomFileName())
        try {
            Invoke-WebRequest -Uri $spec.Url -OutFile $tmp -UseBasicParsing
            $actualHash = (Get-FileHash -LiteralPath $tmp -Algorithm SHA256).Hash.ToLowerInvariant()
            if ($actualHash -ne $spec.Sha256) {
                throw "SHA-256 mismatch for $($spec.File): expected $($spec.Sha256), got $actualHash"
            }
            Move-Item -LiteralPath $tmp -Destination $dest -Force
            $installed++
        } finally {
            if (Test-Path -LiteralPath $tmp) {
                Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
            }
        }
    } else {
        Write-Host "Already present: $($spec.File)"
    }

    Set-ItemProperty -Path $regPath -Name $spec.Name -Value $dest
    [void][Win32.FontNotify]::AddFontResourceW($dest)
}

# Broadcast WM_FONTCHANGE (0x001D) to HWND_BROADCAST (0xFFFF)
$res = [UIntPtr]::Zero
[void][Win32.FontNotify]::SendMessageTimeoutW([IntPtr]0xFFFF, 0x001D, [UIntPtr]::Zero, [IntPtr]::Zero, 0x0002, 1000, [ref]$res)

Write-Host ""
Write-Host "Installed/registered Google Sans Flex & Google Sans Code (OFL 1.1) for user '$env:USERNAME'."
Write-Host "In T3 Code -> Settings -> Appearance -> Typography:"
Write-Host "  - Interface font: Google Sans Flex"
Write-Host "  - Code font:      Google Sans Code"
Write-Host "Restart T3 Code if the new font families do not appear immediately."
