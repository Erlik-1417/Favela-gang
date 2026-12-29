#!/bin/bash
# criterion 9: both scenes take turns, two rounds, nothing else running. new = Scene1_LaneLow_R2, old = Scene1_LaneLow_R1 in its own project copy (ref_r1), so that each scene keeps its own materials.
H="$(cd "$(dirname "$0")" && pwd)"; C=/c/Users/erlik/Desktop/archer/unity-copies/a-scene1-lane-02; O="$H/../data/frame_time.txt"; echo "Frame time in the Editor's Game view, 1440 x 810, 240 frames per view after 60 to settle; the scenes take turns. new = Scene1_LaneLow_R2, old = Scene1_LaneLow_R1" > "$O"
for i in 1 2; do for s in new old; do
 if [ $s = new ]; then unset COPY SCENE; else export COPY=$C/ref_r1/FavelaURPTest SCENE=Assets/Scene1Production/Scene1_LaneLow_R1.unity; fi
 rm -f "$C/work/cost_$s/data/play_cost.txt"; OUT=$C/work/cost_$s LOGNAME=cost_$s ONLY=low_start,low_lane,low_back,stair "$H/run_unity.sh" window cost | grep -E "exit=|NOT RUN|FAIL"; echo "== $s" >> "$O"; grep "^cost" "$C/work/cost_$s/data/play_cost.txt" >> "$O" || echo "NOT RUN" >> "$O"
done; done; cat "$O"; echo "$SECONDS s"
