#!/bin/bash
# generator -> scene -> pictures -> contact sheet. usage: look.sh [OUT_DIR for three small sheets] [skipgen]
H="$(cd "$(dirname "$0")" && pwd)"; R="$H/../../.."; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
[ "$2" = skipgen ] || { "$BL" -b --factory-startup --python-exit-code 1 --python "$R/src/build_scene1_corner_r1.py" 2>&1 | grep -E "^CORNER|^PAIR|Error|line [0-9]" | cut -c1-300; }
bash "$H/run_unity.sh" build && grep -A24 -E "CRITERION" "$H/../data/build_report.txt"; bash "$H/run_unity.sh" window views | tail -3
"$BL" -b --factory-startup --python-exit-code 1 --python "$(cygpath -w "$H/sheet.py")" -- "$1" 2>&1 | grep -i error
