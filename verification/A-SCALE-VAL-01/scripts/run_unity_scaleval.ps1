# A-SCALE-VAL-01 Unity runner (Windows PowerShell 5.1). Never runs Unity on the repository project.
#  1. Mirrors the worktree's unity/FavelaURPTest (Assets, Packages, ProjectSettings) into the disposable copy
#     %LOCALAPPDATA%\Temp\favela-camera-diag\FavelaURPTest and installs ONLY there Assets/ScaleVal (probe + runner).
#  2. Batch Play Mode: collider measurements -> data/measurements_unity.json; raw 1280x720 frames -> <copy>\..\scaleval_out\raw;
#     shot metadata -> data/shots_unity.json; setup log -> data/setup_unity.txt.
#  3. annotate_captures.ps1 draws the measurement marks and writes compact JPEGs to captures/.
#   powershell -File verification/A-SCALE-VAL-01/scripts/run_unity_scaleval.ps1
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$val = Split-Path -Parent $here
$repo = (Resolve-Path "$val\..\..").Path
$proj = Join-Path $repo "unity\FavelaURPTest"
$copy = Join-Path $env:LOCALAPPDATA "Temp\favela-camera-diag\FavelaURPTest"
$out = Join-Path $env:LOCALAPPDATA "Temp\favela-camera-diag\scaleval_out"
$unity = "C:\Program Files\Unity\Hub\Editor\6000.3.12f1\Editor\Unity.exe"
if ($copy.StartsWith($repo) -or $out.StartsWith($repo)) { throw "refusing: copy is inside the repository" }
$logs = Join-Path $val "logs"; New-Item -ItemType Directory -Force $logs, "$val\data" | Out-Null

foreach ($d in "Assets", "Packages", "ProjectSettings") {
    robocopy "$proj\$d" "$copy\$d" /MIR /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy $d failed ($LASTEXITCODE)" }
}
New-Item -ItemType Directory -Force "$copy\Assets\ScaleVal\Editor" | Out-Null
Copy-Item "$here\unity\ScaleValProbe.cs" "$copy\Assets\ScaleVal\"
Copy-Item "$here\unity\Editor\ScaleValRunner.cs" "$copy\Assets\ScaleVal\Editor\"
if (Test-Path $out) { Remove-Item $out -Recurse -Force }
New-Item -ItemType Directory -Force $out | Out-Null

$log = Join-Path $logs "unity_scaleval.log"
$a = @("-batchmode", "-projectPath", "`"$copy`"", "-executeMethod", "ScaleValRunner.Run", "-scaleValProbes", "`"$here\probes.json`"", "-scaleValOut", "`"$out`"", "-logFile", "`"$log`"")
$p = Start-Process -FilePath $unity -ArgumentList $a -Wait -PassThru
Write-Host "unity exit=$($p.ExitCode) compileErrors=$((Select-String -Path $log -Pattern 'error CS').Count)"
Write-Host ((Select-String -Path $log -Pattern 'SCALEVAL_DONE' -SimpleMatch | Select-Object -First 1).Line)
foreach ($f in "measurements_unity.json", "shots_unity.json", "setup_unity.txt") { if (Test-Path "$out\$f") { Copy-Item "$out\$f" "$val\data\$f" -Force } }
& (Join-Path $here "annotate_captures.ps1") -Raw "$out\raw" -Meta "$val\data\shots_unity.json" -Dest "$val\captures"
