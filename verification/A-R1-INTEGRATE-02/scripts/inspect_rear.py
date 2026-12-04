"""A-R1-INTEGRATE-02: read-only inspection of the player home's rear facade and NW/NE corners in IntegratedR1 (Blender 5.3 background).
Lists islands (bmesh flood fill in vertex-index order, as in make_hf_source.py) of every BLD_Residential_001_* mesh touching
Y >= 24.7, and every axis-aligned face lying in the planes Y=25.0 (+Y), X=22.6 (-X, Y>=24.78), X=30.0 (+X, Y>=24.78), Z 2.4-8.3,
then reports cross-object overlapping coplanar pairs with overlap area. Also bboxes of nearby props.
    blender -b --factory-startup --python-exit-code 1 --python inspect_rear.py -- --src <blend> --out <json>
"""
import json, sys, hashlib
from pathlib import Path
import bpy, bmesh
argv = sys.argv[sys.argv.index("--") + 1:]
src = Path(argv[argv.index("--src") + 1]); outp = Path(argv[argv.index("--out") + 1])
bpy.ops.wm.open_mainfile(filepath=str(src))
r = lambda x: round(x, 4)
res = {"src": src.name, "md5": hashlib.md5(src.read_bytes()).hexdigest(), "objects": {}, "faces": [], "props": {}}
PL = [("Y+", 1, 25.0, +1), ("X-", 0, 22.6, -1), ("X+", 0, 30.0, +1)]
for o in bpy.data.objects:
    if o.type != "MESH": continue
    mw = o.matrix_world
    ws = [mw @ v.co for v in o.data.vertices]
    if not ws: continue
    lo = [min(w[k] for w in ws) for k in range(3)]; hi = [max(w[k] for w in ws) for k in range(3)]
    if not o.name.startswith("BLD_Residential_001_"):
        if hi[0] > 21 and lo[0] < 32 and hi[1] > 24 and lo[1] < 27 and hi[2] > 2:
            res["props"][o.name] = {"bbox": [[r(c) for c in lo], [r(c) for c in hi]], "nverts": len(ws)}
        continue
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    isl_of, islands = {}, []
    for v in bm.verts:
        if v.index in isl_of: continue
        st, cur = [v], []; isl_of[v.index] = len(islands)
        while st:
            x = st.pop(); cur.append(x.index)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in isl_of: isl_of[y.index] = len(islands); st.append(y)
        islands.append(cur)
    bm.free()
    isl_faces = {}
    for p in me.polygons: isl_faces.setdefault(isl_of[p.vertices[0]], []).append(p.index)
    rear = []
    for i, isl in enumerate(islands):
        cs = [ws[j] for j in isl]
        a = [min(c[k] for c in cs) for k in range(3)]; b = [max(c[k] for c in cs) for k in range(3)]
        if b[1] >= 24.7 and b[2] > 2.3:
            rear.append({"island": i, "nv": len(isl), "nf": len(isl_faces.get(i, [])), "bbox": [[r(c) for c in a], [r(c) for c in b]]})
    res["objects"][o.name] = {"nverts": len(ws), "npolys": len(me.polygons), "nislands": len(islands), "loc": [r(c) for c in mw.translation],
                              "slots": [s.material.name if s.material else None for s in o.material_slots], "rear_islands": rear}
    for p in me.polygons:
        n = (mw.to_3x3() @ p.normal).normalized()
        pc = [ws[j] for j in p.vertices]
        for tag, ax, val, sg in PL:
            if n[ax] * sg > 0.999 and all(abs(c[ax] - val) < 1e-4 for c in pc):
                a = [min(c[k] for c in pc) for k in range(3)]; b = [max(c[k] for c in pc) for k in range(3)]
                if b[2] <= 2.4 - 1e-4 or a[2] >= 8.3 + 1e-4: continue
                if ax == 0 and b[1] <= 24.78 - 1e-4: continue
                res["faces"].append({"plane": tag, "obj": o.name, "poly": p.index, "island": isl_of[p.vertices[0]], "mat": o.material_slots[p.material_index].material.name,
                                     "lo": [r(c) for c in a], "hi": [r(c) for c in b], "area": r(p.area)})
pairs = []
F = res["faces"]
for i in range(len(F)):
    for j in range(i + 1, len(F)):
        f, g = F[i], F[j]
        if f["plane"] != g["plane"] or (f["obj"] == g["obj"] and f["mat"] == g["mat"]): continue
        ax = 0 if f["plane"].startswith("Y") else 1
        du = min(f["hi"][ax], g["hi"][ax]) - max(f["lo"][ax], g["lo"][ax]); dz = min(f["hi"][2], g["hi"][2]) - max(f["lo"][2], g["lo"][2])
        if du > 1e-4 and dz > 1e-4:
            pairs.append({"plane": f["plane"], "a": [f["obj"][20:], f["poly"], f["island"], f["mat"]], "b": [g["obj"][20:], g["poly"], g["island"], g["mat"]],
                          "overlap_u": [r(max(f["lo"][ax], g["lo"][ax])), r(min(f["hi"][ax], g["hi"][ax]))], "overlap_z": [r(max(f["lo"][2], g["lo"][2])), r(min(f["hi"][2], g["hi"][2]))], "area": r(du * dz)})
res["coplanar_pairs"] = pairs
outp.parent.mkdir(parents=True, exist_ok=True)
outp.write_text(json.dumps(res, indent=1), encoding="utf-8")
print("INSPECT_DONE", len(F), len(pairs))
