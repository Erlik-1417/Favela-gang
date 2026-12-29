#!/bin/bash
# criterion 2 (three parts), 4 and the stairs against their data, side by side
H="$(cd "$(dirname "$0")" && pwd)"; Z=C:/Users/erlik/Desktop/archer; W=$Z/unity-copies; O="$H/../data"; export PYTHONDONTWRITEBYTECODE=1; r() { n=$1; s=$2; shift 2; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 1 --python "$(cygpath -w "$H/$s")" -- "$@" 2>&1 | grep -E "^CHK|Error|, line" > "$O/$n.txt"; }
for m in files blend dump; do r check_rest_$m check_rest.py $m $Z/Favela-gang-a-scene1-lane-02 $Z/Favela-gang-a-scene1-lane-03 $W/a-scene1-lane-02/work/corner $W/a-scene1-lane-03/work/corner $W/a-scene1-lane-03/FavelaURPTest & done
r check_dent check_dent.py $W/a-scene1-lane-02/work/corner $W/a-scene1-lane-03/work/corner & r check_stairs check_stairs.py $W/a-scene1-lane-03/work/corner & wait; for f in check_rest_files check_rest_blend check_rest_dump check_dent check_stairs; do echo "== $f"; cut -c1-1000 "$O/$f.txt"; done; echo "$SECONDS s"
