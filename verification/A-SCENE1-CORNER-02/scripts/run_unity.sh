#!/bin/bash
# usage (Git Bash): run_unity.sh first|build|net|play <parts>|window <parts> [first]      Runs only in the disposable copy; the repository's Unity project is never opened.  ONLY=view,view limits the captures, OUT=folder redirects them.
# first: rebuilds the first delivery (scripts and assets of its worktree, read only) as Assets/Scene1First in the same copy, for comparison. build: this task's Scene1_Corner_R2. BOX=1 switches Box Projection on for a test.
H="$(cd "$(dirname "$0")" && pwd)"; T="$(cd "$H/.." && pwd)"; R="$(cd "$T/../.." && pwd)"; C=/c/Users/erlik/Desktop/archer/unity-copies/a-scene1-corner-02; P="$C/FavelaURPTest"; M="$P/Assets/Scene1Production"; V9="$T/../A-SCENE1-MOCKUP-09/data"; V8="$T/../A-SCENE1-MOCKUP-08/data"
O=/c/Users/erlik/Desktop/archer/Favela-gang-a-scene1-corner-01
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; w() { cygpath -w "$1"; }
export PYTHONDONTWRITEBYTECODE=1; mkdir -p "$M/Editor" "$C/logs" "$C/work"
if [ "$1" = net ]; then   # four flood fills side by side, then one merge
 W="$(cygpath -m "$C/work")"; pids=""; bad=0; for s in 0 1; do for p in 1 2; do "$BL" -b --factory-startup --python-exit-code 1 --python "$(w "$H/net.py")" -- "$W/corner" "$W" flood $s $p > "$C/work/flood_${s}_$p.txt" 2>&1 & pids="$pids $!"; done; done
 for i in $pids; do wait $i || bad=1; done; cat "$C"/work/flood_*.txt | grep -v '^Blender\|^$'; [ $bad = 0 ] || exit 1
 "$PY" "$(w "$H/net.py")" -- "$W/corner" "$W" merge; exit $?
fi
SRC="$H/unity"; [ "$1" = first ] && SRC="$O/verification/A-SCENE1-CORNER-01/scripts/unity"
cp "$SRC"/Editor/*.cs "$M/Editor/"; cp "$SRC"/Runtime/*.cs "$M/"; "$PY" "$H/gen_params.py" "$(w "$M/layout_params.txt")" || exit 9
F="$P/Assets/Scene1First"
if [ "$1" = first ]; then
 mkdir -p "$F/S1Mat"; for d in Models/Scene1CornerR1 Textures/Scene1; do mkdir -p "$F/${d%%/*}"; for f in "$O/unity/FavelaURPTest/Assets/Favela/$d"/*; do case $f in *.meta) ;; *) cp "$f" "$F/${d%%/*}/";; esac; done; done   # without .meta files: new GUIDs
 sed -i 's#"Assets/Scene1Production" : "Assets/Scene1Baseline"#"Assets/Scene1First" : "Assets/Scene1Baseline"#' "$M/Editor/S1Build.cs"
 sed -i 's#"Assets/Favela/Materials/Scene1"#"Assets/Scene1First/S1Mat"#; s#"Assets/Favela/Textures/Scene1"#"Assets/Scene1First/Textures"#; s#"Assets/Favela/Models/Scene1CornerR1/#"Assets/Scene1First/Models/#; s#StartsWith("Assets/Favela/Materials/")#StartsWith("Assets/")#; s#AssetDatabase.CreateFolder("Assets/Favela/Materials", "Scene1")#AssetDatabase.CreateFolder("Assets/Scene1First", "S1Mat")#' "$M/Editor/S1Corner.cs"
fi
# picture settings of the first delivery, only in this copy
sed -i "s/^  m_MSAA: .*/  m_MSAA: 4/; s/^  m_ReflectionProbeBoxProjection: .*/  m_ReflectionProbeBoxProjection: ${BOX:-0}/" "$P/Assets/Favela/Settings/FavelaURP.asset"; sed -i 's/^  m_Active: .*/  m_Active: 1/; s/^    AOMethod: .*/    AOMethod: 1/; s/^    Falloff: .*/    Falloff: 10/' "$P/Assets/Favela/Settings/FavelaURP_Renderer_StageB1.asset"
LOG=$1$3; [ "$1" = window ] && rm -f "$P/UserSettings/Layouts/default-6000.dwlt"   # window layout written by these runs in the copy: start and leave with the default layout
S=Assets/Scene1Production/Scene1_Corner_R2.unity; [ "$3" = first ] && S=Assets/Scene1First/Scene1_Corner_R1.unity
B="-s1Street $(w "$V8/street_surface.obj") -s1Gates $(w "$V8/gates.obj") -s1House $(w "$V9/c02_door.obj")"
case $1 in
 build) for d in Models/Scene1CornerR1 Textures/Scene1 Shaders Materials/Scene1; do mkdir -p "$P/Assets/Favela/$d"; cp -pu "$R/unity/FavelaURPTest/Assets/Favela/$d"/* "$P/Assets/Favela/$d/"; done; cp -p "$R/unity/FavelaURPTest/Assets/Favela"/{Models/Scene1CornerR1,Textures/Scene1,Materials/Scene1}.meta "$P/Assets/Favela/" 2>/dev/null; for d in Models/Scene1CornerR1 Textures/Scene1 Materials/Scene1; do mv -f "$P/Assets/Favela/$(basename $d).meta" "$P/Assets/Favela/$d.meta" 2>/dev/null; done
  X="-executeMethod S1Build.Run -s1Corner -s1Report $(w "$T/data/build_report.txt") $B -s1Scene $S -s1Out $(w "$C/work/corner")"; rm -rf "$C/work/corner";;
 first) S=Assets/Scene1First/Scene1_Corner_R1.unity; X="-executeMethod S1Build.Run -s1Corner -s1Report $(w "$C/work/first_report.txt") $B -s1Scene $S -s1Out $(w "$C/work/first")"; rm -rf "$C/work/first";;
 play|window) X="-executeMethod S1Test.Run -s1SelfTest $2 -s1Scene $S -s1Out $(w "${OUT:-$T}") -s1Tag _$1$3 ${ONLY:+-s1Only $ONLY}";;
esac
"/c/Program Files/Unity/Hub/Editor/6000.3.12f1/Editor/Unity.exe" $([ $1 = window ] || echo -batchmode) -projectPath "$(w "$P")" $X -logFile "$(w "$C/logs/$LOG.log")"; R0=$?; [ "$1" = window ] && rm -f "$P/UserSettings/Layouts/default-6000.dwlt"
echo "$1 exit=$R0 compileErrors=$(grep -c 'error CS' "$C/logs/$LOG.log")"; grep -E 'error CS|S1[A-Z]*_FAIL|S1[A-Z]*_OK|Exception|S1T part|Shader error' "$C/logs/$LOG.log" | sort -u | head -30; exit $R0
