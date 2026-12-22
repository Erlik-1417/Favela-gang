#!/bin/sh
# Rebuild revision 3 only (Git Bash on Windows): mesh check, SVG, PNG.
cd "$(dirname "$0")" || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; T=$(mktemp -d)
"$B" -b --factory-startup --python-exit-code 1 --python check_r3.py > "$T/check" 2>&1 & c=$!
"$B" -b --factory-startup --python-exit-code 1 --python draw_r3.py > "$T/draw" 2>&1 || { cat "$T/draw"; exit 1; }
cd ../maps; f=S1_option_A_r3; s=$(sed -n 's/.*<svg[^>]* width="\([0-9]*\)" height="\([0-9]*\)".*/\1,\2/p' $f.svg | head -1)
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless --disable-gpu --hide-scrollbars --window-size="$s" --screenshot="$(cygpath -w "$PWD/$f.png")" "file:///$(cygpath -m "$PWD/$f.svg")" 2>/dev/null
wait $c || { cat "$T/check"; exit 1; }
grep -vE '^Blender|^\[|^$|Read blend|^Info' "$T/check" > ../check_r3_output.txt
