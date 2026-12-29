#!/bin/bash
# criteria 2 to 6, 8 and 10 on the final scene, side by side
H="$(cd "$(dirname "$0")" && pwd)"; Z=C:/Users/erlik/Desktop/archer; W=$Z/unity-copies; O="$H/../data"; D1=$W/a-scene1-lane-05/work/corner; D0=$W/a-scene1-lane-04/work/corner; export PYTHONDONTWRITEBYTECODE=1; r() { n=$1; s=$2; shift 2; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 1 --python "$(cygpath -w "$H/$s")" -- "$@" 2>&1 | grep -E "^CHK|Error|, line" > "$O/$n.txt"; }
for m in files blend dump joint; do r check_rest_$m check_rest.py $m $Z/Favela-gang-a-scene1-lane-04 $Z/Favela-gang-a-scene1-lane-05 $D0 $D1 $W/a-scene1-lane-05/FavelaURPTest & done
r check_stairs check_stairs.py $D1 & r check_gates check_gates.py gates $D1 $D0 & r check_doors check_gates.py doors $D1 $D0 & r check_ground check_ground.py $D1 $Z/Favela-gang-a-scene1-lane-05/unity/FavelaURPTest/Assets/Favela & wait
for f in check_rest_files check_rest_blend check_rest_dump check_rest_joint check_stairs check_gates check_doors check_ground; do echo "== $f"; cut -c1-1400 "$O/$f.txt" | grep -v " deg: "; done; echo "$SECONDS s"
