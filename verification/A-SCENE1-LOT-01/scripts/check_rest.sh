#!/bin/bash
# criteria 5 and 11 and the finished lanes (scripts of A-SCENE1-LANE-04 and -05) on the final scene, side by side. ONLY="rest_dump flicker" runs a part.
H="$(cd "$(dirname "$0")" && pwd)"; Z=C:/Users/erlik/Desktop/archer; U=$Z/unity-copies/a-scene1-lot-01; O="$H/../data/checks"; mkdir -p "$O"; D1=$U/work/corner; D0=$U/work/base_dump; export PYTHONDONTWRITEBYTECODE=1; ONLY="${ONLY:-flicker rest_files rest_images rest_dump stairs gates doors_lanes ground_flat}"
r() { n=$1; s=$2; shift 2; [[ " $ONLY " == *" $n "* ]] || return 0; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 1 --python "$(cygpath -w "$H/$s")" -- "$@" 2>&1 | grep -E "^CHK|Error|, line" > "$O/$n.txt"; echo "== $n"; cut -c1-1500 "$O/$n.txt" | grep -v " deg: "; }
r flicker check_flicker.py $D1 "$(cygpath -m "$O/flicker_pairs.json")" &
for m in files images dump; do r rest_$m check_rest.py $m $Z/Favela-gang-a-scene1-lane-05 $Z/Favela-gang-a-scene1-lot-01 $D0 $D1 $U/FavelaURPTest & done
r stairs check_stairs.py $D1 & r gates check_gates.py gates $D1 $D0 & r doors_lanes check_gates.py doors $D1 $D0 & r ground_flat check_ground.py $D1 $Z/Favela-gang-a-scene1-lot-01/unity/FavelaURPTest/Assets/Favela & wait; echo "$SECONDS s"
