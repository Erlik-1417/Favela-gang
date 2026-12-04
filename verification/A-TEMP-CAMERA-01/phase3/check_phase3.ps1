# A-TEMP-CAMERA-01C: evaluates the Phase 3 real-environment camera probe (FavelaCompositionV2IntegratedR2_CameraR1).
# Compares phase3/telemetry_P3.csv (production HybridCameraV2 with the fix) against phase3/telemetry_A0.csv (pre-fix camera,
# same scene, same 1/60 s deterministic input, 4 s settle). Act phase only. Writes phase3/thresholds_phase3.md; exits 1 on any FAIL.
#   powershell -File verification/A-TEMP-CAMERA-01/phase3/check_phase3.ps1
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$inv = [Globalization.CultureInfo]::InvariantCulture
function N($s) { [double]::Parse($s, $inv) }
$p3 = @{}; Import-Csv "$here\telemetry_P3.csv" | Where-Object phase -eq "act" | Group-Object scenario, segment | ForEach-Object { $p3[$_.Name] = @($_.Group) }
$a0 = @{}; Import-Csv "$here\telemetry_A0.csv" | Where-Object phase -eq "act" | Group-Object scenario, segment | ForEach-Object { $a0[$_.Name] = @($_.Group) }
$out = New-Object System.Collections.Generic.List[string]
$info = New-Object System.Collections.Generic.List[string]
$fail = 0
function Add-Check([string]$name, [bool]$pass, [string]$detail) {
    $script:out.Add("| $name | $(if ($pass) { 'PASS' } else { 'FAIL' }) | $detail |")
    if (-not $pass) { $script:fail++ }
}
function Stat($rows, [string]$col, [string]$op) { ($rows | ForEach-Object { N $_.$col } | Measure-Object -Minimum -Maximum -Average).$op }
$out.Add("| Check | Result | Measured (P3 / pre-fix A0) |"); $out.Add("|---|---|---|")

# 1. open-air forward motion: no W-dependent pull-in, no pitch kick (the Phase 1 defect)
$open = "open_street_rua_principal", "alley_east", "mercadinho_se_corner", "roof_stair_up", "roof_stair_down"
foreach ($k in ($p3.Keys | Where-Object { $s = $_ -split ', '; $s[0] -in $open -and $s[1] -in "W_walk", "W_run" } | Sort-Object)) {
    $r = $p3[$k]; $b = $a0[$k]
    # pull-in ratio: Distance / min(Distance at segment start, Desired). Running raises Desired 3.40 -> 3.75 m and the camera
    # eases outward over ~2 s by design; a plain Distance/Desired ratio would flag that ease, so it is shown separately.
    $s0 = N $r[0].Distance; $s0A = N $b[0].Distance
    $ratio = ($r | ForEach-Object { (N $_.Distance) / [math]::Min($s0, (N $_.DesiredDistance)) } | Measure-Object -Minimum).Minimum
    $ratioA = ($b | ForEach-Object { (N $_.Distance) / [math]::Min($s0A, (N $_.DesiredDistance)) } | Measure-Object -Minimum).Minimum
    $plain = ($r | ForEach-Object { (N $_.Distance) / (N $_.DesiredDistance) } | Measure-Object -Minimum).Minimum
    $pitch = ($r | ForEach-Object { [math]::Abs((N $_.ExtraPitch)) } | Measure-Object -Maximum).Maximum
    $pitchA = ($b | ForEach-Object { [math]::Abs((N $_.ExtraPitch)) } | Measure-Object -Maximum).Maximum
    Add-Check "${k}: no pull-in (Distance >= 0.95 x min(start, Desired)), abs(ExtraPitch) < 1 deg" (($ratio -ge 0.95) -and ($pitch -lt 1)) ([string]::Format($inv, "pull-in ratio {0:0.000} / {1:0.000}; pitch {2:0.00} / {3:0.00} deg; P3 min Distance/Desired {4:0.000} (start {5:0.00} m, end {6:0.00} m of {7:0.00} m)", $ratio, $ratioA, $pitch, $pitchA, $plain, $s0, (N $r[-1].Distance), (N $r[-1].DesiredDistance)))
}

# 2. every W segment: no occlusion, camera >= 0.20 m from non-player geometry, no regression vs pre-fix
foreach ($k in ($p3.Keys | Where-Object { $_ -match ', W_' } | Sort-Object)) {
    $r = $p3[$k]; $b = $a0[$k]
    $clr = Stat $r clearance Minimum; $occ = @($r | Where-Object occluded -eq "1").Count
    $hid = @($r | Where-Object bodyVisible -eq "0").Count; $hidA = @($b | Where-Object bodyVisible -eq "0").Count
    $mean = Stat $r Distance Average; $meanA = Stat $b Distance Average
    $ok = ($clr -ge 0.20) -and ($occ -eq 0) -and ($hid -le $hidA) -and ($mean -ge $meanA - 0.01)
    Add-Check "${k}: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix" $ok ([string]::Format($inv, "clr {0:0.000} m; occluded {1}; hidden {2} / {3} of {4}; mean D {5:0.00} / {6:0.00} m", $clr, $occ, $hid, $hidA, $r.Count, $mean, $meanA))
}

# 3. non-W segments: per-frame identical to the pre-fix camera. The look-ahead pivot follows velocity, so strafing can also
#    push it past the capsule; a difference passes only if the pre-fix camera recorded a Player self hit at or before the first
#    diverging frame AND the fixed camera is never closer or narrower than the pre-fix one (the fix removed a self effect).
$selfCols = "LA_self", "FitP_self", "FitA_self", "ShP_self", "ShA_self", "Safe_self"
foreach ($k in ($p3.Keys | Where-Object { $_ -notmatch ', W_' } | Sort-Object)) {
    $r = $p3[$k]; $b = $a0[$k]
    if ($r.Count -ne $b.Count) { Add-Check "$k frame alignment" $false "$($r.Count) vs $($b.Count) frames"; continue }
    $max = 0.0; $at = ""; $first = -1; $worse = 0.0
    for ($i = 0; $i -lt $r.Count; $i++) {
        foreach ($c in "Distance", "pivotToCam", "Shoulder") {
            $d = [math]::Abs((N $r[$i].$c) - (N $b[$i].$c))
            if ($d -gt 0.01 -and $first -lt 0) { $first = $i }
            if ($d -gt $max) { $max = $d; $at = "$c at segT $($r[$i].segT)" }
        }
        $worse = [math]::Max($worse, [math]::Max((N $b[$i].Distance) - (N $r[$i].Distance), [math]::Abs((N $b[$i].Shoulder)) - [math]::Abs((N $r[$i].Shoulder))))
    }
    if ($first -lt 0) { Add-Check "${k}: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder)" $true ([string]::Format($inv, "max delta {0:0.0000} m over {1} frames", $max, $r.Count)); continue }
    $selfAt = -1; for ($i = 0; $i -le $first; $i++) { foreach ($c in $selfCols) { if ($b[$i].$c -eq "1" -and $selfAt -lt 0) { $selfAt = $i; $selfCol = $c } } }
    Add-Check "${k}: differs from pre-fix only through a removed Player self hit, never closer or narrower" (($selfAt -ge 0) -and ($worse -le 0.01)) ([string]::Format($inv, "max delta {0:0.0000} m ({1}); first divergence segT {2}; pre-fix self hit {3} at segT {4}; P3 worse than pre-fix by at most {5:0.0000} m", $max, $at, $r[[math]::Max($first, 0)].segT, $(if ($selfAt -ge 0) { "$selfCol=Player" } else { "NONE" }), $(if ($selfAt -ge 0) { $b[$selfAt].segT } else { "-" }), $worse))
}

# informational: tight geometry (any segment with clearance < 0.20 m or body hidden), shown with the pre-fix values
$info.Add("| Segment | min Distance P3 / A0 | min clearance P3 / A0 | body hidden P3 / A0 | nearest blocker (P3 FitA) |"); $info.Add("|---|---|---|---|---|")
foreach ($k in ($p3.Keys | Sort-Object)) {
    $r = $p3[$k]; $b = $a0[$k]
    $clr = Stat $r clearance Minimum; $hid = @($r | Where-Object bodyVisible -eq "0").Count
    if ($clr -ge 0.20 -and $hid -eq 0) { continue }
    $blk = ($r | Where-Object { $_.FitA_name -and $_.FitA_self -eq "0" } | Group-Object FitA_name | Sort-Object Count -Descending | Select-Object -First 1).Name
    $info.Add([string]::Format($inv, "| $k | {0:0.00} / {1:0.00} m | {2:0.00} / {3:0.00} m | {4:0}% / {5:0}% | {6} |", (Stat $r Distance Minimum), (Stat $b Distance Minimum), $clr, (Stat $b clearance Minimum), (100.0 * $hid / $r.Count), (100.0 * @($b | Where-Object bodyVisible -eq "0").Count / $b.Count), $blk))
}
$summary = "**$(if ($fail -eq 0) { 'ALL PASS' } else { "$fail FAIL" })**, $($out.Count - 2) checks"
$doc = @("# A-TEMP-CAMERA-01C real-environment camera checks (FavelaCompositionV2IntegratedR2_CameraR1)", "",
    "P3 = production HybridCameraV2 (fixed); A0 = pre-fix HybridCameraV2 from 6dd1353, same scene and input. Act phase, 1/60 s, 4 s settle.", "",
    $summary, "") + $out + @("", "## Tight geometry (informational; same constraint exists before the fix)", "") + $info
[IO.File]::WriteAllLines("$here\thresholds_phase3.md", [string[]]$doc, (New-Object Text.UTF8Encoding($false)))
Write-Host $summary
$out | Where-Object { $_ -match '\| FAIL \|' } | ForEach-Object { Write-Host $_ }
exit $(if ($fail -eq 0) { 0 } else { 1 })
