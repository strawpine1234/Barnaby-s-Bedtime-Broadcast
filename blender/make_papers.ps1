# Draws the two wall papers that sometimes replace the show poster. All invented.
Add-Type -AssemblyName System.Drawing
$out = Join-Path $PSScriptRoot "textures"
$rng = New-Object Random 5
function New-Page($w, $h, $r, $g, $b) {
    $bmp = New-Object Drawing.Bitmap $w, $h
    $gr = [Drawing.Graphics]::FromImage($bmp)
    $gr.SmoothingMode = 'AntiAlias'; $gr.TextRenderingHint = 'AntiAlias'
    $gr.Clear([Drawing.Color]::FromArgb($r, $g, $b))
    return $bmp, $gr
}
function Draw-Centered($gr, $text, $font, $size, $style, $y, $w, $color) {
    $f = New-Object Drawing.Font $font, $size, ([Drawing.FontStyle]$style), ([Drawing.GraphicsUnit]::Pixel)
    $fmt = New-Object Drawing.StringFormat; $fmt.Alignment = "Center"; $fmt.FormatFlags = "NoWrap, NoClip"
    $brush = New-Object Drawing.SolidBrush $color
    $gr.DrawString($text, $f, $brush, (New-Object Drawing.RectangleF 0, $y, $w, 900), $fmt)
}
# A portrait so blurred and bleached that nobody could be recognised.
function New-Portrait($skin, $hair, $shirt, $long) {
    $p = New-Object Drawing.Bitmap 200, 240
    $g = [Drawing.Graphics]::FromImage($p); $g.SmoothingMode = 'AntiAlias'
    $g.Clear([Drawing.Color]::FromArgb(150, 145, 128))
    $sb = { param($v) New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb($v, $v, [int]($v * 0.92))) }
    if ($long) { $g.FillEllipse((& $sb $hair), 45, 40, 110, 170) }
    $g.FillEllipse((& $sb $shirt), 20, 175, 160, 120)
    $g.FillEllipse((& $sb $hair), 52, 32, 96, 100)
    $g.FillEllipse((& $sb $skin), 62, 58, 76, 104)
    $g.FillEllipse((& $sb 70), 78, 100, 14, 10); $g.FillEllipse((& $sb 70), 109, 100, 14, 10)
    $g.FillEllipse((& $sb 110), 86, 134, 30, 7)
    $small = New-Object Drawing.Bitmap 17, 20
    $s = [Drawing.Graphics]::FromImage($small); $s.InterpolationMode = 'HighQualityBicubic'
    $s.DrawImage($p, 0, 0, 17, 20)
    return $small
}
function Add-Age($bmp, $gr, $w, $h, $n) {
    for ($i = 0; $i -lt $n; $i++) {
        $x = $rng.Next(-80, $w); $y = $rng.Next(-80, $h); $s = $rng.Next(40, 320)
        $b = New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb($rng.Next(4, 16), 80, 52, 20))
        $gr.FillEllipse($b, $x, $y, $s, [int]($s * (0.5 + $rng.NextDouble())))
    }
    # Creases where it was folded.
    foreach ($f in 0.34, 0.67) {
        $gr.DrawLine((New-Object Drawing.Pen ([Drawing.Color]::FromArgb(70, 60, 45, 25)), 4), 0, [int]($h * $f), $w, [int]($h * $f) + 5)
        $gr.DrawLine((New-Object Drawing.Pen ([Drawing.Color]::FromArgb(80, 240, 232, 205)), 3), 0, [int]($h * $f) + 5, $w, [int]($h * $f) + 10)
    }
}
$w = 800; $h = 1120
$faces = @((190, 70, 95, $false), (170, 50, 180, $true), (200, 120, 80, $false), (150, 45, 130, $true), (185, 160, 60, $false))

$bmp, $gr = New-Page $w $h 214 203 168
$ink = [Drawing.Color]::FromArgb(38, 30, 24)
$red = [Drawing.Color]::FromArgb(132, 24, 18)
Draw-Centered $gr "MISSING" "Impact" 178 "Regular" 32 $w $red
$i = 0
foreach ($f in $faces) {
    $face = New-Portrait $f[0] $f[1] $f[2] $f[3]
    $row = [math]::Floor($i / 3); $col = $i % 3
    $x = if ($row -eq 0) { 40 + $col * 250 } else { 165 + $col * 250 }
    $y = 285 + $row * 305
    $gr.InterpolationMode = 'HighQualityBicubic'
    $gr.FillRectangle((New-Object Drawing.SolidBrush $ink), $x - 4, $y - 4, 228, 278)
    $gr.DrawImage($face, (New-Object Drawing.Rectangle $x, $y, 220, 270))
    $i++
}
Draw-Centered $gr "FIVE CHILDREN" "Arial Black" 72 "Regular" 890 $w $ink
Draw-Centered $gr "last seen at a television taping" "Georgia" 42 "Bold" 995 $w $ink
Add-Age $bmp $gr $w $h 60
$bmp.Save("$out\missing.png")

$bmp, $gr = New-Page $w $h 196 188 160
Draw-Centered $gr "The Evening Lantern" "Georgia" 58 "Bold, Italic" 30 $w $ink
$pen = New-Object Drawing.Pen $ink, 5
$gr.DrawLine($pen, 30, 125, 770, 125)
Draw-Centered $gr "STUDIO`nCLOSED" "Impact" 205 "Regular" 120 $w $ink
Draw-Centered $gr "Barnaby's Bedtime Broadcast`nimplicated in disappearances" "Georgia" 46 "Bold" 600 $w $ink
$gr.DrawLine($pen, 30, 735, 770, 735)
# A photograph of the dark building, and columns too small to read.
$gr.FillRectangle((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(96, 92, 80))), 30, 755, 360, 330)
$gr.FillRectangle((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(40, 37, 32))), 70, 860, 280, 225)
$gr.FillRectangle((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(40, 37, 32))), 255, 785, 12, 90)
for ($k = 0; $k -lt 5; $k++) { $gr.FillRectangle((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(150, 144, 120))), 90 + $k * 50, 900, 28, 34) }
$line = New-Object Drawing.Pen ([Drawing.Color]::FromArgb(95, 85, 68)), 7
foreach ($c in 415, 600) { for ($y = 765; $y -lt 1085; $y += 17) { $gr.DrawLine($line, $c, $y, $c + $rng.Next(110, 170), $y) } }
Add-Age $bmp $gr $w $h 60
$bmp.Save("$out\news.png")
