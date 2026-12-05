# A-MKT-INT-01: read-only inventory of Mercadinho-related objects (name, collection, parent, materials, world AABB, verts, loose parts).
#   blender -b <blend> --factory-startup --python-exit-code 1 --python inventory_mkt.py -- <out.json>
import bpy, bmesh, json, sys
out = sys.argv[sys.argv.index("--") + 1:][0]
dg = bpy.context.evaluated_depsgraph_get()
X0, X1, Y0, Y1 = 39.0, 50.0, 10.0, 21.0   # generous search box around the Mercadinho (block coords)
def parts(ob):
    ev = ob.evaluated_get(dg); me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(ev.matrix_world); bm.verts.ensure_lookup_table()
    seen = set(); res = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); comp = []
        while st:
            c = st.pop(); comp.append(c.co.copy())
            for e in c.link_edges:
                o = e.other_vert(c)
                if o.index not in seen: seen.add(o.index); st.append(o)
        res.append({"min": [round(min(p[i] for p in comp), 4) for i in range(3)], "max": [round(max(p[i] for p in comp), 4) for i in range(3)], "nv": len(comp)})
    nv, nf = len(bm.verts), len(bm.faces); bm.free(); ev.to_mesh_clear()
    return res, nv, nf
rows = []
for ob in bpy.data.objects:
    if ob.type not in ("MESH", "FONT", "CURVE"): continue
    from mathutils import Vector
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    mn = [min(p[i] for p in pts) for i in range(3)]; mx = [max(p[i] for p in pts) for i in range(3)]
    named = "MKT" in ob.name or "Mercad" in ob.name or "M1_" in ob.name
    inside = mn[0] >= X0 and mx[0] <= X1 and mn[1] >= Y0 and mx[1] <= Y1
    if not (named or inside): continue
    r = {"name": ob.name, "type": ob.type, "colls": [c.name for c in ob.users_collection], "parent": ob.parent.name if ob.parent else None,
         "hide_render": ob.hide_render, "visible": ob.visible_get(), "mats": [m.name if m else None for m in getattr(ob.data, "materials", [])],
         "min": [round(v, 4) for v in mn], "max": [round(v, 4) for v in mx], "data_users": ob.data.users if ob.data else 0,
         "mods": [m.type for m in ob.modifiers], "loc": [round(v, 4) for v in ob.matrix_world.translation]}
    if ob.type == "MESH":
        p, nv, nf = parts(ob); r.update(nverts=nv, nfaces=nf, nparts=len(p), parts=p if len(p) <= 60 else p[:60])
    rows.append(r)
cols = {}
def walk(c, d):
    cols[c.name] = {"depth": d, "children": [x.name for x in c.children], "nobj": len(c.objects)}
    for x in c.children: walk(x, d + 1)
walk(bpy.context.scene.collection, 0)
json.dump({"objects": rows, "collections": cols, "unit": bpy.context.scene.unit_settings.scale_length}, open(out, "w"), indent=1)
print("INV_DONE", len(rows), [r["name"] for r in rows])
