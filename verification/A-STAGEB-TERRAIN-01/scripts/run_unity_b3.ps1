# A-STAGEB-TERRAIN-01 Unity runner (Windows PowerShell 5.1). Modeled after verification/A-STAGEB-MAT-01/scripts/run_unity_b2.ps1.
# Disposable copy: %LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest (Library seeded once from favela-stageb-mat-01, else atmos-01 / stagea-b3-01);
# helper installed only in the copy under Assets/StageB3Terrain01. Never runs Unity on the repository project. Copies back ONLY the task's writable paths:
#   Models/StageB3Foliage/** (.meta), Shaders/FavelaTerrainSplatLit.shader.meta, Textures/StageB3/** (.meta),
#   Materials/StageB3/** (.meta), Scenes/FavelaCompositionV2IntegratedR10_TerrainB3.unity(.meta)
#   powershell -File verification/A-STAGEB-TERRAIN-01/scripts/run_unity_b3.ps1 [-SkipBuild] [-SkipVerify] [-SkipRoute] [-SkipCapture] [-SkipDiag] [-Only C12,C13] [-Tags R9,R10]
param([switch]$SkipBuild, [switch]$SkipVerify, [switch]$SkipRoute, [switch]$SkipCapture, [switch]$SkipDiag, [string]$Only = "", [string]$Tags = "R9,R10")
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$task = (Resolve-Path "$here\..").Path
$repo = (Resolve-Path "$here\..\..\..").Path
$proj = Join-Path $repo "unity\FavelaURPTest"
$base = Join-Path $env:LOCALAPPDATA "Temp\favela-stageb-terrain-01"
$copy = Join-Path $base "FavelaURPTest"
$seeds = @(
    (Join-Path $env:LOCALAPPDATA "Temp\favela-stageb-mat-01\FavelaURPTest\Library"),
    (Join-Path $env:LOCALAPPDATA "Temp\favela-stageb-atmos-01\FavelaURPTest\Library"),
    (Join-Path $env:LOCALAPPDATA "Temp\favela-stagea-b3-01\FavelaURPTest\Library")
)
$unity = "C:\Program Files\Unity\Hub\Editor\6000.3.12f1\Editor\Unity.exe"
$helper = "StageB3Terrain01"
if ($copy.StartsWith($repo)) { throw "refusing: copy is inside the repository" }
if (-not (Test-Path "$proj\Assets\Favela\Scenes\FavelaCompositionV2IntegratedR9_MatB2.unity")) { throw "worktree project not found: $proj" }
$logs = Join-Path $base "logs"; New-Item -ItemType Directory -Force $logs | Out-Null
$data = Join-Path $task "data"; New-Item -ItemType Directory -Force $data | Out-Null

function Invoke-Unity([string]$method, [string]$log, [string[]]$extra) {
    $a = @("-batchmode", "-projectPath", "`"$copy`"", "-executeMethod", $method, "-logFile", "`"$log`"") + $extra
    $p = Start-Process -FilePath $unity -ArgumentList $a -PassThru; $p.WaitForExit()   # avoids waiting on lingering Roslyn server
    $errs = (Select-String -Path $log -Pattern "error CS").Count
    $shErr = (Select-String -Path $log -Pattern "Shader error in 'Favela/TerrainSplatLit'").Count
    Write-Host "$method exit=$($p.ExitCode) compileErrors=$errs terrainShaderErrors=$shErr"
    return $p.ExitCode
}

# protected-input hashes (before): every protected file under the project except the task's writable paths
function Get-ProtectedHashes {
    $h = @{}
    $roots = @("Assets\Favela\Scenes", "Assets\Favela\Materials", "Assets\Favela\Textures", "Assets\Favela\Shaders", "Assets\Favela\Settings", "Assets\Favela\Scripts", "Assets\Favela\Prefabs", "Assets\Favela\Models", "ProjectSettings", "Packages")
    foreach ($r in $roots) {
        Get-ChildItem "$proj\$r" -Recurse -File | Where-Object {
            $_.FullName -notlike "*\Materials\StageB3*" -and
            $_.FullName -notlike "*\Textures\StageB3*" -and
            $_.FullName -notlike "*\Models\StageB3Foliage*" -and
            $_.Name -notlike "FavelaTerrainSplatLit.shader*" -and
            $_.Name -notlike "FavelaCompositionV2IntegratedR10_TerrainB3.unity*"
        } | ForEach-Object { $h[$_.FullName.Substring($proj.Length)] = (Get-FileHash $_.FullName -Algorithm MD5).Hash }
    }
    return $h
}
$before = Get-ProtectedHashes
Write-Host "protected inputs hashed: $($before.Count) files"

# 1. sync + install
if (-not (Test-Path "$copy\Library")) {
    $seed = $seeds | Where-Object { Test-Path $_ } | Select-Object -First 1
    if ($seed) {
        robocopy $seed "$copy\Library" /E /NFL /NDL /NJH /NJS /NP /MT:16 | Out-Null
        if ($LASTEXITCODE -ge 8) { throw "robocopy Library seed failed ($LASTEXITCODE)" }
        Write-Host "Library seeded from $seed"
    }
}
foreach ($d in "Assets", "Packages", "ProjectSettings") {
    robocopy "$proj\$d" "$copy\$d" /MIR /NFL /NDL /NJH /NJS /NP /XD "$copy\Assets\$helper" | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy $d failed ($LASTEXITCODE)" }
}
if (Test-Path "$copy\Assets\$helper") { Remove-Item "$copy\Assets\$helper" -Recurse -Force }
if (Test-Path "$copy\Assets\$helper.meta") { Remove-Item "$copy\Assets\$helper.meta" -Force }
New-Item -ItemType Directory -Force "$copy\Assets\$helper\Editor" | Out-Null
Copy-Item "$here\unity\Editor\FavelaStageB3Terrain.cs" "$copy\Assets\$helper\Editor\"

$modelRel = "Assets\Favela\Models\StageB3Foliage"
New-Item -ItemType Directory -Force "$copy\$modelRel" | Out-Null
Copy-Item "$repo\export\favela_stageb3_foliage_r1.fbx", "$repo\export\favela_stageb3_foliage_r1.json" "$copy\$modelRel\" -Force

# 2. build + copy back (allow-list)
if (-not $SkipBuild) {
    $rc = Invoke-Unity "FavelaStageB3Terrain.Build" (Join-Path $logs "unity_build.log") @("-b3Report", "`"$data\unity_build_report.json`"")
    if ($rc -ne 0) { throw "build failed ($rc); see $data\unity_build_report.json and $logs\unity_build.log" }
    foreach ($rel in @($modelRel, "Assets\Favela\Materials\StageB3", "Assets\Favela\Textures\StageB3")) {
        New-Item -ItemType Directory -Force "$proj\$rel" | Out-Null
        robocopy "$copy\$rel" "$proj\$rel" /MIR /NFL /NDL /NJH /NJS /NP | Out-Null
        if ($LASTEXITCODE -ge 8) { throw "robocopy back $rel failed" }
        Copy-Item "$copy\$rel.meta" "$proj\$rel.meta" -Force
    }
    foreach ($o in @(
        "Assets\Favela\Shaders\FavelaTerrainSplatLit.shader.meta",
        "Assets\Favela\Scenes\FavelaCompositionV2IntegratedR10_TerrainB3.unity",
        "Assets\Favela\Scenes\FavelaCompositionV2IntegratedR10_TerrainB3.unity.meta"
    )) {
        Copy-Item "$copy\$o" "$proj\$o" -Force
    }
    Write-Host "copied back the allow-listed Stage B3 outputs"
}

# 3. verify
if (-not $SkipVerify) {
    $vl = Join-Path $logs "unity_verify.log"
    $rc = Invoke-Unity "FavelaStageB3Terrain.Verify" $vl @("-b3Report", "`"$data\unity_verify_report.json`"")
    Write-Host "verify: $((Select-String -Path $vl -Pattern 'B3_VERIFY' -SimpleMatch | Select-Object -First 1).Line)"
    if ($rc -ne 0) { throw "verify failed ($rc); see $data\unity_verify_report.json" }
}

# 4. route self-test on R10 + camera-in-foliage probe
if (-not $SkipRoute) {
    Remove-Item "$copy\FavelaCompV2R1PlayResult.json" -ErrorAction SilentlyContinue
    Remove-Item "$copy\B3RouteFoliageProbe.json" -ErrorAction SilentlyContinue
    $rl = Join-Path $logs "unity_route_selftest.log"
    $rc = Invoke-Unity "FavelaStageB3Terrain.RouteTest" $rl @("-favelaCompV2R1SelfTest", "-b3FoliageProbe", "`"$data\route_foliage_probe_r10.json`"")
    if (Test-Path "$copy\FavelaCompV2R1PlayResult.json") {
        Copy-Item "$copy\FavelaCompV2R1PlayResult.json" "$data\route_selftest_r10_terrainb3.json" -Force
    }
    Write-Host "route: $((Select-String -Path $rl -Pattern 'FAVELA_COMPV2_R1_PLAY' -SimpleMatch | Select-Object -First 1).Line)"
    Write-Host "foliage probe: $((Select-String -Path $rl -Pattern 'B3_ROUTE_FOLIAGE_PROBE' -SimpleMatch | Select-Object -First 1).Line)"
    $exc = (Select-String -Path $rl -Pattern "Exception|NullReference|\(Error\)|^Error|error CS" | Measure-Object).Count
    Write-Host "route log exception/error lines: $exc"
    if ($rc -ne 0) { throw "route self-test failed ($rc); see $rl" }
}

# 5. matched captures (R9 before, R10 after), identical poses
if (-not $SkipCapture) {
    $cap = Join-Path $base "captures"; New-Item -ItemType Directory -Force $cap | Out-Null
    $extra = @(); if ($Only) { $extra = @("-b3Only", $Only) }
    $scenes = @{
        "R9"  = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity"
        "R10" = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR10_TerrainB3.unity"
    }
    foreach ($t in $Tags.Split(",")) {
        $rc = Invoke-Unity "FavelaStageB3Terrain.Capture" (Join-Path $logs "unity_capture_$t.log") (@("-b3Scene", $scenes[$t], "-b3CaptureDir", "`"$cap`"", "-b3Tag", $t) + $extra)
        if ($rc -ne 0) { throw "capture $t failed ($rc)" }
        if (Test-Path "$cap\capture_log_$t.txt") { Copy-Item "$cap\capture_log_$t.txt" "$data\capture_log_$t.txt" -Force }
    }
    Write-Host "captures in $cap"
}

# 6. SSAO / shadow / fog effect on Favela/TerrainSplatLit surfaces (in-memory toggles)
if (-not $SkipDiag) {
    $dg = Join-Path $base "diag"; New-Item -ItemType Directory -Force $dg | Out-Null
    $rc = Invoke-Unity "FavelaStageB3Terrain.Diag" (Join-Path $logs "unity_diag.log") @("-b3CaptureDir", "`"$dg`"", "-b3Report", "`"$data\ssao_shadow_fog_diag.json`"")
    Write-Host "diag: $((Select-String -Path (Join-Path $logs 'unity_diag.log') -Pattern 'B3_DIAG' -SimpleMatch | Select-Object -First 1).Line)"
    if ($rc -ne 0) { throw "diag failed ($rc); see $data\ssao_shadow_fog_diag.json" }
}

# protected-input hashes (after)
$after = Get-ProtectedHashes
$changed = @($before.Keys | Where-Object { $after[$_] -ne $before[$_] }) + @($after.Keys | Where-Object { -not $before.ContainsKey($_) })
if ($changed.Count -gt 0) { throw "PROTECTED INPUT CHANGED: $($changed -join ', ')" }
Write-Host "protected inputs unchanged: $($before.Count) files under Scenes/Materials/Textures/Shaders/Settings/Scripts/Prefabs/Models/ProjectSettings/Packages (task outputs excluded)"
