"""A-STAGEA-B1-01: deterministic pre-export gate for IntegratedR5 StageA-5A (Blender 5.3, background, read-only, never saves).
Pattern: verification/A-CL08-PILOT-01/phase4b/scripts/precheck_r4.py (G1-G6) + the CL08 yard-door lesson, extended to Batch 5A internals.

    blender -b --factory-startup --python-exit-code 1 --python precheck_r5.py -- \
        --r4 blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend \
        --r5 blend/active/favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend --log verification/A-STAGEA-B1-01/data/r5_source_log.json \
        --out verification/A-STAGEA-B1-01/data/precheck_r5.json

G1 coplanar z-fighting (per cluster: 5A meshes + every R4 triangle within the cluster bounds + 1 m): pairs lying in one plane
   (|n1.n2| > 0.9999, < 0.1 mm) with overlap > 1e-6 m2 and at least one 5A face; same-facing = z-fighting (gate 0).
G2a overlaps with R4: world BVH triangle overlap of every 5A mesh against every nearby R4 mesh except the terrain (gate 0 pairs; contact
   counts as overlap, as in CL08).
G2b street corridors: no 5A vertex below 2.30 m headroom inside a street corridor; closures (gates, quintal wall) >= 0.20 m from every street.
G2c internal 5A overlaps: BVH pairs between different 5A groups (unit, annex, closure) tested for real interpenetration (both triangles cross
   each other's plane by > 1 mm). Contact is not penetration. Allowed joints only: party seams of the 3 attached pairs (every crossing point
   within 0.06 m of the shared party line: plinth outsets, parapet caps) and the B02 annex on its host wall (within 0.05 m of the host
   line). Any other penetration fails.
G2d door steps (CL08 lesson): the step faces of every 5A entrance (front and yard) against every other mesh, 5A or R4 (own walls, openings,
   details, gates, walls, annexes; terrain excluded): 0 penetrations; the D05 yard steps lie in the yard, >= 0.30 m from the quintal wall's
   inner face and from the CL08 D03 annex walls.
G3 grounding: precheck_r4 G3 on the 5A Structure / Walls meshes (0 floating base corners).
G4 parity: every R4 object identical in R5 (favela_res.site.obj_sig); materials equal; new collections only NEW_STAGEA_5A / S5A_*;
   5A materials are existing NEW_* only and none of Concrete_Old / Paving / Fibrocement / Cable / Sign_Text.
G5 key views: both Plot Plan R2 key views (Plaza -> landmark, Rua do Alto -> landmark), A-STAGEA-PLAN-01 method (5 eyes x 3 target columns
   x 37 heights, scene ray cast, haze preview hidden): R5 visible rays == R5 with NEW_STAGEA_5A hidden (= R4), 0 rays blocked by 5A.
G6 the protected layout pickle is unchanged.
"""
import hashlib, json, math, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402
L = SL.install(REPO)
from favela_res.site import obj_sig  # noqa: E402
from favela_res.core import OPEN  # noqa: E402
from favela_res.data import stagea_5a as DATA  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("r4", "r5", "log", "out")}
R4_MD5 = "c916c48ba289f34cda3e5239be49b1bb"
assert hashlib.md5(A["r4"].read_bytes()).hexdigest() == R4_MD5
R5_MD5 = hashlib.md5(A["r5"].read_bytes()).hexdigest()
LOG = json.loads(A["log"].read_text(encoding="utf-8"))
RES = {"task": "A-STAGEA-B1-01", "r4": {"file": A["r4"].name, "md5": R4_MD5}, "r5": {"file": A["r5"].name, "md5": R5_MD5}, "checks": {}}
FAIL = []
AVOID = {"NEW_Concrete_Old", "NEW_Paving", "NEW_Fibrocement", "NEW_Cable", "NEW_Sign_Text"}


def check(name, ok, detail):
    RES["checks"][name] = dict(pass_=bool(ok), **detail)
    if not ok:
        FAIL.append(name)
    print("CHECK", name, "PASS" if ok else "FAIL", json.dumps(detail, default=str)[:600])


# ------------------------------------------------------------------ G4 parity (R4 signatures first)
bpy.ops.wm.open_mainfile(filepath=str(A["r4"]))
sig4 = {o.name: obj_sig(o) for o in bpy.data.objects}
types4 = {o.name: o.type for o in bpy.data.objects}
mats4 = sorted(m.name for m in bpy.data.materials)
coll4 = sorted(c.name for c in bpy.data.collections)
bpy.ops.wm.open_mainfile(filepath=str(A["r5"]))
sc = bpy.context.scene
P = DATA.PREFIX
new = [o for o in bpy.data.objects if o.name.startswith(P)]
new_mesh = [o for o in new if o.type == "MESH"]
missing = sorted(n for n in sig4 if n not in bpy.data.objects)
changed = sorted(n for n in sig4 if n in bpy.data.objects and obj_sig(bpy.data.objects[n]) != sig4[n])
extra = sorted(o.name for o in bpy.data.objects if o.name not in sig4 and not o.name.startswith(P))
mats5 = sorted(m.name for m in bpy.data.materials)
new_colls = sorted(set(c.name for c in bpy.data.collections) - set(coll4))
used = sorted({s.material.name for o in new_mesh for s in o.material_slots if s.material})
check("G4_r4_parity", not missing and not changed and not extra and mats4 == mats5 and all(c == DATA.COLLECTION or c.startswith(P) for c in new_colls)
      and all(m.startswith("NEW_") for m in used) and not (set(used) & AVOID),
      dict(r4_objects=len(sig4), r4_mesh_objects=sum(1 for t in types4.values() if t == "MESH"), r4_unchanged=len(sig4) - len(missing) - len(changed),
           missing=missing, changed=changed, extra_non_5a=extra, materials_equal=mats4 == mats5, materials_total=len(mats5),
           new_objects=len(new), new_meshes=len(new_mesh), new_collections=len(new_colls), materials_used_by_5a=used,
           avoided_materials_used=sorted(set(used) & AVOID)))

dg = bpy.context.evaluated_depsgraph_get()


def world_mesh(ob):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ob.matrix_world
    V = [mw @ v.co for v in me.vertices]
    F = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return V, F


def bounds(V):
    a = np.array([tuple(v) for v in V])
    return a.min(0), a.max(0)


NV = {o.name: world_mesh(o) for o in new_mesh}
NB = {n: bounds(V) for n, (V, F) in NV.items()}
GROUP = {}                                      # object -> group id (unit / annex / closure)
for gid, g in LOG["groups"].items():
    for n in g["objects"]:
        GROUP[n] = gid
assert set(GROUP) == set(NV), "log groups and 5A meshes differ"
SKIP = ("FX_Haze", "FIG_")
near = {}
for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVE") or o.name.startswith(P) or o.name.startswith(SKIP):
        continue
    V, F = world_mesh(o)
    if not V:
        continue
    a, b = bounds(V)
    if any(np.all(b >= lo - 1.0) and np.all(a <= hi + 1.0) for lo, hi in NB.values()):
        near[o.name] = (V, F)
RES["context_objects"] = sorted(near)

# ------------------------------------------------------------------ G1 coplanar (MKT method), per cluster
src = (REPO / "verification" / "A-MKT-INT-01" / "scripts" / "precheck_mkt.py").read_text(encoding="utf-8")
NS = {"bpy": bpy, "Vector": Vector}
for fn in ("clip", "area", "tri_overlap", "coplanar"):
    i = src.index(f"\ndef {fn}(")
    j = src.index("\ndef ", i + 5)
    exec(compile(src[i:j], "precheck_mkt.py:" + fn, "exec"), NS)


def tris_of(name):
    out = []
    ob = bpy.data.objects[name]
    me = ob.data
    me.calc_loop_triangles()
    mw = ob.matrix_world
    for t in me.loop_triangles:
        pts = [mw @ me.vertices[i].co for i in t.vertices]
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if n.length < 1e-12:
            continue
        out.append((name, t.polygon_index, [tuple(p) for p in pts], tuple(n.normalized()),
                    me.materials[t.material_index].name if me.materials else ""))
    return out


def cluster_of(gid):
    for cl, ids in DATA.CLUSTERS.items():
        if any(gid == i or gid.startswith(i + "_") for i in ids):
            return cl
    return {"Gap_B03_S2_Gate": "CL03", "Gap_B03_S2_RearWall": "CL03", "Wedge_D05_CL08_Infill": "CL10", "Quintal_D05_Wall": "CL10"}[gid]


ctx_tris_cache = {n: tris_of(n) for n in near if bpy.data.objects[n].type == "MESH"}
g1 = {}
same_all, pairs_all = [], []
for cl in DATA.CLUSTERS:
    names = [n for n in NV if cluster_of(GROUP[n]) == cl]
    lo = np.min([NB[n][0] for n in names], 0) - 1.0
    hi = np.max([NB[n][1] for n in names], 0) + 1.0
    tris = [t for n in names for t in tris_of(n)]
    ctx = []
    for n, ts in ctx_tris_cache.items():
        for t in ts:
            p = np.array(t[2])
            if np.all(p.max(0) >= lo) and np.all(p.min(0) <= hi):
                ctx.append(t)
    pairs = [p for p in NS["coplanar"](tris + ctx) if any(f[0].startswith(P) for f in p["faces"])]
    same = [p for p in pairs if p["same_facing"]]
    same_all += same
    pairs_all += pairs
    g1[cl] = dict(triangles_5a=len(tris), context_triangles=len(ctx), pairs=len(pairs), same_facing=len(same))
check("G1_coplanar_zfight", len(same_all) == 0, dict(per_cluster=g1, same_facing_list=same_all[:20], opposite_facing=len(pairs_all) - len(same_all),
                                                     opposite_facing_by_object=sorted({tuple(sorted(f[0] for f in p["faces"])) for p in pairs_all if not p["same_facing"]})[:60]))

# ------------------------------------------------------------------ G2a overlaps with R4
TREES = {n: BVHTree.FromPolygons(V, F) for n, (V, F) in list(NV.items()) + list(near.items())}
ov, terrain_contacts = [], []
for n in NV:
    for m in near:
        lo, hi = NB[n]
        a, b = bounds(near[m][0])
        if not (np.all(b >= lo - 0.01) and np.all(a <= hi + 0.01)):
            continue
        hits = TREES[n].overlap(TREES[m])
        if hits:
            (terrain_contacts if m.startswith("TERRAIN_") else ov).append(dict(s5a=n, r4=m, tri_pairs=len(hits)))
check("G2a_no_overlap_with_r4", len(ov) == 0, dict(overlaps=ov, terrain_contacts=len(terrain_contacts),
                                                    r4_checked=len([m for m in near if not m.startswith("TERRAIN_")])))

# ------------------------------------------------------------------ G2b street corridors
SEG = []
for st in L.STREETS:
    pts = np.array(st.pts)
    hw = np.array([st.hw(c) for c in st.cum[:-1]])
    SEG.append((st.id, pts[:-1], pts[1:], hw))


def street_sd(xy):
    best = np.full(len(xy), 99.0)
    who = np.array([""] * len(xy), dtype=object)
    for sid, a, b, hw in SEG:
        ab = b - a
        L2 = np.maximum((ab ** 2).sum(1), 1e-12)
        t = np.clip(((xy[:, None, :] - a[None]) * ab[None]).sum(2) / L2[None], 0, 1)
        d = np.linalg.norm(xy[:, None, :] - (a[None] + t[..., None] * ab[None]), axis=2) - hw[None]
        m = d.min(1)
        upd = m < best
        best[upd] = m[upd]
        who[upd] = sid
    return best, who


street_rows, bad = {}, []
for n, (V, F) in NV.items():
    a = np.array([tuple(v) for v in V])
    sd, who = street_sd(a[:, :2])
    gz = np.array([L.ground_z(x, y) for x, y in a[:, :2]])
    low = (sd < 0) & (a[:, 2] - gz < 2.30)
    street_rows[n] = dict(min_sd=round(float(sd.min()), 3), street=str(who[sd.argmin()]), inside=int((sd < 0).sum()), inside_below_2p3=int(low.sum()))
    if low.any():
        bad.append(dict(object=n, n=int(low.sum()), street=sorted(set(who[low])), sample=a[low][:3].round(3).tolist(), sd_min=round(float(sd[low].min()), 3)))
closure_min = {g: min(street_rows[n]["min_sd"] for n in LOG["groups"][g]["objects"]) for g in LOG["groups"] if LOG["groups"][g]["kind"] == "closure"}
check("G2b_street_corridors", not bad and min(closure_min.values()) >= 0.20, dict(violations=bad, closure_min_clear=closure_min, per_object=street_rows))

# ------------------------------------------------------------------ G2c internal 5A interpenetration
TOL = 0.001


def crossing_pts(ta, tb):
    """points where the edges of ta cross plane(tb) and the edges of tb cross plane(ta); None when the pair only touches"""
    def plane(t):
        n = (t[1] - t[0]).cross(t[2] - t[0])
        if n.length < 1e-12:
            return None
        n.normalize()
        return n, n.dot(t[0])
    pa, pb = plane(ta), plane(tb)
    if pa is None or pb is None:
        return None
    da = [pb[0].dot(v) - pb[1] for v in ta]
    db = [pa[0].dot(v) - pa[1] for v in tb]
    if not (min(da) < -TOL and max(da) > TOL and min(db) < -TOL and max(db) > TOL):
        return None
    def inside(p, t, n):                         # p on plane(t): inside t, shrunk by TOL (edge contact is not penetration)
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            e = b - a
            if e.length < 1e-12:
                return False
            if n.cross(e).normalized().dot(p - a) < TOL:
                return False
        return True
    out = []
    for t, d, o, po in ((ta, da, tb, pb), (tb, db, ta, pa)):
        for i in range(3):
            j = (i + 1) % 3
            if (d[i] < 0) != (d[j] < 0) and abs(d[i] - d[j]) > 1e-12:
                p = t[i].lerp(t[j], d[i] / (d[i] - d[j]))
                n = po[0] if (o[1] - o[0]).cross(o[2] - o[0]).dot(po[0]) > 0 else -po[0]
                if inside(p, o, n):
                    out.append(p)
    return out or None


def seg_dist(p, a, b):
    ab = (b[0] - a[0], b[1] - a[1])
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / (ab[0] ** 2 + ab[1] ** 2)))
    return math.hypot(p[0] - a[0] - t * ab[0], p[1] - a[1] - t * ab[1])


def party_line(a, b):
    """shared wall line of party partners a (party right) and b (party left): a's right edge (x = W), extended along its direction to
    cover b's left edge (x = 0) too, so the deeper partner's party wall beyond the shallower one's back corner counts as the seam"""
    pa, pb = DATA.P[a]["bld"], DATA.P[b]["bld"]
    p0, p1 = pa[1], pa[2]
    d = (p1[0] - p0[0], p1[1] - p0[1])
    L2 = d[0] ** 2 + d[1] ** 2
    ts = [((q[0] - p0[0]) * d[0] + (q[1] - p0[1]) * d[1]) / L2 for q in (pa[1], pa[2], pb[0], pb[3])]
    return tuple(p0[i] + min(ts) * d[i] for i in range(2)), tuple(p0[i] + max(ts) * d[i] for i in range(2))


JOINTS = {}
for a, b in DATA.PARTY_PAIRS:
    JOINTS[frozenset((a, b))] = ("party_seam", party_line(a, b), 0.06)
for an in DATA.ANNEXES:
    poly = an["poly"]
    JOINTS[frozenset((an["id"], an["host"]))] = ("annex_host", (poly[an["host_edge"]], poly[(an["host_edge"] + 1) % 4]), 0.05)


def tri(V, f):
    return [V[i] for i in f]


def penetrations(n, m):
    Vn, Fn = NV[n] if n in NV else near[n]
    Vm, Fm = NV[m] if m in NV else near[m]
    out = []
    for i, j in TREES[n].overlap(TREES[m]):
        ta, tb = tri(Vn, Fn[i]), tri(Vm, Fm[j])
        # polygons may be quads / ngons: fan-triangulate both
        for a_ in range(1, len(ta) - 1):
            for b_ in range(1, len(tb) - 1):
                cp = crossing_pts([ta[0], ta[a_], ta[a_ + 1]], [tb[0], tb[b_], tb[b_ + 1]])
                if cp:
                    out.append(cp)
    return out


internal, allowed = [], {}
names = sorted(NV)
for ii, n in enumerate(names):
    for m in names[ii + 1:]:
        if GROUP[n] == GROUP[m]:
            continue
        (a1, b1), (a2, b2) = NB[n], NB[m]
        if not (np.all(b1 >= a2 - 0.01) and np.all(a1 <= b2 + 0.01)):
            continue
        pen = penetrations(n, m)
        if not pen:
            continue
        j = JOINTS.get(frozenset((GROUP[n], GROUP[m])))
        pts = [p for cp in pen for p in cp]
        if j and all(seg_dist((p.x, p.y), *j[1]) <= j[2] for p in pts):
            k = f"{j[0]}:{'/'.join(sorted((GROUP[n], GROUP[m])))}"
            e = allowed.setdefault(k, dict(pairs=0, objects=set(), max_dist_from_line=0.0))
            e["pairs"] += len(pen)
            e["objects"] |= {n, m}
            e["max_dist_from_line"] = round(max(e["max_dist_from_line"], max(seg_dist((p.x, p.y), *j[1]) for p in pts)), 4)
        else:
            far = [p for p in pts if not j or seg_dist((p.x, p.y), *j[1]) > j[2]]
            internal.append(dict(a=n, b=m, tri_pairs=len(pen), sample=[[round(c, 3) for c in p] for p in far[:3]]))
for e in allowed.values():
    e["objects"] = sorted(e["objects"])
check("G2c_internal_5a_overlaps", not internal, dict(unexpected=internal, allowed_joints=allowed))

# ------------------------------------------------------------------ G2d door steps (front + yard) vs everything
step_rows, step_pen = [], []
for uid, ul in LOG["units"].items():
    u = DATA.U[uid]
    Wd, Dd, ffl = u["W"], u["D"], u["plan_ffl"]
    ob = bpy.data.objects[f"{P}{uid}_Structure"]
    me = ob.data
    inv = ob.matrix_world.inverted()           # local unit frame (root at origin / FFL, rotated by theta)
    boxes = []
    for s in ul["door_steps"]:
        dep = max(s.get("depth_m", 0.30), 0.30)
        if s.get("recess_m"):
            continue
        if s.get("side") in ("left", "right"):
            w = OPEN[s["door"]]["w"]
            x0, x1 = (Wd + 0.02, Wd + 0.02 + dep) if s["side"] == "right" else (-0.02 - dep, -0.02)
            boxes.append((s, x0, x1, s["u"] - 0.1, s["u"] + w + 0.1))
    fops = [(uu, k) for uu, k in u["floors"][0]["ops"].get("front", []) if OPEN[k]["kind"] == "door"]
    for (uu, k), s in zip(fops, [s for s in ul["door_steps"] if not s.get("side")]):
        if s.get("recess_m"):                     # risers inside an alcove (none in 5A; kept for completeness)
            boxes.append((s, uu, uu + OPEN[k]["w"], 0.0, s["recess_m"]))
        else:                                     # outward steps start at y 0 (or -0.02 with steps_clear_plinth)
            boxes.append((s, uu - 0.1, uu + OPEN[k]["w"] + 0.1, -0.02 - max(s.get("depth_m", 0.30), 0.30), 0.0))
    for s, x0, x1, y0, y1 in boxes:
        lv = [ob.matrix_world @ v.co for v in me.vertices]
        loc = [inv @ q for q in lv]
        fids = [p.index for p in me.polygons if all(x0 - 0.002 <= loc[i].x <= x1 + 0.002 and y0 - 0.002 <= loc[i].y <= y1 + 0.002 and loc[i].z <= 0.01
                                                     for i in p.vertices)]
        if not fids:
            step_rows.append(dict(unit=uid, door=s["door"], side=s.get("side", "front"), faces=0))
            FAIL.append(f"G2d_no_step_faces_{uid}")
            continue
        V = lv
        F = [tuple(me.polygons[i].vertices) for i in fids]
        tr = BVHTree.FromPolygons(V, F)
        hits = []
        for m in list(NV) + [k for k in near if not k.startswith("TERRAIN_")]:
            if m == ob.name:
                continue
            for i, j in tr.overlap(TREES[m]):
                ta = [V[q] for q in F[i]]
                Vm, Fm = NV[m] if m in NV else near[m]
                tb = [Vm[q] for q in Fm[j]]
                for a_ in range(1, len(ta) - 1):
                    for b_ in range(1, len(tb) - 1):
                        if crossing_pts([ta[0], ta[a_], ta[a_ + 1]], [tb[0], tb[b_], tb[b_ + 1]]):
                            hits.append(m)
        step_rows.append(dict(unit=uid, door=s["door"], side=s.get("side", "front"), u=s.get("u"), risers=s.get("risers"), faces=len(fids),
                              penetrations=sorted(set(hits))))
        if hits:
            step_pen.append(dict(unit=uid, door=s["door"], side=s.get("side", "front"), with_=sorted(set(hits))))

# D05 yard steps: plan clearances (CL08 check_quintal_door method)
yd = next(s for s in LOG["units"]["D05"]["door_steps"] if s.get("side") == "left")
w = OPEN[yd["door"]]["w"]
corners = [DATA.W("D05", x, y) for x in (-0.02, -0.02 - yd["depth_m"]) for y in (yd["u"] - 0.1, yd["u"] + w + 0.1)]
qa, qb = DATA.QUINTAL_WALL["a"], DATA.QUINTAL_WALL["b"]
d = (qb[0] - qa[0], qb[1] - qa[1])
Lq = math.hypot(*d)
nq = (-d[1] / Lq, d[0] / Lq)                    # wall thickness side = yard side
wall_inner = min((c[0] - qa[0]) * nq[0] + (c[1] - qa[1]) * nq[1] - 0.15 for c in corners)
d03 = {p["id"]: p for p in DATA.PLAN["plots"]}["D03"]
ann = {a["kind"]: [tuple(v) for v in a["poly"]] for a in d03["annexes"]}


def poly_clear(c, poly):
    return min(seg_dist(c, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


rear_clear = min(poly_clear(c, ann["rear"]) for c in corners) - 0.02      # annex plinth outset
side_clear = min(poly_clear(c, ann["side-right"]) for c in corners) - 0.02
yard = dict(door=yd, step_clear_to_quintal_wall_inner_m=round(wall_inner, 3), step_clear_to_cl08_d03_rear_annex_m=round(rear_clear, 3),
            step_clear_to_cl08_d03_side_annex_m=round(side_clear, 3))
check("G2d_door_steps", not step_pen and all(r.get("faces", 0) > 0 for r in step_rows) and wall_inner >= 0.30 and rear_clear >= 0.30 and side_clear >= 0.30,
      dict(steps=step_rows, penetrations=step_pen, d05_yard=yard))

# ------------------------------------------------------------------ G3 grounding (precheck_r4 method)
ALL = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get() and not o.name.startswith(SKIP)]


def mesh_any(name):
    return NV.get(name) or near.get(name) or (None, None)


def merged(skip):
    vv, ff = [], []
    for o in ALL:
        if skip(o.name):
            continue
        V, F = mesh_any(o.name)
        if V is None:
            continue
        k = len(vv)
        vv += V
        ff += [tuple(i + k for i in f) for f in F]
    return BVHTree.FromPolygons(vv, ff)


SUPX, SOLX = {}, {}
for n0 in NV:
    if n0.endswith("_Structure") or n0.endswith("_Walls"):
        SUPX[n0] = merged(lambda nm, n0=n0: nm == n0)
        SOLX[n0] = merged(lambda nm, n0=n0: nm == n0 or nm.startswith("TERRAIN_"))
TER = BVHTree.FromPolygons(*near["TERRAIN_District_Zones"])


def embedded(n0, q):
    back = 0
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        d_ = Vector((math.cos(a), math.sin(a), 0))
        h = SOLX[n0].ray_cast(q, d_, 20.0)
        if h[0] is not None and h[1].dot(d_) > 0:
            back += 1
    return back >= 6


def ter_z(x, y):
    h = TER.ray_cast(Vector((x, y, 80.0)), Vector((0, 0, -1)))
    return h[0].z if h[0] else None


def loose_parts(V, F):
    par = list(range(len(V)))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for poly in F:
        for i in poly[1:]:
            a, b = f(poly[0]), f(i)
            if a != b:
                par[a] = b
    g = {}
    for i in range(len(V)):
        g.setdefault(f(i), []).append(i)
    return list(g.values())


floating, parts_checked, corners_checked, embed, inside_solid = [], 0, 0, [], []
for n, (V, F) in NV.items():
    if n not in SUPX:
        continue
    for idx in loose_parts(V, F):
        pts = [V[i] for i in idx]
        zb = min(p.z for p in pts)
        c = sum((p for p in pts), Vector()) / len(pts)
        tz = ter_z(c.x, c.y)
        if tz is None or zb - tz > 0.60:
            continue
        parts_checked += 1
        for p in pts:
            if p.z > zb + 0.005:
                continue
            dl = max((c.xy - p.xy).length, 1e-6)
            q = Vector((p.x + (c.x - p.x) * 0.01 / dl, p.y + (c.y - p.y) * 0.01 / dl, p.z))
            corners_checked += 1
            t = ter_z(q.x, q.y)
            if t is not None and q.z <= t + 0.001:
                embed.append(t - q.z)
                continue
            h = SUPX[n].ray_cast(q + Vector((0, 0, 0.001)), Vector((0, 0, -1)), 0.021)
            if h[0] is None:
                if embedded(n, q + Vector((0, 0, 0.005))):
                    inside_solid.append(n)
                    continue
                floating.append(dict(object=n, xyz=[round(q.x, 3), round(q.y, 3), round(q.z, 3)], terrain=None if t is None else round(t, 3)))
check("G3_grounding", not floating, dict(parts_checked=parts_checked, base_corners_checked=corners_checked, floating=floating[:30], n_floating=len(floating),
                                         corners_inside_other_solid=len(inside_solid), inside_solid_objects=sorted(set(inside_solid)),
                                         embed_depth_min=round(min(embed), 3) if embed else None, embed_depth_max=round(max(embed), 3) if embed else None))

# ------------------------------------------------------------------ G5 key views (A-STAGEA-PLAN-01 method)
for o in bpy.data.objects:
    if o.name.startswith("FX_Haze"):
        o.hide_set(True)
        o.hide_viewport = True
bpy.context.view_layer.update()
EYE, LM_H = 1.675, 18.0


def scene_ground(x, y):
    t = ter_z(x, y)
    return t if t is not None else L.ground_z(x, y)


def cast(view, hide5a):
    hidden = []
    if hide5a:
        for o in new:
            if not o.hide_viewport:
                o.hide_viewport = True
                hidden.append(o)
    bpy.context.view_layer.update()
    d_ = bpy.context.evaluated_depsgraph_get()
    a0, a1 = DATA.KEY_VIEWS[view]
    dx, dy = a1[0] - a0[0], a1[1] - a0[1]
    Ln = math.hypot(dx, dy)
    ux, uy = dx / Ln, dy / Ln
    nx, ny = -uy, ux
    eyes = [a0, (a0[0] + nx, a0[1] + ny), (a0[0] - nx, a0[1] - ny), (a0[0] + ux, a0[1] + uy), (a0[0] - ux, a0[1] - uy)]
    lg = L.ground_z(*a1)
    vis, blk = [], {}
    for ex, ey in eyes:
        e = Vector((ex, ey, scene_ground(ex, ey) + EYE))
        for off in (-2.5, 0.0, 2.5):
            for i in range(37):
                t = Vector((a1[0] + nx * off, a1[1] + ny * off, lg + LM_H * i / 36))
                dv = t - e
                hit = sc.ray_cast(d_, e, dv.normalized(), distance=dv.length - 0.3)
                vis.append(not hit[0])
                if hit[0]:
                    blk[hit[4].name] = blk.get(hit[4].name, 0) + 1
    for o in hidden:
        o.hide_viewport = False
    bpy.context.view_layer.update()
    return vis, blk


g5 = {}
ok5 = True
for view in DATA.KEY_VIEWS:
    v5, b5 = cast(view, False)
    v4, b4 = cast(view, True)
    by5a = sum(v for k, v in b5.items() if k.startswith(P))
    same = v5 == v4
    ok5 = ok5 and same and by5a == 0
    g5[view] = dict(rays=len(v5), visible_r5=round(sum(v5) / len(v5), 3), visible_r4=round(sum(v4) / len(v4), 3), identical_ray_results=same,
                    rays_blocked_by_5a=by5a, blockers_r5=dict(sorted(b5.items(), key=lambda kv: -kv[1])[:6]))
check("G5_key_views_unchanged", ok5, g5)

# ------------------------------------------------------------------ G6 pickle
SL.check(REPO)
check("G6_layout_pickle", True, dict(md5=SL.PKL_MD5))

RES["result"] = "PASS" if not FAIL else "FAIL"
RES["failed"] = FAIL
A["out"].parent.mkdir(parents=True, exist_ok=True)
A["out"].write_text(json.dumps(RES, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else (sorted(o) if isinstance(o, set) else str(o)))
                    .replace('"pass_"', '"pass"'), encoding="utf-8")
print("PRECHECK_R5", RES["result"], FAIL)
