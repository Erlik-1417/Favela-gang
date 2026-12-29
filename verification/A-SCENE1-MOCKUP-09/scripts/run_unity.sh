#!/bin/sh
# usage: run_unity.sh build (also dumps)|dump|net|play <parts>|window <parts> (with an Editor window: the captures need a Game view that draws)   (Git Bash). Runs only in the disposable copy; the repository's Unity project is never opened.
H="$(cd "$(dirname "$0")" && pwd)"; T="$(cd "$H/.." && pwd)"; C=/c/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-09; P="$C/FavelaURPTest"; M="$P/Assets/Scene1Mockup"
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; w() { cygpath -w "$1"; }
export PYTHONDONTWRITEBYTECODE=1; mkdir -p "$M/Editor" "$C/logs" "$C/work"
if [ "$1" = net ]; then   # four flood fills side by side, then one merge
 W="$(cygpath -m "$C/work")"; pids=""; bad=0; for s in 0 1; do for p in 1 2; do "$BL" -b --factory-startup --python-exit-code 1 --python "$(w "$H/net.py")" -- "$W/mockup" "$W" flood $s $p > "$C/work/flood_${s}_$p.txt" 2>&1 & pids="$pids $!"; done; done
 for i in $pids; do wait $i || bad=1; done; cat "$C"/work/flood_*.txt | grep -v '^Blender\|^$'; [ $bad = 0 ] || exit 1
 "$PY" "$(w "$H/net.py")" -- "$W/mockup" "$W" merge; exit $?
fi
cp "$H"/unity/Editor/*.cs "$M/Editor/"; cp "$H"/unity/Runtime/*.cs "$M/"; "$PY" "$H/gen_params.py" "$(w "$M/layout_params.txt")" || exit 9
LOG=$1; [ "$1" = window ] && rm -f "$P/UserSettings/Layouts/default-6000.dwlt"   # window layout written by these runs in the copy: start and leave with the default layout
case $1 in
 build) X="-executeMethod S1Build.Run -s1Report $(w "$T/data/build_report.txt") -s1Street $(w "$T/../A-SCENE1-MOCKUP-08/data/street_surface.obj") -s1Gates $(w "$T/../A-SCENE1-MOCKUP-08/data/gates.obj") -s1House $(w "$T/data/c02_door.obj") -s1Scene Assets/Scene1Mockup/Scene1_Mockup_R9.unity -s1Out $(w "$C/work/mockup")"; rm -rf "$C/work/mockup";;   # build and dump in one session
 dump) X="-quit -executeMethod S1Dump.Run -s1Scene Assets/Scene1Mockup/Scene1_Mockup_R9.unity -s1Out $(w "$C/work/mockup")"; rm -rf "$C/work/mockup";;
 play|window) X="-executeMethod S1Test.Run -s1SelfTest $2 -s1Out $(w "$T") -s1Tag _$1";;
esac
"/c/Program Files/Unity/Hub/Editor/6000.3.12f1/Editor/Unity.exe" $([ $1 = window ] || echo -batchmode) -projectPath "$(w "$P")" $X -logFile "$(w "$C/logs/$LOG.log")"; R=$?; [ "$1" = window ] && rm -f "$P/UserSettings/Layouts/default-6000.dwlt"
echo "$1 exit=$R compileErrors=$(grep -c 'error CS' "$C/logs/$LOG.log")"; grep -E 'error CS|S1[A-Z]*_FAIL|S1[A-Z]*_OK|Exception|S1T part' "$C/logs/$LOG.log" | sort -u | head -30; exit $R
