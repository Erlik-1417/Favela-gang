#!/bin/sh
# usage: all_checks.sh all | offline | play [parts]   After a build and a dump. offline: flood fills and all offline checks side by side.
# play: one Unity session (the copy can be open only once); it needs safety_net.txt from the flood fills. all: play starts as soon as the flood fills are done. Results: ../data and <copy>/../work
cd "$(dirname "$0")"; W=/c/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-06/work; M="$(cygpath -m $W/mockup)"; export PYTHONDONTWRITEBYTECODE=1
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PARTS="plan plan_later ground views closures lips clear flicker flicker_later slits shortcut street street_later through through_later houses gaps1 gaps2 gaps3 yard"
if [ "$1" = play ]; then sh run_unity.sh play ${2:-walk,short,stair,side,edgectl,edge,reach,call,beat,push,random,fence,capture,holes}; exit $?; fi
t() { n=$1; shift; s=$(date +%s); "$@" > $W/chk_$n.txt 2>&1; r=$?; echo "$n exit=$r $(( $(date +%s) - s )) s"; }
for p in $PARTS; do t $p "$PY" check_geometry.py -- "$M" $p & done
t horizon "$B" -b --factory-startup --python-exit-code 1 --python check_geometry.py -- "$M" horizon &
{ t net sh run_unity.sh net; [ "$1" = all ] && { sh run_unity.sh play walk,short,stair,side,edgectl,edge,reach,call,beat,push,random,fence,capture,holes & } ; t sight "$B" -b --factory-startup --python-exit-code 1 --python sight.py -- "$M"; wait; } &
wait
for p in $PARTS horizon sight; do echo "== $p"; grep -v '^Blender\|^$' $W/chk_$p.txt; done > ../data/geometry_checks.txt; grep -v '^Blender\|^$' $W/chk_net.txt > ../data/net_report.txt
