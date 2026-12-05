# A-CL08-PILOT-01B Unity runner (Windows PowerShell 5.1), pattern of verification/A-MKT-INT-01/scripts/run_unity_mkt.ps1. Never runs Unity on
# the repository project.
#  1. Mirrors the worktree's unity/FavelaURPTest (Assets, Packages, ProjectSettings) into the disposable copy
#     %LOCALAPPDATA%\Temp\favela-cl08-pilot-01\FavelaURPTest (Library seeded once from the favela-mkt-int-01 copy) and installs the task
#     helpers in Assets/CL08Pilot01 (builder, verifier, probe). If the R4 model folder is not yet in the worktree, installs the exported FBX + JSON.
#  2. Build (only if the R4 scene is not yet in the worktree): FavelaR4CL08Builder.Build; copies back ONLY the writable outputs:
#     Models/CompositionV2IntegratedR4CL08/** (+ folder .meta) and Scenes/FavelaCompositionV2IntegratedR4_CL08.unity (+ .meta).
#  3. Verify (parity vs FavelaCompositionV2IntegratedR3_MktV2.unity, FBX mesh identity, player rig) -> phase4b/data/unity_verify_report.json
#  4. Route self-test (existing PlayableSelfTestCompV2R1, 39 checks) -> phase4b/data/route_selftest_r4_cl08.json
#  5. CL08 probe (capsule sweeps, scripted walks + camera metrics, captures) -> phase4b/data/cl08_probe_*.{json,csv}, phase4b/captures/P0*.jpg
#   powershell -File verification/A-CL08-PILOT-01/phase4b/scripts/run_unity_cl08.ps1 [-SkipVerify] [-SkipRoute] [-SkipProbe]
param([switch]$SkipVerify, [switch]$SkipRoute, [switch]$SkipProbe)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$task = (Resolve-Path "$here\..").Path
$repo = (Resolve-Path "$here\..\..\..\..").Path
$proj = Join-Path $repo "unity\FavelaURPTest"
$base = Join-Path $env:LOCALAPPDATA "Temp\favela-cl08-pilot-01"
$copy = Join-Path $base "FavelaURPTest"
$seed = Join-Path $env:LOCALAPPDATA "Temp\favela-mkt-int-01\FavelaURPTest\Library"
$unity = "C:\Program Files\Unity\Hub\Editor\6000.3.12f1\Editor\Unity.exe"
if ($copy.StartsWith($repo)) { throw "refusing: copy is inside the repository" }
if (-not (Test-Path "$proj\Assets\Favela\Scenes\FavelaCompositionV2IntegratedR3_MktV2.unity")) { throw "worktree project not found: $proj" }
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
    robocopy "$proj\$d" "$copy\$d" /MIR /NFL /NDL /NJH /NJS /NP /XD "$copy\Assets\CL08Pilot01" | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy $d failed ($LASTEXITCODE)" }
}
if (Test-Path "$copy\Assets\CL08Pilot01") { Remove-Item "$copy\Assets\CL08Pilot01" -Recurse -Force }
if (Test-Path "$copy\Assets\CL08Pilot01.meta") { Remove-Item "$copy\Assets\CL08Pilot01.meta" -Force }
New-Item -ItemType Directory -Force "$copy\Assets\CL08Pilot01\Editor" | Out-Null
Copy-Item "$here\unity\CL08Probe.cs" "$copy\Assets\CL08Pilot01\"
Copy-Item "$here\unity\Editor\FavelaR4CL08Builder.cs", "$here\unity\Editor\FavelaR4CL08Verify.cs" "$copy\Assets\CL08Pilot01\Editor\"
$modelRel = "Assets\Favela\Models\CompositionV2IntegratedR4CL08"
$sceneRel = "Assets\Favela\Scenes\FavelaCompositionV2IntegratedR4_CL08.unity"
if (-not (Test-Path "$proj\$modelRel")) {
    New-Item -ItemType Directory -Force "$copy\$modelRel" | Out-Null
    Copy-Item "$repo\export\favela_composition_v2_integrated_r4_cl08.fbx", "$repo\export\favela_composition_v2_integrated_r4_cl08.json" "$copy\$modelRel\"
    Write-Host "installed exported FBX + JSON into the copy"
}

# 2. build
if (-not (Test-Path "$proj\$sceneRel")) {
    $rc = Invoke-Unity "FavelaR4CL08Builder.Build" (Join-Path $logs "unity_build.log") @()
    Copy-Item "$copy\FavelaR4CL08Report.json" "$data\unity_build_report.json" -Force
    if ($rc -ne 0) { throw "build failed ($rc); see $data\unity_build_report.json" }
    New-Item -ItemType Directory -Force "$proj\$modelRel" | Out-Null
    Copy-Item "$copy\$modelRel\*" "$proj\$modelRel\" -Force
    Copy-Item "$copy\$modelRel.meta" "$proj\$modelRel.meta" -Force
    foreach ($o in @($sceneRel, "$sceneRel.meta")) { Copy-Item "$copy\$o" "$proj\$o" -Force }
    Write-Host "copied back model folder (+ .meta) and scene (+ .meta)"
}

# 3. verify
if (-not $SkipVerify) { $rc = Invoke-Unity "FavelaR4CL08Verify.Verify" (Join-Path $logs "unity_verify.log") @("-cl08Report", "`"$data\unity_verify_report.json`"")
if ($rc -ne 0) { Write-Host "VERIFY FAILED ($rc); see $data\unity_verify_report.json" } }

# 4. route self-test
if (-not $SkipRoute) {
    Remove-Item "$copy\FavelaCompV2R1PlayResult.json" -ErrorAction SilentlyContinue
    $rc = Invoke-Unity "FavelaR4CL08Verify.RouteTest" (Join-Path $logs "unity_route_selftest.log") @("-favelaCompV2R1SelfTest")
    Copy-Item "$copy\FavelaCompV2R1PlayResult.json" "$data\route_selftest_r4_cl08.json" -Force
    Write-Host "route: $((Select-String -Path (Join-Path $logs 'unity_route_selftest.log') -Pattern 'FAVELA_COMPV2_R1_PLAY' -SimpleMatch | Select-Object -First 1).Line)"
}

# 5. probe
if (-not $SkipProbe) {
    $po = Join-Path $base "probe"
    if (Test-Path $po) { Remove-Item $po -Recurse -Force }
    $rc = Invoke-Unity "FavelaR4CL08Verify.Probe" (Join-Path $logs "unity_probe.log") @("-cl08Probe", "`"$po`"")
    Copy-Item "$po\cl08_probe_result.json", "$po\cl08_probe_telemetry.csv" $data -Force
    New-Item -ItemType Directory -Force "$task\captures" | Out-Null
    Copy-Item "$po\captures\*.jpg" "$task\captures\" -Force
    Write-Host "probe: $((Select-String -Path (Join-Path $logs 'unity_probe.log') -Pattern 'CL08PROBE_DONE' -SimpleMatch | Select-Object -First 1).Line)"
}
