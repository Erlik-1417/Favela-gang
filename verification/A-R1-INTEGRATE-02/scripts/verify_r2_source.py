"""A-R1-INTEGRATE-02: verify IntegratedR2 against IntegratedR1 (Blender 5.3, background, read-only).
Signature/compare functions reused from A-R1-INTEGRATE-01/scripts/verify_integrated_source.py.
Checks: locality (only Concrete_Gray + Brick_Red vertex positions, exactly the logged 36 + 72 vertices; C1 Mercadinho and HF SW/MID columns
bit-identical), materials/images, closure of edited islands, coplanar pairs in the rear/NW/NE planes (raw and exposed after occlusion),
brick cap seating against the rear-wall inner face, and BVH clearances / new overlaps against cable, passage, grates, openings and doors.
    blender -b --factory-startup --python-exit-code 1 --python verify_r2_source.py -- --r1 <r1.blend> --r2 <r2.blend> --log <edit_log.json> --out <json>
"""
import hashlib, json, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
P = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("r1", "r2", "log", "out")}
md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest()
h = lambda o: hashlib.md5(repr(o).encode()).hexdigest()
r6 = lambda v: [round(c, 6) for c in v]
PRE = "BLD_Residential_001_"
COL, BRK, MKT = PRE + "Concrete_Gray", PRE + "Brick_Red", "BLD_M1_Mercadinho_Shell"
ELOG = json.loads(P["log"].read_text(encoding="utf-8"))
res = {"r1": {"file": P["r1"].name, "md5": md5(P["r1"])}, "r2": {"file": P["r2"].name, "md5": md5(P["r2"])}}
assert res["r1"]["md5"] == "7fd203177b768b722ae0deb12b85c304"
EDIT_ISL = {COL: [67, 66], BRK: [26, 29, 30, 35, 37, 38]}
TARGETS = ["PROP_Electrical_Cable_Black", "PROP_Passage_Concrete_Gray", "PROP_Passage_Plastic_White", PRE + "Rust_Metal", PRE + "Window_Sash",
           PRE + "Glass_Dark", PRE + "Wood_Weathered", PRE + "Door_Front", PRE + "Door_East", PRE + "Gate_Balcony", PRE + "Galvanized_Steel",
           PRE + "Int_Liner", PRE + "Int_Walls", PRE + "Int_Stair", PRE + "Plaster_Old_White", PRE + "Paint_Turquoise", PRE + "Decals", MKT]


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


def islands_of(me):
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
    open_edges = {}
    for e in bm.edges:
        if len(e.link_faces) != 2: open_edges.setdefault(isl_of[e.verts[0].index], []).append(e.index)
    bm.free()
    return isl_of, islands, open_edges


def geom(oname, faces=None):
    """world-space verts, triangles (+ face centres and edge midpoints as extra sample points) of an object or a face subset"""
    o = bpy.data.objects[oname]; mw = o.matrix_world; me = o.data
    ws = [mw @ v.co for v in me.vertices]
    polys = [p for p in me.polygons if faces is None or p.index in faces]
    used = sorted({j for p in polys for j in p.vertices}); remap = {j: k for k, j in enumerate(used)}
    V = [ws[j] for j in used]
    T = [[remap[j] for j in p.vertices] for p in polys]
    S = list(V) + [sum((ws[j] for j in p.vertices), Vector()) / len(p.vertices) for p in polys]
    for p in polys:
        n = len(p.vertices)
        S += [(ws[p.vertices[k]] + ws[p.vertices[(k + 1) % n]]) / 2 for k in range(n)]
    return V, T, S


def edited_parts():
    parts = {}
    for oname, isls in EDIT_ISL.items():
        me = bpy.data.objects[oname].data
        isl_of, islands, open_edges = islands_of(me)
        for i in isls:
            fs = {p.index for p in me.polygons if isl_of[p.vertices[0]] == i}
            parts[f"{oname[len(PRE):]}#{i}"] = geom(oname, fs) + (len(open_edges.get(i, [])), len(fs), len(islands[i]))
    return parts


def island_boxes(oname):
    o = bpy.data.objects[oname]; mw = o.matrix_world; ws = [mw @ v.co for v in o.data.vertices]
    _, islands, _ = islands_of(o.data)
    return [([min(ws[j][k] for j in isl) for k in range(3)], [max(ws[j][k] for j in isl) for k in range(3)]) for isl in islands]


def vol_overlaps(V, boxes):
    a = [min(v[k] for v in V) for k in range(3)]; b = [max(v[k] for v in V) for k in range(3)]
    return sorted(i for i, (lo, hi) in enumerate(boxes) if all(min(b[k], hi[k]) - max(a[k], lo[k]) > 1e-4 for k in range(3)))


def clearances(parts):
    out = {}
    tg = {t: geom(t) for t in TARGETS if t in bpy.data.objects}
    tbox = {t: island_boxes(t) for t in tg}
    tb = {t: BVHTree.FromPolygons(g[0], g[1]) for t, g in tg.items()}
    for pn, (V, T, S, *_ ) in parts.items():
        pb = BVHTree.FromPolygons(V, T)
        lo = [min(v[k] for v in V) - 0.5 for k in range(3)]; hi = [max(v[k] for v in V) + 0.5 for k in range(3)]
        out[pn] = {}
        for t, (tv, tt, ts) in tg.items():
            near = [s for s in ts if all(lo[k] <= s[k] <= hi[k] for k in range(3))]
            if not near and not any(all(lo[k] <= v[k] <= hi[k] for k in range(3)) for v in tv): continue
            d1 = min((pb.find_nearest(s)[3] for s in near), default=9e9)
            d2 = min((tb[t].find_nearest(s)[3] or 9e9 for s in S), default=9e9)
            out[pn][t] = {"min_distance_m": round(min(d1, d2), 6), "overlap_tri_pairs": len(pb.overlap(tb[t])),
                             "volumetric_island_overlaps": vol_overlaps(V, tbox[t])}
    return out


S1 = snapshot(P["r1"])
parts_r1 = edited_parts(); clr_r1 = clearances(parts_r1)
S2 = snapshot(P["r2"])  # R2 stays open
parts_r2 = edited_parts(); clr_r2 = clearances(parts_r2)
c = compare(S1, S2)
res["compare_r2_vs_r1"] = c
ch = c["objects_changed"]
exp_v = {o: sorted(v["vertex"] for v in ELOG["objects"][o]["moved_vertices"]) for o in (COL, BRK)}
hf_cols = [(24.0, 17.6, 5.5, 24.22, 17.82, 8.3), (22.6, 17.6, 5.5, 22.82, 17.82, 8.3)]
col_r1 = S1[0][COL]["verts"]; col_r2 = S2[0][COL]["verts"]
in_hf = [i for i, v in enumerate(col_r1) if any(b[0] - 0.006 <= v[0] + 22.0 <= b[3] + 0.006 and b[1] - 0.006 <= v[1] + 14.0 <= b[4] + 0.006 and b[2] - 0.006 <= v[2] + 2.4 <= b[5] + 0.006 for b in hf_cols)]
res["checks"] = {
    "only_two_objects_changed": sorted(ch) == sorted([COL, BRK]),
    "no_field_changes": all(not ch[n].get("fields") and not ch[n].get("missing") for n in ch),
    "no_normals_changed": all(ch[n].get("normals_changed_gt_1e-5", 0) == 0 for n in ch),
    "concrete_gray_delta_equals_36_logged": ch.get(COL, {}).get("vertices_changed") == exp_v[COL] and len(exp_v[COL]) == 36,
    "brick_red_delta_equals_72_logged": ch.get(BRK, {}).get("vertices_changed") == exp_v[BRK] and len(exp_v[BRK]) == 72,
    "materials_unchanged": not c["materials_changed"],
    "images_unchanged_and_resolved": not c["images_file_changed"] and not c["images_unresolved_b"],
    "mercadinho_bit_identical": S1[0][MKT] == S2[0][MKT],
    "hf_sw_mid_columns_bit_identical": len(in_hf) >= 48 and all(col_r1[i] == col_r2[i] for i in in_hf),
    "object_count_208": len(S1[0]) == len(S2[0]) == 208,
}
res["hf_column_vertex_count_checked"] = len(in_hf)

# closure
res["edited_islands"] = {pn: {"open_edges": p[3], "faces": p[4], "verts": p[5]} for pn, p in parts_r2.items()}
res["checks"]["edited_islands_closed"] = all(p[3] == 0 and p[4] == 26 and p[5] == 24 for p in parts_r2.values())

# ---------------- coplanar pairs (raw + exposed) in rear/corner planes, Z 2.4-8.3
PL = [("Y+ 25.0", 1, 25.0, +1, None), ("X- 22.6", 0, 22.6, -1, 24.78), ("X+ 30.0", 0, 30.0, +1, 24.78),
      ("Y+ 25.005", 1, 25.005, +1, None), ("X- 22.595", 0, 22.595, -1, 24.78), ("X+ 30.005", 0, 30.005, +1, 24.78), ("Y+ 24.78", 1, 24.78, +1, None)]
faces = []
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(PRE): continue
    mw = o.matrix_world; me = o.data; ws = [mw @ v.co for v in me.vertices]; R = mw.to_3x3()
    for p in me.polygons:
        n = (R @ p.normal).normalized(); pc = [ws[j] for j in p.vertices]
        a = [min(q[k] for q in pc) for k in range(3)]; b = [max(q[k] for q in pc) for k in range(3)]
        if b[2] <= 2.4 + 1e-4 or a[2] >= 8.3 - 1e-4: continue
        for tag, ax, val, sg, ymin in PL:
            if tag == "Y+ 24.78" and o.name[len(PRE):].startswith("Int_"): continue
            if n[ax] * sg > 0.999 and all(abs(q[ax] - val) < 1e-4 for q in pc) and (ymin is None or b[1] > ymin + 1e-4):
                faces.append({"plane": tag, "ax": ax, "sg": sg, "val": val, "obj": o.name[len(PRE):], "poly": p.index, "mat": o.material_slots[p.material_index].material.name, "lo": a, "hi": b})
# candidate occluders: any outward-facing face of the house within 2 cm in front of the plane
occl = []
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(PRE): continue
    mw = o.matrix_world; me = o.data; ws = [mw @ v.co for v in me.vertices]; R = mw.to_3x3()
    for p in me.polygons:
        n = (R @ p.normal).normalized()
        for ax in (0, 1):
            for sg in (-1, 1):
                if n[ax] * sg > 0.999:
                    pc = [ws[j] for j in p.vertices]
                    occl.append((ax, sg, sum(q[ax] for q in pc) / len(pc), [min(q[k] for q in pc) for k in range(3)], [max(q[k] for q in pc) for k in range(3)], o.name[len(PRE):], p.index))
pairs = []
for i in range(len(faces)):
    for j in range(i + 1, len(faces)):
        f, g = faces[i], faces[j]
        if f["plane"] != g["plane"] or (f["obj"] == g["obj"] and f["mat"] == g["mat"]): continue
        u = 1 - f["ax"]
        u0, u1 = max(f["lo"][u], g["lo"][u]), min(f["hi"][u], g["hi"][u]); z0, z1 = max(f["lo"][2], g["lo"][2]), min(f["hi"][2], g["hi"][2])
        if u1 - u0 <= 1e-4 or z1 - z0 <= 1e-4: continue
        front = [x for x in occl if x[0] == f["ax"] and x[1] == f["sg"] and 1e-4 < (x[2] - f["val"]) * f["sg"] <= 0.02]
        N = 20; exposed = 0
        for a in range(N):
            for b in range(N):
                pu = u0 + (a + 0.5) / N * (u1 - u0); pz = z0 + (b + 0.5) / N * (z1 - z0)
                if not any(x[3][u] - 1e-6 <= pu <= x[4][u] + 1e-6 and x[3][2] - 1e-6 <= pz <= x[4][2] + 1e-6 for x in front): exposed += 1
        area = (u1 - u0) * (z1 - z0)
        occ_by = sorted({f"{x[5]}:{x[6]}" for x in front if x[3][u] <= u1 and x[4][u] >= u0 and x[3][2] <= z1 and x[4][2] >= z0})
        pairs.append({"plane": f["plane"], "a": [f["obj"], f["poly"], f["mat"]], "b": [g["obj"], g["poly"], g["mat"]], "u": r6([u0, u1]), "z": r6([z0, z1]),
                      "area_m2": round(area, 5), "exposed_fraction": exposed / N / N, "occluded_by": occ_by})
res["coplanar_pairs_r2"] = pairs
res["coplanar_summary"] = {"raw_pairs": len(pairs), "raw_pairs_involving_edited_meshes": sum(1 for p in pairs if {p["a"][0], p["b"][0]} & {"Concrete_Gray", "Brick_Red"}),
                           "exposed_pairs": sum(1 for p in pairs if p["exposed_fraction"] > 0), "max_exposed_fraction": max((p["exposed_fraction"] for p in pairs), default=0)}
res["checks"]["no_coplanar_pair_involving_edited_meshes"] = res["coplanar_summary"]["raw_pairs_involving_edited_meshes"] == 0
res["checks"]["no_exposed_coplanar_pair"] = res["coplanar_summary"]["exposed_pairs"] == 0

# ---------------- brick caps seated against the rear wall inner face (no through-gap / notch)
brk = bpy.data.objects[BRK]; col = bpy.data.objects[COL]
bw = [brk.matrix_world @ v.co for v in brk.data.vertices]; cw = [col.matrix_world @ v.co for v in col.data.vertices]
inner = [(lo, hi, i) for i, (lo, hi) in enumerate(island_boxes(COL)) if abs(lo[1] - 24.78) < 1e-4 and abs(hi[1] - 25.0) < 1e-4]  # rear-wall solid blocks
seat = []
for p in brk.data.polygons:
    if p.normal.y > 0.999 and all(abs(bw[j].y - 24.78) < 1e-4 for j in p.vertices):
        a = [min(bw[j][k] for j in p.vertices) for k in range(3)]; b = [max(bw[j][k] for j in p.vertices) for k in range(3)]
        # partial coverage by stacked rear-wall islands: sample
        N, hit = 20, 0
        for i in range(N):
            for k in range(N):
                x = a[0] + (i + .5) / N * (b[0] - a[0]); z = a[2] + (k + .5) / N * (b[2] - a[2])
                hit += any(q[0][0] - 1e-5 <= x <= q[1][0] + 1e-5 and q[0][2] - 1e-5 <= z <= q[1][2] + 1e-5 for q in inner)
        seat.append({"brick_face": p.index, "x": r6([a[0], b[0]]), "z": r6([a[2], b[2]]), "covered_fraction_by_rear_wall_solid_blocks": hit / N / N})
res["brick_cap_seating"] = seat
res["checks"]["brick_caps_6_fully_seated"] = len(seat) == 6 and all(s["covered_fraction_by_rear_wall_solid_blocks"] == 1.0 for s in seat)

# ---------------- clearances / overlaps before and after
res["clearance_r1"] = clr_r1; res["clearance_r2"] = clr_r2
# volumetric interpenetration (island AABB overlap > 0.1 mm on every axis) that exists in R2 but not R1; triangle contact counts kept as info
new_ov = {pn: {t: sorted(set(v["volumetric_island_overlaps"]) - set(clr_r1.get(pn, {}).get(t, {}).get("volumetric_island_overlaps", []))) for t, v in d.items()
               if set(v["volumetric_island_overlaps"]) - set(clr_r1.get(pn, {}).get(t, {}).get("volumetric_island_overlaps", []))} for pn, d in clr_r2.items()}
res["triangle_contact_change_info"] = {pn: {t: (clr_r1.get(pn, {}).get(t, {}).get("overlap_tri_pairs"), v["overlap_tri_pairs"]) for t, v in d.items()
                                        if v["overlap_tri_pairs"] != clr_r1.get(pn, {}).get(t, {}).get("overlap_tri_pairs")} for pn, d in clr_r2.items()}
res["new_overlaps_r2_vs_r1"] = {k: v for k, v in new_ov.items() if v}
res["checks"]["no_new_overlaps"] = not res["new_overlaps_r2_vs_r1"]
cab = "PROP_Electrical_Cable_Black"
res["cable"] = {pn: {"r1": clr_r1[pn].get(cab), "r2": clr_r2[pn].get(cab)} for pn in clr_r2 if cab in clr_r2[pn]}
ne = res["cable"].get("Concrete_Gray#66", {}).get("r2")
res["checks"]["ne_column_cable_clearance_gt_5mm_no_overlap"] = bool(ne) and ne["min_distance_m"] > 0.005 and ne["overlap_tri_pairs"] == 0
res["checks"]["all_edited_cable_clearance_positive"] = all(v["r2"]["min_distance_m"] > 0 and v["r2"]["overlap_tri_pairs"] == 0 for v in res["cable"].values())
res["r1_md5_after"] = md5(P["r1"]); res["checks"]["r1_md5_unchanged"] = res["r1_md5_after"] == res["r1"]["md5"]
res["pass"] = all(res["checks"].values())
P["out"].write_text(json.dumps(res, indent=1), encoding="utf-8")
print("R2_VERIFY", json.dumps({"pass": res["pass"], "failed": [k for k, v in res["checks"].items() if not v], "coplanar": res["coplanar_summary"],
                               "cable": {k: (v["r1"]["min_distance_m"], v["r2"]["min_distance_m"]) for k, v in res["cable"].items()}, "new_overlaps": res["new_overlaps_r2_vs_r1"]}))
