#!/bin/bash
# criterion 5 and the houses: match, overlap, and the rays of facing in three parts, all side by side
H="$(cd "$(dirname "$0")" && pwd)"; W=C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-lane-02/work; W0=C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-corner-04/work; O="$H/../data"; export PYTHONDONTWRITEBYTECODE=1
for m in match overlap "facing 0" "facing 1" "facing 2"; do set -- $m; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup "$(cygpath -w "$H/../../../blend/active/favela_scene1_lane_low_r1.blend")" --python-exit-code 1 --python "$(cygpath -w "$H/check_geometry.py")" -- $1 $W/corner $W0/baseline $2 2>&1 | grep -E "^CHK|Error|, line" > "$O/check_$1$2.txt" & done; wait
cat "$O"/check_facing[012].txt > "$O/check_facing.txt"; rm -f "$O"/check_facing[012].txt; cut -c1-1500 "$O"/check_{match,facing,overlap}.txt; echo "$SECONDS s"
