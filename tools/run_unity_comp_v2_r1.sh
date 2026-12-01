#!/usr/bin/env bash
# Composition V2 Playable Slice R1: Blender export -> Unity URP -> new scene + scripted Play Mode route test (Git Bash on Windows).
#   tools/run_unity_comp_v2_r1.sh [project_dir] [--skip-export]   (default project: unity/FavelaURPTest; the Unity Editor must NOT have it open)
# 1. Blender: src/export_unity_composition_v2_r1.py from blend/approved/favela_neighborhood_composition_test_v2.blend (opened read-only, never saved)
# 2. Copy FBX + data into <project>/Assets/Favela/{Models,Data}/CompositionV2R1/ (new folders; textures copied only if absent)
# 3. Unity batch: FavelaCompositionV2R1Builder.Build    -> Assets/Favela/Scenes/FavelaCompositionV2PlayableR1.unity + FavelaCompV2R1Report.json
# 4. Unity batch: FavelaCompositionV2R1Builder.PlayTest -> scripted route test -> FavelaCompV2R1PlayResult.json + Screenshots/compv2r1_*.png
# 5. Copy reports + screenshots to previews/composition_v2_playable_r1/. Verifies that every pre-existing scene, model, data file, project
#    material, editor/gameplay script, the manifest and the source .blend files are byte-identical afterwards.
set -uo pipefail
cd "$(dirname "$0")/.."
BLENDER="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
UNITY="/c/Program Files/Unity/Hub/Editor/6000.3.12f1/Editor/Unity.exe"
PROJ="${1:-unity/FavelaURPTest}"
SKIP_EXPORT=no; for a in "$@"; do [ "$a" = "--skip-export" ] && SKIP_EXPORT=yes; done
[ "$PROJ" = "--skip-export" ] && PROJ=unity/FavelaURPTest
STAMP="$(date +%Y%m%d_%H%M%S)"
OUT=export/unity_comp_v2_playable_r1
PREV=previews/composition_v2_playable_r1
A="$PROJ/Assets/Favela"
mkdir -p unity/logs "$PREV" "$OUT"
win() { cygpath -w "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }

[ -f "$PROJ/Packages/manifest.json" ] || { echo "missing project $PROJ"; exit 1; }
[ -e "$PROJ/Temp/UnityLockfile" ] && ! rm -f "$PROJ/Temp/UnityLockfile" 2>/dev/null && { echo "project is open in the Unity Editor: close it or pass a copy"; exit 1; }

# everything that existed before R1 and must stay byte-identical (R1 writes only to its own new paths)
BLEND_KEEP=(blend/approved/favela_stage1_v10_home.blend blend/approved/favela_neighborhood_composition_test_v2.blend blend/approved/favela_neighborhood_60x60_stageA_v3.blend)
for file in "${BLEND_KEEP[@]}"; do
    [ -f "$file" ] || { echo "missing protected Blender source: $file"; exit 1; }
done
mapfile -t KEEP < <(ls "$A"/Scenes/*.unity "$A"/Models/*.fbx "$A"/Data/*.json "$A"/Materials/*.mat "$A"/Scripts/*.cs "$PROJ"/Assets/Editor/*.cs \
    "$PROJ/Packages/manifest.json" "${BLEND_KEEP[@]}" 2>/dev/null \
    | grep -v -e "FavelaCompositionV2PlayableR1.unity" -e "FavelaCompositionV2R1Builder.cs" -e "PlayableSelfTestCompV2R1.cs")
sums_before="$(md5sum "${KEEP[@]}")"
echo "protected files tracked: ${#KEEP[@]}"

if [ "$SKIP_EXPORT" = no ]; then
    "$BLENDER" --background --factory-startup --python-exit-code 1 --python src/export_unity_composition_v2_r1.py -- \
        --base blend/approved/favela_neighborhood_composition_test_v2.blend --out "$OUT" 2>&1 | grep -E "EXPORT_DONE|\[export_r1\]|Error|Traceback" || { echo "Blender export failed"; exit 1; }
fi
FBX="$OUT/Favela_CompositionV2_R1.fbx"; DATA="$OUT/favela_comp_v2_r1_data.json"
[ -f "$FBX" ] && [ -f "$DATA" ] || { echo "export failed"; exit 1; }
mkdir -p "$A/Models/CompositionV2R1" "$A/Data/CompositionV2R1"
cp "$FBX" "$A/Models/CompositionV2R1/"
cp "$DATA" "$A/Data/CompositionV2R1/"
cp -n textures/T_*.png "$A/Textures/" 2>/dev/null
rm -f "$PROJ"/Screenshots/compv2r1_*.png "$PROJ/FavelaCompV2R1Report.json" "$PROJ/FavelaCompV2R1PlayResult.json"

"$UNITY" -batchmode -projectPath "$(win "$PROJ")" -executeMethod FavelaCompositionV2R1Builder.Build -logFile "$(win "unity/logs/${STAMP}_compv2r1_build.log")"; rc1=$?
rc2=99
if [ "$rc1" -eq 0 ]; then
    timeout 900 "$UNITY" -batchmode -projectPath "$(win "$PROJ")" -executeMethod FavelaCompositionV2R1Builder.PlayTest -favelaCompV2R1SelfTest \
        -logFile "$(win "unity/logs/${STAMP}_compv2r1_play.log")"; rc2=$?
fi

[ "$sums_before" = "$(md5sum "${KEEP[@]}")" ] && keep=yes || { keep=NO; diff <(echo "$sums_before") <(md5sum "${KEEP[@]}"); }
cp "$PROJ"/FavelaCompV2R1Report.json "$PROJ"/FavelaCompV2R1PlayResult.json "$PREV"/ 2>/dev/null
cp "$PROJ"/Screenshots/compv2r1_*.png "$PREV"/ 2>/dev/null
echo "compile errors: $(grep -c 'error CS' "unity/logs/${STAMP}_compv2r1_build.log" 2>/dev/null)"
grep -h "FAVELA_COMPV2_R1_REPORT\|FAVELA_COMPV2_R1_PLAY\|\[R1\] FAIL" "unity/logs/${STAMP}_compv2r1_build.log" "unity/logs/${STAMP}_compv2r1_play.log" 2>/dev/null
echo "build_rc=$rc1 play_rc=$rc2 protected_files_unchanged=$keep stamp=$STAMP"
[ "$rc1" -eq 0 ] && [ "$rc2" -eq 0 ] && [ "$keep" = yes ]
