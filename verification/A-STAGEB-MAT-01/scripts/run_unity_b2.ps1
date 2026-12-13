# A-STAGEB-MAT-01 Unity runner (Windows PowerShell 5.1). Pattern of verification/A-STAGEB-ATMOS-01/scripts/run_unity_b1.ps1.
# Disposable copy: %LOCALAPPDATA%\Temp\favela-stageb-mat-01\FavelaURPTest (Library seeded once from favela-stageb-atmos-01, else favela-stagea-b3-01);
# helper installed only in the copy under Assets/StageB2Mat01. Never runs Unity on the repository project. Copies back ONLY the task's writable paths:
#   Shaders/FavelaTriplanarLit.shader(.meta) + Shaders.meta, Textures/StageB2/** (.meta), Materials/StageB2/**, Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity(.meta)
#   powershell -File verification/A-STAGEB-MAT-01/scripts/run_unity_b2.ps1 [-SkipBuild] [-SkipVerify] [-SkipRoute] [-SkipCapture] [-SkipDiag] [-Only C09,C10] [-Tags R8,R9]
param([switch]$SkipBuild, [switch]$SkipVerify, [switch]$SkipRoute, [switch]$SkipCapture, [switch]$SkipDiag, [string]$Only = "", [string]$Tags = "R8,R9")
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$task = (Resolve-Path "$here\..").Path
$repo = (Resolve-Path "$here\..\..\..").Path
$proj = Join-Path $repo "unity\FavelaURPTest"
$base = Join-Path $env:LOCALAPPDATA "Temp\favela-stageb-mat-01"
$copy = Join-Path $base "FavelaURPTest"
$seeds = @((Join-Path $env:LOCALAPPDATA "Temp\favela-stageb-atmos-01\FavelaURPTest\Library"), (Join-Path $env:LOCALAPPDATA "Temp\favela-stagea-b3-01\FavelaURPTest\Library"))
$unity = "C:\Program Files\Unity\Hub\Editor\6000.3.12f1\Editor\Unity.exe"
$helper = "StageB2Mat01"
if ($copy.StartsWith($repo)) { throw "refusing: copy is inside the repository" }
if (-not (Test-Path "$proj\Assets\Favela\Scenes\FavelaCompositionV2IntegratedR8_AtmosB1.unity")) { throw "worktree project not found: $proj" }
$logs = Join-Path $base "logs"; New-Item -ItemType Directory -Force $logs | Out-Null
$data = Join-Path $task "data"; New-Item -ItemType Directory -Force $data | Out-Null

function Invoke-Unity([string]$method, [string]$log, [string[]]$extra) {
    $a = @("-batchmode", "-projectPath", "`"$copy`"", "-executeMethod", $method, "-logFile", "`"$log`"") + $extra
    $p = Start-Process -FilePath $unity -ArgumentList $a -PassThru; $p.WaitForExit()   # not -Wait: that also waits for the lingering Roslyn compiler server
    $errs = (Select-String -Path $log -Pattern "error CS").Count
    $shErr = (Select-String -Path $log -Pattern "Shader error in 'Favela/TriplanarLit'").Count
    Write-Host "$method exit=$($p.ExitCode) compileErrors=$errs triplanarShaderErrors=$shErr"
    return $p.ExitCode
}

# protected-input hashes (before): every protected file under the project except the task's writable paths
function Get-ProtectedHashes {
    $h = @{}
    $roots = @("Assets\Favela\Scenes", "Assets\Favela\Materials", "Assets\Favela\Textures", "Assets\Favela\Settings", "Assets\Favela\Scripts", "Assets\Favela\Prefabs", "Assets\Favela\Models", "ProjectSettings", "Packages")
    foreach ($r in $roots) {
        Get-ChildItem "$proj\$r" -Recurse -File | Where-Object {
            $_.FullName -notlike "*\Materials\StageB2*" -and $_.FullName -notlike "*\Textures\StageB2*" -and $_.Name -notlike "FavelaCompositionV2IntegratedR9_MatB2.unity*"
        } | ForEach-Object { $h[$_.FullName.Substring($proj.Length)] = (Get-FileHash $_.FullName -Algorithm MD5).Hash }
    }
    return $h
}
$before = Get-ProtectedHashes
Write-Host "protected inputs hashed: $($before.Count) files"

# 1. sync + install
if (-not (Test-Path "$copy\Library")) {
    $seed = $seeds | Where-Object { Test-Path $_ } | Select-Object -First 1
    if ($seed) { robocopy $seed "$copy\Library" /E /NFL /NDL /NJH /NJS /NP /MT:16 | Out-Null; if ($LASTEXITCODE -ge 8) { throw "robocopy Library seed failed ($LASTEXITCODE)" }; Write-Host "Library seeded from $seed" }
}
foreach ($d in "Assets", "Packages", "ProjectSettings") {
    robocopy "$proj\$d" "$copy\$d" /MIR /NFL /NDL /NJH /NJS /NP /XD "$copy\Assets\$helper" | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy $d failed ($LASTEXITCODE)" }
}
if (Test-Path "$copy\Assets\$helper") { Remove-Item "$copy\Assets\$helper" -Recurse -Force }
if (Test-Path "$copy\Assets\$helper.meta") { Remove-Item "$copy\Assets\$helper.meta" -Force }
New-Item -ItemType Directory -Force "$copy\Assets\$helper\Editor" | Out-Null
Copy-Item "$here\unity\Editor\FavelaStageB2Mat.cs" "$copy\Assets\$helper\Editor\"

# 2. build + copy back (allow-list)
if (-not $SkipBuild) {
    $rc = Invoke-Unity "FavelaStageB2Mat.Build" (Join-Path $logs "unity_build.log") @("-b2Report", "`"$data\unity_build_report.json`"")
    if ($rc -ne 0) { throw "build failed ($rc); see $data\unity_build_report.json" }
    foreach ($rel in @("Assets\Favela\Materials\StageB2", "Assets\Favela\Textures\StageB2")) {
        New-Item -ItemType Directory -Force "$proj\$rel" | Out-Null
        robocopy "$copy\$rel" "$proj\$rel" /MIR /NFL /NDL /NJH /NJS /NP | Out-Null
        if ($LASTEXITCODE -ge 8) { throw "robocopy back $rel failed" }
        Copy-Item "$copy\$rel.meta" "$proj\$rel.meta" -Force
    }
    foreach ($o in @("Assets\Favela\Shaders.meta", "Assets\Favela\Shaders\FavelaTriplanarLit.shader.meta",
                     "Assets\Favela\Scenes\FavelaCompositionV2IntegratedR9_MatB2.unity", "Assets\Favela\Scenes\FavelaCompositionV2IntegratedR9_MatB2.unity.meta")) {
        Copy-Item "$copy\$o" "$proj\$o" -Force
    }
    Write-Host "copied back the allow-listed Stage B2 outputs"
}

# 3. verify
if (-not $SkipVerify) {
    $vl = Join-Path $logs "unity_verify.log"
    $rc = Invoke-Unity "FavelaStageB2Mat.Verify" $vl @("-b2Report", "`"$data\unity_verify_report.json`"")
    Write-Host "verify: $((Select-String -Path $vl -Pattern 'B2_VERIFY' -SimpleMatch | Select-Object -First 1).Line)"
}

# 4. route self-test on R9
if (-not $SkipRoute) {
    Remove-Item "$copy\FavelaCompV2R1PlayResult.json" -ErrorAction SilentlyContinue
    $rl = Join-Path $logs "unity_route_selftest.log"
    $rc = Invoke-Unity "FavelaStageB2Mat.RouteTest" $rl @("-favelaCompV2R1SelfTest")
    Copy-Item "$copy\FavelaCompV2R1PlayResult.json" "$data\route_selftest_r9_matb2.json" -Force
    Write-Host "route: $((Select-String -Path $rl -Pattern 'FAVELA_COMPV2_R1_PLAY' -SimpleMatch | Select-Object -First 1).Line)"
    $exc = (Select-String -Path $rl -Pattern "Exception|NullReference|\(Error\)|^Error|error CS" | Measure-Object).Count
    Write-Host "route log exception/error lines: $exc"
}

# 5. matched captures (R8 before, R9 after), identical poses
if (-not $SkipCapture) {
    $cap = Join-Path $base "captures"; New-Item -ItemType Directory -Force $cap | Out-Null
    $extra = @(); if ($Only) { $extra = @("-b2Only", $Only) }
    $scenes = @{ "R8" = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR8_AtmosB1.unity"; "R9" = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity" }
    foreach ($t in $Tags.Split(",")) {
        $rc = Invoke-Unity "FavelaStageB2Mat.Capture" (Join-Path $logs "unity_capture_$t.log") (@("-b2Scene", $scenes[$t], "-b2CaptureDir", "`"$cap`"", "-b2Tag", $t) + $extra)
    }
    Write-Host "captures in $cap"
}

# 6. SSAO / shadow / fog effect on triplanar surfaces (in-memory toggles)
if (-not $SkipDiag) {
    $dg = Join-Path $base "diag"; New-Item -ItemType Directory -Force $dg | Out-Null
    $rc = Invoke-Unity "FavelaStageB2Mat.Diag" (Join-Path $logs "unity_diag.log") @("-b2CaptureDir", "`"$dg`"", "-b2Report", "`"$data\ssao_shadow_fog_diag.json`"")
    Write-Host "diag: $((Select-String -Path (Join-Path $logs 'unity_diag.log') -Pattern 'B2_DIAG' -SimpleMatch | Select-Object -First 1).Line)"
}

# protected-input hashes (after)
$after = Get-ProtectedHashes
$changed = @($before.Keys | Where-Object { $after[$_] -ne $before[$_] }) + @($after.Keys | Where-Object { -not $before.ContainsKey($_) })
if ($changed.Count -gt 0) { throw "PROTECTED INPUT CHANGED: $($changed -join ', ')" }
Write-Host "protected inputs unchanged: $($before.Count) files under Scenes/Materials/Textures/Settings/Scripts/Prefabs/Models/ProjectSettings/Packages (task outputs excluded)"
