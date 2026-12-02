#!/bin/sh
# Read-only Developer B setup check. Run with /bin/sh from a macOS checkout.
set -u

failures=0
result() {
    printf '[%s] %s\n' "$1" "$2"
    if [ "$1" = FAIL ]; then failures=$((failures + 1)); fi
}

if [ "$(uname -s)" != Darwin ]; then
    result FAIL 'This check requires macOS. On Windows use tools/check_setup.ps1.'
    exit 2
fi

root=$(CDPATH= cd "$(dirname "$0")/.." && pwd -P) || exit 2
cd "$root" || exit 2
if ! git_root=$(git rev-parse --show-toplevel 2>/dev/null) ||
    [ "$(CDPATH= cd "$git_root" && pwd -P)" != "$root" ]; then
    result FAIL 'Git or the Favela checkout is unavailable. Run the script from its cloned location.'
    exit 2
fi
result PASS "$(git --version)"

if lfs_version=$(git lfs version 2>/dev/null); then
    result PASS "$lfs_version"
    if listing=$(git lfs ls-files --long HEAD) && [ -n "$listing" ]; then
        before=$failures
        count=0
        while IFS=' ' read -r oid state path; do
            count=$((count + 1))
            if [ ! -f "$path" ]; then
                result FAIL "Missing LFS asset: $path"
            elif [ "$state" = '-' ]; then
                result FAIL "Unresolved LFS pointer: $path"
            elif ! digest=$(shasum -a 256 < "$path") || [ "${digest%% *}" != "$oid" ]; then
                result FAIL "LFS content does not match HEAD: $path"
            fi
        done <<EOF
$listing
EOF
        if [ "$failures" -eq "$before" ]; then
            result PASS "$count LFS working files match HEAD SHA-256 values."
        fi
    else
        result FAIL 'Unable to list the LFS assets in HEAD.'
    fi
else
    result FAIL 'Git LFS is unavailable. See the macOS setup in README.md.'
fi

project=unity/FavelaURPTest
version=6000.3.12f1
if grep -Fq "m_EditorVersionWithRevision: $version (fca03ac9b0d5)" "$project/ProjectSettings/ProjectVersion.txt"; then
    result PASS "Unity project pins $version (fca03ac9b0d5)."
else
    result FAIL 'Unity project version pin is missing or differs from the reference.'
fi
if grep -Eq '"com\.unity\.render-pipelines\.universal"[[:space:]]*:[[:space:]]*"17\.3\.0"' "$project/Packages/manifest.json"; then
    result PASS 'The manifest pins URP 17.3.0.'
else
    result FAIL 'URP 17.3.0 pin is missing from the manifest.'
fi

arch=$(uname -m)
# Check physical Apple Silicon even when the terminal is running under Rosetta.
if [ "$(sysctl -n hw.optional.arm64 2>/dev/null)" = 1 ] ||
    [ "$(sysctl -n sysctl.proc_translated 2>/dev/null)" = 1 ]; then arch=arm64; fi
app=${UNITY_APP:-/Applications/Unity/Hub/Editor/$version/Unity.app}
editor="$app/Contents/MacOS/Unity"
plist="$app/Contents/Info.plist"
if [ ! -x "$editor" ] || [ ! -f "$plist" ]; then
    result FAIL "Unity.app not found at the expected location for $version. Set UNITY_APP for a custom install."
else
    if file -b "$editor" | grep -Fq "$arch"; then
        result PASS "Unity Editor bundle contains a native $arch executable."
    else
        result FAIL "Unity Editor bundle lacks the native $arch executable. Select the matching Editor in Hub."
    fi
    bundle_versions=$(for key in CFBundleShortVersionString CFBundleVersion; do
        plutil -extract "$key" raw -o - "$plist" 2>/dev/null || :
    done)
    releases=$(printf '%s\n' "$bundle_versions" | grep -Eo '[0-9]{4}\.[0-9]+\.[0-9]+[abfp][0-9]+')
    if printf '%s\n' "$releases" | grep -Fxq "$version"; then
        result PASS "Unity bundle reports $version."
    elif [ -n "$releases" ]; then
        result FAIL "Unity bundle version differs from $version."
    else
        result WARN "Bundle metadata does not expose the full release. Confirm $version under Installs in Unity Hub."
    fi
fi

for scene in FavelaCompositionV2PlayableR1 FavelaHomeV10Playable Sandbox_Environment Sandbox_Gameplay; do
    path="$project/Assets/Favela/Scenes/$scene.unity"
    if [ -f "$path" ] && [ -f "$path.meta" ]; then
        result PASS "Scene and .meta found: $scene"
    else
        result FAIL "Scene or .meta missing: $scene"
    fi
done

printf 'Required check failures: %s. Verify licensing, import and Play Mode in Unity Hub.\n' "$failures"
if [ "$failures" -gt 0 ]; then exit 1; fi
