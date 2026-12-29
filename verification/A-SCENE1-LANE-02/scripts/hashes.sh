#!/bin/bash
# usage: hashes.sh before|after   SHA-256 of every file under src/, blend/ and the Unity project in this worktree and in the main clone, and of the last delivery A-SCENE1-LANE-01 (worktree and Unity copy, read only).
# "after" compares only the files that existed before; new files are listed.
D="$(cd "$(dirname "$0")/../data" && pwd)"; A=/c/Users/erlik/Desktop/archer
one() { cd "$2" || exit 1; shift; shift; find "$@" -type f ! -path '*/__pycache__/*' -print0 | xargs -0 -n 40 -P 4 sha256sum -b; }
U="unity/FavelaURPTest/Assets unity/FavelaURPTest/ProjectSettings unity/FavelaURPTest/Packages"
one x $A/Favela-gang-a-scene1-lane-02 src blend docs tools CLAUDE.md AGENTS.md $U | sed 's/\*/*worktree\//' > "$D/.h1" & one x /c/Users/erlik/Desktop/Favela-gang src blend docs tools CLAUDE.md AGENTS.md $U | sed 's/\*/*main\//' > "$D/.h2" &
one x $A/Favela-gang-a-scene1-lane-01 src blend unity verification | sed 's/\*/*lane1\//' > "$D/.h3" & one x $A/unity-copies/a-scene1-lane-01/FavelaURPTest Assets ProjectSettings Packages | sed 's/\*/*lane1_copy\//' > "$D/.h4" & wait
cat "$D"/.h[1-4] | LC_ALL=C sort -k2 > "$D/file_hashes_$1.txt"; rm -f "$D"/.h[1-4]; wc -l < "$D/file_hashes_$1.txt"
if [ "$1" = after ]; then LC_ALL=C comm -23 <(LC_ALL=C sort "$D/file_hashes_before.txt") <(LC_ALL=C sort "$D/file_hashes_after.txt") > "$D/.lost"; echo "changed or missing: $(wc -l < "$D/.lost")"; cut -c67- "$D/.lost"; echo "new files:"; LC_ALL=C comm -13 <(cut -c67- "$D/file_hashes_before.txt" | LC_ALL=C sort) <(cut -c67- "$D/file_hashes_after.txt" | LC_ALL=C sort); rm -f "$D/.lost"; fi
