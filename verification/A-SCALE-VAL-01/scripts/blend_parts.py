# A-SCALE-VAL-01: read-only loose-part breakdown (world AABB per connected component) of selected objects. Never saves.
#   blender -b <r2.blend> --python-exit-code 1 --python blend_parts.py -- <out.json> <obj1,obj2,...>
import bpy, bmesh, json, sys
a = sys.argv[sys.argv.index("--") + 1:]
out, names = a[0], a[1].split(",")
dg = bpy.context.evaluated_depsgraph_get()
res = {}
for n in names:
    ob = bpy.data.objects.get(n)
    if ob is None or ob.type != "MESH":
        res[n] = "missing"; continue
    ev = ob.evaluated_get(dg); me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(ev.matrix_world); bm.verts.ensure_lookup_table()
    seen = set(); parts = []
    for v in bm.verts:
        if v.index in seen: continue
        stack = [v]; seen.add(v.index); comp = []
        while stack:
            c = stack.pop(); comp.append(c.co.copy())
            for e in c.link_edges:
                o = e.other_vert(c)
                if o.index not in seen: seen.add(o.index); stack.append(o)
        mn = [round(min(p[i] for p in comp), 4) for i in range(3)]
        mx = [round(max(p[i] for p in comp), 4) for i in range(3)]
        parts.append({"min": mn, "max": mx, "nv": len(comp)})
    parts.sort(key=lambda p: (p["min"][2], p["min"][0], p["min"][1]))
    res[n] = parts; bm.free(); ev.to_mesh_clear()
json.dump(res, open(out, "w"), indent=0)
print("PARTS_DONE", {k: (len(v) if isinstance(v, list) else v) for k, v in res.items()})
