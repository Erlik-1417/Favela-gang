#!/bin/sh
# usage: all_checks.sh [play parts]   After a build. NONET=1 keeps the flood fills of the last run (only when no collider changed). Offline checks run side by side with the flood fills; Play Mode (one Unity session) starts when the flood fills have written safety_net.txt.
cd "$(dirname "$0")"; W=/c/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-08/work; M="$(cygpath -m $W/mockup)"; export PYTHONDONTWRITEBYTECODE=1
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; PARTS="gates street street_later"
t() { n=$1; shift; s=$(date +%s); "$@" > $W/chk_$n.txt 2>&1; r=$?; echo "$n exit=$r $(( $(date +%s) - s )) s"; }
for p in $PARTS; do t $p "$PY" check_geometry.py -- "$M" $p & done
{ [ -n "$NONET" ] || { t net sh run_unity.sh net; grep -v '^Blender\|^$' $W/chk_net.txt > ../data/net_report.txt; }; s=$(date +%s); sh run_unity.sh play ${1:-aa,walk,gates,call,random,holes}; echo "play $(( $(date +%s) - s )) s"; [ -n "$1" ] || sh run_unity.sh window capture; } &
wait
for p in $PARTS; do echo "== $p"; cat $W/chk_$p.txt; done > ../data/geometry_checks.txt
