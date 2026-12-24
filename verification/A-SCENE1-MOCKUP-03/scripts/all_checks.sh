#!/bin/sh
# After a build and a dump: net first (Play Mode reads it), then Play Mode and every offline check side by side. Results: ../data and <copy>/../work
cd "$(dirname "$0")"; W=/c/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-03/work; M="$(cygpath -m $W/mockup)"; export PYTHONDONTWRITEBYTECODE=1
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
for p in plan ground views closures lips clear flicker slits; do "$PY" check_geometry.py -- "$M" $p > $W/chk_$p.txt 2>&1 & done
sh run_unity.sh net > $W/net.txt 2>&1 || { echo NET FAILED; exit 1; }
"$B" -b --factory-startup --python-exit-code 1 --python sight.py -- "$M" > $W/chk_sight.txt 2>&1 &
sh run_unity.sh play ${1:-walk,reach,push,random,curb,capture} > $W/play.txt 2>&1; wait; cat $W/play.txt
for p in plan ground views closures lips clear flicker slits sight; do echo "== $p"; grep -v '^Blender\|^$' $W/chk_$p.txt; done > ../data/geometry_checks.txt; grep -v '^Blender\|^$' $W/net.txt > ../data/net_report.txt
