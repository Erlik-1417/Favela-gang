# A-TEMP-CAMERA-01C Phase 3 runner (Windows PowerShell 5.1). Never runs Unity on the repository project.
#  1. Mirrors the worktree's unity/FavelaURPTest (Assets, Packages, ProjectSettings) into the disposable copy
#     %LOCALAPPDATA%\Temp\favela-camera-diag\FavelaURPTest; replaces the copy's Assets/CamDiag with the Phase 3 probe + builder and
#     the pre-fix HybridCameraV2Baseline (git show 6dd1353, class renamed) used by variant A0.
#  2. Build (only if the scene is not yet in the worktree; copies back ONLY FavelaCompositionV2IntegratedR2_CameraR1.unity + .meta) or Verify.
#  3. Route self-test (PlayableSelfTestCompV2R1, 39 checks) on the new scene -> phase3/route_selftest/.
#  4. Camera probe, variants P3 (fixed) and A0 (pre-fix), 4 s settle -> phase3/telemetry_*.csv, phase3/captures/.
#   powershell -File verification/A-TEMP-CAMERA-01/phase3/run_phase3.ps1 [-SkipRoute] [-SkipProbe] [-Variants P3,A0]
param([switch]$SkipRoute, [switch]$SkipProbe, [string[]]$Variants = @("P3", "A0"), [string]$Settle = "4")
$ErrorActionPreference = "Stop"
$Variants = @($Variants | ForEach-Object { $_ -split "," } | Where-Object { $_ })
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$repo = (Resolve-Path "$here\..\..\..").Path
$proj = Join-Path $repo "unity\FavelaURPTest"
$copy = Join-Path $env:LOCALAPPDATA "Temp\favela-camera-diag\FavelaURPTest"
$unity = "C:\Program Files\Unity\Hub\Editor\6000.3.12f1\Editor\Unity.exe"
if ($copy.StartsWith($repo)) { throw "refusing: copy is inside the repository" }
$logs = Join-Path $here "logs"; New-Item -ItemType Directory -Force $logs | Out-Null

function Invoke-Unity([string]$method, [string]$log, [string[]]$extra) {
    $a = @("-batchmode", "-projectPath", "`"$copy`"", "-executeMethod", $method, "-logFile", "`"$log`"") + $extra
    $p = Start-Process -FilePath $unity -ArgumentList $a -Wait -PassThru
    $errs = (Select-String -Path $log -Pattern "error CS").Count
    Write-Host "$method exit=$($p.ExitCode) compileErrors=$errs"
    return $p.ExitCode
}

# 1. sync + install
foreach ($d in "Assets", "Packages", "ProjectSettings") {
    robocopy "$proj\$d" "$copy\$d" /MIR /NFL /NDL /NJH /NJS /NP /XD "$copy\Assets\CamDiag" | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy $d failed ($LASTEXITCODE)" }
}
if (Test-Path "$copy\Assets\CamDiag") { Remove-Item "$copy\Assets\CamDiag" -Recurse -Force }
if (Test-Path "$copy\Assets\CamDiag.meta") { Remove-Item "$copy\Assets\CamDiag.meta" -Force }
New-Item -ItemType Directory -Force "$copy\Assets\CamDiag\Editor" | Out-Null
Copy-Item "$here\probe\CamDiagProbe.cs" "$copy\Assets\CamDiag\"
Copy-Item "$here\probe\Editor\CamDiagRunner.cs" "$copy\Assets\CamDiag\Editor\"
Copy-Item "$here\builder\FavelaR2CameraR1Builder.cs" "$copy\Assets\CamDiag\Editor\"
$baseSrc = (git -C $repo show "6dd1353:unity/FavelaURPTest/Assets/Favela/Scripts/HybridCameraV2.cs") -join "`r`n"
if (-not $baseSrc.Contains("public class HybridCameraV2 : HybridCamera")) { throw "baseline source not found" }
[IO.File]::WriteAllText("$copy\Assets\CamDiag\HybridCameraV2Baseline.cs", $baseSrc.Replace("public class HybridCameraV2 : HybridCamera", "public class HybridCameraV2Baseline : HybridCamera"), (New-Object Text.UTF8Encoding($false)))

# 2. build or verify
$sceneRel = "Assets\Favela\Scenes\FavelaCompositionV2IntegratedR2_CameraR1.unity"
$report = Join-Path $here "structure_parity_report.json"
if (-not (Test-Path "$proj\$sceneRel")) {
    $rc = Invoke-Unity "FavelaR2CameraR1Builder.Build" (Join-Path $logs "unity_build.log") @("-camR2Report", "`"$report`"")
    if ($rc -ne 0) { throw "build/verify failed ($rc); see $report" }
    foreach ($o in @($sceneRel, "$sceneRel.meta")) { Copy-Item "$copy\$o" "$proj\$o" -Force }
    Write-Host "copied back scene + meta"
} else {
    $rc = Invoke-Unity "FavelaR2CameraR1Builder.Verify" (Join-Path $logs "unity_verify.log") @("-camR2Report", "`"$report`"")
    if ($rc -ne 0) { throw "verify failed ($rc); see $report" }
}

# 3. route self-test (existing PlayableSelfTestCompV2R1 writes to the copy's project root and Screenshots/)
if (-not $SkipRoute) {
    Remove-Item "$copy\FavelaCompV2R1PlayResult.json" -ErrorAction SilentlyContinue
    Remove-Item "$copy\Screenshots\compv2r1_*.png" -ErrorAction SilentlyContinue
    $rc = Invoke-Unity "FavelaR2CameraR1Builder.RouteTest" (Join-Path $logs "unity_route_selftest.log") @("-favelaCompV2R1SelfTest")
    $rt = Join-Path $here "route_selftest"; New-Item -ItemType Directory -Force $rt | Out-Null
    Copy-Item "$copy\FavelaCompV2R1PlayResult.json" "$rt\route_selftest_r2_camerar1.json" -Force
    Copy-Item "$copy\Screenshots\compv2r1_*.png" $rt -Force
    Write-Host "route: $((Select-String -Path (Join-Path $logs 'unity_route_selftest.log') -Pattern 'FAVELA_COMPV2_R1_PLAY' -SimpleMatch | Select-Object -First 1).Line)"
}

# 4. camera probe
if (-not $SkipProbe) {
    Remove-Item "$here\captures" -Recurse -Force -ErrorAction SilentlyContinue
    foreach ($v in $Variants) {
        Remove-Item "$here\telemetry_$v.csv", "$here\summary_$v.csv", "$here\setup_$v.txt" -ErrorAction SilentlyContinue
        $log = Join-Path $logs "unity_probe_$v.log"
        $rc = Invoke-Unity "CamDiagRunner.Run" $log @("-camDiagVariant", $v, "-camDiagSettle", $Settle, "-camDiagOut", "`"$here`"")
        Write-Host "probe ${v}: $((Select-String -Path $log -Pattern 'CAMDIAG_DONE' -SimpleMatch | Select-Object -First 1).Line)"
    }
}
