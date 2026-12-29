#!/bin/bash
# criteria 2 to 4, 6 to 9 and 12 on the final scene, at most six at a time. ONLY="match doors" runs a part.
H="$(cd "$(dirname "$0")" && pwd)"; W=C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-lot-01/work; O="$H/../data/checks"; mkdir -p "$O"; export PYTHONDONTWRITEBYTECODE=1; ONLY="${ONLY:-match letters doors edges bare joint shots shop limits facing:0:4 facing:1:4 facing:2:4 facing:3:4 ground:0:3 ground:1:3 ground:2:3}"
for m in $ONLY; do while [ "$(jobs -rp | wc -l)" -ge 6 ]; do wait -n; done; IFS=: read a p q <<< "$m"; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 1 --python "$(cygpath -w "$H/check_lot.py")" -- $a "${DUMP:-$W/corner}" $p $q 2>&1 | grep -E "^CHK|Error|, line" > "$O/${m//:/_}.txt" & done; wait
for m in $ONLY; do echo "== $m"; cut -c1-1500 "$O/${m//:/_}.txt"; done; echo "$SECONDS s"
