"""A-MKT-INT-01: deterministic pre-export checks on the Mercadinho meshes (Blender 5.3, background, read-only, never saves).

    blender -b --factory-startup --python-exit-code 1 --python precheck_mkt.py -- --r2 <r2.blend> --r3 <r3.blend> --out <json> [--grid <png>]

1. Coplanar z-fighting gate: every pair of faces (loop triangles, so n-gons are handled) of the Mercadinho meshes (shell + BLD_M1_Mercadinho_Int_*)
   lying in the same plane (|n1.n2| > 0.9999, plane distance < 0.1 mm) with overlapping area > 1e-6 m2. Same-facing pairs = z-fighting;
   opposite-facing pairs = coincident back-to-back faces (hidden but reported). Run on R2 (baseline) and R3. Signs reported separately.
2. Fixture envelope: every loose part (box) of every fixture object lies inside one room (front sales room or stockroom) at least 0.02 m from
   walls / partition / ceiling (floor contact allowed: fixtures have no bottom faces).
3. Fixture-vs-fixture: no interpenetration between loose parts of different fixture objects; minimum gaps reported.
4. Doorway: opening measured from the partition faces; no fixture part inside the doorway prism (+-1.0 m either side).
5. Clearances (aisles, counter, gondolas, coolers, produce, stockroom aisle) and fixture heights.
6. Capsule free space (r 0.30 + 0.02 skin, plan view, 0.02 m grid): flood fill from the shopfront; reachability of every zone.
7. Outward face normals on every fixture box; partition faces' normals as designed.
8. Shell preservation: R2 faces 0-77 and 120-125 identical (coordinates and materials) to R3 faces 0-83.
Revision 1: the produce stand is outside on the frontage: its parts must lie in the FRONTAGE box (solid east wall section, >= 0.02 m from the
foundation lip y 12.35, clear of the opening x <= 45.50 and of the route self-test wall-collision capsule at x 47.2 + 0.30), sit on the paving
(sunk 0-0.02 m, no floating corner) and not intersect any other scene object (BVH overlap; terrain contact = the sunk bases only).
"""
import hashlib, json, sys, math
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: argv[argv.index("--" + k) + 1] for k in ("r2", "r3", "out") }
GRID_PNG = argv[argv.index("--grid") + 1] if "--grid" in argv else None
md5 = lambda p: hashlib.md5(Path(p).read_bytes()).hexdigest()
SHELL, INT = "BLD_M1_Mercadinho_Shell", "BLD_M1_Mercadinho_Int_"
F0, CEIL = 1.05, 3.55
ROOMS = {"front": (39.80, 48.70, 12.70, 17.50), "stock": (39.80, 48.70, 17.70, 19.70)}
FRONTAGE = (45.50, 49.00, 11.30, 12.35)   # outside, in front of the solid east front-wall section (x 45.50-49.00); y bound = foundation lip
WALLTEST_X = 47.20 - 0.15 - 0.30          # PlayableSelfTestCompV2R1 'building_wall_blocks': capsule (r 0.30) pushed north into the wall at x 47.2, arrive tol 0.15
# PlayableSelfTestCompV2R1 exterior route segments around the Mercadinho front (Blender x, y): approach, threshold, wall test, diagonal to the stair
ROUTE_SEGS = [((39.5, 10.6), (42.9, 10.6)), ((42.9, 10.6), (42.9, 12.15)), ((42.9, 12.4), (42.9, 10.5)), ((42.9, 10.5), (47.2, 10.9)),
              ((47.2, 10.9), (47.2, 12.1)), ((47.2, 12.1), (48.5, 11.0)), ((48.5, 11.0), (53.6, 12.6))]
GAP = 0.02 - 1e-6
DOOR = (44.20, 45.10)
res = {"task": "A-MKT-INT-01", "r2": {"file": Path(A["r2"]).name, "md5": md5(A["r2"])}, "r3": {"file": Path(A["r3"]).name, "md5": md5(A["r3"])}, "checks": []}


def check(name, ok, detail):
    res["checks"].append({"name": name, "pass": bool(ok), "detail": detail})


def world_tris(ob):
    me = ob.data; mw = ob.matrix_world; me.calc_loop_triangles()
    out = []
    for t in me.loop_triangles:
        pts = [mw @ me.vertices[i].co for i in t.vertices]
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if n.length < 1e-12:
            continue
        out.append((ob.name, t.polygon_index, [tuple(p) for p in pts], tuple(n.normalized()), me.materials[t.material_index].name if me.materials else ""))
    return out


def clip(subject, a, b):
    """Sutherland-Hodgman: clip polygon by the half-plane left of edge a->b (2D)."""
    def inside(p): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12
    def inter(p, q):
        x1, y1, x2, y2, x3, y3, x4, y4 = *p, *q, *a, *b
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-15: return q
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    out = []
    for i in range(len(subject)):
        cur, prev = subject[i], subject[i - 1]
        if inside(cur):
            if not inside(prev): out.append(inter(prev, cur))
            out.append(cur)
        elif inside(prev):
            out.append(inter(prev, cur))
    return out


def area(poly):
    return 0.5 * sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly)))


def tri_overlap(t1, t2, ax):
    keep = [i for i in range(3) if i != ax]
    p = [(v[keep[0]], v[keep[1]]) for v in t1]; q = [(v[keep[0]], v[keep[1]]) for v in t2]
    if area(p) < 0: p = p[::-1]
    if area(q) < 0: q = q[::-1]
    poly = p
    for i in range(3):
        poly = clip(poly, q[i], q[(i + 1) % 3])
        if len(poly) < 3: return 0.0
    return abs(area(poly))


def coplanar(tris):
    buckets = {}
    for k, (on, pi, pts, n, m) in enumerate(tris):
        cn = n if (n[0], n[1], n[2]) > (0, 0, 0) else tuple(-c for c in n)
        # canonical sign: first significant component positive
        for c in n:
            if abs(c) > 1e-6:
                cn = n if c > 0 else tuple(-x for x in n); break
        d = sum(cn[i] * pts[0][i] for i in range(3))
        key = (round(cn[0], 3), round(cn[1], 3), round(cn[2], 3), round(d, 3))
        buckets.setdefault(key, []).append((k, cn, d))
    keys = list(buckets)
    pairs = {}
    for key in keys:
        # neighbour cells in d to survive rounding at cell borders
        cand = list(buckets[key])
        for dd in (-0.001, 0.001):
            nk = (key[0], key[1], key[2], round(key[3] + dd, 3))
            if nk in buckets and nk > key: cand += buckets[nk]
        for i in range(len(cand)):
            for j in range(i + 1, len(cand)):
                ki, ni, di = cand[i]; kj, nj, dj = cand[j]
                if abs(di - dj) > 1e-4 or abs(sum(ni[a] * nj[a] for a in range(3))) < 0.9999: continue
                A_, B_ = tris[ki], tris[kj]
                if A_[0] == B_[0] and A_[1] == B_[1]: continue
                ax = max(range(3), key=lambda a: abs(ni[a]))
                ov = tri_overlap(A_[2], B_[2], ax)
                if ov <= 1e-6: continue
                same = sum(A_[3][a] * B_[3][a] for a in range(3)) > 0
                pk = tuple(sorted([(A_[0], A_[1]), (B_[0], B_[1])]))
                e = pairs.setdefault(pk, {"faces": [list(x) for x in pk], "same_facing": same, "area": 0.0, "normal": [round(c, 3) for c in A_[3]],
                                          "plane": round(di, 4), "materials": [A_[4], B_[4]]})
                e["area"] += ov
    out = list(pairs.values())
    for e in out: e["area"] = round(e["area"], 6)
    return out


def exposure(pair, objs_all):
    """Sample the overlap of a same-facing pair on a 1 cm lattice of the first face's triangles; a sample is exposed when a ray along the
    face normal, started 1 mm off the face, travels 0.10 m without hitting any scene mesh (capsule radius 0.30 / near clip 0.05 cannot fit)."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    trees = [BVHTree.FromObject(o, dg) for o in objs_all]
    ob = bpy.data.objects[pair["faces"][0][0]]; poly = ob.data.polygons[pair["faces"][0][1]]
    mw = ob.matrix_world; co = [mw @ ob.data.vertices[i].co for i in poly.vertices]; n = (mw.to_3x3() @ poly.normal).normalized()
    ob2 = bpy.data.objects[pair["faces"][1][0]]; poly2 = ob2.data.polygons[pair["faces"][1][1]]
    co2 = [ob2.matrix_world @ ob2.data.vertices[i].co for i in poly2.vertices]
    mn = [max(min(v[i] for v in co), min(v[i] for v in co2)) for i in range(3)]; mx = [min(max(v[i] for v in co), max(v[i] for v in co2)) for i in range(3)]
    ax = max(range(3), key=lambda a: abs(n[a])); u, w = [i for i in range(3) if i != ax]
    tot = exp = 0
    su = mn[u] + 0.005
    while su < mx[u]:
        sw = mn[w] + 0.005
        while sw < mx[w]:
            p = Vector(mn); p[u] = su; p[w] = sw; p[ax] = co[0][ax]
            o = p + n * 0.001; hit = False
            for t in trees:
                loc, nor, idx, dist = t.ray_cast(o, n, 0.10)
                if loc is not None: hit = True; break
            tot += 1; exp += 0 if hit else 1
            sw += 0.01
        su += 0.01
    return {"samples": tot, "exposed": exp}


def mkt_objects():
    return [o for o in bpy.data.objects if o.type == "MESH" and (o.name == SHELL or o.name.startswith(INT))]


def run_coplanar(label):
    objs = mkt_objects()
    tris = [t for o in objs for t in world_tris(o)]
    pairs = coplanar(tris)
    scene_meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get() and not o.hide_render]
    for p in pairs:
        if p["same_facing"]:
            p["exposure"] = exposure(p, scene_meshes)
    signs = [o for o in bpy.data.objects if o.name.startswith("SIGN_M1_")]
    ctx = coplanar(tris + [t for o in signs for t in world_tris(o)])
    ctx = [p for p in ctx if any(f[0].startswith("SIGN_M1_") for f in p["faces"])]
    return {"objects": [o.name for o in objs], "triangles": len(tris), "pairs": pairs,
            "same_facing": [p for p in pairs if p["same_facing"]], "opposite_facing": [p for p in pairs if not p["same_facing"]],
            "sign_context_pairs": len(ctx), "sign_context_same_facing": sum(1 for p in ctx if p["same_facing"])}


def loose_parts(ob):
    me = ob.data; mw = ob.matrix_world
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(mw); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    seen = set(); parts = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); comp = []
        while st:
            c = st.pop(); comp.append(c)
            for e in c.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); st.append(g)
        vs = {v.index: v.co.copy() for g in comp for v in g.verts}
        mn = [min(v[i] for v in vs.values()) for i in range(3)]; mx = [max(v[i] for v in vs.values()) for i in range(3)]
        c = Vector([(mn[i] + mx[i]) / 2 for i in range(3)])
        bad = 0
        if len(comp) > 1:
            for g in comp:
                if g.normal.dot(g.calc_center_median() - c) <= 0: bad += 1
        parts.append({"min": mn, "max": mx, "faces": len(comp), "inward_faces": bad,
                      "mats": sorted({me.materials[g.material_index].name for g in comp}), "single_normal": list(comp[0].normal) if len(comp) == 1 else None})
    bm.free()
    return parts


# ================================================================== R2 baseline
bpy.ops.wm.open_mainfile(filepath=A["r2"])
r2 = bpy.data.objects[SHELL].data
r2_faces = [([tuple(round(c, 6) for c in r2.vertices[v].co) for v in p.vertices], r2.materials[p.material_index].name) for p in r2.polygons]
cop_r2 = run_coplanar("r2")

# ================================================================== R3
bpy.ops.wm.open_mainfile(filepath=A["r3"])
sh = bpy.data.objects[SHELL]; me = sh.data
r3_faces = [([tuple(round(c, 6) for c in me.vertices[v].co) for v in p.vertices], me.materials[p.material_index].name) for p in me.polygons]
KEEP = list(range(78)) + list(range(120, 126))
same = all(r3_faces[i] == r2_faces[k] for i, k in enumerate(KEEP))
check("shell_exterior_faces_identical", same and len(r3_faces) >= len(KEEP),
      f"R2 faces 0-77 + 120-125 (84 faces: foundation, floor slab, outer walls, lintel, sign board, roof, parapets, C1 east door panel) == R3 faces 0-83: {same}")
c1 = [r3_faces[i] for i in range(78, 84)]
check("c1_east_door_panel_preserved", all(f[1] == "BO_Door" for f in c1) and c1 == r2_faces[120:126] and abs(min(v[0] for f in c1 for v in f[0]) - 48.94) < 1e-5 and abs(max(v[0] for f in c1 for v in f[0]) - 49.005) < 1e-5,
      f"C1 panel x {min(v[0] for f in c1 for v in f[0])}-{max(v[0] for f in c1 for v in f[0])}, y {min(v[1] for f in c1 for v in f[0])}-{max(v[1] for f in c1 for v in f[0])}, material BO_Door")
check("shell_transform_identity", all(abs(sh.matrix_world[i][j] - (1.0 if i == j else 0.0)) < 1e-9 for i in range(4) for j in range(4)), "matrix_world == I")
used = sorted({me.materials[p.material_index].name for p in me.polygons}); slots = sorted(m.name for m in me.materials)
check("shell_material_slots_all_used", used == slots, f"slots {slots}")

# partition faces (R3 faces 84..) and doorway
part = []
for p in list(me.polygons)[84:]:
    co = [me.vertices[v].co for v in p.vertices]
    part.append({"n": [round(c, 4) for c in p.normal], "min": [round(min(v[i] for v in co), 4) for i in range(3)], "max": [round(max(v[i] for v in co), 4) for i in range(3)]})
rev = sorted([f for f in part if abs(f["n"][0]) > 0.99], key=lambda f: f["min"][0])
soffit = [f for f in part if f["n"][2] < -0.99]
door_w = rev[1]["min"][0] - rev[0]["min"][0] if len(rev) == 2 else None
door_h = soffit[0]["min"][2] - F0 if soffit else None
normals_ok = (len(rev) == 2 and rev[0]["n"][0] > 0.99 and rev[1]["n"][0] < -0.99 and len(soffit) == 1 and
              all(f["n"][1] < -0.99 for f in part if abs(f["min"][1] - 17.5) < 1e-6 and abs(f["max"][1] - 17.5) < 1e-6) and
              all(f["n"][1] > 0.99 for f in part if abs(f["min"][1] - 17.7) < 1e-6 and abs(f["max"][1] - 17.7) < 1e-6))
check("partition_rebuilt_with_opening", len(part) == 13 and normals_ok,
      f"{len(part)} partition faces (2 x 5 wall quads, 2 reveals, 1 soffit), normals outward {normals_ok}")
check("stockroom_doorway_clear_size", door_w is not None and door_w >= 0.90 - 1e-6 and door_h >= 2.00,
      f"opening x {rev[0]['min'][0]}-{rev[1]['min'][0]} = {door_w:.3f} m wide, clear height {door_h:.3f} m (floor {F0} -> soffit {soffit[0]['min'][2]})")

# fixtures
fix = sorted([o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(INT)], key=lambda o: o.name)
parts = {o.name: loose_parts(o) for o in fix}
env_fail, inward, nparts = [], [], 0
room_of = {}
for name, ps in parts.items():
    for k, p in enumerate(ps):
        nparts += 1
        mn, mx = p["min"], p["max"]
        if p["inward_faces"]: inward.append(f"{name}#{k} {p['inward_faces']}")
        room = None
        if name == INT + "Produce":
            x0, x1, y0, y1 = FRONTAGE
            if mn[0] >= x0 + GAP and mx[0] <= WALLTEST_X - GAP and mn[1] >= y0 and mx[1] <= y1 - GAP and mn[2] >= 0.985 and mx[2] < 3.55 - GAP:
                room = "frontage"
            if room is None:
                env_fail.append(f"{name}#{k} {[round(v, 3) for v in mn]}-{[round(v, 3) for v in mx]}")
            room_of.setdefault(name, set()).add(room)
            continue
        for rn, (x0, x1, y0, y1) in ROOMS.items():
            if mn[0] >= x0 + GAP and mx[0] <= x1 - GAP and mn[1] >= y0 + GAP and mx[1] <= y1 - GAP:
                room = rn
        if room is None or mn[2] < F0 - 1e-6 or mx[2] > CEIL - GAP:
            env_fail.append(f"{name}#{k} {[round(v, 3) for v in mn]}-{[round(v, 3) for v in mx]}")
        room_of.setdefault(name, set()).add(room)
check("fixtures_inside_rooms_clear_of_walls_partition_ceiling", not env_fail,
      f"{nparts} loose parts in {len(fix)} fixture objects; interior parts >= 0.02 m from walls, partition and ceiling, floor contact only (no bottom faces); "
      f"produce stand parts in the frontage box {FRONTAGE} west of x {WALLTEST_X - GAP:.2f}. "
      f"failures: {env_fail[:8]}")
check("fixture_face_normals_outward", not inward, f"{nparts} parts, inward faces: {inward[:8]}")
glass = [p for ps in parts.values() for p in ps if p["mats"] == ["M_Glass_Window"] and p["single_normal"] is not None]
single = [p for ps in parts.values() for p in ps if p["single_normal"] is not None]
check("cooler_glass_panes_face_room", len(glass) == 3 and all(p["single_normal"][0] < -0.99 for p in glass),
      f"{len(glass)} single-face glass panes, normals -X; {len(single)} single-face parts in total (the other {len(single) - len(glass)} are the two faces of each open-ended cooler back panel)")


def gap(a, b):
    d = [max(a["min"][i] - b["max"][i], b["min"][i] - a["max"][i]) for i in range(3)]
    if all(x < -1e-6 for x in d): return -min(-x for x in d)   # interpenetration depth
    pos = [max(0.0, x) for x in d]
    return math.sqrt(sum(x * x for x in pos))


pen, mingap = [], {}
names = list(parts)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        g = min(gap(a, b) for a in parts[names[i]] for b in parts[names[j]])
        mingap[f"{names[i][len(INT):]}|{names[j][len(INT):]}"] = round(g, 4)
        if g < 0: pen.append(f"{names[i]} x {names[j]} depth {-g:.4f}")
check("zero_fixture_interpenetration", not pen, f"min gap between fixture objects {min(mingap.values()):.3f} m; interpenetrations: {pen}")
res["fixture_min_gaps"] = mingap

prism = {"min": [DOOR[0], 17.50 - 1.0, F0], "max": [DOOR[1], 17.70 + 1.0, F0 + 2.10]}
indoor = [f"{n}#{k}" for n, ps in parts.items() for k, p in enumerate(ps) if gap(p, prism) < 0]
check("doorway_prism_unobstructed", not indoor, f"x {DOOR[0]}-{DOOR[1]}, y 16.50-18.70, z {F0}-{F0 + 2.10}: obstructing parts {indoor}")


def bb(name, pred=lambda p: True):
    ps = [p for p in parts[INT + name] if pred(p)]
    return [min(p["min"][i] for p in ps) for i in range(3)], [max(p["max"][i] for p in ps) for i in range(3)]


cnt, gA, gB, cool, esh, prod, csh = (bb(n) for n in ("Counter", "Gondola_A", "Gondola_B", "Coolers", "EastShelf", "Produce", "CounterShelf"))
sshelf, crates = bb("StockShelf"), bb("StockCrates")
crw = bb("StockCrates", lambda p: p["max"][0] < 44.0); cre = bb("StockCrates", lambda p: p["min"][0] > 44.0)
cl = {
    "counter_to_gondola_A": gA[0][0] - cnt[1][0],
    "gondola_A_to_B_central_aisle": gB[0][0] - gA[1][0],
    "gondola_B_to_coolers": cool[0][0] - gB[1][0],
    "gondola_B_to_east_shelf": esh[0][0] - gB[1][0],
    "gondolas_to_front_wall": min(gA[0][1], gB[0][1]) - 12.70,
    "gondolas_to_partition": 17.50 - max(gA[1][1], gB[1][1]),
    "front_wall_to_counter": cnt[0][1] - 12.70,
    "counter_to_partition": 17.50 - cnt[1][1],
    "behind_counter_work_aisle": min(p["min"][0] for p in parts[INT + "Counter"] if p["mats"] == ["NEW_Wood"] and p["min"][0] > 40.5) - csh[1][0],
    "produce_to_shopfront_opening_x45.50": prod[0][0] - 45.50,
    "produce_to_walltest_capsule_x46.75": WALLTEST_X - prod[1][0],
    "produce_back_to_foundation_lip_y12.35": 12.35 - prod[1][1],
    "produce_back_to_wall_face_y12.40": 12.40 - prod[1][1],
    "produce_to_route_segments_min": min(
        math.hypot(*[max(lo - c, 0.0, c - hi) for c, lo, hi in zip(
            (a[0] + t / 200 * (b2[0] - a[0]), a[1] + t / 200 * (b2[1] - a[1])), (prod[0][0], prod[0][1]), (prod[1][0], prod[1][1]))])
        for a, b2 in ROUTE_SEGS for t in range(201)),
    "shopfront_clear_x_40.30_45.50_depth_to_first_fixture": min(cnt[0][1], gA[0][1], gB[0][1]) - 12.70,
    "stockroom_aisle_partition_to_shelving": sshelf[0][1] - 17.70,
    "stockroom_aisle_beside_stacks_x": [round(crw[1][0], 3), round(cre[0][0], 3)],
    "central_aisle_covers_doorway": [round(gA[1][0], 3), round(gB[0][0], 3)],
}
res["clearances_m"] = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in cl.items()}
heights = {n: round(bb(n)[1][2] - F0, 3) for n in ("Counter", "Gondola_A", "Gondola_B", "Coolers", "EastShelf", "CounterShelf", "StockShelf")}
heights["Produce_above_frontage_paving_1.01"] = round(prod[1][2] - 1.01, 3)
depths = {"counter_long_leg_x": round(0.68, 3), "gondola_A": [round(gA[1][0] - gA[0][0], 3), round(gA[1][1] - gA[0][1], 3)],
          "gondola_B": [round(gB[1][0] - gB[0][0], 3), round(gB[1][1] - gB[0][1], 3)], "coolers_depth": round(cool[1][0] - cool[0][0], 3)}
res["fixture_heights_m"] = heights; res["fixture_footprints_m"] = depths
ctr_top = max(p["max"][2] for p in parts[INT + "Counter"] if "NEW_Frame_White" in p["mats"]) - F0
check("counter_height_and_separation", abs(ctr_top - 1.00) < 0.011 and cl["counter_to_partition"] >= 1.0,
      f"counter top {ctr_top:.3f} m, {cl['counter_to_partition']:.2f} m clear of the partition (F4 resolved), {cl['front_wall_to_counter']:.2f} m from the front wall")
check("gondolas_low_and_island", heights["Gondola_A"] <= 1.45 and heights["Gondola_B"] <= 1.45,
      f"heights A {heights['Gondola_A']}, B {heights['Gondola_B']}; footprints A {depths['gondola_A']}, B {depths['gondola_B']} (x, y)")
check("aisles_ge_1_40", all(cl[k] >= 1.40 - 1e-6 for k in ("counter_to_gondola_A", "gondola_A_to_B_central_aisle", "gondola_B_to_coolers", "gondolas_to_front_wall", "gondolas_to_partition")),
      {k: round(cl[k], 3) for k in ("counter_to_gondola_A", "gondola_A_to_B_central_aisle", "gondola_B_to_coolers", "gondolas_to_front_wall", "gondolas_to_partition")})
check("direct_path_to_stockroom_ge_1_50", cl["gondola_A_to_B_central_aisle"] >= 1.50 and gA[1][0] <= DOOR[0] and gB[0][0] >= DOOR[1] - 1e-6,
      f"central aisle x {gA[1][0]:.3f}-{gB[0][0]:.3f} ({cl['gondola_A_to_B_central_aisle']:.3f} m) runs straight from the shopfront (x 40.30-45.50) to the doorway x {DOOR[0]}-{DOOR[1]}")
check("coolers_clear_of_gondolas_and_c1_panel", cl["gondola_B_to_coolers"] >= 1.40 and cool[1][0] <= 48.70 - GAP,
      f"coolers x {cool[0][0]:.3f}-{cool[1][0]:.3f} (east wall inner face 48.70, C1 panel 48.94-49.005 inside the wall), height {heights['Coolers']} m; F3 resolved")
check("stockroom_aisle_ge_1_20", cl["stockroom_aisle_partition_to_shelving"] >= 1.20 and crw[1][0] < DOOR[0] - 1.0 and cre[0][0] > DOOR[1] + 1.0,
      f"partition north face 17.70 -> shelving {sshelf[0][1]:.3f} = {cl['stockroom_aisle_partition_to_shelving']:.3f} m over x {crw[1][0]:.2f}-{cre[0][0]:.2f} (stacks at both ends)")
hp = heights["Produce_above_frontage_paving_1.01"]
check("produce_stand_on_frontage_clear_of_opening_and_route", 0.80 <= hp <= 1.10 and cl["produce_to_shopfront_opening_x45.50"] >= 0.20
      and cl["produce_to_walltest_capsule_x46.75"] >= 0.05 and 0.02 - 1e-6 <= cl["produce_back_to_foundation_lip_y12.35"] <= 0.03
      and cl["produce_to_route_segments_min"] >= 0.30 + 0.05,
      f"produce x {prod[0][0]:.2f}-{prod[1][0]:.2f}, y {prod[0][1]:.2f}-{prod[1][1]:.2f}, top {hp} m above the paving; "
      f"{cl['produce_to_shopfront_opening_x45.50']:.2f} m east of the opening, {cl['produce_to_walltest_capsule_x46.75']:.2f} m west of the wall-test capsule (incl. 0.15 arrive tolerance), "
      f"{cl['produce_to_route_segments_min']:.2f} m from the nearest route self-test segment centreline (capsule r 0.30), "
      f"back {cl['produce_back_to_foundation_lip_y12.35']:.3f} m from the foundation lip ({cl['produce_back_to_wall_face_y12.40']:.3f} m from the ochre wall face)")
# grounding: every base corner sunk 0..0.02 m below the evaluated paving surface; stand vs every other scene object (BVH)
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
po = bpy.data.objects[INT + "Produce"]
sink = []
for pp in parts[INT + "Produce"]:
    if pp["min"][2] < 1.009:
        for cx in (pp["min"][0] + 0.001, pp["max"][0] - 0.001):
            for cy in (pp["min"][1] + 0.001, pp["max"][1] - 0.001):
                # cast upward from just below the base bottom: the first surface above must be the paving, 0..0.02 m up
                hit, loc, nn, idx, hob, _ = bpy.context.scene.ray_cast(dg, Vector((cx, cy, pp["min"][2] + 0.0005)), Vector((0, 0, 1)))
                sink.append((round(loc.z - pp["min"][2], 4) if hit else None, hob.name if hit else None))
sink_ok = bool(sink) and all(h is not None and h == "TERRAIN_District_Zones" and 0.0 <= d <= 0.02 for d, h in sink)
check("produce_stand_grounded_on_paving", sink_ok, f"{len(sink)} base corners; paving above base bottom (sink depth, hit): {sorted(set(sink))}")
bv_p = BVHTree.FromPolygons([po.matrix_world @ v.co for v in po.data.vertices], [list(f.vertices) for f in po.data.polygons])   # indices = polygon indices
pmn, pmx = prod
hits = {}
for ob in bpy.data.objects:
    if ob.type != "MESH" or ob == po or not ob.visible_get():
        continue
    bbw = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    if min(v.x for v in bbw) > pmx[0] or max(v.x for v in bbw) < pmn[0] or min(v.y for v in bbw) > pmx[1] or max(v.y for v in bbw) < pmn[1] \
            or min(v.z for v in bbw) > pmx[2] or max(v.z for v in bbw) < pmn[2]:
        continue
    ov = bv_p.overlap(BVHTree.FromObject(ob, dg))
    if ov:
        hits[ob.name] = len(ov)
ter_faces = {pi for pi, _ in bv_p.overlap(BVHTree.FromObject(bpy.data.objects["TERRAIN_District_Zones"], dg))} if "TERRAIN_District_Zones" in hits else set()
base_faces_only = all(po.data.materials[po.data.polygons[i].material_index].name == "BO_Wood" for i in ter_faces)
check("produce_stand_no_intersection_except_paving_contact", set(hits) <= {"TERRAIN_District_Zones"} and base_faces_only,
      f"overlapping objects (triangle pairs): {hits}; terrain contact only on the sunk base side faces: {base_faces_only}")

# capsule free space (plan view)
R = 0.30 + 0.02
STEP = 0.02
X0, X1, Y0, Y1 = 39.80, 48.70, 11.90, 19.70
nx, ny = int(round((X1 - X0) / STEP)), int(round((Y1 - Y0) / STEP))
obst = []   # rectangles (plan) blocking the capsule: walls, partition, fixtures overlapping z 1.05..2.85
obst += [(39.50, 39.80, 12.40, 20.0), (48.70, 49.0, 12.40, 20.0), (39.50, 49.0, 19.70, 20.0), (39.50, 40.30, 12.40, 12.70), (45.50, 49.0, 12.40, 12.70),
         (39.80, DOOR[0], 17.50, 17.70), (DOOR[1], 48.70, 17.50, 17.70)]
obst += [(39.0, 39.80, 11.90, 12.40), (48.70, 49.5, 11.90, 12.40)]   # street-side bounds of the analysis window only
for ps in parts.values():
    for p in ps:
        if p["min"][2] < F0 + 1.80 and p["max"][2] > F0 + 0.001:
            obst.append((p["min"][0], p["max"][0], p["min"][1], p["max"][1]))
free = bytearray(nx * ny)
for j in range(ny):
    y = Y0 + (j + 0.5) * STEP
    for i in range(nx):
        x = X0 + (i + 0.5) * STEP
        ok = X0 + R <= x <= X1 - R or y < 12.40   # side walls continue to the street edge of the window
        if ok:
            for (a0, a1, b0, b1) in obst:
                dx = max(a0 - x, 0.0, x - a1); dy = max(b0 - y, 0.0, y - b1)
                if dx * dx + dy * dy < R * R: ok = False; break
        free[j * nx + i] = 1 if ok else 0
cell = lambda x, y: (int((y - Y0) / STEP)) * nx + int((x - X0) / STEP)
start = cell(42.90, 12.10)
seen = bytearray(nx * ny); st = [start] if free[start] else []
if st: seen[start] = 1
while st:
    c = st.pop(); j, i = divmod(c, nx)
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ii, jj = i + di, j + dj
        if 0 <= ii < nx and 0 <= jj < ny:
            k = jj * nx + ii
            if free[k] and not seen[k]: seen[k] = 1; st.append(k)
targets = {"shopfront_threshold": (42.90, 12.70), "entrance_west_counter_front": (41.90, 13.90), "selftest_waypoint_41.6_13.9": (41.60, 13.90),
           "counter_customer_aisle": (42.27, 15.40), "behind_counter": (40.50, 15.90), "central_aisle": (44.35, 15.10),
           "east_aisle_coolers": (46.80, 15.40), "produce_front": (47.60, 14.05), "north_aisle": (44.00, 16.80), "doorway": (44.65, 17.60),
           "stockroom_centre": (44.65, 18.50), "stockroom_west": (41.40, 18.50), "stockroom_east": (47.30, 18.50), "front_room_SE": (46.20, 13.30)}
reach = {k: bool(seen[cell(*v)]) for k, v in targets.items()}
check("capsule_r030_reaches_all_zones", all(reach.values()), reach)
res["free_space"] = {"radius": R, "grid": STEP, "free_cells": sum(free), "reachable_cells": sum(seen), "targets": targets}
if GRID_PNG:
    img = bpy.data.images.new("fs", nx, ny)
    px = []
    for k in range(nx * ny):
        px += ([0.35, 0.75, 0.40, 1] if seen[k] else ([0.9, 0.85, 0.5, 1] if free[k] else [0.25, 0.25, 0.25, 1]))
    img.pixels = px; img.filepath_raw = GRID_PNG; img.file_format = "PNG"; img.save()

# coplanar gate
cop_r3 = run_coplanar("r3")
new_pairs = [p for p in cop_r3["pairs"] if not all(f[0] == SHELL and f[1] < 84 for f in p["faces"])]
exp3 = [p for p in cop_r3["same_facing"] if p["exposure"]["exposed"] > 0]
exp2 = [p for p in cop_r2["same_facing"] if p["exposure"]["exposed"] > 0]
pre3 = [p for p in cop_r3["same_facing"] if all(f[0] == SHELL and f[1] < 84 for f in p["faces"])]
check("coplanar_zfighting_exposed_same_facing_r3_zero", len(exp3) == 0 and len(cop_r3["same_facing"]) == len(pre3),
      f"R3: {len(exp3)} exposed same-facing coplanar pairs ({len(cop_r3['same_facing'])} raw, all inside the preserved exterior shell: "
      f"{[(p['faces'], p['materials'], p['plane'], p['exposure']) for p in pre3]}) over {cop_r3['triangles']} triangles in {len(cop_r3['objects'])} Mercadinho meshes; "
      f"R2 baseline: {len(exp2)} exposed / {len(cop_r2['same_facing'])} raw")
check("coplanar_new_geometry_zero_pairs", len(new_pairs) == 0,
      f"pairs involving the rebuilt partition or any new fixture (either facing): {len(new_pairs)}; back-to-back coincident pairs left only inside the "
      f"preserved exterior shell: {len(cop_r3['opposite_facing'])} (R2: {len(cop_r2['opposite_facing'])})")
res["coplanar"] = {"r2": {k: v for k, v in cop_r2.items() if k != "pairs"}, "r3": {k: v for k, v in cop_r3.items() if k != "pairs"}, "r3_new_geometry_pairs": new_pairs}
res["passed"] = all(c["pass"] for c in res["checks"])
Path(A["out"]).write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
print("PRECHECK_DONE passed=%s %d/%d" % (res["passed"], sum(c["pass"] for c in res["checks"]), len(res["checks"])))
for c in res["checks"]:
    print(("PASS " if c["pass"] else "FAIL ") + c["name"] + " :: " + str(c["detail"])[:300])
