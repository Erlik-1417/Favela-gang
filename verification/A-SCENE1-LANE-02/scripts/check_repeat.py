# Criterion 1: two runs of a generator give the same meshes. blender -b --factory-startup --python check_repeat.py -- FIRST.blend SECOND.blend
import bpy, sys, numpy as np
A, B = sys.argv[sys.argv.index("--") + 1:]
def get(c, n, k, t="f4"): v = np.empty(len(c) * k, t); c.foreach_get(n, v); return v
def load(p):
    bpy.ops.wm.open_mainfile(filepath=p); d = {}
    for o in bpy.data.objects:
        if o.type == "MESH": m = o.data; d[o.name] = [get(m.vertices, "co", 3), get(m.loops, "vertex_index", 1, "i4"), get(m.polygons, "loop_total", 1, "i4"), get(m.polygons, "material_index", 1, "i4"), get(m.corner_normals, "vector", 3), np.array([q.name for q in m.materials]), np.array(o.matrix_world)] + [get(u.data, "uv", 2) for u in m.uv_layers] + [get(q.data, "color", 4) for q in m.color_attributes]
    return d
a, b = load(A), load(B); bad = [n for n in a if n not in b or len(a[n]) != len(b[n]) or any(not np.array_equal(p, q) for p, q in zip(a[n], b[n]))]
print("CHK", "PASS" if a and set(a) == set(b) and not bad else "FAIL", f"1 {len(a)} mesh objects, {sum(len(v[0]) // 3 for v in a.values())} points: points, faces, materials, normals, colours and map coordinates equal in both runs; different: {bad}")
