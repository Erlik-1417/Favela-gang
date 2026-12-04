"""A-R1-INTEGRATE-02: create the versioned IntegratedR2 source from IntegratedR1 (Blender 5.3, background).

Adapted from A-R1-HOME-FACADE-FIX-01/scripts/make_hf_source.py (same cap + 8 mm chamfer-ring translation).
1. Opens IntegratedR1 (md5 7fd20317...), saves it unchanged as the versioned R2 file under blend/active/ (paths remapped), reopens it.
2. BLD_Residential_001_Concrete_Gray, upper-floor corner columns (closed 24-vertex / 26-face chamfered boxes, Z 5.5-8.3):
     NW island bbox X 22.60-22.82, Y 24.78-25.00: -X cap (X <= 22.608) by -5 mm, +Y cap (Y >= 24.992) by +5 mm
     NE island bbox X 29.78-30.00, Y 24.78-25.00: +X cap (X >= 29.992) by +5 mm, +Y cap (Y >= 24.992) by +5 mm
   12 vertices per cap (cap 4 + chamfer ring 8); the corner vertices take both moves, so 18 vertices per column.
3. BLD_Residential_001_Brick_Red, ground-floor side-wall islands that run through the rear corners into the Concrete_Gray rear wall:
     west X 22.60-22.82: (Y 17.6-25.0, Z 2.4-3.4), (Y 23.4-25.0, Z 3.4-4.5), (Y 17.6-25.0, Z 4.5-5.3)
     east X 29.78-30.00: (Y 17.6-25.0, Z 2.4-4.0), (Y 18.9-25.0, Z 4.0-4.5), (Y 17.6-25.0, Z 4.5-5.3)
   +Y cap and chamfer ring (Y >= 24.992, 12 vertices) translated by -0.220 m: cap 25.000 -> 24.780, flush with the rear wall inner face.
Normals, topology, material indices and UV loops must be unchanged; any count or bbox mismatch aborts before saving the edit.
    blender -b --factory-startup --python-exit-code 1 --python make_r2_source.py -- --base <integrated_r1.blend> --approved <approved.blend> --out <r2.blend> --log <json>
"""
import hashlib, json, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

R1_MD5, APPROVED_MD5 = "7fd203177b768b722ae0deb12b85c304", "dbbc540cbca4bdfcd4ea0281bcef0492"
EPS, RING = 1e-5, 0.008
# object: {name: (bbox lo, bbox hi, expected island index, [(axis, old plane, side, delta)])}   side -1: coord <= plane+RING, +1: coord >= plane-RING
EDITS = {
    "BLD_Residential_001_Concrete_Gray": {
        "NW_column": ((22.60, 24.78, 5.5), (22.82, 25.00, 8.3), 67, [(0, 22.600, -1, -0.005), (1, 25.000, +1, +0.005)]),
        "NE_column": ((29.78, 24.78, 5.5), (30.00, 25.00, 8.3), 66, [(0, 30.000, +1, +0.005), (1, 25.000, +1, +0.005)]),
    },
    "BLD_Residential_001_Brick_Red": {
        "W_2.4-3.4": ((22.60, 17.60, 2.4), (22.82, 25.00, 3.4), 26, [(1, 25.000, +1, -0.220)]),
        "W_3.4-4.5": ((22.60, 23.40, 3.4), (22.82, 25.00, 4.5), 29, [(1, 25.000, +1, -0.220)]),
        "W_4.5-5.3": ((22.60, 17.60, 4.5), (22.82, 25.00, 5.3), 30, [(1, 25.000, +1, -0.220)]),
        "E_2.4-4.0": ((29.78, 17.60, 2.4), (30.00, 25.00, 4.0), 35, [(1, 25.000, +1, -0.220)]),
        "E_4.0-4.5": ((29.78, 18.90, 4.0), (30.00, 25.00, 4.5), 37, [(1, 25.000, +1, -0.220)]),
        "E_4.5-5.3": ((29.78, 17.60, 4.5), (30.00, 25.00, 5.3), 38, [(1, 25.000, +1, -0.220)]),
    },
}
EXPECTED = {"BLD_Residential_001_Concrete_Gray": 36, "BLD_Residential_001_Brick_Red": 72}
argv = sys.argv[sys.argv.index("--") + 1:]
base, appr, out, logp = (Path(argv[argv.index(k) + 1]).resolve() for k in ("--base", "--approved", "--out", "--log"))
md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest()
r6 = lambda v: [round(c, 6) for c in v]
assert md5(base) == R1_MD5, "IntegratedR1 checksum mismatch"
assert md5(appr) == APPROVED_MD5, "approved checksum mismatch"
assert not out.exists(), f"refusing to overwrite {out}"
log = {"task": "A-R1-INTEGRATE-02", "base": base.name, "base_md5_before": R1_MD5, "approved_md5_before": APPROVED_MD5, "out": out.name}

bpy.ops.wm.open_mainfile(filepath=str(base))
bpy.ops.wm.save_as_mainfile(filepath=str(out), copy=False, relative_remap=True)
log["copy_md5_pre_edit"] = md5(out)
bpy.ops.wm.open_mainfile(filepath=str(out))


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
    bm.free()
    return isl_of, islands


inbox = lambda c, lo, hi: all(lo[k] - EPS <= c[k] <= hi[k] + EPS for k in range(3))
log["objects"] = {}
for oname, cols in EDITS.items():
    o = bpy.data.objects[oname]; mw = o.matrix_world; me = o.data
    assert all(abs(mw[r][c] - (1.0 if r == c else 0.0)) < 1e-9 for r in range(3) for c in range(3)), "rotation/scale not identity"
    assert me.users == 1 and not o.modifiers, "shared mesh or modifiers present"
    W = lambda v: mw @ v.co
    isl_of, islands = islands_of(me)
    poly_before = {p.index: (p.normal.copy(), list(p.vertices), p.material_index) for p in me.polygons}
    uv_before = hashlib.md5(repr([tuple(l.uv) for u in me.uv_layers for l in u.data]).encode()).hexdigest()
    moves, per_isl = {}, {}
    for name, (lo, hi, exp_isl, planes) in cols.items():
        cand = [i for i, isl in enumerate(islands) if all(inbox(W(me.vertices[j]), lo, hi) for j in isl)]
        assert len(cand) == 1, (oname, name, cand)
        isl = islands[cand[0]]
        assert cand[0] == exp_isl, (oname, name, "island index", cand[0], exp_isl)
        assert len(isl) == 24, (name, len(isl))
        cs = [W(me.vertices[j]) for j in isl]
        assert all(abs(min(c[k] for c in cs) - lo[k]) < EPS and abs(max(c[k] for c in cs) - hi[k]) < EPS for k in range(3)), name
        nfaces = sorted({p.index for p in me.polygons if set(p.vertices) <= set(isl)})
        assert len(nfaces) == 26, (name, len(nfaces))
        per = {}
        for axis, plane, side, d in planes:
            sel = [j for j in isl if (W(me.vertices[j])[axis] <= plane + RING + EPS if side < 0 else W(me.vertices[j])[axis] >= plane - RING - EPS)]
            assert len(sel) == 12, (name, axis, len(sel))
            per["XYZ"[axis] + ("-" if side < 0 else "+")] = {"old_plane": plane, "new_plane": round(plane + d, 6), "delta": d, "vertices": sorted(sel)}
            for j in sel:
                moves.setdefault(j, Vector((0, 0, 0)))[axis] += d
        per_isl[name] = {"island": cand[0], "faces": nfaces, "moves": per, "moved": len({j for p in per.values() for j in p["vertices"]})}
    # disconnected duplicates at moved positions (reported; abort if inside an edited island bbox)
    edited = {v["island"] for v in per_isl.values()}
    pos = {j: W(me.vertices[j]) for j in moves}
    dups = []
    for v in me.vertices:
        if isl_of[v.index] in edited: continue
        w = W(v)
        for j, p in pos.items():
            if (w - p).length < EPS: dups.append({"vertex": v.index, "island": isl_of[v.index], "pos": r6(w), "coincides_with": j})
    for d in dups:
        cs = [W(me.vertices[j]) for j in islands[d["island"]]]
        for name, (lo, hi, _, _) in cols.items():
            assert not all(inbox(c, lo, hi) for c in cs), f"disconnected duplicate island inside {name}"
    moved = []
    for j, dv in sorted(moves.items()):
        b = W(me.vertices[j]).copy(); me.vertices[j].co += dv
        moved.append({"vertex": j, "before": r6(b), "after": r6(W(me.vertices[j]))})
    me.update()
    ndev = {p.index: (p.normal - poly_before[p.index][0]).length for p in me.polygons}
    n_changed = [i for i, d in ndev.items() if d > 1e-5]
    t_changed = [p.index for p in me.polygons if (list(p.vertices), p.material_index) != tuple(poly_before[p.index][1:])]
    uv_after = hashlib.md5(repr([tuple(l.uv) for u in me.uv_layers for l in u.data]).encode()).hexdigest()
    assert len(moved) == EXPECTED[oname], (oname, len(moved))
    assert not n_changed and not t_changed and uv_after == uv_before, (n_changed, t_changed)
    log["objects"][oname] = {"islands": per_isl, "moved_count": len(moved), "moved_vertices": moved, "coincident_vertices_outside_left_unchanged": dups,
                             "normal_max_deviation": max(ndev.values()), "normals_changed_gt_1e-5": n_changed, "topology_or_material_changed": t_changed,
                             "uv_hash_before": uv_before, "uv_hash_after": uv_after}

bpy.ops.wm.save_mainfile(filepath=str(out))
log["out_md5"] = md5(out)
log["base_md5_after"] = md5(base); log["approved_md5_after"] = md5(appr)
assert log["base_md5_after"] == R1_MD5 and log["approved_md5_after"] == APPROVED_MD5
imgs = [(i.name, i.filepath, Path(bpy.path.abspath(i.filepath)).is_file()) for i in bpy.data.images if i.source == "FILE"]
log["images"] = {"count": len(imgs), "unresolved": [i for i in imgs if not i[2]]}
logp.parent.mkdir(parents=True, exist_ok=True)
logp.write_text(json.dumps(log, indent=1), encoding="utf-8")
print("R2_SOURCE_DONE", json.dumps({k: v["moved_count"] for k, v in log["objects"].items()}), log["out_md5"], "unresolved", len(log["images"]["unresolved"]),
      "dups", {k: len(v["coincident_vertices_outside_left_unchanged"]) for k, v in log["objects"].items()})
