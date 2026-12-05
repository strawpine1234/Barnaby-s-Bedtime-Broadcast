# Draws the bubble lettering for the TV and the two storybook covers.
# Writes assets/title/*.png and blender/textures/book_*.png.
Add-Type -AssemblyName System.Drawing
$root = Split-Path -Parent $PSScriptRoot
$out = Join-Path $root "assets\title"
New-Item -ItemType Directory -Force $out | Out-Null

function Color($hex, $a = 255) {
    $c = [Drawing.ColorTranslator]::FromHtml($hex)
    [Drawing.Color]::FromArgb($a, $c.R, $c.G, $c.B)
}

function New-Canvas($w, $h) {
    $script:bmp = New-Object Drawing.Bitmap $w, $h
    $g = [Drawing.Graphics]::FromImage($script:bmp)
    $g.SmoothingMode = "AntiAlias"
    $g
}

# One line of inflated letters, centred on (cx, cy). Each letter bobs and tips a little.
function Write-Bubble($g, $text, $cx, $cy, $size, $fat, $edge, $dark, $light, $palette = $null) {
    $family = New-Object Drawing.FontFamily "Comic Sans MS"
    $format = [Drawing.StringFormat]::GenericTypographic
    $font = New-Object Drawing.Font $family, $size, ([Drawing.FontStyle]::Bold), ([Drawing.GraphicsUnit]::Pixel)
    $gap = $fat * 0.62
    $widths = @()
    $total = 0
    foreach ($ch in $text.ToCharArray()) {
        $w = if ($ch -eq ' ') { $size * 0.3 } else { $g.MeasureString([string]$ch, $font, 9999, $format).Width + $gap }
        $widths += $w
        $total += $w
    }
    $x = $cx - $total / 2
    $letters = @()
    for ($i = 0; $i -lt $text.Length; $i++) {
        $ch = [string]$text[$i]
        if ($ch -ne ' ') {
            $path = New-Object Drawing.Drawing2D.GraphicsPath
            $path.AddString($ch, $family, 1, $size, (New-Object Drawing.PointF 0, 0), $format)
            $m = New-Object Drawing.Drawing2D.Matrix
            $m.Translate($x + $gap / 2, $cy - $size * 0.72 + [Math]::Sin($i * 1.9) * $size * 0.035)
            $m.RotateAt([Math]::Sin($i * 2.7 + 1) * 4, (New-Object Drawing.PointF ($widths[$i] / 2), ($size * 0.7)))
            $path.Transform($m)
            $letters += ,@($path, $i)
        }
        $x += $widths[$i]
    }
    $stroke = {
        param($path, $color, $width, $dx, $dy)
        $s = $g.Save()
        $g.TranslateTransform($dx, $dy)
        $pen = New-Object Drawing.Pen $color, $width
        $pen.LineJoin = "Round"; $pen.StartCap = "Round"; $pen.EndCap = "Round"
        $g.DrawPath($pen, $path)
        $g.FillPath((New-Object Drawing.SolidBrush $color), $path)
        $g.Restore($s)
    }
    # All the outlines first, so no letter's outline cuts into its neighbour.
    foreach ($l in $letters) { & $stroke $l[0] (Color $edge) ($fat * 1.75) ($fat * 0.12) ($fat * 0.3) }
    foreach ($l in $letters) {
        $d = $dark; $b = $light
        if ($palette) { $pair = $palette[$l[1] % $palette.Count]; $d = $pair[0]; $b = $pair[1] }
        $from = Color $d; $to = Color $b
        for ($k = 0; $k -le 10; $k++) {
            $t = $k / 10
            $c = [Drawing.Color]::FromArgb(255,
                [int]($from.R + ($to.R - $from.R) * $t), [int]($from.G + ($to.G - $from.G) * $t), [int]($from.B + ($to.B - $from.B) * $t))
            & $stroke $l[0] $c ([Math]::Max(0.5, $fat * (1.1 - 0.95 * $t))) (-$fat * 0.1 * $t) (-$fat * 0.16 * $t)
        }
        # A wet little shine near the top left of each letter.
        $r = $l[0].GetBounds()
        $s = $g.Save()
        $g.SetClip((New-Object Drawing.RectangleF ($r.X - $fat), ($r.Y - $fat), ($r.Width * 0.62 + $fat), ($r.Height * 0.36 + $fat)))
        $pen = New-Object Drawing.Pen (Color "#ffffff" 150), ($fat * 0.16)
        $pen.LineJoin = "Round"
        $g.TranslateTransform(-$fat * 0.2, -$fat * 0.24)
        $g.DrawPath($pen, $l[0])
        $g.Restore($s)
    }
}

function Rounded($x, $y, $w, $h, $r) {
    $p = New-Object Drawing.Drawing2D.GraphicsPath
    $p.AddArc($x, $y, 2 * $r, 2 * $r, 180, 90)
    $p.AddArc($x + $w - 2 * $r, $y, 2 * $r, 2 * $r, 270, 90)
    $p.AddArc($x + $w - 2 * $r, $y + $h - 2 * $r, 2 * $r, 2 * $r, 0, 90)
    $p.AddArc($x, $y + $h - 2 * $r, 2 * $r, 2 * $r, 90, 90)
    $p.CloseFigure()
    $p
}

# --- On the television ------------------------------------------------------

$nursery = @(@("#b8862b", "#ffe9a6"), @("#b5523a", "#ffc3a4"), @("#4a7d8c", "#c9eef2"), @("#6f8a3c", "#e2f0b0"))
$g = New-Canvas 1120 660
Write-Bubble $g "Barnaby's" 560 125 150 32 "#0b0d1c" "" "" $nursery
Write-Bubble $g "Bedtime" 560 330 150 32 "#0b0d1c" "" "" $nursery
Write-Bubble $g "Broadcast!" 560 530 160 34 "#0b0d1c" "#b8862b" "#ffeeb8"
$bmp.Save("$out\title.png"); $g.Dispose()

$g = New-Canvas 480 170
$p = Rounded 14 14 452 136 62
$g.FillPath((New-Object Drawing.SolidBrush (Color "#0b0d1c")), $p)
$p = Rounded 24 22 432 118 56
$g.FillPath((New-Object Drawing.SolidBrush (Color "#a8452f")), $p)
$p = Rounded 32 26 416 100 48
$g.FillPath((New-Object Drawing.SolidBrush (Color "#d2694a")), $p)
Write-Bubble $g "START" 240 78 84 16 "#2a0d0a" "#c9a45a" "#fff6d8"
$bmp.Save("$out\start.png"); $g.Dispose()

# --- Storybook spines -------------------------------------------------------

function Draw-Spine($name, $text, $cloth, $trim, $seed, $ink) {
    $w = 1520; $h = 320
    $g = New-Canvas $w $h
    $rng = New-Object Random $seed
    $g.Clear((Color $cloth))
    # Gilt bands near each end, and a cream title label between them.
    foreach ($x in @(46, 84, ($w - 100), ($w - 62))) { $g.FillRectangle((New-Object Drawing.SolidBrush (Color $trim 220)), $x, 0, 16, $h) }
    $g.FillPath((New-Object Drawing.SolidBrush (Color "#17110c")), (Rounded 150 28 1220 264 70))
    $g.FillPath((New-Object Drawing.SolidBrush (Color "#b79a62")), (Rounded 162 36 1196 248 64))
    $g.FillPath((New-Object Drawing.SolidBrush (Color "#eadbb0")), (Rounded 176 46 1168 228 56))
    Write-Bubble $g $text 760 168 150 24 "#1c120d" $cloth $ink
    # Wear.
    for ($k = 0; $k -lt 700; $k++) {
        $x = $rng.Next($w); $y = $rng.Next($h); $l = $rng.Next(2, 22)
        $a = $rng.Next(8, 46)
        $c = if ($rng.Next(3)) { Color "#140e0a" $a } else { Color "#d8c8a0" ([int]($a * 0.6)) }
        $g.DrawLine((New-Object Drawing.Pen $c, ($rng.Next(1, 4))), $x, $y, $x + $rng.Next(-$l, $l), $y + $rng.Next(-$l, $l))
    }
    $bmp.Save("$root/blender/textures/spine_$name.png"); $g.Dispose()
}

Draw-Spine "settings" "SETTINGS" "#5d2320" "#c79a4a" 4 "#e0603f"
Draw-Spine "fullscreen" "FULL SCREEN" "#1f3f4d" "#c79a4a" 9 "#58b0cc"
Draw-Spine "art" "CONCEPT ART" "#2c4426" "#c79a4a" 15 "#8fb85a"
Draw-Spine "credits" "CREDITS" "#41294d" "#c79a4a" 21 "#a77cc4"
