#!/bin/bash
# usage: generate.sh [FOLDER]   The corner first, then both lanes side by side (they read its ground). With FOLDER everything is written there, for the second run of criterion 1, all three side by side; the lanes then read the corner of the repository, which has to exist.
# ONLY="scene1_lane_up_r1" runs a part.
R="$(cd "$(dirname "$0")/../../.." && pwd)"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; export PYTHONDONTWRITEBYTECODE=1; F="$1"; ONLY="${ONLY:-scene1_corner_r1 scene1_lane_low_r1 scene1_lane_up_r1 scene1_gates_r1}"
run() { [[ " $ONLY " == *" $1 "* ]] || return 0; a=(); [ -n "$F" ] && a=(-- --blend "$(cygpath -m "$F")/$1.blend" --assets "$(cygpath -m "$F")/assets"); "$BL" -b --factory-startup --python-exit-code 1 --python "$(cygpath -w "$R/src/build_$1.py")" "${a[@]}" 2>&1 | grep -E "^(CORNER|LANELOW|LANEUP|GATES|TEX|PAIR|JOINT)|Error|, line"; echo "$1 exit ${PIPESTATUS[0]} after $SECONDS s"; }
[ -n "$F" ] && mkdir -p "$F"
if [ -n "$F" ]; then run scene1_corner_r1 & else run scene1_corner_r1; fi
run scene1_lane_low_r1 & run scene1_lane_up_r1 & run scene1_gates_r1 & wait
