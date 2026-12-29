#!/bin/bash
# criteria 3, 4, 6 (colour), 7, 8 (smoothness) and 10, side by side
H="$(cd "$(dirname "$0")" && pwd)"; Z=C:/Users/erlik/Desktop/archer; W=$Z/unity-copies; O="$H/../data"; export PYTHONDONTWRITEBYTECODE=1; r() { n=$1; s=$2; shift 2; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 1 --python "$(cygpath -w "$H/$s")" -- "$@" 2>&1 | grep -E "^CHK|Error|, line" > "$O/$n.txt"; }
for m in files blend dump joint; do r check_rest_$m check_rest.py $m $Z/Favela-gang-a-scene1-lane-03 $Z/Favela-gang-a-scene1-lane-04 $W/a-scene1-lane-03/work/corner $W/a-scene1-lane-04/work/corner $W/a-scene1-lane-04/FavelaURPTest & done
r check_stairs check_stairs.py $W/a-scene1-lane-04/work/corner & wait; for f in check_rest_files check_rest_blend check_rest_dump check_rest_joint check_stairs; do echo "== $f"; cut -c1-1400 "$O/$f.txt"; done; echo "$SECONDS s"
