#!/bin/bash
# usage: run_unity.sh build|baseline (both also dump)|net|play <parts>|window <parts> [baseline]   (Git Bash). Runs only in the disposable copy; the repository's Unity project is never opened.
H="$(cd "$(dirname "$0")" && pwd)"; T="$(cd "$H/.." && pwd)"; R="$(cd "$T/../.." && pwd)"; C=/c/Users/erlik/Desktop/archer/unity-copies/a-scene1-corner-01; P="$C/FavelaURPTest"; M="$P/Assets/Scene1Production"; V9="$T/../A-SCENE1-MOCKUP-09/data"; V8="$T/../A-SCENE1-MOCKUP-08/data"
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; w() { cygpath -w "$1"; }
export PYTHONDONTWRITEBYTECODE=1; mkdir -p "$M/Editor" "$C/logs" "$C/work"
if [ "$1" = net ]; then   # four flood fills side by side, then one merge
 W="$(cygpath -m "$C/work")"; pids=""; bad=0; for s in 0 1; do for p in 1 2; do "$BL" -b --factory-startup --python-exit-code 1 --python "$(w "$H/net.py")" -- "$W/corner" "$W" flood $s $p > "$C/work/flood_${s}_$p.txt" 2>&1 & pids="$pids $!"; done; done
 for i in $pids; do wait $i || bad=1; done; cat "$C"/work/flood_*.txt | grep -v '^Blender\|^$'; [ $bad = 0 ] || exit 1
 "$PY" "$(w "$H/net.py")" -- "$W/corner" "$W" merge; exit $?
fi
cp "$H"/unity/Editor/*.cs "$M/Editor/"; cp "$H"/unity/Runtime/*.cs "$M/"; "$PY" "$H/gen_params.py" "$(w "$M/layout_params.txt")" || exit 9
# picture settings of task 6, only in this copy
sed -i 's/^  m_MSAA: .*/  m_MSAA: 4/' "$P/Assets/Favela/Settings/FavelaURP.asset"; sed -i 's/^  m_Active: .*/  m_Active: 1/; s/^    AOMethod: .*/    AOMethod: 1/; s/^    Falloff: .*/    Falloff: 10/' "$P/Assets/Favela/Settings/FavelaURP_Renderer_StageB1.asset"
LOG=$1$3; [ "$1" = window ] && rm -f "$P/UserSettings/Layouts/default-6000.dwlt"   # window layout written by these runs in the copy: start and leave with the default layout
S=Assets/Scene1Production/Scene1_Corner_R1.unity; [ "$3" = baseline ] && S=Assets/Scene1Baseline/Scene1_Baseline_R9.unity
B="-s1Street $(w "$V8/street_surface.obj") -s1Gates $(w "$V8/gates.obj") -s1House $(w "$V9/c02_door.obj")"
case $1 in
 build) for d in Models/Scene1CornerR1 Textures/Scene1; do mkdir -p "$P/Assets/Favela/$d"; cp -p "$R/unity/FavelaURPTest/Assets/Favela/$d"/* "$P/Assets/Favela/$d/"; done
  X="-executeMethod S1Build.Run -s1Corner -s1Report $(w "$T/data/build_report.txt") $B -s1Scene $S -s1Out $(w "$C/work/corner")"; rm -rf "$C/work/corner";;
 baseline) X="-executeMethod S1Build.Run -s1Report $(w "$C/work/baseline_report.txt") $B -s1Scene Assets/Scene1Baseline/Scene1_Baseline_R9.unity -s1Out $(w "$C/work/baseline")"; rm -rf "$C/work/baseline";;
 play|window) X="-executeMethod S1Test.Run -s1SelfTest $2 -s1Scene $S -s1Out $(w "$T") -s1Tag _$1$3";;
esac
"/c/Program Files/Unity/Hub/Editor/6000.3.12f1/Editor/Unity.exe" $([ $1 = window ] || echo -batchmode) -projectPath "$(w "$P")" $X -logFile "$(w "$C/logs/$LOG.log")"; R0=$?; [ "$1" = window ] && rm -f "$P/UserSettings/Layouts/default-6000.dwlt"
echo "$1 exit=$R0 compileErrors=$(grep -c 'error CS' "$C/logs/$LOG.log")"; grep -E 'error CS|S1[A-Z]*_FAIL|S1[A-Z]*_OK|Exception|S1T part|Shader error' "$C/logs/$LOG.log" | sort -u | head -30; exit $R0
