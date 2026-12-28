# make_pairs.ps1 -Dir <pictures> -Views a,b,c : puts the before picture above the after picture of the same view. Marks.txt lines "view x y label" (0..1) write a numbered tag on both.
param([string]$Dir,[string]$Views,[string]$Marks='')
Add-Type -AssemblyName System.Drawing
$Tags=@(); if($Marks){ $Tags=Get-Content $Marks | ForEach-Object { ,($_ -split '\s+') } }
$enc=[System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$ep=New-Object System.Drawing.Imaging.EncoderParameters 1; $ep.Param[0]=New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality),([long]90)
$sf=New-Object System.Drawing.StringFormat; $sf.Alignment='Center'; $sf.LineAlignment='Center'
foreach($v in $Views -split ','){
  $a=[System.Drawing.Image]::FromFile("$Dir\${v}_before.jpg"); $b=[System.Drawing.Image]::FromFile("$Dir\${v}_after.jpg"); $w=$a.Width; $h=$a.Height
  $o=New-Object System.Drawing.Bitmap $w,($h*2+8); $g=[System.Drawing.Graphics]::FromImage($o); $g.Clear([System.Drawing.Color]::White); $g.SmoothingMode='AntiAlias'; $g.TextRenderingHint='AntiAlias'
  $k=$w/1280; $f=New-Object System.Drawing.Font 'Segoe UI',(20*$k),([System.Drawing.FontStyle]::Bold),([System.Drawing.GraphicsUnit]::Pixel); $i=0
  foreach($p in $a,$b){ $y=$i*($h+8); $g.DrawImage($p,0,$y,$w,$h)
    $t=('BEFORE','AFTER')[$i]; $g.FillRectangle((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(200,20,20,20))),[single](12*$k),[single]($y+12*$k),[single](110*$k),[single](34*$k)); $g.DrawString($t,$f,[System.Drawing.Brushes]::White,(New-Object System.Drawing.RectangleF (12*$k),($y+12*$k),(110*$k),(34*$k)),$sf)
    foreach($m in $Tags){ if($m[0] -eq $v){ $x=[double]$m[1]*$w; $q=$y+[double]$m[2]*$h; $r=17*$k; $g.FillEllipse([System.Drawing.Brushes]::White,[single]($x-$r),[single]($q-$r),[single](2*$r),[single](2*$r)); $g.DrawString($m[3],$f,[System.Drawing.Brushes]::Black,(New-Object System.Drawing.RectangleF ($x-$r),($q-$r),(2*$r),(2*$r)),$sf) } }
    $i++ }
  $g.Dispose(); $o.Save("$Dir\pair_$v.jpg",$enc,$ep); $o.Dispose(); $a.Dispose(); $b.Dispose() }
