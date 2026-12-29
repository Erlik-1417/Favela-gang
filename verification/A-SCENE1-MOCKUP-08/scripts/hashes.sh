#!/bin/sh
# usage: hashes.sh before|after   SHA-256 of Assets, ProjectSettings and Packages in this worktree and in the main clone (line endings differ between the two)
D="$(cd "$(dirname "$0")/../data" && pwd)"
for r in worktree:/c/Users/erlik/Desktop/archer/Favela-gang-a-scene1-mockup-08 main:/c/Users/erlik/Desktop/Favela-gang; do cd "${r#*:}/unity/FavelaURPTest" || exit 1; find Assets ProjectSettings Packages -type f -print0 | xargs -0 -n 60 -P 6 sha256sum -b | sed "s/\*/*${r%%:*}\//" | LC_ALL=C sort -k2; done > "$D/unity_hashes_$1.txt"
wc -l < "$D/unity_hashes_$1.txt"; [ "$1" = after ] && cmp "$D/unity_hashes_before.txt" "$D/unity_hashes_after.txt" && echo "PASS hashes identical"
