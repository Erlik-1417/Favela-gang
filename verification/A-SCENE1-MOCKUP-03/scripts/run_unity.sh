#!/bin/sh
# usage: run_unity.sh build|dump|net|play walk/reach/push/random/capture   (Git Bash). Runs only in the disposable copy; the repository's Unity project is never opened.
H="$(cd "$(dirname "$0")" && pwd)"; T="$(cd "$H/.." && pwd)"; C=/c/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-03; P="$C/FavelaURPTest"; M="$P/Assets/Scene1Mockup"
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; w() { cygpath -w "$1"; }
export PYTHONDONTWRITEBYTECODE=1; mkdir -p "$M/Editor" "$C/logs" "$C/work"; cp "$H"/unity/Editor/*.cs "$M/Editor/"; cp "$H"/unity/Runtime/*.cs "$M/"
"$PY" "$H/gen_params.py" "$(w "$M/layout_params.txt")" || exit 9
LOG=$1; [ -n "$2" ] && LOG=$1_$(echo $2 | tr , _)
case $1 in
 net) "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 1 --python "$(w "$H/net.py")" -- "$(w "$C/work/mockup")"; exit $?;;
 build) X="-executeMethod S1Build.Run -s1Report $(w "$T/data/build_report.txt")";;
 dump) X="-quit -executeMethod S1Dump.Run -s1Scene Assets/Scene1Mockup/Scene1_Mockup_R3.unity -s1Out $(w "$C/work/mockup")"; rm -rf "$C/work/mockup";;
 play) X="-executeMethod S1Test.Run -s1SelfTest $2 -s1Out $(w "$T")";;
esac
"/c/Program Files/Unity/Hub/Editor/6000.3.12f1/Editor/Unity.exe" -batchmode -projectPath "$(w "$P")" $X -logFile "$(w "$C/logs/$LOG.log")"; R=$?
echo "$1 exit=$R compileErrors=$(grep -c 'error CS' "$C/logs/$LOG.log")"; grep -E 'error CS|S1[A-Z]*_FAIL|S1[A-Z]*_OK|Exception' "$C/logs/$LOG.log" | sort -u | head -20; exit $R
