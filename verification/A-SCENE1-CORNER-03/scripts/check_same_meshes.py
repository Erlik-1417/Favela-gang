# Criterion 1: every mesh object of this blend against the second delivery's. blender -b --factory-startup --python check_same_meshes.py -- SECOND.blend NOW.blend
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; R = []
def get(c, n, k, t="f4"): v = np.empty(len(c) * k, t); c.foreach_get(n, v); return v.tobytes()
for p in A:
    bpy.ops.wm.open_mainfile(filepath=p); d = {}
    for o in bpy.data.objects:
        if o.type == "MESH": m = o.data; d[o.name] = (get(m.vertices, "co", 3), get(m.loops, "vertex_index", 1, "i4"), get(m.polygons, "loop_total", 1, "i4"), get(m.polygons, "material_index", 1, "i4"), get(m.corner_normals, "vector", 3), [get(u.data, "uv", 2) for u in m.uv_layers], [q.name for q in m.materials], tuple(map(tuple, o.matrix_world)), len(m.polygons))
    R.append(d)
a, b = R; bad = sorted(n for n in set(a) | set(b) if a.get(n) != b.get(n)); other = [n for n in bad if not n.endswith("_Cracks")]
print("CHK", "PASS" if not other else "FAIL", f"{len(a)} mesh objects before, {len(b)} now; vertices, faces, normals, UVs, materials and position different in: {bad}; triangles of the crack strips {sum(2 * q[8] for n, q in a.items() if n.endswith('_Cracks'))} before, {sum(2 * q[8] for n, q in b.items() if n.endswith('_Cracks'))} now")
