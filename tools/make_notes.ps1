# Draws the six notes as sheets of paper: assets/notes/note_1.png to note_6.png.
# The words match ObjectiveData.MEMOS; anything that only describes the paper
# (blurred names, underlining, the signature) is drawn rather than written.
Add-Type -AssemblyName System.Drawing
$out = Join-Path $PSScriptRoot "../assets/notes"
New-Item -ItemType Directory -Force $out | Out-Null
$W = 1100; $H = 1360

function Color($a, $r, $g, $b) { [System.Drawing.Color]::FromArgb($a, $r, $g, $b) }
function Brush($a, $r, $g, $b) { New-Object System.Drawing.SolidBrush (Color $a $r $g $b) }
function Pen($a, $r, $g, $b, $w) {
    $p = New-Object System.Drawing.Pen (Color $a $r $g $b), $w
    $p.StartCap = "Round"; $p.EndCap = "Round"; $p
}
function Font($name, $size, $style = "Regular") { New-Object System.Drawing.Font $name, $size, ([System.Drawing.FontStyle]$style), ([System.Drawing.GraphicsUnit]::Pixel) }

# Writes wrapped text and returns where the next line may start.
function Write-Block($text, $font, $brush, $x, $y, $width, $align = "Near") {
    $f = New-Object System.Drawing.StringFormat
    $f.Alignment = [System.Drawing.StringAlignment]$align
    $size = $g.MeasureString($text, $font, [int]$width, $f)
    $g.DrawString($text, $font, $brush, (New-Object System.Drawing.RectangleF $x, $y, $width, ($size.Height + 20)), $f)
    $y + $size.Height
}

# A hand-drawn line: slightly unsteady.
function Stroke($pen, $x0, $y0, $x1, $y1) {
    $pts = foreach ($i in 0..6) {
        $t = $i / 6
        New-Object System.Drawing.PointF ($x0 + ($x1 - $x0) * $t), ($y0 + ($y1 - $y0) * $t + $rng.Next(-3, 4))
    }
    $g.DrawCurve($pen, [System.Drawing.PointF[]]$pts)
}

# Soft copy of a picture: shrunk by this much, to be blown up again when drawn.
function Soften($from, $by) {
    $small = New-Object System.Drawing.Bitmap ([math]::Max(2, [int]($from.Width / $by))), ([math]::Max(2, [int]($from.Height / $by)))
    $s = [System.Drawing.Graphics]::FromImage($small)
    $s.InterpolationMode = "HighQualityBilinear"
    $s.DrawImage($from, 0, 0, $small.Width, $small.Height)
    $s.Dispose()
    $small
}

# Draws part of a picture at a fraction of its strength.
function Wash($image, $x, $y, $w, $h, $strength, $srcY = 0, $srcH = 0) {
    if ($srcH -eq 0) { $srcH = $image.Height }
    $m = New-Object System.Drawing.Imaging.ColorMatrix
    $m.Matrix33 = $strength
    $a = New-Object System.Drawing.Imaging.ImageAttributes
    $a.SetColorMatrix($m)
    $a.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
    $g.DrawImage($image, (New-Object System.Drawing.Rectangle ([int]$x), ([int]$y), ([int]$w), ([int]$h)), 0, $srcY, $image.Width, $srcH, ([System.Drawing.GraphicsUnit]::Pixel), $a)
    $a.Dispose()
}

# A word that water got to: the ink swollen, dragged about, run downwards, and a tide mark left round it.
function Fuzzy($text, $font, $brush, $x, $y) {
    $size = $g.MeasureString($text, $font)
    $w = [int]$size.Width + 40; $h = [int]$size.Height + 24
    $full = New-Object System.Drawing.Bitmap $w, $h
    $s = [System.Drawing.Graphics]::FromImage($full)
    $s.TextRenderingHint = "AntiAlias"
    $s.DrawString($text, $font, $brush, 20, 12)
    $s.Dispose()
    $bleed = Soften $full 24
    $soft = Soften $full 15
    $left = $x - 20; $top = $y - 12
    Wash $bleed ($left - 8) ($top - 5) ($w + 16) ($h + 12) 0.8
    Wash $bleed ($left + 3) ($top + 12) $w ($h * 1.25) 0.4 # Run downwards.
    $rows = 6
    foreach ($k in 0..($rows - 1)) { # Dragged sideways, unevenly.
        $from = [int]($soft.Height * $k / $rows); $to = [int]($soft.Height * ($k + 1) / $rows)
        if ($to -le $from) { continue }
        Wash $soft ($left + $rng.Next(-7, 8)) ($top + $h * $from / $soft.Height) ($w + $rng.Next(-8, 14)) ([math]::Ceiling($h * ($to - $from) / $soft.Height)) 0.85 $from ($to - $from)
    }
    $pts = foreach ($i in 0..13) {
        $a = $i / 14 * 2 * [math]::PI
        $r = 0.82 + $rng.NextDouble() * 0.36
        New-Object System.Drawing.PointF ($left + $w / 2 + [math]::Cos($a) * $w * 0.52 * $r), ($top + $h / 2 + [math]::Sin($a) * $h * 0.62 * $r)
    }
    $g.FillClosedCurve((Brush 16 120 100 70), [System.Drawing.PointF[]]$pts)
    $g.DrawClosedCurve((Pen 24 120 85 45 3), [System.Drawing.PointF[]]$pts)
    $full.Dispose(); $bleed.Dispose(); $soft.Dispose()
}

function New-Paper($base, $ruled, $tilt) {
    $script:bmp = New-Object System.Drawing.Bitmap $W, $H
    $script:g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = "AntiAlias"; $g.TextRenderingHint = "AntiAliasGridFit"; $g.InterpolationMode = "HighQualityBicubic"
    $g.TranslateTransform($W / 2, $H / 2); $g.RotateTransform($tilt); $g.TranslateTransform(-$W / 2, -$H / 2)
    $edge = @()
    foreach ($i in 0..20) { $edge += New-Object System.Drawing.PointF (50 + 50 * $i), (40 + $rng.Next(-4, 5)) }
    foreach ($i in 1..25) { $edge += New-Object System.Drawing.PointF (1050 + $rng.Next(-4, 5)), (40 + 51 * $i) }
    foreach ($i in 19..0) { $edge += New-Object System.Drawing.PointF (50 + 50 * $i), (1315 + $rng.Next(-7, 8)) }
    foreach ($i in 24..1) { $edge += New-Object System.Drawing.PointF (50 + $rng.Next(-4, 5)), (40 + 51 * $i) }
    $poly = [System.Drawing.PointF[]]$edge
    $g.TranslateTransform(12, 16); $g.FillPolygon((Brush 120 0 0 0), $poly); $g.TranslateTransform(-12, -16)
    $g.FillPolygon((Brush 255 $base[0] $base[1] $base[2]), $poly)
    $clip = New-Object System.Drawing.Drawing2D.GraphicsPath
    $clip.AddPolygon($poly)
    $g.SetClip($clip)
    foreach ($i in 1..2600) { $g.FillEllipse((Brush ($rng.Next(8, 34)) 90 65 35), $rng.Next(50, 1050), $rng.Next(40, 1320), $rng.Next(1, 5), $rng.Next(1, 5)) }
    foreach ($i in 1..7) { # Stains.
        $x = $rng.Next(40, 900); $y = $rng.Next(40, 1200); $r = $rng.Next(80, 260)
        foreach ($k in 1..6) { $g.FillEllipse((Brush 6 130 90 40), $x + $k * 5, $y + $k * 4, $r - $k * 10, $r - $k * 9) }
    }
    foreach ($i in 0..40) { # Browned edges.
        $g.DrawPolygon((Pen 3 95 55 25 ($i * 3 + 2)), $poly)
    }
    if ($ruled) {
        foreach ($i in 0..19) { $g.DrawLine((Pen 70 80 110 140 2), 50, 215 + $i * 55, 1050, 215 + $i * 55) }
        $g.DrawLine((Pen 80 170 60 55 2), 135, 40, 135, 1320)
    }
    $g.DrawLine((Pen 28 80 55 30 3), 50, 470, 1050, 478) # Folds from being pocketed.
    $g.DrawLine((Pen 40 255 250 230 2), 50, 474, 1050, 482)
    $g.DrawLine((Pen 28 80 55 30 3), 50, 900, 1050, 893)
    $g.DrawLine((Pen 40 255 250 230 2), 50, 904, 1050, 897)
}

function Save-Paper($n) {
    $g.Dispose()
    $bmp.Save((Join-Path $out "note_$n.png"), [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
}

$ink = Brush 235 38 30 26
$blue = Brush 235 28 38 78
$red = Brush 225 150 30 25

# 1: an office memorandum, typed.
$rng = New-Object System.Random 11
New-Paper @(212, 199, 162) $false -0.8
$y = Write-Block "MEMORANDUM" (Font "Courier New" 74 "Bold") $ink 110 120 880 "Center"
$g.DrawLine((Pen 200 40 30 25 4), 130, $y + 10, 970, $y + 10)
$y = Write-Block "To: all floor staff." (Font "Courier New" 48 "Bold") $ink 130 ($y + 55) 840
$null = Write-Block "The hosts stay switched on overnight from now on. Restarting them costs us a morning and I don't care what the maintenance workers say about `"wear and tear`".`n`nNobody is to be on the floor alone with them... just in case..." (Font "Courier New" 46) $ink 130 ($y + 40) 850
$g.DrawEllipse((Pen 130 150 30 25 6), 720, 1140, 250, 100)
$null = Write-Block "INTERNAL" (Font "Arial" 38 "Bold") (Brush 140 150 30 25) 720 1168 250 "Center"
Save-Paper 1

# 2: the maintenance log, written by hand on ruled paper.
$rng = New-Object System.Random 22
New-Paper @(218, 210, 184) $true 0.9
$null = Write-Block "Maintenance log." (Font "Segoe Print" 56 "Bold") $blue 160 110 860
$null = Write-Block "The owl is scared of the light again. Might be the optical sensors. Why the hell does the owl need to be like a real owl? None of these dumb kids care.`n`nI was told the hosts are 'only being friendly' and to stop writing things down.`n`nHypocrites." (Font "Segoe Print" 41) $blue 160 235 870
Stroke (Pen 200 28 38 78 4) 170 1205 420 1195
Save-Paper 2

# 3: the audience list, five names underlined, and what someone wrote across it.
$rng = New-Object System.Random 33
New-Paper @(222, 214, 188) $false -0.5
$y = Write-Block "AUDIENCE LIST" (Font "Courier New" 70 "Bold") $ink 110 115 880 "Center"
$y = Write-Block "final taping" (Font "Courier New" 46) $ink 110 $y 880 "Center"
$g.DrawLine((Pen 200 40 30 25 4), 130, $y + 15, 970, $y + 15)
$marked = 2, 3, 5, 8, 9
$names = "John Smith", "Mary Johnson", "David Brown", "Susan Miller", "Michael Davis", "Linda Wilson",
    "James Taylor", "Karen Anderson", "Robert Thomas", "Lisa Martin", "William Clark"
$null = Write-Block "Date:" (Font "Courier New" 34) $ink 700 70 130
Fuzzy "10/14/1987" (Font "Courier New" 34 "Bold") $ink 815 64
foreach ($k in 1..11) {
    $row = 300 + ($k - 1) * 70
    $null = Write-Block "$k." (Font "Courier New" 38) $ink 140 ($row + 6) 100
    $name = $names[$k - 1]
    $len = $g.MeasureString($name, (Font "Segoe Print" 40)).Width
    Fuzzy $name (Font "Segoe Print" 40) $ink 240 ($row - 12)
    $g.DrawLine((Pen 60 60 45 30 2), 235, $row + 58, 940, $row + 58)
    if ($marked -contains $k) { Stroke (Pen 220 160 30 25 6) 232 ($row + 55) (250 + $len) ($row + 51) }
}
$g.TranslateTransform(560, 1170); $g.RotateTransform(-9)
$null = Write-Block "say they went home early" (Font "Ink Free" 62 "Bold") $red -440 -45 880 "Center"
$g.ResetTransform()
Save-Paper 3

# 4: the order about the tapes.
$rng = New-Object System.Random 44
New-Paper @(208, 196, 164) $false 0.6
$y = Write-Block "FROM THE DIRECTOR" (Font "Courier New" 58 "Bold") $ink 110 125 880 "Center"
$g.DrawLine((Pen 200 40 30 25 4), 130, $y + 12, 970, $y + 12)
$y = Write-Block "Tapes of the final taping are to be collected and wiped" (Font "Courier New" 48) $ink 130 ($y + 60) 850
$y = Write-Block "AT ALL COSTS." (Font "Courier New" 86 "Bold") $ink 110 ($y + 45) 880 "Center"
foreach ($i in 0..2) { Stroke (Pen 225 165 25 20 8) (215 + $i * 9) ($y + 4 + $i * 21) (885 - $i * 6) ($y - 4 + $i * 21) }
$null = Write-Block "If the police ask, we never record rehearsals.`n`nRefusal means termination and barring from any of Barnaby's establishments." (Font "Courier New" 46) $ink 130 ($y + 110) 850
Save-Paper 4

# 5: a letter, never posted.
$rng = New-Object System.Random 55
New-Paper @(224, 216, 192) $false -1.2
$null = Write-Block "They went in for a `"zero day flaw`" but no one was told what it was." (Font "Segoe Script" 44) $ink 130 170 850
$null = Write-Block "They weren't in the workshop..." (Font "Segoe Script" 44) $ink 130 500 850
$null = Write-Block "We knew, and we left them running." (Font "Segoe Script" 44) $ink 130 700 850
$g.TranslateTransform(130, 960); $g.RotateTransform(-3)
$null = Write-Block "Jesus Christ, we knew..." (Font "Segoe Script" 56 "Bold") $ink 0 0 900
$g.ResetTransform()
foreach ($i in 1..5) { # Where drops fell on it.
    $x = $rng.Next(180, 880); $yy = $rng.Next(820, 1230); $r = $rng.Next(34, 66)
    $g.FillEllipse((Brush 30 90 80 70), $x, $yy, $r, [int]($r * 1.15))
    $g.DrawEllipse((Pen 60 110 85 55 3), $x, $yy, $r, [int]($r * 1.15))
}
Save-Paper 5

# 6: the station manager's signed statement.
$rng = New-Object System.Random 66
New-Paper @(226, 220, 200) $false 0.4
$y = Write-Block "STATEMENT" (Font "Times New Roman" 80 "Bold") $ink 110 125 880 "Center"
$y = Write-Block "of the station manager" (Font "Times New Roman" 42 "Italic") $ink 110 $y 880 "Center"
$g.DrawLine((Pen 200 40 30 25 3), 200, $y + 20, 900, $y + 20)
$null = Write-Block "`"I had no idea the hosts were unsafe. I kept the show on the air.`"" (Font "Times New Roman" 58) $ink 150 ($y + 110) 800
$g.DrawLine((Pen 200 40 30 25 3), 520, 1050, 950, 1050)
$pts = foreach ($i in 0..26) { New-Object System.Drawing.PointF (540 + $i * 14 + $rng.Next(-20, 21)), (1015 + $rng.Next(-48, 30)) }
$g.DrawCurve((Pen 235 28 38 78 4), [System.Drawing.PointF[]]$pts, 0.7)
Stroke (Pen 235 28 38 78 4) 545 1040 930 1005
Fuzzy "Richard Jones" (Font "Times New Roman" 40) $ink 615 1054
$null = Write-Block "Station Manager" (Font "Times New Roman" 34 "Italic") $ink 520 1100 430 "Center"
$null = Write-Block "Dated:" (Font "Times New Roman" 40) $ink 130 1150 200
Fuzzy "November 3, 1987" (Font "Ink Free" 50 "Bold") $blue 270 1136
$g.DrawLine((Pen 160 40 30 25 2), 270, 1205, 840, 1205)
Save-Paper 6
