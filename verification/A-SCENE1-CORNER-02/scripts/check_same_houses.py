# Criterion 2: the house and S5B_C02 objects of this blend against the first delivery's. blender -b --factory-startup --python check_same_houses.py -- FIRST.blend NOW.blend
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; R = []
for p in A:
    bpy.ops.wm.open_mainfile(filepath=p); d = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.name.startswith("S1_Lane"): v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); d[o.name] = (v, [tuple(q.vertices) for q in o.data.polygons], [o.data.materials[q.material_index].name for q in o.data.polygons])
    R.append(d)
a, b = R; bad = [n for n in a if n not in b or len(a[n][0]) != len(b[n][0]) or np.abs(a[n][0] - b[n][0]).max() > 0 or a[n][1:] != b[n][1:]]
print("CHK", "PASS" if not bad else "FAIL", f"{len(a)} objects of the first delivery (houses, S5B_C02, joint, wires): vertices, faces and materials different in {len(bad)} {bad}; new objects {sorted(set(b) - set(a))}")
