# A-MKT-INT-01 Unity runner (Windows PowerShell 5.1). Never runs Unity on the repository project.
#  1. Mirrors the worktree's unity/FavelaURPTest (Assets, Packages, ProjectSettings) into the disposable copy
#     %LOCALAPPDATA%\Temp\favela-mkt-int-01\FavelaURPTest (Library seeded from the A-TEMP-CAMERA-01 copy) and installs the task helpers in
#     Assets/MktInt01 (builder, verifier, probe). If the R3 model folder is not yet in the worktree, installs the exported FBX + JSON from export/.
#  2. Build (only if the R3 scene is not yet in the worktree): FavelaR3MktV2Builder.Build; copies back ONLY the writable outputs:
#     Models/CompositionV2IntegratedR3MktV2/** (+ folder .meta) and Scenes/FavelaCompositionV2IntegratedR3_MktV2.unity (+ .meta).
#  3. Verify (parity vs FavelaCompositionV2IntegratedR2_CameraR1.unity, FBX mesh identity, player rig) -> data/unity_verify_report.json
#  4. Route self-test (existing PlayableSelfTestCompV2R1, 39 checks) -> data/route_selftest_r3_mktv2.json
#  5. Mercadinho probe (capsule sweeps, scripted walk + camera metrics, captures) -> data/mkt_probe_*.{json,csv}, captures/U0*.jpg
#   powershell -File verification/A-MKT-INT-01/scripts/run_unity_mkt.ps1 [-SkipVerify] [-SkipRoute] [-SkipProbe]
param([switch]$SkipVerify, [switch]$SkipRoute, [switch]$SkipProbe, [switch]$Rebuild)
# -Rebuild (Revision 1): rebuild the scene from the updated FBX in the copy while keeping every GUID: the worktree keeps its FBX/JSON/scene .meta
#  files, the copy's scene (+ .meta) is deleted before the build, only the scene content (.unity) is copied back, and .fbx.meta / .json.meta are
#  copied back only if their GUID is unchanged.
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$task = (Resolve-Path "$here\..").Path
$repo = (Resolve-Path "$here\..\..\..").Path
$proj = Join-Path $repo "unity\FavelaURPTest"
$copy = Join-Path $env:LOCALAPPDATA "Temp\favela-mkt-int-01\FavelaURPTest"
$unity = "C:\Program Files\Unity\Hub\Editor\6000.3.12f1\Editor\Unity.exe"
if ($copy.StartsWith($repo)) { throw "refusing: copy is inside the repository" }
$logs = Join-Path $env:LOCALAPPDATA "Temp\favela-mkt-int-01\logs"; New-Item -ItemType Directory -Force $logs | Out-Null
$data = Join-Path $task "data"; New-Item -ItemType Directory -Force $data | Out-Null

function Invoke-Unity([string]$method, [string]$log, [string[]]$extra) {
    $a = @("-batchmode", "-projectPath", "`"$copy`"", "-executeMethod", $method, "-logFile", "`"$log`"") + $extra
    $p = Start-Process -FilePath $unity -ArgumentList $a -Wait -PassThru
    $errs = (Select-String -Path $log -Pattern "error CS").Count
    Write-Host "$method exit=$($p.ExitCode) compileErrors=$errs"
    return $p.ExitCode
}

# 1. sync + install
foreach ($d in "Assets", "Packages", "ProjectSettings") {
    robocopy "$proj\$d" "$copy\$d" /MIR /NFL /NDL /NJH /NJS /NP /XD "$copy\Assets\MktInt01" | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy $d failed ($LASTEXITCODE)" }
}
if (Test-Path "$copy\Assets\MktInt01") { Remove-Item "$copy\Assets\MktInt01" -Recurse -Force }
if (Test-Path "$copy\Assets\MktInt01.meta") { Remove-Item "$copy\Assets\MktInt01.meta" -Force }
New-Item -ItemType Directory -Force "$copy\Assets\MktInt01\Editor" | Out-Null
Copy-Item "$here\unity\MktProbe.cs" "$copy\Assets\MktInt01\"
Copy-Item "$here\unity\Editor\FavelaR3MktV2Builder.cs", "$here\unity\Editor\FavelaR3MktV2Verify.cs" "$copy\Assets\MktInt01\Editor\"
$modelRel = "Assets\Favela\Models\CompositionV2IntegratedR3MktV2"
$sceneRel = "Assets\Favela\Scenes\FavelaCompositionV2IntegratedR3_MktV2.unity"
if (-not (Test-Path "$proj\$modelRel")) {
    New-Item -ItemType Directory -Force "$copy\$modelRel" | Out-Null
    Copy-Item "$repo\export\favela_composition_v2_integrated_r3_mkt_v2.fbx", "$repo\export\favela_composition_v2_integrated_r3_mkt_v2.json" "$copy\$modelRel\"
    Write-Host "installed exported FBX + JSON into the copy"
}

# 2b. rebuild with stable GUIDs
if ($Rebuild) {
    Remove-Item "$copy\$sceneRel", "$copy\$sceneRel.meta" -Force
    $rc = Invoke-Unity "FavelaR3MktV2Builder.Build" (Join-Path $logs "unity_build.log") @()
    Copy-Item "$copy\FavelaR3MktV2Report.json" "$data\unity_build_report.json" -Force
    if ($rc -ne 0) { throw "rebuild failed ($rc); see $data\unity_build_report.json" }
    Copy-Item "$copy\$sceneRel" "$proj\$sceneRel" -Force
    foreach ($m in "favela_composition_v2_integrated_r3_mkt_v2.fbx.meta", "favela_composition_v2_integrated_r3_mkt_v2.json.meta") {
        $gw = (Select-String -Path "$proj\$modelRel\$m" -Pattern '^guid: (\w+)').Matches[0].Groups[1].Value
        $gc = (Select-String -Path "$copy\$modelRel\$m" -Pattern '^guid: (\w+)').Matches[0].Groups[1].Value
        if ($gw -ne $gc) { throw "GUID changed for $m ($gw -> $gc)" }
        Copy-Item "$copy\$modelRel\$m" "$proj\$modelRel\$m" -Force
    }
    Write-Host "rebuilt scene content copied back (scene/FBX/JSON GUIDs unchanged)"
}

# 2. build
if (-not $Rebuild -and -not (Test-Path "$proj\$sceneRel")) {
    $rc = Invoke-Unity "FavelaR3MktV2Builder.Build" (Join-Path $logs "unity_build.log") @()
    Copy-Item "$copy\FavelaR3MktV2Report.json" "$data\unity_build_report.json" -Force
    if ($rc -ne 0) { throw "build failed ($rc); see $data\unity_build_report.json" }
    New-Item -ItemType Directory -Force "$proj\$modelRel" | Out-Null
    Copy-Item "$copy\$modelRel\*" "$proj\$modelRel\" -Force
    Copy-Item "$copy\$modelRel.meta" "$proj\$modelRel.meta" -Force
    foreach ($o in @($sceneRel, "$sceneRel.meta")) { Copy-Item "$copy\$o" "$proj\$o" -Force }
    Write-Host "copied back model folder (+ .meta) and scene (+ .meta)"
}

# 3. verify
if (-not $SkipVerify) { $rc = Invoke-Unity "FavelaR3MktV2Verify.Verify" (Join-Path $logs "unity_verify.log") @("-mktReport", "`"$data\unity_verify_report.json`"")
if ($rc -ne 0) { Write-Host "VERIFY FAILED ($rc); see $data\unity_verify_report.json" } }

# 4. route self-test
if (-not $SkipRoute) {
    Remove-Item "$copy\FavelaCompV2R1PlayResult.json" -ErrorAction SilentlyContinue
    $rc = Invoke-Unity "FavelaR3MktV2Verify.RouteTest" (Join-Path $logs "unity_route_selftest.log") @("-favelaCompV2R1SelfTest")
    Copy-Item "$copy\FavelaCompV2R1PlayResult.json" "$data\route_selftest_r3_mktv2.json" -Force
    Write-Host "route: $((Select-String -Path (Join-Path $logs 'unity_route_selftest.log') -Pattern 'FAVELA_COMPV2_R1_PLAY' -SimpleMatch | Select-Object -First 1).Line)"
}

# 5. probe
if (-not $SkipProbe) {
    $po = Join-Path $env:LOCALAPPDATA "Temp\favela-mkt-int-01\probe"
    if (Test-Path $po) { Remove-Item $po -Recurse -Force }
    $rc = Invoke-Unity "FavelaR3MktV2Verify.Probe" (Join-Path $logs "unity_probe.log") @("-mktProbe", "`"$po`"")
    Copy-Item "$po\mkt_probe_result.json", "$po\mkt_probe_telemetry.csv" $data -Force
    New-Item -ItemType Directory -Force "$task\captures" | Out-Null
    Copy-Item "$po\captures\*.jpg" "$task\captures\" -Force
    Write-Host "probe: $((Select-String -Path (Join-Path $logs 'unity_probe.log') -Pattern 'MKTPROBE_DONE' -SimpleMatch | Select-Object -First 1).Line)"
}
