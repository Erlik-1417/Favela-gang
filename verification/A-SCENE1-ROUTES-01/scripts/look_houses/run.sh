#!/bin/bash
# run.sh <out> <before|after> "<views>;<views>" [fast]: one Blender per group, at most two at a time on the one graphics card
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; H="$(cd "$(dirname "$0")" && pwd)"; IFS=';' read -ra G <<< "$3"; i=0
for g in "${G[@]}"; do "$B" -b --factory-startup --python "$H/look_houses.py" -- "$1" "$2" "$g" $4 > "${TMPDIR:-/tmp}/look_$2_$i.txt" 2>&1 & i=$((i+1)); [ $((i%2)) = 0 ] && wait; done; wait
grep -hE "Error|^  File .*line|assert" ${TMPDIR:-/tmp}/look_$2_[0-9].txt | tail -8
