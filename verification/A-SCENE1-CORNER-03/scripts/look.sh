#!/bin/bash
# scene -> pictures -> checks 2 to 4. usage: look.sh OUT_DIR SECOND_CAPTURES   (run the generator first: src/build_scene1_corner_r1.py; the shader: make_shader.py)
H="$(cd "$(dirname "$0")" && pwd)"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; export OUT="$1"
bash "$H/run_unity.sh" build | grep -v "^ArgumentOut" || exit 1; bash "$H/run_unity.sh" window views 2>&1 | grep -E "S1TEST|part|FAIL|rror"; grep -E "Shader (error|warning)" "$H/../../../../unity-copies/a-scene1-corner-03/logs"/{build,window}.log | sort -u | head
"$BL" -b --factory-startup --python-exit-code 1 --python "$(cygpath -w "$H/check_pictures.py")" -- "$(cygpath -w "$2")" "$(cygpath -w "$1/captures")" 2>&1 | grep -E "^CHK|Error"
