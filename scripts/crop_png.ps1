param(
    [Parameter(Mandatory = $true)][string]$InFile,
    [Parameter(Mandatory = $true)][string]$OutFile,
    [int]$X, [int]$Y, [int]$W, [int]$H, [int]$Scale = 2
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Add-Type -AssemblyName System.Drawing
$src = [System.Drawing.Bitmap]::FromFile($InFile)
$dst = $null
$g = $null
try {
    $dst = New-Object System.Drawing.Bitmap ($W * $Scale), ($H * $Scale)
    $g = [System.Drawing.Graphics]::FromImage($dst)
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
    $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
    $g.DrawImage($src, (New-Object System.Drawing.Rectangle 0, 0, ($W * $Scale), ($H * $Scale)), (New-Object System.Drawing.Rectangle $X, $Y, $W, $H), [System.Drawing.GraphicsUnit]::Pixel)
    $dst.Save($OutFile, [System.Drawing.Imaging.ImageFormat]::Png)
} finally {
    if ($g) { $g.Dispose() }
    if ($dst) { $dst.Dispose() }
    if ($src) { $src.Dispose() }
}
Write-Output "ok $OutFile"
