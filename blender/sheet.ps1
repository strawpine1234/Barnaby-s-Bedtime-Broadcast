# Joins images into one labelled contact sheet: sheet.ps1 out.png a.png b.png ...
Add-Type -AssemblyName System.Drawing
$out = $args[0]; $files = $args[1..($args.Count-1)]
$rows = [math]::Ceiling($files.Count / 2)
$b = New-Object Drawing.Bitmap 1280, ($rows * 360); $g = [Drawing.Graphics]::FromImage($b)
$font = New-Object Drawing.Font "Arial", 13
for ($i = 0; $i -lt $files.Count; $i++) {
  $im = [Drawing.Image]::FromFile($files[$i]); $x = ($i % 2) * 640; $y = [math]::Floor($i / 2) * 360
  $g.DrawImage($im, $x, $y, 640, 360); $im.Dispose()
  $g.DrawString([IO.Path]::GetFileNameWithoutExtension($files[$i]), $font, [Drawing.Brushes]::Yellow, $x + 6, $y + 6)
}
$b.Save($out); $b.Dispose()
