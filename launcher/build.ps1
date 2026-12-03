# Rebuilds "Barnaby's Bedtime Broadcast.exe" with Barnaby's face as its icon.
Add-Type -AssemblyName System.Drawing
$here = $PSScriptRoot; $game = Split-Path $here
$src = [Drawing.Image]::FromFile("$game\assets\jumpscares\barnaby_06.png")
$icon = New-Object Drawing.Bitmap 256, 256
$g = [Drawing.Graphics]::FromImage($icon); $g.InterpolationMode = 'HighQualityBicubic'
$side = $src.Height
$from = New-Object Drawing.Rectangle (($src.Width - $side) / 2), 0, $side, $side
$g.DrawImage($src, (New-Object Drawing.Rectangle 0, 0, 256, 256), $from, 'Pixel')
$png = New-Object IO.MemoryStream; $icon.Save($png, [Drawing.Imaging.ImageFormat]::Png); $src.Dispose()
$icon.Save("$here\icon.png")
# An .ico holding one 256 px PNG.
$w = New-Object IO.BinaryWriter ([IO.File]::Create("$here\icon.ico"))
$w.Write([uint16]0); $w.Write([uint16]1); $w.Write([uint16]1)
$w.Write([byte]0); $w.Write([byte]0); $w.Write([byte]0); $w.Write([byte]0)
$w.Write([uint16]1); $w.Write([uint16]32); $w.Write([uint32]$png.Length); $w.Write([uint32]22)
$w.Write($png.ToArray()); $w.Close()
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe /reference:System.Windows.Forms.dll `
  "/win32icon:$here\icon.ico" "/out:$game\Barnaby's Bedtime Broadcast.exe" "$here\Launcher.cs"
