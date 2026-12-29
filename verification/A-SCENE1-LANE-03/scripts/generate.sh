#!/bin/bash
# usage: generate.sh [FOLDER]   Runs both generators one after the other (the lower lane reads the ground of the corner). With FOLDER everything is written there, for the second run of criterion 1; the lower lane then reads the corner of the repository, which has to exist.
R="$(cd "$(dirname "$0")/../../.." && pwd)"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; export PYTHONDONTWRITEBYTECODE=1; F="$1"
run() { a=(); [ -n "$F" ] && a=(-- --blend "$(cygpath -m "$F")/$1.blend" --assets "$(cygpath -m "$F")/assets"); "$BL" -b --factory-startup --python-exit-code 1 --python "$(cygpath -w "$R/src/build_$1.py")" "${a[@]}" 2>&1 | grep -E "^(CORNER|LANELOW|TEX|PAIR)|Error|, line"; echo "$1 exit ${PIPESTATUS[0]} after $SECONDS s"; }
if [ -n "$F" ]; then mkdir -p "$F"; run scene1_corner_r1 & run scene1_lane_low_r1 & wait; else run scene1_corner_r1; run scene1_lane_low_r1; fi
