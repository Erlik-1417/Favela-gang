#!/bin/sh
# Rebuild the plans (Git Bash on Windows): checks, SVG, then PNG through headless Chrome.
cd "$(dirname "$0")" || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
T=$(mktemp -d)
for o in A B C; do "$B" -b --factory-startup --python-exit-code 1 --python check.py -- $o > "$T/$o" 2>&1 & p="$p $!"; done   # C = option A, revision 2
"$B" -b --factory-startup --python-exit-code 1 --python draw.py > "$T/draw" 2>&1 & p="$p $!"
for i in $p; do wait "$i" || { cat "$T"/*; exit 1; }; done
cat "$T/A" "$T/B" "$T/C" | grep -v Blender > ../check_output.txt
cd ../maps
for f in *.svg; do
  s=$(sed -n 's/.*<svg[^>]* width="\([0-9]*\)" height="\([0-9]*\)".*/\1,\2/p' "$f" | head -1)
  "/c/Program Files/Google/Chrome/Application/chrome.exe" --headless --disable-gpu --hide-scrollbars --window-size="$s" --screenshot="$(cygpath -w "$PWD/${f%.svg}.png")" "file:///$(cygpath -m "$PWD/$f")" 2>/dev/null
done
ls -la
