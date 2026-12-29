#!/bin/bash
# usage: hashes.sh before|after   SHA-256 of every file under src/, blend/ and unity/FavelaURPTest in this worktree and in the main clone, 8 hashers side by side.
# "after" compares only the files that existed before; new files are listed.
D="$(cd "$(dirname "$0")/../data" && pwd)"
one() { cd "$2" || exit 1; find src blend unity/FavelaURPTest/Assets unity/FavelaURPTest/ProjectSettings unity/FavelaURPTest/Packages -type f ! -path '*/__pycache__/*' -print0 | xargs -0 -n 40 -P 4 sha256sum -b | sed "s/\*/*$1\//"; }
{ one worktree /c/Users/erlik/Desktop/archer/Favela-gang-a-scene1-corner-03 > "$D/.h1"; } & { one main /c/Users/erlik/Desktop/Favela-gang > "$D/.h2"; } & wait
cat "$D/.h1" "$D/.h2" | LC_ALL=C sort -k2 > "$D/file_hashes_$1.txt"; rm -f "$D/.h1" "$D/.h2"; wc -l < "$D/file_hashes_$1.txt"
if [ "$1" = after ]; then LC_ALL=C comm -23 <(LC_ALL=C sort "$D/file_hashes_before.txt") <(LC_ALL=C sort "$D/file_hashes_after.txt") > "$D/.lost"; echo "changed or missing: $(wc -l < "$D/.lost")"; cat "$D/.lost"; echo "new files: $(LC_ALL=C comm -13 <(cut -c67- "$D/file_hashes_before.txt" | LC_ALL=C sort) <(cut -c67- "$D/file_hashes_after.txt" | LC_ALL=C sort) | wc -l)"; rm -f "$D/.lost"; fi
# the second delivery's worktree and the assets of its Unity copy (both read only for this task)
{ cd /c/Users/erlik/Desktop/archer/Favela-gang-a-scene1-corner-02 && find src blend unity verification -type f ! -path '*/__pycache__/*' -print0 | xargs -0 -n 40 -P 4 sha256sum -b | sed 's/\*/*second\//'; cd /c/Users/erlik/Desktop/archer/unity-copies/a-scene1-corner-02/FavelaURPTest && find Assets ProjectSettings Packages -type f -print0 | xargs -0 -n 40 -P 4 sha256sum -b | sed 's/\*/*second_copy\//'; } | LC_ALL=C sort -k2 > "$D/second_hashes_$1.txt"; wc -l < "$D/second_hashes_$1.txt"
[ "$1" = after ] && { cmp "$D/second_hashes_before.txt" "$D/second_hashes_after.txt" && echo "second delivery, worktree and Unity copy: identical"; }
