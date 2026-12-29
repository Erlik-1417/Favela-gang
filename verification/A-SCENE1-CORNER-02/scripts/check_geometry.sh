#!/bin/bash
# criteria 2 and 3, three parts side by side
H="$(cd "$(dirname "$0")" && pwd)"; W=C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-corner-02/work; O="$H/../data"
for m in match facing overlap; do "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup "$(cygpath -w "$H/../../../blend/active/favela_scene1_corner_r1.blend")" --python-exit-code 1 --python "$(cygpath -w "$H/check_geometry.py")" -- $m $W/corner $W/baseline 2>&1 | grep -E "^CHK|Error|, line" > "$O/check_$m.txt" & done; wait; cut -c1-1500 "$O"/check_{match,facing,overlap}.txt
