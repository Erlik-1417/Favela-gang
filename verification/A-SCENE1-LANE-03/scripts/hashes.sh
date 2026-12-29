#!/bin/bash
# usage: hashes.sh before|after   SHA-256 of every file under src/, blend/ and the Unity project in this worktree and in the main clone, and of the last delivery A-SCENE1-LANE-02 (worktree and Unity copy, read only).
# "after" compares only the files that existed before; new files are listed. The eight lists are made side by side.
D="$(cd "$(dirname "$0")/../data" && pwd)"; A=/c/Users/erlik/Desktop/archer; W="$(mktemp -d)"
one() { cd "$2" || exit 1; o="$1"; p="$3"; shift 3; find "$@" -type f ! -path '*/__pycache__/*' -print0 | xargs -0 -n 60 -P 3 sha256sum -b | sed "s/\*/*$p\//" > "$W/$o"; }
S="src blend docs tools CLAUDE.md AGENTS.md unity/FavelaURPTest/ProjectSettings unity/FavelaURPTest/Packages"; U=unity/FavelaURPTest/Assets; M=/c/Users/erlik/Desktop/Favela-gang
one 1 $A/Favela-gang-a-scene1-lane-03 worktree $S & one 2 $A/Favela-gang-a-scene1-lane-03 worktree $U & one 3 $M main $S & one 4 $M main $U &
one 5 $A/Favela-gang-a-scene1-lane-02 lane2 src blend verification/A-SCENE1-* & one 6 $A/Favela-gang-a-scene1-lane-02 lane2 unity & one 7 $A/unity-copies/a-scene1-lane-02/FavelaURPTest lane2_copy Assets & one 8 $A/unity-copies/a-scene1-lane-02/FavelaURPTest lane2_copy ProjectSettings Packages & wait
cat "$W"/[1-8] | LC_ALL=C sort -k2 > "$D/file_hashes_$1.txt"; wc -l < "$D/file_hashes_$1.txt"
if [ "$1" = after ]; then LC_ALL=C comm -23 <(LC_ALL=C sort "$D/file_hashes_before.txt") <(LC_ALL=C sort "$D/file_hashes_after.txt") > "$W/lost"; echo "changed or missing: $(wc -l < "$W/lost")"; cut -c67- "$W/lost"; echo "new files:"; LC_ALL=C comm -13 <(cut -c67- "$D/file_hashes_before.txt" | LC_ALL=C sort) <(cut -c67- "$D/file_hashes_after.txt" | LC_ALL=C sort); fi; echo "$SECONDS s"
