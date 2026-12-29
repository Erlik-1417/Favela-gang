#!/bin/bash
# usage (Git Bash): run_unity.sh build|net|play <parts>|window <parts>      Runs only in the disposable copy; the repository's Unity project is never opened.
# COPY=folder runs in another project folder, LOGNAME=name keeps two runs apart. ONLY=view,view limits the captures, OUT=folder redirects captures and data (then nothing tracked is written). VARIANTS=folder with *.shader files is copied into the copy for the shader measurements (S1SelfTest part "shaders").
H="$(cd "$(dirname "$0")" && pwd)"; T="$(cd "$H/.." && pwd)"; R="$(cd "$T/../.." && pwd)"; C=/c/Users/erlik/Desktop/archer/unity-copies/a-scene1-lot-01; P="${COPY:-$C/FavelaURPTest}"; M="$P/Assets/Scene1Production"; V9="$T/../A-SCENE1-MOCKUP-09/data"; V8="$T/../A-SCENE1-MOCKUP-08/data"
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; w() { cygpath -w "$1"; }
export PYTHONDONTWRITEBYTECODE=1; mkdir -p "$M/Editor" "$C/logs" "$C/work"; O="${OUT:-$T}"; mkdir -p "$O/data" "$O/captures"
if [ "$1" = net ]; then   # four flood fills side by side with the passage gate shut, four with it open, then one merge of the first four
 W="$(cygpath -m "$C/work")"; bad=0; for g in shut open; do pids=""; for s in 0 1; do for p in 1 2; do "$BL" -b --factory-startup --python-exit-code 1 --python "$(w "$H/net.py")" -- "$W/corner" "$W" flood $s $p $g > "$C/work/flood_${s}_${p}_$g.txt" 2>&1 & pids="$pids $!"; done; done
 for i in $pids; do wait $i || bad=1; done; done; cat "$C"/work/flood_*.txt | grep -v '^Blender\|^$'; [ $bad = 0 ] || exit 1
 "$PY" "$(w "$H/net.py")" -- "$W/corner" "$W" merge; exit $?
fi
cp "$H"/unity/Editor/*.cs "$M/Editor/"; cp "$H"/unity/Runtime/*.cs "$M/"; "$PY" "$H/gen_params.py" "$(w "$M/layout_params.txt")" || exit 9
[ -n "$VARIANTS" ] && { mkdir -p "$P/Assets/S1ShaderVariants"; for f in "$P"/Assets/S1ShaderVariants/*.shader; do [ -e "$f" ] && [ ! -e "$VARIANTS/$(basename "$f")" ] && rm -f "$f" "$f.meta"; done; cp "$VARIANTS"/*.shader "$P/Assets/S1ShaderVariants/"; }   # only copies made by shader_parts.py lie there
# picture settings of the first and second delivery, only in this copy
sed -i "s/^  m_MSAA: .*/  m_MSAA: 4/; s/^  m_ReflectionProbeBoxProjection: .*/  m_ReflectionProbeBoxProjection: 0/" "$P/Assets/Favela/Settings/FavelaURP.asset"; sed -i 's/^  m_Active: .*/  m_Active: 1/; s/^    AOMethod: .*/    AOMethod: 1/; s/^    Falloff: .*/    Falloff: 10/' "$P/Assets/Favela/Settings/FavelaURP_Renderer_StageB1.asset"
LOG=${LOGNAME:-$1}; [ "$1" = window ] && rm -f "$P/UserSettings/Layouts/default-6000.dwlt"   # window layout written by these runs in the copy: start and leave with the default layout
S="${SCENE:-Assets/Scene1Production/Scene1_Lot_R1.unity}"
B="-s1Street $(w "$V8/street_surface.obj") -s1Gates $(w "$V8/gates.obj") -s1House $(w "$V9/c02_door.obj") -s1Flicker $(w "$T/data/flicker_fix.json")"
case $1 in
 build) for d in Models/Scene1CornerR1 Models/Scene1LaneLowR1 Models/Scene1LaneUpR1 Models/Scene1GatesR1 Models/Scene1LotR1 Models/Scene1MarketR1 Textures/Scene1 Shaders Materials/Scene1; do mkdir -p "$P/Assets/Favela/$d"; cp -pu "$R/unity/FavelaURPTest/Assets/Favela/$d"/* "$P/Assets/Favela/$d/"; done
  X="-executeMethod S1Build.Run -s1Corner -s1Report $(w "$O/data/build_report.txt") $B -s1Scene $S -s1Out $(w "$C/work/corner")"; rm -rf "$C/work/corner";;
 play|window) X="-executeMethod S1Test.Run -s1SelfTest $2 -s1Scene $S -s1Out $(w "$O") -s1Tag _$1 ${ONLY:+-s1Only $ONLY} ${ROUNDS:+-s1Rounds $ROUNDS} ${SHOT:+-s1Shot 1} ${NOLOWPROBE:+-s1NoLowProbe 1} ${NOLOTPROBE:+-s1NoLotProbe 1} ${NOLAMP:+-s1NoLamp 1} ${NOUPPROBE:+-s1NoUpProbe 1}";;
esac
# wait until no Unity with this project path is running, at most 60 s; never close one
export S1P="$(w "$P")"; for i in $(seq 30); do n=$(powershell.exe -NoProfile -Command '$p=$env:S1P; @(Get-CimInstance Win32_Process | Where-Object { $_.Name -eq "Unity.exe" -and $_.CommandLine -and $_.CommandLine.Contains($p) }).Count' | tr -d '\r'); [ "$n" = 0 ] && break; sleep 2; done; [ "$n" = 0 ] || { echo "NOT RUN: a Unity with this project path is still running after 60 s"; exit 8; }
"/c/Program Files/Unity/Hub/Editor/6000.3.12f1/Editor/Unity.exe" $([ $1 = window ] || echo -batchmode) -projectPath "$(w "$P")" $X -logFile "$(w "$C/logs/$LOG.log")"; R0=$?; [ "$1" = window ] && rm -f "$P/UserSettings/Layouts/default-6000.dwlt"
echo "$1 exit=$R0 compileErrors=$(grep -c 'error CS' "$C/logs/$LOG.log")"; grep -E 'error CS|S1[A-Z]*_FAIL|S1[A-Z]*_OK|Exception|S1T part|Shader error' "$C/logs/$LOG.log" | sort -u | head -30; exit $R0
