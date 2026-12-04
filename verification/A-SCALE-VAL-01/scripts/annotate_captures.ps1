# A-SCALE-VAL-01: draws measurement marks onto the raw 1280x720 Unity frames (System.Drawing) and saves compact JPEGs.
#   cyan  = mannequin height 1.80 m (feet -> head)      red    = eye line 1.675 m
#   yellow = Unity collider measurement (V clear height / H clear width)   orange = fixed Blender-measured reference segment (Z)
param([Parameter(Mandatory)] [string]$Raw, [Parameter(Mandatory)] [string]$Meta, [Parameter(Mandatory)] [string]$Dest, [int]$Quality = 85)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
New-Item -ItemType Directory -Force $Dest | Out-Null
$m = [IO.File]::ReadAllText($Meta) | ConvertFrom-Json
$inv = [Globalization.CultureInfo]::InvariantCulture
$enc = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq "image/jpeg" }
$ep = New-Object Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object Drawing.Imaging.EncoderParameter ([Drawing.Imaging.Encoder]::Quality), ([long]$Quality)
$font = New-Object Drawing.Font "Consolas", 11, ([Drawing.FontStyle]::Bold), ([Drawing.GraphicsUnit]::Pixel)
$fontH = New-Object Drawing.Font "Consolas", 13, ([Drawing.FontStyle]::Bold), ([Drawing.GraphicsUnit]::Pixel)
$bg = New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(190, 0, 0, 0))

function Fmt($v) { if ($null -eq $v) { "n/a" } else { ([double]$v).ToString("0.000", $inv) } }
function Ok($p) { $null -ne $p -and [double]$p[2] -gt 0 }
function Label($g, [string]$t, [double]$x, [double]$y, $color) {
    $sz = $g.MeasureString($t, $font)
    $x = [Math]::Min([Math]::Max($x, 2.0), 1278.0 - $sz.Width); $y = [Math]::Min([Math]::Max($y, 40.0), 716.0 - $sz.Height)
    $g.FillRectangle($bg, [single]$x, [single]$y, $sz.Width, $sz.Height)
    $g.DrawString($t, $font, (New-Object Drawing.SolidBrush $color), [single]$x, [single]$y)
}
function Seg($g, $a, $b, $color, [string]$text) {
    if (-not ((Ok $a) -and (Ok $b))) { return $false }
    $pen = New-Object Drawing.Pen $color, 2.5
    $ax = [single]$a[0]; $ay = [single]$a[1]; $bx = [single]$b[0]; $by = [single]$b[1]
    $g.DrawLine($pen, $ax, $ay, $bx, $by)
    $dx = $bx - $ax; $dy = $by - $ay; $len = [Math]::Max([Math]::Sqrt($dx * $dx + $dy * $dy), 1.0)
    $nx = [single](-$dy / $len * 6); $ny = [single]($dx / $len * 6)
    $g.DrawLine($pen, $ax - $nx, $ay - $ny, $ax + $nx, $ay + $ny); $g.DrawLine($pen, $bx - $nx, $by - $ny, $bx + $nx, $by + $ny)
    if ($text) { Label $g $text (($ax + $bx) / 2 + 8) (($ay + $by) / 2 - 8) $color }
    return $true
}

foreach ($s in $m.shots) {
    $src = Join-Path $Raw "$($s.id).png"
    if (-not (Test-Path $src)) { Write-Host "missing $src"; continue }
    $img = [Drawing.Image]::FromFile($src); $bmp = New-Object Drawing.Bitmap $img; $img.Dispose()
    $g = [Drawing.Graphics]::FromImage($bmp); $g.SmoothingMode = "AntiAlias"; $g.TextRenderingHint = "AntiAliasGridFit"
    $f = $s.mannequin_feet_blender; $c = $s.camera_blender; $l = $s.look_at_blender
    $g.FillRectangle($bg, 0, 0, 1280, 36)
    $g.DrawString("$($s.id): $($s.label)", $fontH, [Drawing.Brushes]::White, 6, 2)
    $g.DrawString(("mannequin feet (Blender) {0}, {1}, {2} | camera {3}, {4}, {5} -> {6}, {7}, {8} | vFOV {9} | Unity = (-x, z, -y)" -f (Fmt $f[0]), (Fmt $f[1]), (Fmt $f[2]), (Fmt $c[0]), (Fmt $c[1]), (Fmt $c[2]), (Fmt $l[0]), (Fmt $l[1]), (Fmt $l[2]), $s.fov_v), $font, [Drawing.Brushes]::Gainsboro, 6, 20)
    if (Seg $g $s.feet $s.head ([Drawing.Color]::Cyan) "") { Label $g "mannequin 1.800" ([double]$s.head[0] - 60) ([double]$s.head[1] - 34) ([Drawing.Color]::Cyan) }
    if (Seg $g $s.eye_a $s.eye_b ([Drawing.Color]::Red) "") { Label $g "eye 1.675" ([double]$s.eye_a[0] - 80) ([double]$s.eye_a[1] - 8) ([Drawing.Color]::Red) }
    foreach ($k in $s.marks) {
        if ($k.error) { continue }
        $col = if ($k.kind -eq "Z") { [Drawing.Color]::Orange } else { [Drawing.Color]::Yellow }
        $txt = if ($k.kind -eq "Z") { $k.label } else { "$($k.label) $(Fmt $k.value) m" }
        [void](Seg $g $k.a $k.b $col $txt)
    }
    $g.Dispose()
    $dst = Join-Path $Dest "$($s.id).jpg"
    $bmp.Save($dst, $enc, $ep); $bmp.Dispose()
    Write-Host ("{0}  {1:N0} KB" -f $dst, ((Get-Item $dst).Length / 1KB))
}
