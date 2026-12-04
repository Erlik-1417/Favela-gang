# A-TEMP-CAMERA-01 Phase 1 diagnostic runner (Windows PowerShell 5.1).
# Installs the probe into the DISPOSABLE Unity copy only, generates the self-filtered A/B variant from the protected
# HybridCameraV2.cs by text substitution (the protected file is only read), runs variants A, B, C in batch Play Mode and
# copies telemetry back to verification/A-TEMP-CAMERA-01/.
#   powershell -File verification/A-TEMP-CAMERA-01/probe/run_diag.ps1 [-Variants A,B,C]
param([string[]]$Variants = @("A", "B", "C"))
$ErrorActionPreference = "Stop"
$Variants = @($Variants | ForEach-Object { $_ -split "," } | Where-Object { $_ })   # "-File" passes "A,B,C" as one string
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$ver = Split-Path -Parent $here
$repo = (Resolve-Path "$ver\..\..").Path
$copy = Join-Path $env:LOCALAPPDATA "Temp\favela-camera-diag\FavelaURPTest"
$unity = "C:\Program Files\Unity\Hub\Editor\6000.3.12f1\Editor\Unity.exe"
if (-not (Test-Path "$copy\Assets")) { throw "disposable copy missing: $copy" }
if ($copy.StartsWith($repo)) { throw "refusing: copy is inside the repository" }

# 1. probe into the copy
$diag = Join-Path $copy "Assets\CamDiag"
New-Item -ItemType Directory -Force "$diag\Editor" | Out-Null
Copy-Item "$here\CamDiagProbe.cs" "$diag\" -Force
Copy-Item "$here\Editor\CamDiagRunner.cs" "$diag\Editor\" -Force

# 2. variant B: verbatim copy of the protected HybridCameraV2.cs; only the class name and the 4 Physics.SphereCast calls change
$src = Get-Content "$repo\unity\FavelaURPTest\Assets\Favela\Scripts\HybridCameraV2.cs" -Raw
$n = ([regex]::Matches($src, "Physics\.SphereCast\(")).Count
if ($n -ne 4) { throw "expected 4 Physics.SphereCast calls, found $n" }
$b = $src.Replace("public class HybridCameraV2 : HybridCamera", "public class HybridCameraV2SelfFiltered : HybridCamera").Replace("Physics.SphereCast(", "CastNoSelf(")
$helper = @'
        float opennessVelocity;

        // A-TEMP-CAMERA-01 variant B: Physics.SphereCast semantics, but the target's own colliders (CharacterController and children) are skipped.
        readonly RaycastHit[] castBuffer = new RaycastHit[32];
        bool CastNoSelf(Vector3 origin, float radius, Vector3 direction, out RaycastHit best, float maxDistance, int mask, QueryTriggerInteraction q)
        {
            best = default; float bd = float.MaxValue; bool found = false;
            int n = Physics.SphereCastNonAlloc(origin, radius, direction, castBuffer, maxDistance, mask, q);
            for (int i = 0; i < n; i++)
            {
                var h = castBuffer[i];
                if (h.collider == null || (target != null && h.collider.transform.IsChildOf(target))) continue;
                if (h.distance <= 0f && h.point == Vector3.zero) continue;   // initial overlap: Physics.SphereCast ignores these too
                if (h.distance < bd) { bd = h.distance; best = h; found = true; }
            }
            return found;
        }
'@
if (-not $b.Contains("        float opennessVelocity;")) { throw "anchor not found" }
$b = $b.Replace("        float opennessVelocity;", $helper.TrimEnd())
Set-Content -Path "$diag\HybridCameraV2SelfFiltered.cs" -Value $b -Encoding UTF8
Copy-Item "$diag\HybridCameraV2SelfFiltered.cs" "$here\generated_HybridCameraV2SelfFiltered.cs.txt" -Force

# 3. run
$logs = Join-Path $ver "logs"; New-Item -ItemType Directory -Force $logs | Out-Null
$out = Join-Path $ver "telemetry"; New-Item -ItemType Directory -Force $out | Out-Null
foreach ($v in $Variants) {
    $log = Join-Path $logs "unity_variant_$v.log"
    Write-Host "variant $v ..."
    $p = Start-Process -FilePath $unity -ArgumentList @("-batchmode", "-projectPath", "`"$copy`"", "-executeMethod", "CamDiagRunner.Run", "-camDiagVariant", $v, "-camDiagOut", "`"$out`"", "-logFile", "`"$log`"") -Wait -PassThru
    $done = Select-String -Path $log -Pattern "CAMDIAG_DONE" -SimpleMatch | Select-Object -First 1
    $errs = (Select-String -Path $log -Pattern "error CS").Count
    Write-Host "variant $v exit=$($p.ExitCode) compileErrors=$errs $($done.Line)"
}
