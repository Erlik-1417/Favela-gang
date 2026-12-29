#!/bin/bash
# criterion 6, four parts side by side
H="$(cd "$(dirname "$0")" && pwd)"; Z=C:/Users/erlik/Desktop/archer; W=$Z/unity-copies; O="$H/../data"; export PYTHONDONTWRITEBYTECODE=1
for m in files images blend dump; do "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 1 --python "$(cygpath -w "$H/check_rest.py")" -- $m $Z/Favela-gang-a-scene1-lane-01 $Z/Favela-gang-a-scene1-lane-02 $W/a-scene1-lane-01/work/corner $W/a-scene1-lane-02/work/corner $W/a-scene1-lane-02/FavelaURPTest 2>&1 | grep -E "^CHK|Error|, line" > "$O/check_rest_$m.txt" & done; wait; cut -c1-1200 "$O"/check_rest_{files,images,blend,dump}.txt
