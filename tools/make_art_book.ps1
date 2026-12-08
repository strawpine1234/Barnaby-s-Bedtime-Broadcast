# Builds the title screen's concept art book: sized copies of earlier renders in assets/art_book.
# The page order and captions are TitleView.ART_BOOK. Run from anywhere.
Add-Type -AssemblyName System.Drawing
$root = Split-Path $PSScriptRoot -Parent
$out = Join-Path $root "assets\art_book"
New-Item -ItemType Directory -Force $out | Out-Null
$jpg = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq "image/jpeg"
$quality = New-Object System.Drawing.Imaging.EncoderParameters 1
$quality.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 90L

# name = source (under blender/). "tall" cuts the empty wall and floor off a full-length shot.
$pages = [ordered]@{
    t2_lineup = "lineup"; t2_barnaby = "full_barnaby"; t2_barnaby_face = "face_barnaby"
    t2_pippin = "full_pippin"; t2_pippin_face = "face_pippin"; t2_odette = "full_odette"; t2_odette_face = "face_odette"
    t2_wallace = "full_wallace"; t2_wallace_face = "face_wallace"; t2_understudy = "full_understudy"; t2_understudy_face = "face_understudy"
    early_group = "preview\barn_cast"; early_barnaby = "preview\barn_cast_barnaby|tall"; early_barnaby_face = "preview\barn_cast_barnaby_close"
    early_hank = "preview\barn_cast_hank|tall"; early_hank_face = "preview\barn_cast_hank_close"
    early_ricky_bird = "preview\barn_cast_ricky|tall"; early_ricky_cowboy = "preview\barn_cast_ricky_w|tall"; early_ricky_joints = "preview\barn_cast_ricky_n|tall"
    early_sally = "preview\barn_cast_sally|tall"; early_sally_face = "preview\barn_cast_sally_close"
    early_sally_ears = "preview\barn_cast_sally_close_c"; early_sally_jaw = "preview\barn_cast_sally_close_d"
    barn_front = "preview\lineup_front"; barn_angle = "preview\lineup_angle"
}
foreach ($name in $pages.Keys) {
    $source, $cut = $pages[$name] -split "\|"
    $image = [System.Drawing.Image]::FromFile((Join-Path $root "blender\$source.png"))
    $from = New-Object System.Drawing.Rectangle 0, 0, $image.Width, $image.Height
    if ($cut -eq "tall") { $from = New-Object System.Drawing.Rectangle 0, ([int]($image.Height * 0.17)), $image.Width, ([int]($image.Height * 0.69)) }
    $scale = [math]::Min(1.0, [math]::Min(1120 / $from.Width, 640 / $from.Height))
    $copy = New-Object System.Drawing.Bitmap ([int]($from.Width * $scale)), ([int]($from.Height * $scale))
    $g = [System.Drawing.Graphics]::FromImage($copy)
    $g.InterpolationMode = "HighQualityBicubic"
    $g.DrawImage($image, (New-Object System.Drawing.Rectangle 0, 0, $copy.Width, $copy.Height), $from, "Pixel")
    $copy.Save((Join-Path $out "$name.jpg"), $jpg, $quality)
    $g.Dispose(); $copy.Dispose(); $image.Dispose()
}
"$($pages.Count) pages in $out"
