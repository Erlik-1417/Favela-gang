#!/bin/bash
# usage: generate.sh [FOLDER]   Corner first, then the lanes, gates and market, then the lot (it reads the blend of the upper lane). With FOLDER everything is written there, for the second run of criterion 1, at most three side by side; the generators then read the finished files of the repository, which have to exist.
# ONLY="scene1_lane_up_r1 scene1_lot_r1" runs a part.
R="$(cd "$(dirname "$0")/../../.." && pwd)"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; export PYTHONDONTWRITEBYTECODE=1; F="$1"; ONLY="${ONLY:-scene1_corner_r1 scene1_lane_low_r1 scene1_lane_up_r1 scene1_gates_r1 scene1_market_r1 scene1_lot_r1}"
run() { a=(); [ -n "$F" ] && a=(-- --blend "$(cygpath -m "$F")/$1.blend" --assets "$(cygpath -m "$F")/assets"); "$BL" -b --factory-startup --python-exit-code 1 --python "$(cygpath -w "$R/src/build_$1.py")" "${a[@]}" 2>&1 | grep -E "^(CORNER|LANELOW|LANEUP|GATES|LOT|MARKET|TEX|PAIR|JOINT)|Error|, line" | cut -c1-600; echo "$1 exit ${PIPESTATUS[0]} after $SECONDS s"; }
group() { for n in "$@"; do [[ " $ONLY " == *" $n "* ]] || continue; while [ "$(jobs -rp | wc -l)" -ge 3 ]; do wait -n; done; run $n & done; wait; }
if [ -n "$F" ]; then mkdir -p "$F"; group scene1_lot_r1 scene1_lane_up_r1 scene1_lane_low_r1 scene1_market_r1 scene1_corner_r1 scene1_gates_r1
else group scene1_corner_r1; group scene1_lane_up_r1 scene1_lane_low_r1 scene1_market_r1 scene1_gates_r1; group scene1_lot_r1; fi
