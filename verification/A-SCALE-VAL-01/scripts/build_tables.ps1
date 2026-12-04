# A-SCALE-VAL-01: merges data/measurements_blender.json and data/measurements_unity.json into data/measurements.csv
# (one row per probe metric: Blender value, Unity collider value, delta, baseline comparison).
#   powershell -File verification/A-SCALE-VAL-01/scripts/build_tables.ps1
$ErrorActionPreference = "Stop"
$val = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$inv = [Globalization.CultureInfo]::InvariantCulture
$bAll = ([IO.File]::ReadAllText("$val\data\measurements_blender.json") | ConvertFrom-Json).probes
$uAll = ([IO.File]::ReadAllText("$val\data\measurements_unity.json") | ConvertFrom-Json).probes
$rows = New-Object Collections.Generic.List[string]
$rows.Add("id,category,label,metric,blender_m,unity_m,delta_m,baseline_check")
function N($v) { if ($null -eq $v) { "" } else { ([double]$v).ToString("0.000", $inv) } }
function Row($id, $cat, $label, $metric, $bv, $uv, $check) {
    $d = if ($null -ne $bv -and $null -ne $uv) { N ([double]$uv - [double]$bv) } else { "" }
    $rows.Add(('{0},{1},"{2}",{3},{4},{5},{6},"{7}"' -f $id, $cat, $label.Replace('"', "'"), $metric, (N $bv), (N $uv), $d, $check))
}
function Cmp($v, [double]$lim, [string]$op, [string]$name) {
    if ($null -eq $v) { return "" }
    $ok = if ($op -eq ">=") { [double]$v -ge $lim } else { [double]$v -le $lim }
    "{0} {1} {2} {3}" -f $(if ($ok) { "OK" } else { "BELOW" }), $op, $lim.ToString("0.00", $inv), $name
}
foreach ($p in $bAll.PSObject.Properties) {
    $id = $p.Name; $B = $p.Value; $U = $uAll.$id; $c = $B.cat; $l = $B.label
    switch ($B.type) {
        { $_ -in "opening", "width", "walk" } {
            Row $id $c $l "floor_z" $B.floor_z $U.floor_z ""
            foreach ($h in "0.3", "1.0", "1.675") { $hu = if ($h -eq "1.0") { "1" } else { $h }; Row $id $c $l "width_at_$h" $B.widths.$h.width $U.widths.$hu.width $(if ($B.type -eq "opening") { Cmp $B.widths.$h.width 0.60 ">=" "capsule 2r" } else { "" }) }
            Row $id $c $l "min_width" $B.min_width $U.min_width $(if ($B.type -eq "opening") { Cmp $B.min_width 0.90 ">=" "LAYOUT doorway target" } else { Cmp $B.min_width 0.60 ">=" "capsule 2r" })
            Row $id $c $l "clear_height" $B.clear_height $U.clear_height (Cmp $B.clear_height 1.80 ">=" "mannequin")
            if ($B.type -eq "walk") { Row $id $c $l "walk_width" $B.walk.width $U.walk.width ("edges B: {0} / {1}; U: {2} / {3}" -f $B.walk.minus_edge, $B.walk.plus_edge, $U.walk.minus_edge, $U.walk.plus_edge) }
            $rows.Add(('{0},{1},"{2}",capsule_fit_unity,,{3},,"{4}"' -f $id, $c, $l, $(if ($U.capsule.fits) { 1 } else { 0 }), ($U.capsule.overlaps -join "; ")))
        }
        "stair" {
            foreach ($k in "risers", "treads", "headroom", "width") {
                Row $id $c $l "${k}_min" $B.$k.min $U.$k.min ""; Row $id $c $l "${k}_max" $B.$k.max $U.$k.max ""
            }
            Row $id $c $l "riser_count" $B.risers.n $U.risers.n ""
            Row $id $c $l "total_rise" $B.total_rise $U.total_rise ""
        }
        "rail" {
            Row $id $c $l "rail_height" $B.height $U.height ("B: {0} / U: {1}" -f $(if ($B.error) { $B.error } else { $B.top_hit }), $(if ($U.error) { $U.error } else { $U.top_hit }))
        }
        "levels" {
            $bs = @($B.steps); $us = @($U.steps)
            for ($i = 0; $i -lt $bs.Count; $i++) { Row $id $c $l ("step_{0}_to_{1}" -f $bs[$i].from, $bs[$i].to) $bs[$i].delta $us[$i].delta "" }
        }
    }
}
[IO.File]::WriteAllLines("$val\data\measurements.csv", $rows, (New-Object Text.UTF8Encoding($false)))
Write-Host "rows: $($rows.Count - 1)"
