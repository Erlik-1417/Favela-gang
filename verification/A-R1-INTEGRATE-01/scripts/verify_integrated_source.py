"""A-R1-INTEGRATE-01: prove the combined source is the exact union of the C1 and HF edits (Blender 5.3, background, read-only).

Signatures of every object (type, parent, world matrix, visibility, slots, modifiers, data name, vertex coordinates at full float32
precision, polygon vertex/material/smooth, UV loops, polygon normals), every material node tree and every image (resolved file md5) are
taken from the approved source (R1), C1, HF and the combined file. Required:
  combined vs C1 : only BLD_Residential_001_Concrete_Gray differs (vertex positions only)
  combined vs HF : only BLD_M1_Mercadinho_Shell differs (vertex positions only)
  combined vs R1 : only those two meshes differ; Mercadinho = the 12 C1 vertices (X 49.000 -> 49.005), Concrete_Gray = the 30 HF vertices
  Mercadinho mesh bit-identical to C1, Concrete_Gray bit-identical to HF; materials identical; textures resolve to identical files.
Geometry on the combined file: Mercadinho panel planes, perimeter continuity and front-plane exclusivity (as verify_c1_source.py);
column planes, outside-corner chamfer, closure, coplanar exposure and downpipe clearance (as verify_hf_source.py).
    blender --background --factory-startup --python-exit-code 1 --python verify_integrated_source.py -- \
        --approved <r1.blend> --c1 <c1.blend> --hf <hf.blend> --int <combined.blend> --out <json>
"""
import hashlib, json, sys
from pathlib import Path
import bpy, bmesh
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
P = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("approved", "c1", "hf", "int", "out")}
md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest()
h = lambda o: hashlib.md5(repr(o).encode()).hexdigest()
MKT, COL, PIPE = "BLD_M1_Mercadinho_Shell", "BLD_Residential_001_Concrete_Gray", "BLD_Residential_001_Galvanized_Steel"
TOL = 1e-5
res = {k: {"file": P[k].name, "md5": md5(P[k])} for k in ("approved", "c1", "hf", "int")}


def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    objs = {}
    for o in bpy.data.objects:
        d = {"type": o.type, "parent": o.parent.name if o.parent else None, "matrix": h([v for r in o.matrix_world for v in r]),
             "hide": (o.hide_render, o.hide_viewport), "slots": [s.material.name if s.material else None for s in o.material_slots],
             "modifiers": [(m.type, m.name) for m in o.modifiers], "data": o.data.name if o.data is not None else None}
        if o.type == "MESH":
            me = o.data
            d["verts"] = [tuple(v.co) for v in me.vertices]
            d["polys"] = h([(tuple(p.vertices), p.material_index, p.use_smooth) for p in me.polygons])
            d["uv"] = h([[tuple(l.uv) for l in u.data] for u in me.uv_layers])
            d["normals"] = [tuple(p.normal) for p in me.polygons]
        objs[o.name] = d
    mats = {}
    for m in bpy.data.materials:
        if m.node_tree is None: mats[m.name] = repr(tuple(m.diffuse_color)); continue
        sig = [(n.name, n.bl_idname, getattr(getattr(n, "image", None), "name", None),
                [(s.identifier, repr(getattr(s, "default_value", None))[:80]) for s in n.inputs]) for n in sorted(m.node_tree.nodes, key=lambda n: n.name)]
        sig.append(sorted((l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier) for l in m.node_tree.links))
        mats[m.name] = h(sig)
    imgs = {}
    for i in bpy.data.images:
        if i.source != "FILE": continue
        f = Path(bpy.path.abspath(i.filepath))
        imgs[i.name] = {"filepath": i.filepath, "exists": f.is_file(), "file_md5": md5(f) if f.is_file() else None}
    return objs, mats, imgs


def compare(A, B):
    (oa, ma, ia), (ob, mb, ib) = A, B
    ch = {}
    for n in sorted(set(oa) | set(ob)):
        a, b = oa.get(n), ob.get(n)
        if a is None or b is None: ch[n] = {"missing": "a" if a is None else "b"}; continue
        fields = [k for k in a if k not in ("verts", "normals") and a[k] != b.get(k)]
        vd = []
        if "verts" in a:
            if len(a["verts"]) != len(b["verts"]): fields.append("vertex_count")
            else: vd = [i for i in range(len(a["verts"])) if a["verts"][i] != b["verts"][i]]
        nd = 0
        if "normals" in a and len(a["normals"]) == len(b["normals"]):
            nd = sum(1 for x, y in zip(a["normals"], b["normals"]) if max(abs(x[k] - y[k]) for k in range(3)) > 1e-5)
        if fields or vd or nd: ch[n] = {"fields": fields, "vertices_changed": vd, "normals_changed_gt_1e-5": nd}
    return {"objects_changed": ch,
            "materials_changed": sorted(k for k in set(ma) | set(mb) if ma.get(k) != mb.get(k)),
            "images_file_changed": sorted(k for k in set(ia) | set(ib) if (ia.get(k) or {}).get("file_md5") != (ib.get(k) or {}).get("file_md5")),
            "images_unresolved_b": sorted(k for k, v in ib.items() if not v["exists"])}


S = {k: snapshot(P[k]) for k in ("approved", "c1", "hf")}
S["int"] = snapshot(P["int"])   # combined file stays open for the geometry checks
cmp_ = {"int_vs_c1": compare(S["c1"], S["int"]), "int_vs_hf": compare(S["hf"], S["int"]), "int_vs_r1": compare(S["approved"], S["int"]),
        "c1_vs_r1": compare(S["approved"], S["c1"]), "hf_vs_r1": compare(S["approved"], S["hf"])}
res["comparisons"] = cmp_
clean = lambda c: not c["materials_changed"] and not c["images_file_changed"] and not c["images_unresolved_b"]
only = lambda c, names: sorted(c["objects_changed"]) == sorted(names) and all(not c["objects_changed"][n].get("fields") and not c["objects_changed"][n].get("missing")
                                                                            and not c["objects_changed"][n]["normals_changed_gt_1e-5"] for n in names)
oi = S["int"][0]
res["checks"] = {
    "int_vs_c1_only_concrete_gray": only(cmp_["int_vs_c1"], [COL]) and clean(cmp_["int_vs_c1"]),
    "int_vs_hf_only_mercadinho": only(cmp_["int_vs_hf"], [MKT]) and clean(cmp_["int_vs_hf"]),
    "int_vs_r1_only_two_meshes": only(cmp_["int_vs_r1"], [MKT, COL]) and clean(cmp_["int_vs_r1"]),
    "mercadinho_bit_identical_to_c1": oi[MKT] == S["c1"][0][MKT],
    "concrete_gray_bit_identical_to_hf": oi[COL] == S["hf"][0][COL],
    "mercadinho_delta_is_c1_delta": cmp_["int_vs_r1"]["objects_changed"].get(MKT, {}).get("vertices_changed") == cmp_["c1_vs_r1"]["objects_changed"][MKT]["vertices_changed"]
                                    and len(cmp_["c1_vs_r1"]["objects_changed"][MKT]["vertices_changed"]) == 12,
    "concrete_gray_delta_is_hf_delta": cmp_["int_vs_r1"]["objects_changed"].get(COL, {}).get("vertices_changed") == cmp_["hf_vs_r1"]["objects_changed"][COL]["vertices_changed"]
                                       and len(cmp_["hf_vs_r1"]["objects_changed"][COL]["vertices_changed"]) == 30,
}
res["object_counts"] = {k: len(S[k][0]) for k in S}

# ---------------- Mercadinho panel (combined file; transform identity as in C1)
o = bpy.data.objects[MKT]; me = o.data
assert all(abs(o.matrix_world[r][c] - (1.0 if r == c else 0.0)) < 1e-9 for r in range(4) for c in range(4))
slot = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name == "BO_Door"][0]
wslot = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name == "BO_Wall_ochre"][0]
V = lambda i: me.vertices[i].co
panel = [p for p in me.polygons if p.material_index == slot and all(14.19 <= V(v).y <= 15.11 and 1.04 <= V(v).z <= 3.16 and 48.93 <= V(v).x <= 49.01 for v in p.vertices)]
front = [p for p in panel if p.normal.x > 0.999][0]; rear = [p for p in panel if p.normal.x < -0.999][0]
sides = [p for p in panel if abs(p.normal.x) < 1e-6]
wall = [p for p in me.polygons if p.material_index == wslot and p.normal.x > 0.999 and all(abs(V(v).x - 49.0) < TOL for v in p.vertices)
        and min(V(v).y for v in p.vertices) < 14.2 and max(V(v).y for v in p.vertices) > 15.1]
perim = []
for k in range(4):
    a, b = front.vertices[k], front.vertices[(k + 1) % 4]; pa, pb = V(a), V(b); m = []
    for s in sides:
        outer = [v for v in s.vertices if abs(V(v).x - 49.005) < TOL]
        if len(outer) == 2:
            d = min(max((V(outer[0]) - pa).length, (V(outer[1]) - pb).length), max((V(outer[0]) - pb).length, (V(outer[1]) - pa).length))
            if d < 1e-3: m.append({"side_face": s.index, "max_endpoint_distance_m": d})
    perim.append({"front_edge": [a, b], "matches": m})
plane_faces = [p.index for p in me.polygons if p.index != front.index and abs(p.normal.x) > 0.999 and all(abs(V(v).x - 49.005) < 1e-4 for v in p.vertices)]
res["panel"] = {"faces": {"front": front.index, "rear": rear.index, "sides": [s.index for s in sides], "wall": [w.index for w in wall]},
                "front_x": sorted({round(V(v).x, 6) for v in front.vertices}), "wall_x": sorted({round(V(v).x, 6) for w in wall for v in w.vertices}),
                "rear_x": sorted({round(V(v).x, 6) for v in rear.vertices}),
                "front_bounds_yz": [[round(min(V(v)[k] for v in front.vertices), 6), round(max(V(v)[k] for v in front.vertices), 6)] for k in (1, 2)],
                "perimeter": perim, "other_faces_in_front_plane": plane_faces}
pn = res["panel"]
res["checks"]["panel_planes"] = (len(wall) == 1 and all(abs(x - 49.005) < TOL for x in pn["front_x"]) and all(abs(x - 49.0) < TOL for x in pn["wall_x"])
                                 and all(abs(x - 48.94) < TOL for x in pn["rear_x"]))
res["checks"]["panel_perimeter_continuous"] = all(len(e["matches"]) == 1 and e["matches"][0]["max_endpoint_distance_m"] < TOL for e in perim) and not plane_faces

# ---------------- columns (combined file)
o = bpy.data.objects[COL]; me = o.data; mw = o.matrix_world; R = mw.to_3x3()
W = lambda i: mw @ me.vertices[i].co
inb = lambda c, lo, hi: all(lo[k] - TOL <= c[k] <= hi[k] + TOL for k in range(3))
cols = {"MID": ((24.00, 17.595, 5.5), (24.22, 17.82, 8.3)), "SW": ((22.595, 17.595, 5.5), (22.82, 17.82, 8.3))}
res["columns"] = {}
for name, (lo, hi) in cols.items():
    faces = [p for p in me.polygons if all(inb(W(v), lo, hi) for v in p.vertices)]
    eu = {}
    for p in faces:
        for e in p.edge_keys: eu.setdefault(e, []).append(p.index)
    planes = {}
    for p in faces:
        n = (R @ p.normal).normalized()
        for ax, lab in ((0, "-X"), (1, "-Y")):
            if n[ax] < -0.999: planes[lab] = sorted({round(W(v)[ax], 6) for v in p.vertices})
    entry = {"faces": len(faces), "open_edges": sum(1 for u in eu.values() if len(u) != 2), "planes": planes}
    if name == "SW":
        ch = [p for p in faces if abs((R @ p.normal).normalized().x + 0.7071) < 1e-3 and abs((R @ p.normal).normalized().y + 0.7071) < 1e-3]
        entry["outside_corner_chamfer"] = [sorted([round(W(v).x, 6), round(W(v).y, 6)] for v in p.vertices) for p in ch]
    res["columns"][name] = entry
c = res["columns"]
res["checks"]["column_planes"] = (c["MID"]["planes"].get("-Y") and abs(c["MID"]["planes"]["-Y"][0] - 17.595) < TOL and len(c["MID"]["planes"]["-Y"]) == 1
                                  and abs(c["SW"]["planes"]["-X"][0] - 22.595) < TOL and len(c["SW"]["planes"]["-X"]) == 1
                                  and abs(c["SW"]["planes"]["-Y"][0] - 17.595) < TOL and len(c["SW"]["planes"]["-Y"]) == 1)
res["checks"]["columns_closed"] = c["MID"]["faces"] == 26 and c["SW"]["faces"] == 26 and c["MID"]["open_edges"] == 0 and c["SW"]["open_edges"] == 0

hits = []
for ob in bpy.data.objects:
    if ob.type != "MESH" or not ob.name.startswith("BLD_Residential_001_"): continue
    m2 = ob.matrix_world; R2 = m2.to_3x3()
    for p in ob.data.polygons:
        n = (R2 @ p.normal).normalized(); cs = [m2 @ ob.data.vertices[v].co for v in p.vertices]
        for lab, ax, cc, span in (("MID -Y", 1, 17.595, (24.0, 24.22)), ("SW -Y", 1, 17.595, (22.595, 22.82)), ("SW -X", 0, 22.595, (17.595, 17.82))):
            if ob.name == COL and abs(cc - cs[0][ax]) < 1e-6: continue
            if abs(n[ax]) < 0.999 or any(abs(x[ax] - cc) > 5e-4 for x in cs): continue
            oa = 1 - ax; lo2, hi2 = min(x[oa] for x in cs), max(x[oa] for x in cs)
            if min(hi2, span[1]) - max(lo2, span[0]) > 1e-5 and min(max(x.z for x in cs), 8.3) - max(min(x.z for x in cs), 5.5) > 1e-5:
                hits.append({"cap": lab, "object": ob.name, "poly": p.index})
res["coplanar_exposed_columns"] = hits
res["checks"]["columns_no_coplanar_exposure"] = not hits


def part(ob, sel):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not sel([v.co for v in f.verts])], context="FACES"); return bm


inbx = lambda cs, lo, hi: all(lo[k] <= x[k] <= hi[k] for x in cs for k in range(3))
pipe = part(bpy.data.objects[PIPE], lambda cs: inbx(cs, (22.60, 17.48, 2.3), (22.72, 17.60, 8.6)))
colb = part(o, lambda cs: inbx(cs, (22.58, 17.58, 5.49), (22.83, 17.83, 8.31)))
tp, tc = BVHTree.FromBMesh(pipe), BVHTree.FromBMesh(colb)
best = 1e9
for src, tree in ((colb, tp), (pipe, tc)):
    pts = [v.co.copy() for v in src.verts]
    for e in src.edges:
        a, b = e.verts[0].co, e.verts[1].co; n = max(1, int((b - a).length / 0.001))
        pts += [a.lerp(b, i / n) for i in range(1, n)]
    for p in pts:
        hit = tree.find_nearest(p)
        if hit[0] is not None: best = min(best, hit[3])
res["downpipe_clearance_m"] = round(best, 6)
res["downpipe_overlap"] = tc.overlap(tp) != []
res["checks"]["downpipe_clearance_positive"] = best > 0 and not res["downpipe_overlap"]
res["pass"] = all(bool(v) for v in res["checks"].values())
res["inputs_md5_after"] = {k: md5(P[k]) for k in ("approved", "c1", "hf")}
P["out"].write_text(json.dumps(res, indent=1), encoding="utf-8")
print("INT_VERIFY", json.dumps({"pass": res["pass"], "checks": res["checks"], "clearance": res["downpipe_clearance_m"], "panel": {k: pn[k] for k in ("front_x", "wall_x", "rear_x")},
                                "columns": {k: v["planes"] for k, v in c.items()}, "counts": res["object_counts"]}))
