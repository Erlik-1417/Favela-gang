# A-TEMP-CAMERA-01B Phase 2 runner (Windows PowerShell 5.1). Never runs Unity on the repository project.
#  1. Mirrors the worktree's unity/FavelaURPTest (Assets, Packages, ProjectSettings) into the disposable copy
#     %LOCALAPPDATA%\Temp\favela-camera-diag\FavelaURPTest (Library kept for speed; Assets/CamDiag replaced).
#  2. Installs phase2/probe + phase2/builder into the copy's Assets/CamDiag/.
#  3. If the Phase 2 assets are not yet in the worktree: FavelaCameraR1Builder.Build in the copy, then copies back ONLY
#     M_Mannequin_MatteGray.mat, Prefabs/PlayerMannequin_180cm.prefab, Prefabs.meta and Sandbox_Gameplay_CameraR1.unity (+ .meta).
#     Otherwise: FavelaCameraR1Builder.Verify on the synced assets.
#  4. Runs the regression probe (variant P2) on Sandbox_Gameplay_CameraR1 -> phase2/telemetry/.
#   powershell -File verification/A-TEMP-CAMERA-01/phase2/run_phase2.ps1 [-SkipProbe] [-Variants P2,A0] [-Settle 4] [-OutName telemetry_settle4]
#   A0 = pre-fix baseline: HybridCameraV2.cs text at 6dd1353 (git show), class renamed to HybridCameraV2Baseline, generated in the copy only.
param([switch]$SkipProbe, [string[]]$Variants = @("P2"), [string]$Settle = "1.5", [string]$OutName = "telemetry")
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

# 1. sync (the copy's CamDiag folder is excluded from mirroring and replaced below)
foreach ($d in "Assets", "Packages", "ProjectSettings") {
    robocopy "$proj\$d" "$copy\$d" /MIR /NFL /NDL /NJH /NJS /NP /XD "$copy\Assets\CamDiag" | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy $d failed ($LASTEXITCODE)" }
}
# 2. probe + builder
if (Test-Path "$copy\Assets\CamDiag") { Remove-Item "$copy\Assets\CamDiag" -Recurse -Force }
if (Test-Path "$copy\Assets\CamDiag.meta") { Remove-Item "$copy\Assets\CamDiag.meta" -Force }
New-Item -ItemType Directory -Force "$copy\Assets\CamDiag\Editor" | Out-Null
Copy-Item "$here\probe\CamDiagProbe.cs" "$copy\Assets\CamDiag\"
Copy-Item "$here\probe\Editor\CamDiagRunner.cs" "$copy\Assets\CamDiag\Editor\"
Copy-Item "$here\builder\FavelaCameraR1Builder.cs" "$copy\Assets\CamDiag\Editor\"
$baseSrc = (git -C $repo show "6dd1353:unity/FavelaURPTest/Assets/Favela/Scripts/HybridCameraV2.cs") -join "`r`n"
if (-not $baseSrc.Contains("public class HybridCameraV2 : HybridCamera")) { throw "baseline source not found" }
$baseSrc = $baseSrc.Replace("public class HybridCameraV2 : HybridCamera", "public class HybridCameraV2Baseline : HybridCamera")
[IO.File]::WriteAllText("$copy\Assets\CamDiag\HybridCameraV2Baseline.cs", $baseSrc, (New-Object Text.UTF8Encoding($false)))

# 3. build or verify
$outputs = @("Assets\Favela\Materials\M_Mannequin_MatteGray.mat", "Assets\Favela\Materials\M_Mannequin_MatteGray.mat.meta",
             "Assets\Favela\Prefabs.meta", "Assets\Favela\Prefabs\PlayerMannequin_180cm.prefab", "Assets\Favela\Prefabs\PlayerMannequin_180cm.prefab.meta",
             "Assets\Favela\Scenes\Sandbox_Gameplay_CameraR1.unity", "Assets\Favela\Scenes\Sandbox_Gameplay_CameraR1.unity.meta")
$report = Join-Path $here "structure_report.json"
if (-not (Test-Path "$proj\Assets\Favela\Scenes\Sandbox_Gameplay_CameraR1.unity")) {
    $rc = Invoke-Unity "FavelaCameraR1Builder.Build" (Join-Path $logs "unity_build.log") @("-camR1Report", "`"$report`"")
    if ($rc -ne 0) { throw "build failed ($rc)" }
    foreach ($o in $outputs) {
        if (-not (Test-Path "$copy\$o")) { throw "missing output $o" }
        New-Item -ItemType Directory -Force (Split-Path "$proj\$o") | Out-Null
        Copy-Item "$copy\$o" "$proj\$o" -Force
    }
    Write-Host "copied back $($outputs.Count) files"
} else {
    $rc = Invoke-Unity "FavelaCameraR1Builder.Verify" (Join-Path $logs "unity_verify.log") @("-camR1Report", "`"$report`"")
    if ($rc -ne 0) { throw "verify failed ($rc)" }
}

# 4. regression probe
if (-not $SkipProbe) {
    $out = Join-Path $here $OutName
    if (Test-Path $out) { Remove-Item $out -Recurse -Force }
    New-Item -ItemType Directory -Force $out | Out-Null
    foreach ($v in $Variants) {
        $log = Join-Path $logs "unity_probe_${v}_$OutName.log"
        $rc = Invoke-Unity "CamDiagRunner.Run" $log @("-camDiagVariant", $v, "-camDiagSettle", $Settle, "-camDiagOut", "`"$out`"", "-camDiagScene", "Assets/Favela/Scenes/Sandbox_Gameplay_CameraR1.unity")
        $done = Select-String -Path $log -Pattern "CAMDIAG_DONE" -SimpleMatch | Select-Object -First 1
        Write-Host "probe ${v}: $($done.Line)"
    }
}
