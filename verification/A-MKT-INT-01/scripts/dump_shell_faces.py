# A-MKT-INT-01: read-only per-face dump of BLD_M1_Mercadinho_Shell (material, normal, world bounds). Never saves.
#   blender -b <blend> --factory-startup --python-exit-code 1 --python dump_shell_faces.py -- <out.json>
import bpy, json, sys
out = sys.argv[sys.argv.index("--") + 1:][0]
ob = bpy.data.objects["BLD_M1_Mercadinho_Shell"]; me = ob.data; mw = ob.matrix_world
rows = []
for p in me.polygons:
    co = [mw @ me.vertices[i].co for i in p.vertices]
    rows.append({"i": p.index, "mat": me.materials[p.material_index].name, "n": [round(v, 3) for v in (mw.to_3x3() @ p.normal).normalized()],
                 "min": [round(min(c[k] for c in co), 4) for k in range(3)], "max": [round(max(c[k] for c in co), 4) for k in range(3)],
                 "verts": list(p.vertices), "uv": [[round(v, 4) for v in me.uv_layers.active.data[li].uv] for li in p.loop_indices] if me.uv_layers.active else None})
json.dump({"uv_layers": [u.name for u in me.uv_layers], "faces": rows, "attrs": [a.name for a in me.attributes]}, open(out, "w"), indent=0)
print("FACES_DONE", len(rows))
