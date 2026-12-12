# A-STAGEB-ATMOS-01 Unity runner (Windows PowerShell 5.1). Pattern of verification/A-STAGEA-B3-01/scripts/run_unity_s5c.ps1.
# Disposable copy: %LOCALAPPDATA%\Temp\favela-stageb-atmos-01\FavelaURPTest (Library seeded once from favela-stagea-b3-01); helper installed
# only in the copy under Assets/StageB1Atmos01. Never runs Unity on the repository project. Copies back ONLY the task's writable Unity paths:
#   Models/StageB1Backdrop/**, Materials/StageB1/**, Settings/FavelaURP_Renderer_StageB1.asset, Settings/FavelaPostFX_StageB1.asset,
#   Settings/FavelaURP.asset (index-1 renderer + soft shadows / shadow distance / depth texture), Scenes/FavelaCompositionV2IntegratedR8_AtmosB1.unity (+ .meta)
#   powershell -File verification/A-STAGEB-ATMOS-01/scripts/run_unity_b1.ps1 [-SkipBuild] [-SkipVerify] [-SkipRoute] [-SkipCapture] [-Only C01,C02]
param([switch]$SkipBuild, [switch]$SkipVerify, [switch]$SkipRoute, [switch]$SkipCapture, [string]$Only = "")
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$task = (Resolve-Path "$here\..").Path
$repo = (Resolve-Path "$here\..\..\..").Path
$proj = Join-Path $repo "unity\FavelaURPTest"
$base = Join-Path $env:LOCALAPPDATA "Temp\favela-stageb-atmos-01"
$copy = Join-Path $base "FavelaURPTest"
$seed = Join-Path $env:LOCALAPPDATA "Temp\favela-stagea-b3-01\FavelaURPTest\Library"
$unity = "C:\Program Files\Unity\Hub\Editor\6000.3.12f1\Editor\Unity.exe"
$helper = "StageB1Atmos01"
if ($copy.StartsWith($repo)) { throw "refusing: copy is inside the repository" }
if (-not (Test-Path "$proj\Assets\Favela\Scenes\FavelaCompositionV2IntegratedR7_StageAFinal.unity")) { throw "worktree project not found: $proj" }
$logs = Join-Path $base "logs"; New-Item -ItemType Directory -Force $logs | Out-Null
$data = Join-Path $task "data"; New-Item -ItemType Directory -Force $data | Out-Null

function Invoke-Unity([string]$method, [string]$log, [string[]]$extra) {
    $a = @("-batchmode", "-projectPath", "`"$copy`"", "-executeMethod", $method, "-logFile", "`"$log`"") + $extra
    $p = Start-Process -FilePath $unity -ArgumentList $a -Wait -PassThru
    $errs = (Select-String -Path $log -Pattern "error CS").Count
    Write-Host "$method exit=$($p.ExitCode) compileErrors=$errs"
    return $p.ExitCode
}

# protected-input hashes (before)
$protect = @("Assets\Favela\Scenes\FavelaCompositionV2IntegratedR7_StageAFinal.unity", "Assets\Favela\Settings\FavelaURP_Renderer.asset", "Assets\Favela\Settings\FavelaPostFX.asset")
$before = @{}; foreach ($p in $protect) { $before[$p] = (Get-FileHash "$proj\$p" -Algorithm MD5).Hash }

# 1. sync + install
if (-not (Test-Path "$copy\Library") -and (Test-Path $seed)) {
    robocopy $seed "$copy\Library" /E /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy Library seed failed ($LASTEXITCODE)" }
    Write-Host "Library seeded from $seed"
}
foreach ($d in "Assets", "Packages", "ProjectSettings") {
    robocopy "$proj\$d" "$copy\$d" /MIR /NFL /NDL /NJH /NJS /NP /XD "$copy\Assets\$helper" | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy $d failed ($LASTEXITCODE)" }
}
if (Test-Path "$copy\Assets\$helper") { Remove-Item "$copy\Assets\$helper" -Recurse -Force }
if (Test-Path "$copy\Assets\$helper.meta") { Remove-Item "$copy\Assets\$helper.meta" -Force }
New-Item -ItemType Directory -Force "$copy\Assets\$helper\Editor" | Out-Null
Copy-Item "$here\unity\Editor\FavelaStageB1Atmos.cs" "$copy\Assets\$helper\Editor\"
$modelRel = "Assets\Favela\Models\StageB1Backdrop"
New-Item -ItemType Directory -Force "$copy\$modelRel" | Out-Null
Copy-Item "$repo\export\favela_stageb1_backdrop_r1.fbx", "$repo\export\favela_stageb1_backdrop_r1.json" "$copy\$modelRel\" -Force
$matRel = "Assets\Favela\Materials\StageB1"
New-Item -ItemType Directory -Force "$copy\$matRel" | Out-Null

# 2. build + copy back (allow-list)
if (-not $SkipBuild) {
    $rc = Invoke-Unity "FavelaStageB1Atmos.Build" (Join-Path $logs "unity_build.log") @("-b1Report", "`"$data\unity_build_report.json`"")
    if ($rc -ne 0) { throw "build failed ($rc); see $data\unity_build_report.json" }
    foreach ($rel in @($modelRel, $matRel)) {
        New-Item -ItemType Directory -Force "$proj\$rel" | Out-Null
        robocopy "$copy\$rel" "$proj\$rel" /MIR /NFL /NDL /NJH /NJS /NP | Out-Null
        if ($LASTEXITCODE -ge 8) { throw "robocopy back $rel failed" }
        Copy-Item "$copy\$rel.meta" "$proj\$rel.meta" -Force
    }
    foreach ($o in @("Assets\Favela\Settings\FavelaURP_Renderer_StageB1.asset", "Assets\Favela\Settings\FavelaPostFX_StageB1.asset",
                     "Assets\Favela\Scenes\FavelaCompositionV2IntegratedR8_AtmosB1.unity")) {
        Copy-Item "$copy\$o" "$proj\$o" -Force; Copy-Item "$copy\$o.meta" "$proj\$o.meta" -Force
    }
    Copy-Item "$copy\Assets\Favela\Settings\FavelaURP.asset" "$proj\Assets\Favela\Settings\FavelaURP.asset" -Force
    Write-Host "copied back the allow-listed Stage B1 outputs"
}

# 3. verify
if (-not $SkipVerify) {
    $rc = Invoke-Unity "FavelaStageB1Atmos.Verify" (Join-Path $logs "unity_verify.log") @("-b1Report", "`"$data\unity_verify_report.json`"")
    Write-Host "verify: $((Select-String -Path (Join-Path $logs 'unity_verify.log') -Pattern 'B1_VERIFY' -SimpleMatch | Select-Object -First 1).Line)"
}

# 4. route self-test on R8
if (-not $SkipRoute) {
    Remove-Item "$copy\FavelaCompV2R1PlayResult.json" -ErrorAction SilentlyContinue
    $rl = Join-Path $logs "unity_route_selftest.log"
    $rc = Invoke-Unity "FavelaStageB1Atmos.RouteTest" $rl @("-favelaCompV2R1SelfTest")
    Copy-Item "$copy\FavelaCompV2R1PlayResult.json" "$data\route_selftest_r8_atmosb1.json" -Force
    Write-Host "route: $((Select-String -Path $rl -Pattern 'FAVELA_COMPV2_R1_PLAY' -SimpleMatch | Select-Object -First 1).Line)"
    $exc = (Select-String -Path $rl -Pattern "Exception|NullReference|\(Error\)|^Error|error CS" | Measure-Object).Count
    Write-Host "route log exception/error lines: $exc"
}

# 5. matched captures (R7 before, R8 after), identical poses
if (-not $SkipCapture) {
    $cap = Join-Path $base "captures"; New-Item -ItemType Directory -Force $cap | Out-Null
    $extra = @(); if ($Only) { $extra = @("-b1Only", $Only) }
    foreach ($t in @(@("R7", "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR7_StageAFinal.unity"), @("R8", "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR8_AtmosB1.unity"))) {
        $rc = Invoke-Unity "FavelaStageB1Atmos.Capture" (Join-Path $logs "unity_capture_$($t[0]).log") (@("-b1Scene", $t[1], "-b1CaptureDir", "`"$cap`"", "-b1Tag", $t[0]) + $extra)
    }
    Write-Host "captures in $cap"
}

# protected-input hashes (after)
foreach ($p in $protect) { $a = (Get-FileHash "$proj\$p" -Algorithm MD5).Hash; if ($a -ne $before[$p]) { throw "PROTECTED INPUT CHANGED: $p" } }
Write-Host "protected inputs unchanged: $($protect -join ', ')"
