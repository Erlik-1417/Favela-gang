# A-STAGEA-B3-01 Unity runner (Windows PowerShell 5.1), generated from verification/A-STAGEA-B2-01/scripts/run_unity_s5b.ps1 by name
# substitution: disposable copy %LOCALAPPDATA%\Temp\favela-stagea-b3-01\FavelaURPTest (Library seeded once from favela-stagea-b2-01), helpers in
# Assets/StageA5C01, R7 model folder / scene, reference scene IntegratedR6_StageA5B, outputs in verification/A-STAGEA-B3-01/{data,captures}.
# Never runs Unity on the repository project; copies back ONLY Models/CompositionV2IntegratedR7StageAFinal/** (+ .meta) and the R7 scene (+ .meta).
#   powershell -File verification/A-STAGEA-B3-01/scripts/run_unity_s5c.ps1 [-SkipVerify] [-SkipRoute] [-SkipProbe]
param([switch]$SkipVerify, [switch]$SkipRoute, [switch]$SkipProbe)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$task = (Resolve-Path "$here\..").Path
$repo = (Resolve-Path "$here\..\..\..").Path
$proj = Join-Path $repo "unity\FavelaURPTest"
$base = Join-Path $env:LOCALAPPDATA "Temp\favela-stagea-b3-01"
$copy = Join-Path $base "FavelaURPTest"
$seed = Join-Path $env:LOCALAPPDATA "Temp\favela-stagea-b2-01\FavelaURPTest\Library"
$unity = "C:\Program Files\Unity\Hub\Editor\6000.3.12f1\Editor\Unity.exe"
if ($copy.StartsWith($repo)) { throw "refusing: copy is inside the repository" }
if (-not (Test-Path "$proj\Assets\Favela\Scenes\FavelaCompositionV2IntegratedR6_StageA5B.unity")) { throw "worktree project not found: $proj" }
$logs = Join-Path $base "logs"; New-Item -ItemType Directory -Force $logs | Out-Null
$data = Join-Path $task "data"; New-Item -ItemType Directory -Force $data | Out-Null

function Invoke-Unity([string]$method, [string]$log, [string[]]$extra) {
    $a = @("-batchmode", "-projectPath", "`"$copy`"", "-executeMethod", $method, "-logFile", "`"$log`"") + $extra
    $p = Start-Process -FilePath $unity -ArgumentList $a -Wait -PassThru
    $errs = (Select-String -Path $log -Pattern "error CS").Count
    Write-Host "$method exit=$($p.ExitCode) compileErrors=$errs"
    return $p.ExitCode
}

# 1. sync + install
if (-not (Test-Path "$copy\Library") -and (Test-Path $seed)) {
    robocopy $seed "$copy\Library" /E /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy Library seed failed ($LASTEXITCODE)" }
    Write-Host "Library seeded from $seed"
}
foreach ($d in "Assets", "Packages", "ProjectSettings") {
    robocopy "$proj\$d" "$copy\$d" /MIR /NFL /NDL /NJH /NJS /NP /XD "$copy\Assets\StageA5C01" | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy $d failed ($LASTEXITCODE)" }
}
if (Test-Path "$copy\Assets\StageA5C01") { Remove-Item "$copy\Assets\StageA5C01" -Recurse -Force }
if (Test-Path "$copy\Assets\StageA5C01.meta") { Remove-Item "$copy\Assets\StageA5C01.meta" -Force }
New-Item -ItemType Directory -Force "$copy\Assets\StageA5C01\Editor" | Out-Null
Copy-Item "$here\unity\S5CProbe.cs" "$copy\Assets\StageA5C01\"
Copy-Item "$here\unity\Editor\FavelaR7StageAFinalBuilder.cs", "$here\unity\Editor\FavelaR7StageAFinalVerify.cs" "$copy\Assets\StageA5C01\Editor\"
$modelRel = "Assets\Favela\Models\CompositionV2IntegratedR7StageAFinal"
$sceneRel = "Assets\Favela\Scenes\FavelaCompositionV2IntegratedR7_StageAFinal.unity"
if (-not (Test-Path "$proj\$modelRel")) {
    New-Item -ItemType Directory -Force "$copy\$modelRel" | Out-Null
    Copy-Item "$repo\export\favela_composition_v2_integrated_r7_stagea_final.fbx", "$repo\export\favela_composition_v2_integrated_r7_stagea_final.json" "$copy\$modelRel\"
    Write-Host "installed exported FBX + JSON into the copy"
}

# 2. build
if (-not (Test-Path "$proj\$sceneRel")) {
    $rc = Invoke-Unity "FavelaR7StageAFinalBuilder.Build" (Join-Path $logs "unity_build.log") @()
    Copy-Item "$copy\FavelaR7StageAFinalReport.json" "$data\unity_build_report.json" -Force
    if ($rc -ne 0) { throw "build failed ($rc); see $data\unity_build_report.json" }
    New-Item -ItemType Directory -Force "$proj\$modelRel" | Out-Null
    Copy-Item "$copy\$modelRel\*" "$proj\$modelRel\" -Force
    Copy-Item "$copy\$modelRel.meta" "$proj\$modelRel.meta" -Force
    foreach ($o in @($sceneRel, "$sceneRel.meta")) { Copy-Item "$copy\$o" "$proj\$o" -Force }
    Write-Host "copied back model folder (+ .meta) and scene (+ .meta)"
}

# 3. verify
if (-not $SkipVerify) { $rc = Invoke-Unity "FavelaR7StageAFinalVerify.Verify" (Join-Path $logs "unity_verify.log") @("-s5cReport", "`"$data\unity_verify_report.json`"")
if ($rc -ne 0) { Write-Host "VERIFY FAILED ($rc); see $data\unity_verify_report.json" } }

# 4. route self-test
if (-not $SkipRoute) {
    Remove-Item "$copy\FavelaCompV2R1PlayResult.json" -ErrorAction SilentlyContinue
    $rc = Invoke-Unity "FavelaR7StageAFinalVerify.RouteTest" (Join-Path $logs "unity_route_selftest.log") @("-favelaCompV2R1SelfTest")
    Copy-Item "$copy\FavelaCompV2R1PlayResult.json" "$data\route_selftest_r7_stagea_final.json" -Force
    Write-Host "route: $((Select-String -Path (Join-Path $logs 'unity_route_selftest.log') -Pattern 'FAVELA_COMPV2_R1_PLAY' -SimpleMatch | Select-Object -First 1).Line)"
}

# 5. probe
if (-not $SkipProbe) {
    $po = Join-Path $base "probe"
    if (Test-Path $po) { Remove-Item $po -Recurse -Force }
    $rc = Invoke-Unity "FavelaR7StageAFinalVerify.Probe" (Join-Path $logs "unity_probe.log") @("-s5cProbe", "`"$po`"")
    Copy-Item "$po\s5c_probe_result.json", "$po\s5c_probe_telemetry.csv" $data -Force
    New-Item -ItemType Directory -Force "$task\captures" | Out-Null
    Copy-Item "$po\captures\*.jpg" "$task\captures\" -Force
    Write-Host "probe: $((Select-String -Path (Join-Path $logs 'unity_probe.log') -Pattern 'S5CPROBE_DONE' -SimpleMatch | Select-Object -First 1).Line)"
}
