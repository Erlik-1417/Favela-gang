#requires -Version 5.1
[CmdletBinding()]
param(
    [ValidateSet('A', 'B')]
    [string]$Role = 'B',
    [string]$UnityExe,
    [string]$BlenderExe
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$script:failures = 0
$script:warnings = 0

function Write-Result([string]$Level, [string]$Message) {
    if ($Level -eq 'FAIL') { $script:failures++ }
    if ($Level -eq 'WARN') { $script:warnings++ }
    Write-Host ('[{0}] {1}' -f $Level, $Message)
}

function Invoke-SetupProbe([string]$Command, [string[]]$Arguments) {
    # Windows PowerShell 5.1 can treat redirected native stderr as an error record.
    $ErrorActionPreference = 'Continue'
    $PSNativeCommandUseErrorActionPreference = $false
    & $Command @Arguments 2>$null
}

Write-Host "Favela setup check, Developer $Role, PowerShell $($PSVersionTable.PSVersion)"
if (!(Get-Command git -CommandType Application -ErrorAction SilentlyContinue)) {
    Write-Result FAIL 'Git for Windows is required.'
    exit 2
}
$gitRoot = Invoke-SetupProbe git @('-C', $root, 'rev-parse', '--show-toplevel')
$gitExit = $LASTEXITCODE
if ($gitExit -ne 0 -or [IO.Path]::GetFullPath($gitRoot) -ne [IO.Path]::GetFullPath($root)) {
    Write-Result FAIL 'Run this script from a Favela Git checkout containing tools/check_setup.ps1.'
    exit 2
}
Write-Result PASS ((& git --version) -join ' ')

$lfsVersion = Invoke-SetupProbe git @('-C', $root, 'lfs', 'version')
if ($LASTEXITCODE -ne 0) {
    Write-Result FAIL 'Git LFS is unavailable. Install Git LFS before obtaining project assets.'
} else {
    Write-Result PASS ($lfsVersion -join ' ')
    $entries = @(Invoke-SetupProbe git @('-C', $root, 'lfs', 'ls-files', '--long', 'HEAD'))
    if ($LASTEXITCODE -ne 0 -or $entries.Count -eq 0) {
        Write-Result FAIL 'Unable to list the LFS assets in HEAD.'
    } else {
        $before = $script:failures
        $prefix = [IO.Path]::GetFullPath($root) + [IO.Path]::DirectorySeparatorChar
        foreach ($entry in $entries) {
            if ($entry -notmatch '^([0-9a-f]{64}) [*-] (.+)$') {
                Write-Result FAIL 'Unexpected Git LFS listing format.'
                continue
            }
            $expected = $Matches[1]
            $relative = $Matches[2]
            $path = [IO.Path]::GetFullPath((Join-Path $root $relative))
            if (!$path.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) {
                Write-Result FAIL 'An LFS path resolves outside the checkout.'
            } elseif (!(Test-Path -LiteralPath $path -PathType Leaf)) {
                Write-Result FAIL "Missing LFS asset: $relative"
            } else {
                try {
                    if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $expected) {
                        $isPointer = (Get-Item -LiteralPath $path).Length -lt 1024 -and
                            (Get-Content -LiteralPath $path -TotalCount 1) -eq 'version https://git-lfs.github.com/spec/v1'
                        if ($isPointer) {
                            Write-Result FAIL "Unresolved LFS pointer: $relative"
                        } else {
                            Write-Result FAIL "LFS content differs from HEAD: $relative"
                        }
                    }
                } catch {
                    Write-Result FAIL "Cannot read LFS asset: $relative"
                }
            }
        }
        if ($script:failures -eq $before) {
            Write-Result PASS "$($entries.Count) LFS working files match HEAD SHA-256 values."
        }
    }
}

$project = Join-Path $root 'unity/FavelaURPTest'
$unityVersion = '6000.3.12f1'
$unityRevision = 'fca03ac9b0d5'
if (!$UnityExe) {
    $UnityExe = Join-Path $env:ProgramFiles "Unity/Hub/Editor/$unityVersion/Editor/Unity.exe"
}
if (!(Test-Path -LiteralPath $UnityExe -PathType Leaf)) {
    Write-Result FAIL "Unity $unityVersion executable not found. Supply -UnityExe for a custom install."
} elseif ((Get-Item -LiteralPath $UnityExe).VersionInfo.ProductVersion -ne "${unityVersion}_$unityRevision") {
    Write-Result FAIL "Unity executable version mismatch. Expected $unityVersion ($unityRevision)."
} else {
    Write-Result PASS "Unity executable $unityVersion ($unityRevision). Editor licensing is checked separately through Hub."
}

$versionFile = Join-Path $project 'ProjectSettings/ProjectVersion.txt'
if ((Test-Path -LiteralPath $versionFile -PathType Leaf) -and
    (Select-String -LiteralPath $versionFile -SimpleMatch "m_EditorVersionWithRevision: $unityVersion ($unityRevision)" -Quiet)) {
    Write-Result PASS 'Unity project editor pin matches.'
} else {
    Write-Result FAIL 'Unity project editor pin is missing or differs from the reference.'
}
try {
    $manifest = Get-Content -LiteralPath (Join-Path $project 'Packages/manifest.json') -Raw | ConvertFrom-Json
    $lock = Get-Content -LiteralPath (Join-Path $project 'Packages/packages-lock.json') -Raw | ConvertFrom-Json
    if ($manifest.dependencies.'com.unity.render-pipelines.universal' -ne '17.3.0' -or
        $lock.dependencies.'com.unity.render-pipelines.universal'.version -ne '17.3.0') {
        throw 'Unexpected URP version'
    }
    Write-Result PASS 'URP 17.3.0 is pinned in the manifest and package lock.'
} catch {
    Write-Result FAIL 'URP 17.3.0 pin is missing, invalid, or inconsistent.'
}

$sceneGuids = @()
foreach ($scene in 'FavelaCompositionV2PlayableR1', 'FavelaHomeV10Playable', 'Sandbox_Environment', 'Sandbox_Gameplay') {
    $scenePath = Join-Path $project "Assets/Favela/Scenes/$scene.unity"
    if (!(Test-Path -LiteralPath $scenePath -PathType Leaf) -or !(Test-Path -LiteralPath "$scenePath.meta" -PathType Leaf)) {
        Write-Result FAIL "Scene or .meta missing: $scene"
        continue
    }
    $guid = Select-String -LiteralPath "$scenePath.meta" -Pattern '^guid: ([a-f0-9]{32})$'
    if (!$guid -or $sceneGuids -contains $guid.Matches[0].Groups[1].Value) {
        Write-Result FAIL "Scene GUID missing or duplicated: $scene"
        continue
    }
    $sceneGuids += $guid.Matches[0].Groups[1].Value
    Write-Result PASS "Scene and unique reference/sandbox GUID: $scene"
}

if (!$BlenderExe) {
    $BlenderExe = Join-Path $env:ProgramFiles 'Blender Foundation/Blender 5.3/blender.exe'
}
$blenderLevel = if ($Role -eq 'A') { 'FAIL' } else { 'WARN' }
if (!(Test-Path -LiteralPath $BlenderExe -PathType Leaf)) {
    Write-Result $blenderLevel 'Blender 5.3.0 not found. Supply -BlenderExe for a custom install.'
} else {
    $blenderVersion = Invoke-SetupProbe $BlenderExe @('--version') | Select-Object -First 1
    if ($LASTEXITCODE -eq 0 -and $blenderVersion -match '^Blender 5\.3\.0(?:\s|$)') {
        Write-Result PASS 'Blender 5.3.0.'
    } else {
        Write-Result $blenderLevel 'Blender version mismatch or unreadable version. Expected 5.3.0.'
    }
}

Write-Host "Result: $script:failures failure(s), $script:warnings warning(s)."
if ($script:failures -gt 0) { exit 1 }
exit 0
