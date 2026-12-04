# A-TEMP-CAMERA-01B: evaluates the Phase 2 acceptance thresholds on <Dir>/telemetry_P2.csv (act phase only) and compares
# non-W segments frame by frame against a pre-fix baseline telemetry file. Writes phase2/<Report> and exits 1 on any FAIL.
#   check_thresholds.ps1 -Dir telemetry_settle4 -Baseline phase2/telemetry_settle4/telemetry_A0.csv -Report thresholds_settle4.md   (primary)
#   check_thresholds.ps1 -Dir telemetry -Baseline telemetry/telemetry_A.csv -Report thresholds_vs_phase1.md                         (Phase 1 harness, 1.5 s settle)
param([string]$Dir = "telemetry_settle4", [string]$Baseline = "phase2/telemetry_settle4/telemetry_A0.csv", [string]$Report = "thresholds_settle4.md")
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$ver = Split-Path -Parent $here
$inv = [Globalization.CultureInfo]::InvariantCulture
function N($s) { [double]::Parse($s, $inv) }
$rows = Import-Csv "$here\$Dir\telemetry_P2.csv" | Where-Object phase -eq "act"
$groups = $rows | Group-Object scenario, segment
$out = New-Object System.Collections.Generic.List[string]
$fail = 0
function Add-Check([string]$name, [bool]$pass, [string]$detail) {
    $script:out.Add("| $name | $(if ($pass) { 'PASS' } else { 'FAIL' }) | $detail |")
    if (-not $pass) { $script:fail++ }
}
$out.Add("| Check | Result | Measured |"); $out.Add("|---|---|---|")

# open ground W walk
$ow = $rows | Where-Object { $_.scenario -eq "open_ground" -and $_.segment -eq "W_walk" }
$ratio = ($ow | ForEach-Object { (N $_.Distance) / (N $_.DesiredDistance) } | Measure-Object -Minimum).Minimum
$pitch = ($ow | ForEach-Object { [math]::Abs((N $_.ExtraPitch)) } | Measure-Object -Maximum).Maximum
Add-Check "open_ground W walk: min Distance >= 0.95 x DesiredDistance" ($ratio -ge 0.95) ("min ratio {0:0.0000} over {1} frames" -f $ratio, $ow.Count)
Add-Check "open_ground W walk: abs(ExtraPitch) < 1 deg" ($pitch -lt 1) ("max {0:0.0000} deg" -f $pitch)

# every W segment
foreach ($g in $groups | Where-Object { $_.Name -match ', W_' }) {
    $clr = ($g.Group | ForEach-Object { N $_.clearance } | Measure-Object -Minimum).Minimum
    $occ = ($g.Group | Where-Object occluded -eq "1").Count
    $hid = ($g.Group | Where-Object bodyVisible -eq "0").Count
    Add-Check "$($g.Name): clearance >= 0.20 m, 0% occlusion, 0% body hidden" (($clr -ge 0.20) -and $occ -eq 0 -and $hid -eq 0) ("min clearance {0:0.000} m, occluded {1}/{3}, hidden {2}/{3}" -f $clr, $occ, $hid, $g.Count)
}

# non-W segments vs Phase 1 baseline: frame-by-frame (deterministic 1/60 s runs, identical frame alignment) against the
# unrounded Phase 1 telemetry of the production camera before the fix (telemetry/telemetry_A.csv). Stricter than comparing
# the 3-decimal summaries, which round a 0.0098 m difference up to 0.010.
$baseRows = @{}; Import-Csv "$ver\$Baseline" | Where-Object phase -eq "act" | Group-Object scenario, segment | ForEach-Object { $baseRows[$_.Name] = @($_.Group) }
foreach ($g in ($groups | Where-Object { $_.Name -notmatch ', W_' } | Sort-Object Name)) {
    $a = $baseRows[$g.Name]; $b = @($g.Group)
    if ($a.Count -ne $b.Count) { Add-Check "$($g.Name) frame alignment" $false "$($a.Count) vs $($b.Count) frames"; continue }
    $max = 0.0; $at = ""
    for ($i = 0; $i -lt $a.Count; $i++) {
        foreach ($c in "Distance", "pivotToCam", "Shoulder") {
            $d = [math]::Abs((N $a[$i].$c) - (N $b[$i].$c))
            if ($d -gt $max) { $max = $d; $at = "$c at segT $($b[$i].segT)" }
        }
    }
    Add-Check "$($g.Name) vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m" ($max -le 0.01) ("max delta {0:0.0000} m{1}" -f $max, $(if ($at) { " ($at)" } else { "" }))
}
# self-hit columns: informational (the replayed plain SphereCast still sees the capsule; the camera ignores it)
$selfA = ($rows | Where-Object FitA_self -eq "1").Count
$out.Add("")
$out.Add("Informational: the probe's replayed plain Physics.SphereCast still meets the player capsule in $selfA act frames (FitA). The fixed camera skips these hits through CastNoSelf, so its Distance and ExtraPitch are unaffected.")
$summary = "**$(if ($fail -eq 0) { 'ALL PASS' } else { "$fail FAIL" })**, $($out.Count - 4) checks"
Set-Content -Path "$here\$Report" -Value (@("# A-TEMP-CAMERA-01B regression thresholds (Sandbox_Gameplay_CameraR1, production HybridCameraV2)", "", "Telemetry: phase2/$Dir/telemetry_P2.csv; pre-fix baseline: $Baseline", "", $summary, "") + $out) -Encoding UTF8
Write-Host $summary
$out | Where-Object { $_ -match 'FAIL' } | ForEach-Object { Write-Host $_ }
exit $(if ($fail -eq 0) { 0 } else { 1 })
