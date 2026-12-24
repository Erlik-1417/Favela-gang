# A-STAGEA2-PLAN-01: Render all 6 annotated high-clarity architectural maps & diagrams
# using .NET System.Drawing (AntiAlias + TrueType) from data/site_survey.json,
# data/stagea2_analysis.json, and maps/_base_5cm_1200.png.
#
# Run: powershell -ExecutionPolicy Bypass -File verification/A-STAGEA2-PLAN-01/scripts/render_plan_maps.ps1

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
[System.Threading.Thread]::CurrentThread.CurrentCulture = [System.Globalization.CultureInfo]::InvariantCulture
Add-Type -AssemblyName System.Drawing

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TaskDir   = Split-Path -Parent $ScriptDir
$DataDir   = Join-Path $TaskDir 'data'
$MapsDir   = Join-Path $TaskDir 'maps'

$Survey = Get-Content (Join-Path $DataDir 'site_survey.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$Ana    = Get-Content (Join-Path $DataDir 'stagea2_analysis.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$BasePath = Join-Path $MapsDir '_base_5cm_1200.png'
if (-not (Test-Path $BasePath)) { throw "Missing base raster: $BasePath. Run export_base_rasters.py first." }

# JPEG encoder with quality control (lean <6 MB budget)
$JpegCodec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
function Save-Jpeg([System.Drawing.Bitmap]$bmp, [string]$path, [long]$quality = 88) {
    $ep = New-Object System.Drawing.Imaging.EncoderParameters(1)
    $ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, $quality)
    $bmp.Save($path, $JpegCodec, $ep)
    $ep.Dispose()
}

# Coordinate mapper: Blender (x, y) in [0..60] -> pixel inside a 1200x1200 map placed at (ox, oy)
function Pt([double]$x, [double]$y, [double]$ox = 0, [double]$oy = 0) {
    return New-Object System.Drawing.PointF([float]($ox + $x * 20.0), [float]($oy + (60.0 - $y) * 20.0))
}

function PolyPts($poly, [double]$ox = 0, [double]$oy = 0) {
    $arr = New-Object 'System.Drawing.PointF[]' ($poly.Count)
    for ($i = 0; $i -lt $poly.Count; $i++) {
        $arr[$i] = Pt ([double]$poly[$i][0]) ([double]$poly[$i][1]) $ox $oy
    }
    return ,$arr
}

function Draw-Badge([System.Drawing.Graphics]$g, [string]$text, [float]$cx, [float]$cy,
    [System.Drawing.Color]$bg, [System.Drawing.Color]$fg, [System.Drawing.Color]$border,
    [float]$fontSize = 8.5, [bool]$bold = $true) {
    $style = if ($bold) { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }
    $font = New-Object System.Drawing.Font('Segoe UI', $fontSize, $style)
    $sz = $g.MeasureString($text, $font)
    $w = [Math]::Ceiling($sz.Width) + 5
    $h = [Math]::Ceiling($sz.Height) + 1
    $rect = New-Object System.Drawing.RectangleF(($cx - $w / 2.0), ($cy - $h / 2.0), $w, $h)
    $br = New-Object System.Drawing.SolidBrush($bg)
    $pen = New-Object System.Drawing.Pen($border, 1.2)
    $g.FillRectangle($br, $rect)
    $g.DrawRectangle($pen, $rect.X, $rect.Y, $rect.Width, $rect.Height)
    $tbr = New-Object System.Drawing.SolidBrush($fg)
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Center
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
    $g.DrawString($text, $font, $tbr, $rect, $sf)
    $font.Dispose(); $br.Dispose(); $pen.Dispose(); $tbr.Dispose(); $sf.Dispose()
}

function Draw-Pin([System.Drawing.Graphics]$g, [float]$cx, [float]$cy, [float]$r, [string]$label,
    [System.Drawing.Color]$fill, [System.Drawing.Color]$fg, [float]$fontSize = 7.8) {
    $br = New-Object System.Drawing.SolidBrush($fill)
    $pen = New-Object System.Drawing.Pen([System.Drawing.Color]::White, 1.8)
    $g.FillEllipse($br, $cx - $r, $cy - $r, 2*$r, 2*$r)
    $g.DrawEllipse($pen, $cx - $r, $cy - $r, 2*$r, 2*$r)
    if ($label) {
        $font = New-Object System.Drawing.Font('Segoe UI', $fontSize, [System.Drawing.FontStyle]::Bold)
        $tbr = New-Object System.Drawing.SolidBrush($fg)
        $sf = New-Object System.Drawing.StringFormat
        $sf.Alignment = [System.Drawing.StringAlignment]::Center
        $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
        $rect = New-Object System.Drawing.RectangleF(($cx - $r - 1), ($cy - $r), (2*$r + 2), (2*$r + 1))
        $g.DrawString($label, $font, $tbr, $rect, $sf)
        $font.Dispose(); $tbr.Dispose(); $sf.Dispose()
    }
    $br.Dispose(); $pen.Dispose()
}

function Draw-ArrowLine([System.Drawing.Graphics]$g, [System.Drawing.Pen]$pen, [System.Drawing.PointF]$p1, [System.Drawing.PointF]$p2, [bool]$drawMidArrow = $false) {
    $g.DrawLine($pen, $p1, $p2)
    if ($drawMidArrow) {
        $dx = $p2.X - $p1.X; $dy = $p2.Y - $p1.Y
        $len = [Math]::Sqrt($dx*$dx + $dy*$dy)
        if ($len -gt 28) {
            $ux = $dx / $len; $uy = $dy / $len
            $mx = ($p1.X + $p2.X) * 0.5; $my = ($p1.Y + $p2.Y) * 0.5
            $sz = 7.0
            $a1 = New-Object System.Drawing.PointF([float]($mx - $ux*$sz - $uy*($sz*0.55)), [float]($my - $uy*$sz + $ux*($sz*0.55)))
            $a2 = New-Object System.Drawing.PointF([float]($mx - $ux*$sz + $uy*($sz*0.55)), [float]($my - $uy*$sz - $ux*($sz*0.55)))
            $tip = New-Object System.Drawing.PointF([float]($mx + $ux*2.0), [float]($my + $uy*2.0))
            $br = New-Object System.Drawing.SolidBrush($pen.Color)
            $g.FillPolygon($br, [System.Drawing.PointF[]]@($tip, $a1, $a2))
            $br.Dispose()
        }
    }
}

function Init-Canvas([int]$w, [int]$h, [System.Drawing.Color]$bg) {
    $bmp = New-Object System.Drawing.Bitmap($w, $h, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.Clear($bg)
    return @($bmp, $g)
}

function Draw-MapFrame([System.Drawing.Graphics]$g, [System.Drawing.Image]$baseImg, [int]$ox, [int]$oy, [string]$title, [string]$subtitle) {
    $g.DrawImage($baseImg, $ox, $oy, 1200, 1200)
    $borderPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(40, 46, 54), 2.0)
    $g.DrawRectangle($borderPen, $ox, $oy, 1200, 1200)
    $borderPen.Dispose()

    # Title banner at top
    $fTitle = New-Object System.Drawing.Font('Segoe UI', 14.5, [System.Drawing.FontStyle]::Bold)
    $fSub   = New-Object System.Drawing.Font('Segoe UI', 9.2, [System.Drawing.FontStyle]::Regular)
    $bDark  = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(24, 30, 38))
    $bSub   = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(80, 90, 102))
    $g.DrawString($title, $fTitle, $bDark, [float]$ox, 8.0)
    $g.DrawString($subtitle, $fSub, $bSub, [float]$ox, 32.0)
    $fTitle.Dispose(); $fSub.Dispose(); $bDark.Dispose(); $bSub.Dispose()

    # 5 m axis ticks & Blender coordinate labels
    $fAxis = New-Object System.Drawing.Font('Consolas', 8.5, [System.Drawing.FontStyle]::Regular)
    $bAxis = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(55, 62, 70))
    $pTick = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(90, 98, 108), 1.0)
    for ($m = 0; $m -le 60; $m += 5) {
        $px = $ox + $m * 20
        $py = $oy + (60 - $m) * 20
        $g.DrawLine($pTick, $px, $oy + 1200, $px, $oy + 1205)
        $g.DrawString("${m}m", $fAxis, $bAxis, [float]($px - 10), [float]($oy + 1207))
        $g.DrawLine($pTick, $ox - 5, $py, $ox, $py)
        $g.DrawString("${m}m", $fAxis, $bAxis, [float]($ox - 32), [float]($py - 6))
    }
    $g.DrawString("Blender X (East) ->  |  Unity X = -Blender X", $fAxis, $bAxis, [float]($ox + 420), [float]($oy + 1226))
    # North arrow & 10m scale bar in bottom-left inside map
    $brBox = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(218, 255, 255, 255))
    $g.FillRectangle($brBox, $ox + 12, $oy + 1142, 232, 46)
    $g.DrawRectangle($pTick, $ox + 12, $oy + 1142, 232, 46)
    $bBlk = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(25, 28, 32))
    $bWht = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
    $g.FillRectangle($bBlk, $ox + 22, $oy + 1168, 100, 8)
    $g.FillRectangle($bWht, $ox + 122, $oy + 1168, 100, 8)
    $g.DrawRectangle($pTick, $ox + 22, $oy + 1168, 200, 8)
    $g.DrawString("0", $fAxis, $bBlk, [float]($ox + 18), [float]($oy + 1150))
    $g.DrawString("5 m", $fAxis, $bBlk, [float]($ox + 109), [float]($oy + 1150))
    $g.DrawString("10 m (1px=5cm)", $fAxis, $bBlk, [float]($ox + 150), [float]($oy + 1150))
    # North arrow top-right inside map
    $g.FillRectangle($brBox, $ox + 1144, $oy + 12, 44, 52)
    $g.DrawRectangle($pTick, $ox + 1144, $oy + 12, 44, 52)
    $g.FillPolygon($bBlk, [System.Drawing.PointF[]]@(
        (New-Object System.Drawing.PointF(($ox + 1166), ($oy + 20))),
        (New-Object System.Drawing.PointF(($ox + 1156), ($oy + 44))),
        (New-Object System.Drawing.PointF(($ox + 1166), ($oy + 38))),
        (New-Object System.Drawing.PointF(($ox + 1176), ($oy + 44)))
    ))
    $fN = New-Object System.Drawing.Font('Segoe UI', 9.0, [System.Drawing.FontStyle]::Bold)
    $g.DrawString("N (+Y)", $fN, $bBlk, [float]($ox + 1147), [float]($oy + 46))
    $fAxis.Dispose(); $bAxis.Dispose(); $pTick.Dispose(); $brBox.Dispose(); $bBlk.Dispose(); $bWht.Dispose(); $fN.Dispose()
}

$BaseImg = [System.Drawing.Image]::FromFile($BasePath)

# ==============================================================================
# HELPER: Draw D1 overlays (doors, H1-H4, M1, Plaza, Events E1-E10, Area 1 & Area 2)
# ==============================================================================
function Draw-D1-Overlays([System.Drawing.Graphics]$g, [double]$ox, [double]$oy, [bool]$includeCamCone) {
    # 1. Ground/near-ground doors (tiny blue dots)
    $dBr = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(200, 30, 120, 210))
    foreach ($d in $Survey.doors) {
        if ([double]$d.z -lt 5.5) {
            $p = Pt ([double]$d.x) ([double]$d.y) $ox $oy
            $g.FillEllipse($dBr, $p.X - 2.5, $p.Y - 2.5, 5.0, 5.0)
        }
    }
    $dBr.Dispose()

    # 2. Plaza polygon outline + tree marker
    $plPts = PolyPts $Survey.plaza_v3.poly $ox $oy
    $pPl = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(220, 155, 105, 20), 2.2)
    $pPl.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
    $g.DrawPolygon($pPl, $plPts)
    $pPl.Dispose()
    $tp = Pt ([double]$Survey.plaza_v3.tree[0]) ([double]$Survey.plaza_v3.tree[1]) $ox $oy
    $tBr = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(145, 42, 148, 56))
    $g.FillEllipse($tBr, $tp.X - 18, $tp.Y - 18, 36, 36)
    $tBr.Dispose()

    # 3. Owner Area 1 (Campinho) & Area 2 (Mercadinho candidate / Plaza) bold red dashed outlines matching markup
    $a1Pts = PolyPts @(@(33.2,28.8), @(45.5,25.8), @(46.8,33.2), @(34.8,36.4)) $ox $oy
    $a2Pts = PolyPts @(@(21.45,29.15), @(31.15,29.15), @(31.15,36.92), @(21.45,36.92)) $ox $oy
    $brA1 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(46, 220, 38, 38))
    $brA2 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(46, 217, 70, 239))
    $pA1  = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(235, 210, 24, 24), 2.8)
    $pA1.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
    $pA2  = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(235, 162, 28, 175), 2.8)
    $pA2.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
    $g.FillPolygon($brA1, $a1Pts); $g.DrawPolygon($pA1, $a1Pts)
    $g.FillPolygon($brA2, $a2Pts); $g.DrawPolygon($pA2, $a2Pts)
    $brA1.Dispose(); $brA2.Dispose(); $pA1.Dispose(); $pA2.Dispose()

    # Area 1 / Area 2 labels
    $p1c = Pt 40.0 31.2 $ox $oy
    $p2c = Pt 26.3 33.0 $ox $oy
    Draw-Badge $g "OWNER AREA 1 (Campinho)" $p1c.X $p1c.Y ([System.Drawing.Color]::FromArgb(230, 185, 28, 28)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 8.5 $true
    Draw-Badge $g "OWNER AREA 2 (Plaza / Mkt Cand.)" $p2c.X ($p2c.Y - 12) ([System.Drawing.Color]::FromArgb(230, 134, 25, 143)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 8.2 $true

    # Optional camera pose cone matching owner_markup_area1_campinho_area2_mercadinho.webp
    if ($includeCamCone) {
        $camP = Pt 41.2 38.2 $ox $oy
        $tL   = Pt 35.0 26.5 $ox $oy
        $tR   = Pt 23.0 34.5 $ox $oy
        $cBr  = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(40, 255, 220, 40))
        $cPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(220, 180, 120, 0), 1.8)
        $cPen.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dot
        $g.FillPolygon($cBr, [System.Drawing.PointF[]]@($camP, $tL, $tR))
        $g.DrawLine($cPen, $camP, $tL); $g.DrawLine($cPen, $camP, $tR)
        Draw-Badge $g "Markup Cam (41.2,38.2)" ($camP.X + 44) ($camP.Y - 10) ([System.Drawing.Color]::FromArgb(235, 250, 204, 21)) ([System.Drawing.Color]::Black) ([System.Drawing.Color]::FromArgb(120, 80, 0)) 7.6 $true
        $cBr.Dispose(); $cPen.Dispose()
    }

    # 4. Highlight H1-H4 and M1 Mercadinho labels
    $landmarks = @(
        @("H1 Home (3F)", 26.8, 21.0, 220, 25, 95, 180),
        @("H2 Armarinho", 34.6, 20.0, 210, 60, 75, 90),
        @("H3 Rosa", 27.0, 27.3, 210, 155, 65, 90),
        @("H4 Azul", 34.4, 26.3, 210, 45, 95, 140),
        @("M1 Mercadinho V2", 44.2, 16.2, 230, 180, 75, 15),
        @("S5B_E01", 45.3, 37.8, 195, 70, 70, 70),
        @("CL08_D03", 35.5, 42.9, 195, 70, 70, 70),
        @("CL08_D04", 28.2, 43.0, 195, 70, 70, 70),
        @("NEW_W1", 18.6, 22.0, 195, 70, 70, 70),
        @("NEW_W2", 18.6, 28.0, 195, 70, 70, 70),
        @("NEW_E1", 42.8, 23.2, 195, 70, 70, 70),
        @("NEW_E2", 48.1, 23.8, 195, 70, 70, 70),
        @("S5B_F02", 53.7, 32.9, 195, 70, 70, 70),
        @("S5A_B02", 9.5, 20.1, 195, 70, 70, 70)
    )
    foreach ($lm in $landmarks) {
        $p = Pt $lm[1] $lm[2] $ox $oy
        Draw-Badge $g $lm[0] $p.X $p.Y ([System.Drawing.Color]::FromArgb($lm[3], $lm[4], $lm[5], $lm[6])) ([System.Drawing.Color]::White) ([System.Drawing.Color]::FromArgb(210, 255, 255, 255)) 7.6 $true
    }

    # Highlight H1 front door & H1_Plaza_Gap shortcut
    $hd = Pt 25.45 16.6 $ox $oy
    Draw-Pin $g $hd.X $hd.Y 6.5 "" ([System.Drawing.Color]::FromArgb(255, 14, 165, 233)) ([System.Drawing.Color]::White)

    # 5. EVENTS E1-E10
    foreach ($ev in $Survey.events) {
        $p = Pt ([double]$ev.xy[0]) ([double]$ev.xy[1]) $ox $oy
        Draw-Pin $g $p.X $p.Y 9.5 $ev.id ([System.Drawing.Color]::FromArgb(245, 234, 88, 12)) ([System.Drawing.Color]::White) 7.4
    }

    # Street name tags
    $stTags = @(
        @("P: Rua Principal", 30.0, 9.6),
        @("S1: Rua da Volta (W)", 12.2, 27.5),
        @("S1: Rua da Volta (E)", 54.4, 21.0),
        @("S2: Ladeira Oeste", 7.5, 39.0),
        @("S3: Beco da Caixa", 23.6, 51.0),
        @("S4: Ladeira Leste", 42.5, 48.0),
        @("S5: Rua do Alto", 54.0, 40.5),
        @("A1", 18.0, 17.2),
        @("A2", 38.1, 21.5),
        @("S11", 6.5, 26.2),
        @("S12", 7.5, 14.5),
        @("S8", 9.6, 48.0),
        @("S10", 51.0, 53.5)
    )
    foreach ($st in $stTags) {
        $p = Pt $st[1] $st[2] $ox $oy
        Draw-Badge $g $st[0] $p.X $p.Y ([System.Drawing.Color]::FromArgb(205, 255, 255, 255)) ([System.Drawing.Color]::FromArgb(30, 36, 44)) ([System.Drawing.Color]::FromArgb(140, 100, 110, 120)) 7.2 $true
    }
}

# ==============================================================================
# MAP 1: D1_site_survey_5cm.png (EXACT 1200x1200, 1 px = 5 cm)
# ==============================================================================
$c1 = Init-Canvas 1200 1200 ([System.Drawing.Color]::White)
$bmp1 = $c1[0]; $g1 = $c1[1]
$g1.DrawImage($BaseImg, 0, 0, 1200, 1200)
Draw-D1-Overlays $g1 0 0 $true
# Crisp corner title & scale inside 1200x1200 (zero shift to coordinates!)
$brT = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(225, 20, 24, 30))
$g1.FillRectangle($brT, 10, 10, 448, 36)
$fT = New-Object System.Drawing.Font('Segoe UI', 9.5, [System.Drawing.FontStyle]::Bold)
$bW = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$g1.DrawString("D1 SITE SURVEY (R10) — 60x60 m @ 1 px = 5 cm (1200x1200)", $fT, $bW, 18, 19)
$brT.Dispose(); $fT.Dispose(); $bW.Dispose()
$bmp1.Save((Join-Path $MapsDir 'D1_site_survey_5cm.png'), [System.Drawing.Imaging.ImageFormat]::Png)
$g1.Dispose(); $bmp1.Dispose()
Write-Host "Wrote D1_site_survey_5cm.png"

# ==============================================================================
# MAP 2: D1_site_survey_overview.jpg (1560x1300 annotated JPEG with legend)
# ==============================================================================
$c2 = Init-Canvas 1560 1300 ([System.Drawing.Color]::FromArgb(247, 248, 250))
$bmp2 = $c2[0]; $g2 = $c2[1]
Draw-MapFrame $g2 $BaseImg 42 56 "D1 — Favela Site Survey (R10 Baseline, 60 x 60 m Core)" "Measured from R7 .blend + layout v3 | 1 px = 5 cm ortho map with Owner Area 1 (Campinho) & Area 2 (Plaza/Mercadinho) matched to markup"
Draw-D1-Overlays $g2 42 56 $true

# Right side panel (x = 1262..1542)
$px = 1262; $py = 56
$bPanel = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$pBox   = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(200, 206, 214), 1.2)
$g2.FillRectangle($bPanel, $px, $py, 282, 1200)
$g2.DrawRectangle($pBox, $px, $py, 282, 1200)
$fH = New-Object System.Drawing.Font('Segoe UI', 10.5, [System.Drawing.FontStyle]::Bold)
$fB = New-Object System.Drawing.Font('Segoe UI', 8.7, [System.Drawing.FontStyle]::Regular)
$fM = New-Object System.Drawing.Font('Consolas', 8.4, [System.Drawing.FontStyle]::Regular)
$bTxt = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(25, 30, 38))

$yCur = $py + 14
$g2.DrawString("MAP LEGEND", $fH, $bTxt, [float]($px + 14), [float]$yCur); $yCur += 24
$swatches = @(
    @([System.Drawing.Color]::FromArgb(218,176,132), "1-Storey Building (1F)"),
    @([System.Drawing.Color]::FromArgb(196,134,96),  "2-Storey Building (2F)"),
    @([System.Drawing.Color]::FromArgb(162,94,74),   "3-Storey Building (3F)"),
    @([System.Drawing.Color]::FromArgb(124,64,58),   "4-Storey Building (4F)"),
    @([System.Drawing.Color]::FromArgb(76,80,88),    "Asphalt Road (Rua Principal)"),
    @([System.Drawing.Color]::FromArgb(186,184,176), "Concrete Sidewalk"),
    @([System.Drawing.Color]::FromArgb(214,206,192), "Concrete Streets / Alleys"),
    @([System.Drawing.Color]::FromArgb(228,212,166), "Plaza Largo (29.3 m2, to remove)"),
    @([System.Drawing.Color]::FromArgb(224,152,92),  "Exterior Stairs"),
    @([System.Drawing.Color]::FromArgb(164,179,134), "Exposed Soil / Grass (1m contours)"),
    @([System.Drawing.Color]::FromArgb(30,120,210),  "Ground-Level Doors / Openings"),
    @([System.Drawing.Color]::FromArgb(234,88,12),   "EVENTS E1-E10 (layout v3)"),
    @([System.Drawing.Color]::FromArgb(210,24,24),   "Owner Area 1 (Campinho)"),
    @([System.Drawing.Color]::FromArgb(162,28,175),  "Owner Area 2 (Plaza / Mkt Cand.)")
)
foreach ($sw in $swatches) {
    $sb = New-Object System.Drawing.SolidBrush($sw[0])
    $g2.FillRectangle($sb, $px + 14, $yCur + 2, 16, 12)
    $g2.DrawRectangle($pBox, $px + 14, $yCur + 2, 16, 12)
    $g2.DrawString($sw[1], $fB, $bTxt, [float]($px + 38), [float]$yCur)
    $sb.Dispose(); $yCur += 21
}

$yCur += 14
$g2.DrawLine($pBox, $px + 12, $yCur, $px + 270, $yCur); $yCur += 12
$g2.DrawString("MEASURED COVER (60x60 m)", $fH, $bTxt, [float]($px + 14), [float]$yCur); $yCur += 24
$cs = $Survey.cover_stats
$coverLines = @(
    "Total core area:   3,600.0 m2",
    ("Built cover:       {0,5:N1}% ({1,6:N1} m2)" -f $cs.built_cover_pct, $cs.built_cover_m2),
    ("Walls/structures:  {0,5:N2}%" -f $cs.walls_structures_pct),
    ("Paved total:       {0,5:N2}% ({1,6:N1} m2)" -f $cs.paved_total_pct, $cs.paved_total_m2),
    ("  - Asphalt road:  {0,5:N2}%" -f $cs.paved_asphalt_road_pct),
    ("  - Sidewalks:     {0,5:N2}%" -f $cs.paved_sidewalk_pct),
    ("  - Lanes/alleys:  {0,5:N2}%" -f $cs.paved_paths_alleys_pct),
    ("  - Plaza largo:   {0,5:N2}%" -f $cs.paved_plaza_largo_pct),
    ("  - Stairs:        {0,5:N2}%" -f $cs.paved_stairs_pct),
    ("Exposed soil/grass:{0,5:N2}% ({1,6:N1} m2)" -f $cs.exposed_soil_grass_pct, $cs.exposed_soil_grass_m2)
)
foreach ($ln in $coverLines) { $g2.DrawString($ln, $fM, $bTxt, [float]($px + 14), [float]$yCur); $yCur += 18 }

$yCur += 14
$g2.DrawLine($pBox, $px + 12, $yCur, $px + 270, $yCur); $yCur += 12
$g2.DrawString("EVENTS (E1-E10)", $fH, $bTxt, [float]($px + 14), [float]$yCur); $yCur += 24
$evShort = @{
    'E1'='Soleira da casa'; 'E2'='Balcao Mercadinho'; 'E3'='Pracinha (Plaza)';
    'E4'='Entrada Beco da Casa'; 'E5'='Rua Principal (casa)'; 'E6'='Laje do Mercadinho';
    'E7'='Beco do Mercado (top)'; 'E8'='Mirante da rua'; 'E9'='Viela Norte'; 'E10'='Plataforma leste'
}
foreach ($ev in $Survey.events) {
    $lbl = if ($evShort.ContainsKey($ev.id)) { $evShort[$ev.id] } else { $ev.label }
    $line = "{0,-3} ({1,4:N1},{2,4:N1}) {3}" -f $ev.id, $ev.xy[0], $ev.xy[1], $lbl
    $g2.DrawString($line, $fM, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 17
}

$yCur += 14
$g2.DrawLine($pBox, $px + 12, $yCur, $px + 270, $yCur); $yCur += 12
$g2.DrawString("OWNER MARKUP MATCH", $fH, $bTxt, [float]($px + 14), [float]$yCur); $yCur += 22
$matchLines = @(
    "Markup photo camera verified in",
    "Blender at B(41.2, 38.2, 4.95)",
    "looking SW toward Plaza tree:",
    " - Left fg:  S5B_E01",
    " - Right fg: CL08_D03 (turquoise)",
    " - Behind 1: H4_CasaAzul",
    " - Behind 2: H3_CasaRosa & NEW_W2",
    " - Red 1 = Open dirt SE of Plaza",
    " - Red 2 = Plaza tree/bench site"
)
foreach ($ln in $matchLines) { $g2.DrawString($ln, $fB, $bTxt, [float]($px + 14), [float]$yCur); $yCur += 18 }

$bPanel.Dispose(); $pBox.Dispose(); $fH.Dispose(); $fB.Dispose(); $fM.Dispose(); $bTxt.Dispose()
Save-Jpeg $bmp2 (Join-Path $MapsDir 'D1_site_survey_overview.jpg') 88
$g2.Dispose(); $bmp2.Dispose()
Write-Host "Wrote D1_site_survey_overview.jpg"

# ==============================================================================
# MAP 3: D1_wall_to_wall_width_map.jpg (Wall-to-Wall Width Heatmap + Table)
# ==============================================================================
$c3 = Init-Canvas 1560 1300 ([System.Drawing.Color]::FromArgb(247, 248, 250))
$bmp3 = $c3[0]; $g3 = $c3[1]
Draw-MapFrame $g3 $BaseImg 42 56 "D1 — Measured Wall-to-Wall Street Width Map (R10 Baseline)" "Horizontal raycasts at z = ground + 1.25 m across all 15 streets + H1_Alley + H1_Plaza_Gap (proving setback excess vs narrow paving)"

# Subtle desaturation veil over base map so width dots pop
$veil = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(85, 255, 255, 255))
$g3.FillRectangle($veil, 42, 56, 1200, 1200)
$veil.Dispose()

function WidthColor([double]$w) {
    if ($w -lt 2.0)  { return [System.Drawing.Color]::FromArgb(245, 220, 24, 38) }   # Red: <2.0m camera risk
    if ($w -lt 3.5)  { return [System.Drawing.Color]::FromArgb(245, 234, 128, 16) }  # Orange-Amber: 2.0-3.5m favela ideal
    if ($w -lt 6.0)  { return [System.Drawing.Color]::FromArgb(245, 163, 185, 24) }  # Olive-Yellow: 3.5-6.0m road/moderate
    if ($w -lt 12.0) { return [System.Drawing.Color]::FromArgb(245, 28, 168, 184) }  # Teal: 6.0-12.0m wide setback
    return [System.Drawing.Color]::FromArgb(245, 37, 99, 235)                        # Cobalt Blue: >=12.0m very open
}

foreach ($s in $Survey.w2w_samples) {
    $p = Pt ([double]$s[0]) ([double]$s[1]) 42 56
    $col = WidthColor ([double]$s[2])
    $br = New-Object System.Drawing.SolidBrush($col)
    $g3.FillEllipse($br, $p.X - 5.0, $p.Y - 5.0, 10.0, 10.0)
    $br.Dispose()
}

# Labels per street with min / med
$stLabelPos = @{
    'P'            = @(30.0, 9.5)
    'S1'           = @(30.5, 35.8)
    'A1'           = @(18.0, 17.3)
    'A2'           = @(38.2, 22.8)
    'A3'           = @(27.2, 4.5)
    'A4'           = @(48.7, 3.8)
    'S2'           = @(7.5, 39.2)
    'S3'           = @(24.5, 49.0)
    'S4'           = @(42.0, 48.0)
    'S5'           = @(53.5, 39.8)
    'S6'           = @(56.5, 28.0)
    'S8'           = @(9.2, 49.5)
    'S10'          = @(51.5, 53.5)
    'S11'          = @(6.8, 26.2)
    'S12'          = @(7.5, 14.5)
    'H1_Alley'     = @(26.5, 16.0)
    'H1_Plaza_Gap' = @(31.5, 24.5)
}
foreach ($sid in $stLabelPos.Keys) {
    $sw = $Survey.street_widths.$sid
    $pos = $stLabelPos[$sid]
    $p = Pt $pos[0] $pos[1] 42 56
    $txt = "{0}: {1:N1}/{2:N1}m" -f $sid, $sw.w2w_all_min_m, $sw.w2w_all_median_m
    $bg = if ($sw.w2w_all_min_m -lt 2.0) { [System.Drawing.Color]::FromArgb(235, 185, 28, 28) } else { [System.Drawing.Color]::FromArgb(230, 24, 32, 46) }
    Draw-Badge $g3 $txt $p.X $p.Y $bg ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 7.6 $true
}

# Right side table
$px = 1262; $py = 56
$bPanel = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$pBox   = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(200, 206, 214), 1.2)
$g3.FillRectangle($bPanel, $px, $py, 282, 1200)
$g3.DrawRectangle($pBox, $px, $py, 282, 1200)
$fH = New-Object System.Drawing.Font('Segoe UI', 10.2, [System.Drawing.FontStyle]::Bold)
$fB = New-Object System.Drawing.Font('Segoe UI', 8.5, [System.Drawing.FontStyle]::Regular)
$fM = New-Object System.Drawing.Font('Consolas', 8.0, [System.Drawing.FontStyle]::Regular)
$fMB = New-Object System.Drawing.Font('Consolas', 8.0, [System.Drawing.FontStyle]::Bold)
$bTxt = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(25, 30, 38))

$yCur = $py + 14
$g3.DrawString("WALL-TO-WALL SCALE", $fH, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 24
$wBands = @(
    @([System.Drawing.Color]::FromArgb(220,24,38),  "< 2.0 m  (Camera pinch risk)"),
    @([System.Drawing.Color]::FromArgb(234,128,16), "2.0-3.5 m (Ideal favela lane)"),
    @([System.Drawing.Color]::FromArgb(163,185,24), "3.5-6.0 m (Road / moderate)"),
    @([System.Drawing.Color]::FromArgb(28,168,184), "6.0-12.0 m (Wide setback)"),
    @([System.Drawing.Color]::FromArgb(37,99,235),  "> 12.0 m  (Open / detached)")
)
foreach ($wb in $wBands) {
    $sb = New-Object System.Drawing.SolidBrush($wb[0])
    $g3.FillEllipse($sb, $px + 14, $yCur + 2, 12, 12)
    $g3.DrawString($wb[1], $fB, $bTxt, [float]($px + 34), [float]$yCur)
    $sb.Dispose(); $yCur += 21
}

$yCur += 14
$g3.DrawLine($pBox, $px + 10, $yCur, $px + 272, $yCur); $yCur += 12
$g3.DrawString("PAVED vs WALL-TO-WALL (R10)", $fH, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 22
$g3.DrawString("ID   Paved  Min   Med  Exc", $fMB, $bTxt, [float]($px + 10), [float]$yCur); $yCur += 18
$order = @('P','S1','A1','A2','A3','A4','S2','S3','S4','S5','S6','S8','S10','S11','S12','H1_Alley','H1_Plaza_Gap')
foreach ($sid in $order) {
    $sw = $Survey.street_widths.$sid
    $shortId = if ($sid -eq 'H1_Alley') { 'H1Al' } elseif ($sid -eq 'H1_Plaza_Gap') { 'Gap ' } else { $sid }
    $ln = "{0,-4} {1,4:N1}m {2,4:N1}m {3,4:N1}m +{4,4:N1}" -f $shortId, $sw.paved_width_median_m, $sw.w2w_all_min_m, $sw.w2w_all_median_m, $sw.setback_excess_median_m
    $g3.DrawString($ln, $fM, $bTxt, [float]($px + 10), [float]$yCur); $yCur += 17
}

$yCur += 16
$g3.DrawLine($pBox, $px + 10, $yCur, $px + 272, $yCur); $yCur += 12
$g3.DrawString("DIRECTOR FINDING CONFIRMED", $fH, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 22
$conf = @(
    "Paved widths are already tight:",
    "  Rua Principal = 3.83 m",
    "  Rua da Volta  = 2.42 m",
    "  Other lanes   = 1.39-1.95 m",
    "",
    "Yet measured wall-to-wall medians",
    "are 10.15-16.66 m (+8.3 to +14.6 m",
    "setback excess) because detached",
    "houses sit behind grass strips.",
    "",
    "Exception: H1_Plaza_Gap shortcut",
    "pinches to 1.40 m (<2.0 m camera",
    "risk) — closing it in Stage A2",
    "solves both narrative & camera!"
)
foreach ($ln in $conf) { $g3.DrawString($ln, $fB, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 18 }

$bPanel.Dispose(); $pBox.Dispose(); $fH.Dispose(); $fB.Dispose(); $fM.Dispose(); $fMB.Dispose(); $bTxt.Dispose()
Save-Jpeg $bmp3 (Join-Path $MapsDir 'D1_wall_to_wall_width_map.jpg') 88
$g3.Dispose(); $bmp3.Dispose()
Write-Host "Wrote D1_wall_to_wall_width_map.jpg"

# ==============================================================================
# MAP 4: D2_D3_D4_stagea2_options_map.jpg (Routes, Campinho, Mercadinho A/B/C, D6b)
# ==============================================================================
$c4 = Init-Canvas 1560 1300 ([System.Drawing.Color]::FromArgb(247, 248, 250))
$bmp4 = $c4[0]; $g4 = $c4[1]
Draw-MapFrame $g4 $BaseImg 42 56 "D2 / D3 / D4 / D6 — Stage A2 Routes, Campinho & Mercadinho Relocation Options" "Closed Home->Plaza shortcut, Route 1 (SE Loop) & Route 2 (Hillside) + 16 discovery pockets, Campinho Area 1, Mercadinho A/B/C & Old M1 site"

$veil4 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(55, 255, 255, 255))
$g4.FillRectangle($veil4, 42, 56, 1200, 1200)
$veil4.Dispose()

# Old Mercadinho site (D6b residential replacement)
$oldMkt = PolyPts @(@(39.4,12.28), @(49.1,12.28), @(49.1,20.05), @(39.4,20.05)) 42 56
$brOld = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(90, 245, 158, 11))
$pOld  = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(230, 180, 83, 9), 2.5)
$pOld.DashStyle = [System.Drawing.Drawing2D.DashStyle]::DashDot
$g4.FillPolygon($brOld, $oldMkt); $g4.DrawPolygon($pOld, $oldMkt)
$brOld.Dispose(); $pOld.Dispose()

# Mercadinho Option B (dashed cyan) & Option C (dashed violet)
$optB = PolyPts $Ana.mercadinho_options.OptB_NW_Volta_Hub.poly 42 56
$pOptB = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(225, 8, 145, 178), 2.5)
$pOptB.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
$brOptB = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(38, 6, 182, 212))
$g4.FillPolygon($brOptB, $optB); $g4.DrawPolygon($pOptB, $optB)
$pOptB.Dispose(); $brOptB.Dispose()

$optC = PolyPts $Ana.mercadinho_options.OptC_East_Hub_Swap.poly 42 56
$pOptC = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(220, 109, 40, 217), 2.5)
$pOptC.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dot
$brOptC = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(30, 124, 58, 237))
$g4.FillPolygon($brOptC, $optC); $g4.DrawPolygon($pOptC, $optC)
$pOptC.Dispose(); $brOptC.Dispose()

# Mercadinho Option A (RECOMMENDED — bold magenta)
$optA = PolyPts $Ana.mercadinho_options.OptA_Area2_Plaza.poly 42 56
$brOptA = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(105, 192, 38, 211))
$pOptA  = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(245, 134, 25, 143), 3.0)
$g4.FillPolygon($brOptA, $optA); $g4.DrawPolygon($pOptA, $optA)
$brOptA.Dispose(); $pOptA.Dispose()

# Campinho Axis-aligned Alt (dashed light green) & Primary Recommended (solid bright green)
$cAlt = PolyPts $Ana.campinho_candidates.Camp_Alt_9p5x7_0deg.poly 42 56
$pCAlt = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(190, 21, 128, 61), 2.0)
$pCAlt.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
$g4.DrawPolygon($pCAlt, $cAlt); $pCAlt.Dispose()

$cRec = PolyPts $Ana.campinho_candidates.Camp_Rec_10x7_m35deg.poly 42 56
$brCRec = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(110, 34, 197, 94))
$pCRec  = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(245, 20, 83, 45), 3.0)
$g4.FillPolygon($brCRec, $cRec); $g4.DrawPolygon($pCRec, $cRec)
$brCRec.Dispose(); $pCRec.Dispose()

# Closed Shortcut (red dashed + bold X)
$scWps = $Ana.routes.current_shortcut_closed_in_A2.waypoints
$pSc = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(230, 220, 38, 38), 3.0)
$pSc.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
for ($i = 0; $i -lt $scWps.Count - 1; $i++) {
    $g4.DrawLine($pSc, (Pt $scWps[$i][0] $scWps[$i][1] 42 56), (Pt $scWps[$i+1][0] $scWps[$i+1][1] 42 56))
}
$pSc.Dispose()
$xPt = Pt 31.12 27.6 42 56
$pX = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 220, 20, 20), 4.0)
$g4.DrawLine($pX, $xPt.X - 11, $xPt.Y - 11, $xPt.X + 11, $xPt.Y + 11)
$g4.DrawLine($pX, $xPt.X - 11, $xPt.Y + 11, $xPt.X + 11, $xPt.Y - 11)
$pX.Dispose()

# Route 1b West-Slope variant (dashed light blue)
$r1b = $Ana.routes.Route_1b_SE_Loop_WestSlope.waypoints
$pR1b = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(190, 59, 130, 246), 2.5)
$pR1b.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dot
for ($i = 0; $i -lt 5; $i++) {
    $g4.DrawLine($pR1b, (Pt $r1b[$i][0] $r1b[$i][1] 42 56), (Pt $r1b[$i+1][0] $r1b[$i+1][1] 42 56))
}
$pR1b.Dispose()

# Route 1 (Royal Blue, thick)
$r1 = $Ana.routes.Route_1_Grand_SE_Loop_Paved.waypoints
$pR1 = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(245, 29, 78, 216), 4.2)
for ($i = 0; $i -lt $r1.Count - 1; $i++) {
    Draw-ArrowLine $g4 $pR1 (Pt $r1[$i][0] $r1[$i][1] 42 56) (Pt $r1[$i+1][0] $r1[$i+1][1] 42 56) ($i % 2 -eq 1)
}
$pR1.Dispose()

# Route 2 (Vibrant Orange, thick)
$r2 = $Ana.routes.Route_2_WestNorth_Hillside.waypoints
$pR2 = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(245, 234, 88, 12), 4.2)
for ($i = 0; $i -lt $r2.Count - 1; $i++) {
    Draw-ArrowLine $g4 $pR2 (Pt $r2[$i][0] $r2[$i][1] 42 56) (Pt $r2[$i+1][0] $r2[$i+1][1] 42 56) ($i % 2 -eq 1)
}
$pR2.Dispose()

# Discovery Pockets (Route 1 = blue pins 1..8, Route 2 = orange pins 1..8)
$idx = 1
foreach ($dp in $Ana.discovery_pockets.Route_1_Grand_SE_Loop_Paved) {
    $p = Pt ([double]$dp.xy[0]) ([double]$dp.xy[1]) 42 56
    Draw-Pin $g4 $p.X $p.Y 9.0 ("1." + $idx) ([System.Drawing.Color]::FromArgb(250, 30, 64, 175)) ([System.Drawing.Color]::White) 6.8
    $idx++
}
$idx = 1
foreach ($dp in $Ana.discovery_pockets.Route_2_WestNorth_Hillside) {
    $p = Pt ([double]$dp.xy[0]) ([double]$dp.xy[1]) 42 56
    $dyOff = if ($idx -le 2) { -15 } else { 0 } # avoid overlap on shared DP1/DP2 start
    Draw-Pin $g4 $p.X ($p.Y + $dyOff) 9.0 ("2." + $idx) ([System.Drawing.Color]::FromArgb(250, 194, 65, 12)) ([System.Drawing.Color]::White) 6.8
    $idx++
}

# Start H1 door pin & Campinho Dev B entry/spawn pins
$pH1 = Pt 25.45 16.6 42 56
Draw-Badge $g4 "START: H1 Door (25.45,16.6)" ($pH1.X + 18) ($pH1.Y - 22) ([System.Drawing.Color]::FromArgb(245, 15, 23, 42)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::Yellow) 8.0 $true
$pNW = Pt 35.40 34.37 42 56
$pSE = Pt 43.60 28.63 42 56
Draw-Pin $g4 $pNW.X $pNW.Y 7.5 "NW" ([System.Drawing.Color]::FromArgb(255, 22, 163, 74)) ([System.Drawing.Color]::White) 6.5
Draw-Pin $g4 $pSE.X $pSE.Y 7.5 "SE" ([System.Drawing.Color]::FromArgb(255, 22, 163, 74)) ([System.Drawing.Color]::White) 6.5

# Key Zone Callouts
$pA = Pt 26.3 33.0 42 56
Draw-Badge $g4 "MKT OPT A (Area 2, Rec.)" $pA.X $pA.Y ([System.Drawing.Color]::FromArgb(240, 134, 25, 143)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 8.2 $true
$pB = Pt 21.0 37.8 42 56
Draw-Badge $g4 "Opt B (NW)" $pB.X $pB.Y ([System.Drawing.Color]::FromArgb(225, 14, 116, 144)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 7.5 $true
$pC = Pt 35.5 36.6 42 56
Draw-Badge $g4 "Opt C (Swap)" $pC.X $pC.Y ([System.Drawing.Color]::FromArgb(220, 109, 40, 217)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 7.5 $true
$pCp = Pt 39.5 31.5 42 56
Draw-Badge $g4 "CAMPINHO 10x7m (-35°)" $pCp.X $pCp.Y ([System.Drawing.Color]::FromArgb(240, 20, 83, 45)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 8.4 $true
$pOldL = Pt 44.2 16.2 42 56
Draw-Badge $g4 "OLD M1 -> D6b Residential" $pOldL.X $pOldL.Y ([System.Drawing.Color]::FromArgb(240, 180, 83, 9)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 8.0 $true
$pScL = Pt 31.1 24.0 42 56
Draw-Badge $g4 "SHORTCUT CLOSED (INF-01)" $pScL.X $pScL.Y ([System.Drawing.Color]::FromArgb(240, 185, 28, 28)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 7.4 $true

# Right side summary panel
$px = 1262; $py = 56
$bPanel = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$pBox   = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(200, 206, 214), 1.2)
$g4.FillRectangle($bPanel, $px, $py, 282, 1200)
$g4.DrawRectangle($pBox, $px, $py, 282, 1200)
$fH = New-Object System.Drawing.Font('Segoe UI', 10.0, [System.Drawing.FontStyle]::Bold)
$fB = New-Object System.Drawing.Font('Segoe UI', 8.4, [System.Drawing.FontStyle]::Regular)
$fM = New-Object System.Drawing.Font('Consolas', 8.1, [System.Drawing.FontStyle]::Regular)
$bTxt = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(25, 30, 38))

$yCur = $py + 14
$g4.DrawString("D2 WALK ROUTES (SHORTCUT CLOSED)", $fH, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 22
$rLines = @(
    "Closed Shortcut (H1_Plaza_Gap):",
    "  23.0 m | 23s @1.0 / 14s @1.6 m/s",
    "  Blocked at y=26.2..29.0 (INF-01)",
    "",
    "Route 1 (Blue — Grand SE Loop):",
    "  86.1 m (100% paved) | 71.2 m slope",
    "  86s @1.0 m/s | 54s @1.6 m/s",
    "  Gain +2.10 m | Max grade 38.3%",
    "  Min w2w after: 2.09 m (0 <2m)",
    "  Pins 1.1-1.8: 8 pockets <=3.0 m",
    "",
    "Route 2 (Orange — Hillside Walk):",
    "  51.0 m | 51s @1.0 | 32s @1.6 m/s",
    "  Gain +1.96 m | Max grade 38.3%",
    "  Passes Mercadinho Opt A directly!",
    "  Min w2w after: 2.09 m (0 <2m)",
    "  Pins 2.1-2.8: 8 pockets <=3.0 m"
)
foreach ($ln in $rLines) { $g4.DrawString($ln, $fB, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 17 }

$yCur += 10
$g4.DrawLine($pBox, $px + 10, $yCur, $px + 272, $yCur); $yCur += 12
$g4.DrawString("D3 CAMPINHO (OWNER AREA 1)", $fH, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 22
$cLines = @(
    "Primary Rec (solid green):",
    "  10.0 x 7.0 m (70.0 m2), -35 deg",
    "  0% bld/stair overlap; >4.5m clear",
    "  Natural slope 9.7% (dz=0.96 m)",
    "  Level pad z=2.63 m (~6.7 m3 c/f)",
    "  NW (35.4,34.4) & SE (43.6,28.6)",
    "  2.0 m entries; >=3 walls 1.4-2.2m",
    "Axis-Aligned Alt (dashed green):",
    "  9.5 x 7.0 m (66.5 m2), 0 deg",
    "  Lowest earthwork (dz=0.72 m)"
)
foreach ($ln in $cLines) { $g4.DrawString($ln, $fB, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 17 }

$yCur += 10
$g4.DrawLine($pBox, $px + 10, $yCur, $px + 272, $yCur); $yCur += 12
$g4.DrawString("D4 MERCADINHO (9.70 x 7.77 m)", $fH, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 22
$mLines = @(
    "Option A (Magenta — RECOMMENDED):",
    "  Owner Area 2 (26.3, 33.0), 0 deg",
    "  0% overlap, dz=0.77 m, pad 2.72 m",
    "  Faces N onto S1 (>=2.12 m w2w)",
    "  Attached S to H3_CasaRosa",
    "",
    "Option B (Cyan — NW Volta Hub):",
    "  (23.0, 34.8), -5 deg, dz=0.80 m",
    "  Frees E Plaza for 8x10 Campinho",
    "  Requires shifting S3 mouth ~2.5 m",
    "",
    "Option C (Violet — Area 1/2 Swap):",
    "  (35.5, 33.0), +5 deg, dz=0.77 m",
    "  Serves Route 1 & 2; swaps Area 1/2",
    "",
    "Old M1 Site (Amber — D6b):",
    "  New 2-3F attached residential",
    "  on Rua Principal (opt. 1F shop)"
)
foreach ($ln in $mLines) { $g4.DrawString($ln, $fB, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 17 }

$bPanel.Dispose(); $pBox.Dispose(); $fH.Dispose(); $fB.Dispose(); $fM.Dispose(); $bTxt.Dispose()
Save-Jpeg $bmp4 (Join-Path $MapsDir 'D2_D3_D4_stagea2_options_map.jpg') 88
$g4.Dispose(); $bmp4.Dispose()
Write-Host "Wrote D2_D3_D4_stagea2_options_map.jpg"

# ==============================================================================
# MAP 5: D5_mercadinho_interior_plan.png (Scaled 2D Blueprint: V2 vs Proposed D5)
# ==============================================================================
$c5 = Init-Canvas 1500 1060 ([System.Drawing.Color]::FromArgb(248, 250, 252))
$bmp5 = $c5[0]; $g5 = $c5[1]

$fTitle5 = New-Object System.Drawing.Font('Segoe UI', 15.0, [System.Drawing.FontStyle]::Bold)
$fSub5   = New-Object System.Drawing.Font('Segoe UI', 9.5, [System.Drawing.FontStyle]::Regular)
$fSec5   = New-Object System.Drawing.Font('Segoe UI', 11.5, [System.Drawing.FontStyle]::Bold)
$fLbl5   = New-Object System.Drawing.Font('Segoe UI', 8.2, [System.Drawing.FontStyle]::Bold)
$fDim5   = New-Object System.Drawing.Font('Consolas', 8.5, [System.Drawing.FontStyle]::Bold)
$fTbl5   = New-Object System.Drawing.Font('Consolas', 8.8, [System.Drawing.FontStyle]::Regular)
$bDark5  = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(20, 26, 36))
$bMut5   = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(80, 90, 104))

$g5.DrawString("D5 — Mercadinho Interior Efficiency Proposal (Identical 9.70 x 7.77 m Shell / 8.84 x 7.06 m Clear)", $fTitle5, $bDark5, 36, 14)
$g5.DrawString("Apples-to-apples comparison at 68 px/m | Clear aisles >= 1.25 m for 0.30 m capsule + third-person camera | Rear stock consolidated into corner room", $fSub5, $bMut5, 36, 42)

$sc = 68.0  # pixels per meter (8.84m = 601 px, 7.06m = 480 px)
$xLeft = 66.0; $xRight = 796.0; $yTop = 128.0  # y=0 (street/shutter) at BOTTOM of plan, y=7.06 (rear) at TOP!
$Wpx = [float](8.84 * $sc); $Hpx = [float](7.06 * $sc)

function Draw-Shell([float]$ox, [float]$oy, [string]$hdr, [float]$shX0, [float]$shX1) {
    $g5.DrawString($hdr, $fSec5, $bDark5, $ox - 16, $oy - 44)
    # Outer wall shell (0.43 m visual thickness to represent 9.70 x 7.77 outer envelope)
    $bWall = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(56, 65, 82))
    $bFlr  = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(241, 237, 229))
    $g5.FillRectangle($bWall, $ox - 24, $oy - 24, $Wpx + 48, $Hpx + 48)
    $g5.FillRectangle($bFlr, $ox, $oy, $Wpx, $Hpx)
    # 1m floor tile grid
    $pGrid = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(215, 210, 200), 1.0)
    for ($m = 1; $m -le 8; $m++) { $g5.DrawLine($pGrid, $ox + $m*$sc, $oy, $ox + $m*$sc, $oy + $Hpx) }
    for ($m = 1; $m -le 6; $m++) { $g5.DrawLine($pGrid, $ox, $oy + $Hpx - $m*$sc, $ox + $Wpx, $oy + $Hpx - $m*$sc) }
    # Open rolling shutter along bottom edge (y=0)
    $bOp = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(230, 245, 255))
    $pOp = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(14, 165, 233), 2.5)
    $pOp.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
    $sx = $ox + $shX0 * $sc; $sw = ($shX1 - $shX0) * $sc
    $g5.FillRectangle($bOp, $sx, $oy + $Hpx, $sw, 24)
    $g5.DrawLine($pOp, $sx, $oy + $Hpx + 12, $sx + $sw, $oy + $Hpx + 12)
    $g5.DrawString(("ROLLING SHUTTER ENTRY ({0:N1} m)" -f ($shX1 - $shX0)), $fDim5, $bDark5, $sx + 14, $oy + $Hpx + 30)
    $bWall.Dispose(); $bFlr.Dispose(); $pGrid.Dispose(); $bOp.Dispose(); $pOp.Dispose()
}

function Draw-Fix([float]$ox, [float]$oy, [double]$x0, [double]$y0, [double]$x1, [double]$y1, [System.Drawing.Color]$fill, [System.Drawing.Color]$edge, [string]$lbl) {
    $rx = [float]($ox + $x0 * $sc)
    $ry = [float]($oy + $Hpx - $y1 * $sc)
    $rw = [float](($x1 - $x0) * $sc)
    $rh = [float](($y1 - $y0) * $sc)
    $br = New-Object System.Drawing.SolidBrush($fill)
    $pn = New-Object System.Drawing.Pen($edge, 1.8)
    $g5.FillRectangle($br, $rx, $ry, $rw, $rh)
    $g5.DrawRectangle($pn, $rx, $ry, $rw, $rh)
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Center
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
    $tbr = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(24, 28, 34))
    $rectF = [System.Drawing.RectangleF]::new([float]($rx + 2), [float]($ry + 2), [float]([Math]::Max(2.0, $rw - 4)), [float]([Math]::Max(2.0, $rh - 4)))
    $g5.DrawString($lbl, $fLbl5, $tbr, $rectF, $sf)
    $br.Dispose(); $pn.Dispose(); $sf.Dispose(); $tbr.Dispose()
}

function Draw-Dim([float]$x1, [float]$y1, [float]$x2, [float]$y2, [string]$txt, [System.Drawing.Color]$col) {
    $pn = New-Object System.Drawing.Pen($col, 2.0)
    $g5.DrawLine($pn, $x1, $y1, $x2, $y2)
    $mx = ($x1 + $x2) * 0.5; $my = ($y1 + $y2) * 0.5
    Draw-Badge $g5 $txt $mx $my ([System.Drawing.Color]::White) $col $col 7.6 $true
    $pn.Dispose()
}

# --- LEFT: CURRENT V2 INTERIOR (measured directly from R7) ---
# Local mapping: V2 X_local = X - 39.82 (0..8.84), Y_local = Y - 12.60 (0..7.06)
Draw-Shell $xLeft $yTop "CURRENT V2 INTERIOR (Measured from R7 — 62.4 m2 clear)" 0.48 5.68
Draw-Fix $xLeft $yTop 0.00 1.73 1.75 3.77 ([System.Drawing.Color]::FromArgb(254,215,170)) ([System.Drawing.Color]::FromArgb(194,65,12)) "Counter / POS`n1.75x2.04m"
Draw-Fix $xLeft $yTop 0.00 2.50 0.30 4.60 ([System.Drawing.Color]::FromArgb(253,186,116)) ([System.Drawing.Color]::FromArgb(154,52,18)) ""
Draw-Fix $xLeft $yTop 3.15 1.50 3.75 3.50 ([System.Drawing.Color]::FromArgb(191,219,254)) ([System.Drawing.Color]::FromArgb(29,78,216)) "Gond.`nA`n2.0m"
Draw-Fix $xLeft $yTop 5.30 1.50 5.90 3.50 ([System.Drawing.Color]::FromArgb(191,219,254)) ([System.Drawing.Color]::FromArgb(29,78,216)) "Gond.`nB`n2.0m"
Draw-Fix $xLeft $yTop 8.14 1.80 8.84 3.98 ([System.Drawing.Color]::FromArgb(165,243,252)) ([System.Drawing.Color]::FromArgb(14,116,144)) "Cooler`n2.18m"
Draw-Fix $xLeft $yTop 8.48 4.06 8.84 4.80 ([System.Drawing.Color]::FromArgb(253,230,138)) ([System.Drawing.Color]::FromArgb(161,98,7)) ""
Draw-Fix $xLeft $yTop 0.02 5.14 8.82 5.92 ([System.Drawing.Color]::FromArgb(226,232,240)) ([System.Drawing.Color]::FromArgb(100,116,139)) "Stock Crates Strip (8.80 x 0.78 m — blocks full rear width)"
Draw-Fix $xLeft $yTop 0.18 6.63 8.68 7.06 ([System.Drawing.Color]::FromArgb(203,213,225)) ([System.Drawing.Color]::FromArgb(71,85,105)) "Rear Stock Shelf (8.50 m)"
Draw-Fix $xLeft $yTop 5.90 -0.90 6.86 -0.27 ([System.Drawing.Color]::FromArgb(187,247,208)) ([System.Drawing.Color]::FromArgb(21,128,61)) "Ext.`n0.6m2"

# V2 aisle dimensions
$cOk  = [System.Drawing.Color]::FromArgb(21, 128, 61)
$cWrn = [System.Drawing.Color]::FromArgb(180, 83, 9)
$cBad = [System.Drawing.Color]::FromArgb(220, 38, 38)
Draw-Dim ($xLeft + 1.75*$sc) ($yTop + $Hpx - 2.5*$sc) ($xLeft + 3.15*$sc) ($yTop + $Hpx - 2.5*$sc) "1.40m" $cOk
Draw-Dim ($xLeft + 3.75*$sc) ($yTop + $Hpx - 2.5*$sc) ($xLeft + 5.30*$sc) ($yTop + $Hpx - 2.5*$sc) "1.55m" $cOk
Draw-Dim ($xLeft + 5.90*$sc) ($yTop + $Hpx - 2.5*$sc) ($xLeft + 8.14*$sc) ($yTop + $Hpx - 2.5*$sc) "2.24m (unused)" $cWrn
Draw-Dim ($xLeft + 4.4*$sc) ($yTop + $Hpx - 5.92*$sc) ($xLeft + 4.4*$sc) ($yTop + $Hpx - 6.63*$sc) "0.71m TIGHT!" $cBad
Draw-Dim ($xLeft + 3.45*$sc) ($yTop + $Hpx) ($xLeft + 3.45*$sc) ($yTop + $Hpx - 1.50*$sc) "1.50m" $cOk

# --- RIGHT: PROPOSED EFFICIENT D5 INTERIOR ---
Draw-Shell $xRight $yTop "PROPOSED D5 EFFICIENT INTERIOR (Same 62.4 m2 — All Aisles >= 1.25 m)" 1.80 6.20
Draw-Fix $xRight $yTop 0.00 0.45 1.55 2.55 ([System.Drawing.Color]::FromArgb(254,215,170)) ([System.Drawing.Color]::FromArgb(194,65,12)) "Checkout / POS`nL-Counter`n(near entry)"
Draw-Fix $xRight $yTop 0.00 3.00 0.45 6.56 ([System.Drawing.Color]::FromArgb(253,230,138)) ([System.Drawing.Color]::FromArgb(161,98,7)) "W`nShlf`n3.6m"
Draw-Fix $xRight $yTop 2.95 1.60 3.55 4.40 ([System.Drawing.Color]::FromArgb(191,219,254)) ([System.Drawing.Color]::FromArgb(29,78,216)) "Gond.`nA`n2.80m"
Draw-Fix $xRight $yTop 5.05 1.60 5.65 4.40 ([System.Drawing.Color]::FromArgb(191,219,254)) ([System.Drawing.Color]::FromArgb(29,78,216)) "Gond.`nB`n2.80m"
Draw-Fix $xRight $yTop 8.14 2.05 8.84 5.45 ([System.Drawing.Color]::FromArgb(165,243,252)) ([System.Drawing.Color]::FromArgb(14,116,144)) "4-Door`nCoolers`n3.40m"
Draw-Fix $xRight $yTop 6.30 0.00 8.50 0.80 ([System.Drawing.Color]::FromArgb(187,247,208)) ([System.Drawing.Color]::FromArgb(21,128,61)) "Indoor Produce / Bread`n2.20 x 0.80 m (1.76 m2)"
Draw-Fix $xRight $yTop 0.45 6.61 5.85 7.06 ([System.Drawing.Color]::FromArgb(253,230,138)) ([System.Drawing.Color]::FromArgb(161,98,7)) "Rear Bulk & Household Wall Shelving (5.40 m)"
Draw-Fix $xRight $yTop 6.04 5.66 8.84 7.06 ([System.Drawing.Color]::FromArgb(226,232,240)) ([System.Drawing.Color]::FromArgb(71,85,105)) "Compact Back Stock Room`n2.80 x 1.40 m (3.92 m2)`n+ 2.60 m racks"
Draw-Fix $xRight $yTop 6.30 -1.06 8.70 -0.36 ([System.Drawing.Color]::FromArgb(134,239,172)) ([System.Drawing.Color]::FromArgb(20,83,45)) "Ext. Produce Stand`n2.40 x 0.70 m (1.68 m2, 2.8x)"

# Proposed D5 aisle dimensions (ALL >= 1.25 m!)
Draw-Dim ($xRight + 1.55*$sc) ($yTop + $Hpx - 1.9*$sc) ($xRight + 2.95*$sc) ($yTop + $Hpx - 1.9*$sc) "1.40m" $cOk
Draw-Dim ($xRight + 3.55*$sc) ($yTop + $Hpx - 3.0*$sc) ($xRight + 5.05*$sc) ($yTop + $Hpx - 3.0*$sc) "1.50m" $cOk
Draw-Dim ($xRight + 5.65*$sc) ($yTop + $Hpx - 3.0*$sc) ($xRight + 8.14*$sc) ($yTop + $Hpx - 3.0*$sc) "2.49m" $cOk
Draw-Dim ($xRight + 4.30*$sc) ($yTop + $Hpx) ($xRight + 4.30*$sc) ($yTop + $Hpx - 1.60*$sc) "1.60m" $cOk
Draw-Dim ($xRight + 3.25*$sc) ($yTop + $Hpx - 4.40*$sc) ($xRight + 3.25*$sc) ($yTop + $Hpx - 6.61*$sc) "2.21m" $cOk
Draw-Dim ($xRight + 6.80*$sc) ($yTop + $Hpx - 4.40*$sc) ($xRight + 6.80*$sc) ($yTop + $Hpx - 5.66*$sc) "1.26m" $cOk
Draw-Dim ($xRight + 8.35*$sc) ($yTop + $Hpx - 0.80*$sc) ($xRight + 8.35*$sc) ($yTop + $Hpx - 2.05*$sc) "1.25m" $cOk

# Player 0.30m capsule + 0.65m turning envelope shown in central aisle
$capX = [float]($xRight + 4.30 * $sc); $capY = [float]($yTop + $Hpx - 2.20 * $sc)
$pEnv = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(200, 220, 38, 38), 1.6)
$pEnv.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dot
$brCap = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(210, 220, 38, 38))
$g5.DrawEllipse($pEnv, $capX - 0.60*$sc, $capY - 0.60*$sc, 1.20*$sc, 1.20*$sc)
$g5.FillEllipse($brCap, $capX - 0.30*$sc, $capY - 0.30*$sc, 0.60*$sc, 0.60*$sc)
Draw-Badge $g5 "0.30m capsule" $capX ($capY + 26) ([System.Drawing.Color]::FromArgb(230, 185, 28, 28)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 7.2 $true
$pEnv.Dispose(); $brCap.Dispose()

# Bottom Quantitative Comparison Panel
$by = 708
$bBox = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$pBox = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(190, 200, 212), 1.5)
$g5.FillRectangle($bBox, 42, $by, 1416, 324)
$g5.DrawRectangle($pBox, 42, $by, 1416, 324)
$g5.DrawString("FIXTURE CAPACITY & CIRCULATION COMPARISON (V2 Measured vs Proposed D5)", $fSec5, $bDark5, 62, $by + 14)

$rows5 = @(
    "METRIC                              | CURRENT V2 (R7)    | PROPOSED D5        | DELTA / BENEFIT",
    "------------------------------------+--------------------+--------------------+----------------------------------------------",
    "Outer Shell / Clear Interior        | 9.70x7.77 / 62.4m2 | 9.70x7.77 / 62.4m2 | Same footprint (zero shrinkage, meets rule)",
    "Active Customer Retail Area         | 45.4 m2 (72.7%)    | 58.5 m2 (93.7%)    | +13.1 m2 (+28.8% usable shopping floor)",
    "Back Storage Area                   | 17.0 m2 (full rear)| 3.92 m2 (SE corner)| Eliminates wasted full-width rear corridor",
    "Double-Sided Gondola Shelf Faces    | 8.00 lin. m        | 11.20 lin. m       | +3.20 lin. m (+40.0% product facing)",
    "Wall + Stock Shelving Run           | 11.34 lin. m       | 13.66 lin. m       | +2.32 lin. m (+20.5% dry/bulk capacity)",
    "Beverage / Dairy Coolers            | 2.18 lin. m        | 3.40 lin. m       | +1.22 lin. m (+56.0% cooler frontage)",
    "Indoor Produce / Bakery Display     | 0.00 m2 (none)     | 1.76 m2 (front-E)  | New focal zone at entry (low 0.90 m height)",
    "Exterior Produce Stand (Street)     | 0.60 m2 (0.96x0.63)| 1.68 m2 (2.40x0.70)| 2.8x larger sidewalk/street storytelling draw",
    "Minimum Clear Public Aisle          | 1.40 m (back 0.71m)| 1.25 m (loop 1.40+)| Zero <1.25 m pinches; clean 3rd-person orbit",
    "Camera & Gameplay Readiness         | Rear dead-end trap | Full U-loop flow   | Supports Father+Child + HybridCameraV2 indoor"
)
$ry5 = $by + 44
$fTblB = New-Object System.Drawing.Font('Consolas', 8.8, [System.Drawing.FontStyle]::Bold)
for ($i = 0; $i -lt $rows5.Count; $i++) {
    $fUse = if ($i -eq 0) { $fTblB } else { $fTbl5 }
    $g5.DrawString($rows5[$i], $fUse, $bDark5, 62, [float]$ry5)
    $ry5 += 22
}
$bBox.Dispose(); $pBox.Dispose(); $fTitle5.Dispose(); $fSub5.Dispose(); $fSec5.Dispose(); $fLbl5.Dispose(); $fDim5.Dispose(); $fTbl5.Dispose(); $fTblB.Dispose(); $bDark5.Dispose(); $bMut5.Dispose()
$bmp5.Save((Join-Path $MapsDir 'D5_mercadinho_interior_plan.png'), [System.Drawing.Imaging.ImageFormat]::Png)
$g5.Dispose(); $bmp5.Dispose()
Write-Host "Wrote D5_mercadinho_interior_plan.png"

# ==============================================================================
# MAP 6: D7_densification_infill_map.jpg (22 Numbered Infill Candidates + Metrics)
# ==============================================================================
$c6 = Init-Canvas 1560 1300 ([System.Drawing.Color]::FromArgb(247, 248, 250))
$bmp6 = $c6[0]; $g6 = $c6[1]
Draw-MapFrame $g6 $BaseImg 42 56 "D7 — Attached Densification Infill Candidates (INF-01 to INF-22)" "0% building/stair/road overlap | Pulls facades to street line | Rua Principal preserved; main walking network >= 2.0 m wall-to-wall"

$veil6 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(50, 255, 255, 255))
$g6.FillRectangle($veil6, 42, 56, 1200, 1200)
$veil6.Dispose()

# Draw Option A Mercadinho + Campinho for context
$optA6 = PolyPts $Ana.mercadinho_options.OptA_Area2_Plaza.poly 42 56
$brOA6 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(95, 192, 38, 211))
$pOA6  = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(230, 134, 25, 143), 2.5)
$g6.FillPolygon($brOA6, $optA6); $g6.DrawPolygon($pOA6, $optA6)
$brOA6.Dispose(); $pOA6.Dispose()

$cp6 = PolyPts $Ana.campinho_candidates.Camp_Rec_10x7_m35deg.poly 42 56
$brCP6 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(85, 34, 197, 94))
$pCP6  = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(230, 20, 83, 45), 2.5)
$g6.FillPolygon($brCP6, $cp6); $g6.DrawPolygon($pCP6, $cp6)
$brCP6.Dispose(); $pCP6.Dispose()

# Draw all 22 INF polygons color-coded by category
foreach ($inf in $Ana.densification_candidates) {
    $pts = PolyPts $inf.poly 42 56
    if ($inf.id -eq 'INF-01') {
        $fc = [System.Drawing.Color]::FromArgb(175, 220, 38, 38); $ec = [System.Drawing.Color]::FromArgb(255, 127, 29, 29)
    } elseif ($inf.is_overhead) {
        $fc = [System.Drawing.Color]::FromArgb(120, 14, 165, 233); $ec = [System.Drawing.Color]::FromArgb(245, 3, 105, 161)
    } elseif ($inf.type -like '*Quintal*') {
        $fc = [System.Drawing.Color]::FromArgb(165, 234, 179, 8); $ec = [System.Drawing.Color]::FromArgb(245, 133, 77, 14)
    } elseif ($inf.type -like '*stair*') {
        $fc = [System.Drawing.Color]::FromArgb(165, 249, 115, 22); $ec = [System.Drawing.Color]::FromArgb(245, 154, 52, 18)
    } else {
        $fc = [System.Drawing.Color]::FromArgb(150, 225, 29, 72); $ec = [System.Drawing.Color]::FromArgb(245, 136, 19, 55)
    }
    $br = New-Object System.Drawing.SolidBrush($fc)
    $pn = New-Object System.Drawing.Pen($ec, 2.2)
    if ($inf.is_overhead) { $pn.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash }
    $g6.FillPolygon($br, $pts); $g6.DrawPolygon($pn, $pts)
    $br.Dispose(); $pn.Dispose()

    $cp = Pt ([double]$inf.center[0]) ([double]$inf.center[1]) 42 56
    $num = $inf.id.Replace('INF-', '')
    Draw-Badge $g6 $num $cp.X $cp.Y $ec ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 7.6 $true
}

$pOA6L = Pt 26.3 33.0 42 56
Draw-Badge $g6 "MKT OPT A" $pOA6L.X $pOA6L.Y ([System.Drawing.Color]::FromArgb(230, 134, 25, 143)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 8.0 $true
$pCP6L = Pt 39.5 31.5 42 56
Draw-Badge $g6 "CAMPINHO" $pCP6L.X $pCP6L.Y ([System.Drawing.Color]::FromArgb(230, 20, 83, 45)) ([System.Drawing.Color]::White) ([System.Drawing.Color]::White) 8.0 $true

# Right panel: Categories + Before/After Cover & W2W Model
$px = 1262; $py = 56
$bPanel = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$pBox   = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(200, 206, 214), 1.2)
$g6.FillRectangle($bPanel, $px, $py, 282, 1200)
$g6.DrawRectangle($pBox, $px, $py, 282, 1200)
$fH = New-Object System.Drawing.Font('Segoe UI', 10.0, [System.Drawing.FontStyle]::Bold)
$fB = New-Object System.Drawing.Font('Segoe UI', 8.4, [System.Drawing.FontStyle]::Regular)
$fM = New-Object System.Drawing.Font('Consolas', 8.0, [System.Drawing.FontStyle]::Regular)
$fMB = New-Object System.Drawing.Font('Consolas', 8.0, [System.Drawing.FontStyle]::Bold)
$bTxt = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(25, 30, 38))

$yCur = $py + 14
$g6.DrawString("INFILL CATEGORIES (22 ITEMS)", $fH, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 24
$cats6 = @(
    @([System.Drawing.Color]::FromArgb(225,29,72),  "Attached 1-2F Puxadinho / Annex"),
    @([System.Drawing.Color]::FromArgb(220,38,38),  "INF-01 Shortcut Closure (1F)"),
    @([System.Drawing.Color]::FromArgb(234,179,8),  "Quintal Wall / Yard Closure"),
    @([System.Drawing.Color]::FromArgb(14,165,233), "Overhead Bridge / 2F Overhang"),
    @([System.Drawing.Color]::FromArgb(249,115,22), "External Laje Stair (INF-22)"),
    @([System.Drawing.Color]::FromArgb(192,38,211), "Relocated Mercadinho (Opt A)"),
    @([System.Drawing.Color]::FromArgb(34,197,94),  "Leveled Campinho Court (70 m2)")
)
foreach ($ct in $cats6) {
    $sb = New-Object System.Drawing.SolidBrush($ct[0])
    $g6.FillRectangle($sb, $px + 14, $yCur + 2, 16, 12)
    $g6.DrawRectangle($pBox, $px + 14, $yCur + 2, 16, 12)
    $g6.DrawString($ct[1], $fB, $bTxt, [float]($px + 36), [float]$yCur)
    $sb.Dispose(); $yCur += 21
}

$yCur += 12
$g6.DrawLine($pBox, $px + 10, $yCur, $px + 272, $yCur); $yCur += 12
$g6.DrawString("COVER BEFORE vs AFTER (EST.)", $fH, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 22
$cb = $Ana.cover_before_after_estimate.before_measured
$ca = $Ana.cover_before_after_estimate.after_model_estimate
$cEst = @(
    ("Built cover:  {0,4:N1}% -> {1,4:N1}% (+{2:N1}%)" -f $cb.built_cover_pct, $ca.built_cover_pct, ($ca.built_cover_pct - $cb.built_cover_pct)),
    ("Paved+Court:  {0,4:N1}% -> {1,4:N1}% (+{2:N1}%)" -f $cb.paved_pct, $ca.paved_plus_campinho_pct, ($ca.paved_plus_campinho_pct - $cb.paved_pct)),
    ("Walls/struct: {0,4:N1}% -> {1,4:N1}%" -f $cb.walls_structures_pct, $ca.walls_structures_pct),
    ("Exposed soil: {0,4:N1}% -> {1,4:N1}% ({2:N1}%)" -f $cb.exposed_soil_pct, $ca.exposed_soil_pct, ($ca.exposed_soil_pct - $cb.exposed_soil_pct)),
    ("Added ground infill: +{0:N1} m2" -f $ca.added_infill_m2),
    ("Added Opt A Mkt:     +{0:N1} m2" -f $ca.added_relocated_mercadinho_m2)
)
foreach ($ln in $cEst) { $g6.DrawString($ln, $fM, $bTxt, [float]($px + 10), [float]$yCur); $yCur += 18 }

$yCur += 12
$g6.DrawLine($pBox, $px + 10, $yCur, $px + 272, $yCur); $yCur += 12
$g6.DrawString("W2W MEDIAN BEFORE -> AFTER*", $fH, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 22
$g6.DrawString("ID   BefMed AftMed AftMin", $fMB, $bTxt, [float]($px + 10), [float]$yCur); $yCur += 18
$stList = @('P','S1','A1','A2','S2','S3','S4','S5','S6','S8','S10','S11','S12')
foreach ($sid in $stList) {
    $m = $Ana.street_w2w_before_after_model.$sid
    $ln = "{0,-4} {1,5:N1}m {2,5:N1}m {3,5:N1}m" -f $sid, $m.before_measured.median_m, $m.after_model_estimate.median_m, $m.after_model_estimate.min_m
    $g6.DrawString($ln, $fM, $bTxt, [float]($px + 10), [float]$yCur); $yCur += 17
}
$yCur += 8
$g6.DrawString("*In-memory BVH raycast model", $fB, $bTxt, [float]($px + 10), [float]$yCur); $yCur += 16
$g6.DrawString("(ESTIMATE). All main walking", $fB, $bTxt, [float]($px + 10), [float]$yCur); $yCur += 16
$g6.DrawString("streets stay >=2.12 m w2w;", $fB, $bTxt, [float]($px + 10), [float]$yCur); $yCur += 16
$g6.DrawString("Rua Principal keeps full width.", $fB, $bTxt, [float]($px + 10), [float]$yCur); $yCur += 22

$g6.DrawLine($pBox, $px + 10, $yCur, $px + 272, $yCur); $yCur += 10
$g6.DrawString("QUICK INDEX (01-22)", $fH, $bTxt, [float]($px + 12), [float]$yCur); $yCur += 20
$idxLines = @(
    "01 Shortcut closure (H3-H4)",
    "02 SE alley drop-off wall",
    "03-07 Rua Principal N & gaps",
    "08-10 W hillside / S11 / S2",
    "11-13 Beco da Caixa (S3) W",
    "14-15 Ladeira Leste (S4)",
    "16-17 S1 East leg enclosure",
    "18/20 Overhead bridge/overhang",
    "19 NW Viela Norte | 21 Backstop",
    "22 Opt A west laje stair"
)
foreach ($ln in $idxLines) { $g6.DrawString($ln, $fB, $bTxt, [float]($px + 10), [float]$yCur); $yCur += 16 }

$bPanel.Dispose(); $pBox.Dispose(); $fH.Dispose(); $fB.Dispose(); $fM.Dispose(); $fMB.Dispose(); $bTxt.Dispose()
Save-Jpeg $bmp6 (Join-Path $MapsDir 'D7_densification_infill_map.jpg') 88
$g6.Dispose(); $bmp6.Dispose()
Write-Host "Wrote D7_densification_infill_map.jpg"

$BaseImg.Dispose()
Remove-Item $BasePath -Force
Write-Host "Removed temporary _base_5cm_1200.png. All 6 maps rendered cleanly."
Get-ChildItem $MapsDir | Select-Object Name, @{N='KB';E={[Math]::Round($_.Length/1024,1)}} | Format-Table -AutoSize
