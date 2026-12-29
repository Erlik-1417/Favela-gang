#!/bin/sh
# usage: all_checks.sh   After a build. The two offline checks run side by side with the flood fills. Play Mode needs safety_net.txt of the flood fills; the captures need an Editor window, and one project opens only once, so these two follow each other.
cd "$(dirname "$0")"; U=/c/Users/erlik/Desktop/archer/unity-copies; W=$U/a-scene1-mockup-09/work; M="$(cygpath -m $W/mockup)"; O="$(cygpath -m $U/a-scene1-mockup-08/work/mockup)"; export PYTHONDONTWRITEBYTECODE=1
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
t() { n=$1; shift; s=$(date +%s); "$@" > $W/chk_$n.txt 2>&1; r=$?; echo "$n exit=$r $(( $(date +%s) - s )) s"; }
for p in house same; do t $p "$PY" check_geometry.py -- "$M" "$O" $p & done
{ t net sh run_unity.sh net; grep -v '^Blender\|^$' $W/chk_net.txt > ../data/net_report.txt; t play sh run_unity.sh play aa,walk,stoop; t window sh run_unity.sh window capture; } &
wait; cat $W/chk_house.txt $W/chk_same.txt > ../data/geometry_checks.txt; cat ../data/geometry_checks.txt $W/chk_play.txt $W/chk_window.txt
