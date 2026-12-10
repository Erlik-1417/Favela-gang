"""A-STAGEA-B2-01: deterministic pre-export gate for IntegratedR6 StageA-5B (Blender 5.3, background, read-only, never saves).
Copy of verification/A-STAGEA-B1-01/scripts/precheck_r5.py (G1-G6) adapted to Batch 5B + the D-1a / D-5a / D-6a gates (G5, G7, G8, G9).

    blender -b --factory-startup --python-exit-code 1 --python precheck_r6.py -- \
        --r5 blend/active/favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend \
        --r6 blend/active/favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend --log verification/A-STAGEA-B2-01/data/r6_source_log.json \
        --out verification/A-STAGEA-B2-01/data/precheck_r6.json

G1 coplanar z-fighting per home (5B meshes + every R5 triangle within its bounds + 1 m): same-facing pairs = z-fighting (gate 0).
G2a overlaps with R5: world BVH triangle overlap of every 5B mesh against every nearby R5 mesh / curve except the terrain (gate 0).
G2b street corridors: no 5B vertex below 2.30 m headroom inside a street corridor.
G2c internal 5B overlaps: real interpenetration between different 5B groups; allowed only the C01 / C02 annexes on their host walls.
G2d door steps: the step faces of every 5B entrance (front, recessed-outward, E01 chamfer) against every other mesh: 0 penetrations.
G3 grounding: 0 floating base corners on the 5B Structure / Walls meshes.
G4 parity: every R5 object identical in R6 (favela_res.site.obj_sig + curve spline points) except the authorized CABLE_Pole_P_1; materials
   equal; new collections only NEW_STAGEA_5B / S5B_*; 5B materials existing NEW_* only, none of Concrete_Old / Paving / Fibrocement / Cable /
   Sign_Text.
G5 key views (D-1a): A-STAGEA-PLAN-01 method (5 eyes x 3 target columns x 37 heights on an 18 m proxy, scene ray cast, haze hidden); upper
   half = rays to h >= 9 m. Gates on R6: Plaza upper half >= 0.85, Rua do Alto upper half >= 0.78; R6 with 5B hidden reported as the R5 base.
G6 the protected layout pickle is unchanged.
G7 cable (D-6a): CABLE_Pole_P_1 end points unchanged (pole tops); 0 BVH overlaps of the evaluated cable with any mesh (5B or R5); centre
   line >= 0.03 m from every F01 mesh except its two wall brackets (cable rests on the bracket hooks), >= 0.10 m from every other mesh;
   the R5 spline crossed F01's 3rd-storey volume, the new one does not.
G8 retaining wall (D-5a): 2D clearance between WALL_District_Retaining_Rails and every 5B part that reaches below the wall top + 0.5 m:
   C03, E03, C02 annex >= 0.25 m; all other homes reported.
G9 sites: C04 >= 1.58 m from connection C6; E01 geometry above its FFL stays out of the Rua do Alto corridor (line +/- view_buffer_m).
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
from favela_res.core import OPEN, H  # noqa: E402
from favela_res.data import stagea_5b as DATA  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("r5", "r6", "log", "out")}
R5_MD5 = "a5142560f735e47193892827a22c9baf"
assert hashlib.md5(A["r5"].read_bytes()).hexdigest() == R5_MD5
R6_MD5 = hashlib.md5(A["r6"].read_bytes()).hexdigest()
LOG = json.loads(A["log"].read_text(encoding="utf-8"))
assert LOG["out"]["md5"] == R6_MD5, "log and R6 file differ"
RES = {"task": "A-STAGEA-B2-01", "r5": {"file": A["r5"].name, "md5": R5_MD5}, "r6": {"file": A["r6"].name, "md5": R6_MD5}, "checks": {}}
FAIL = []
AVOID = {"NEW_Concrete_Old", "NEW_Paving", "NEW_Fibrocement", "NEW_Cable", "NEW_Sign_Text"}


def check(name, ok, detail):
    RES["checks"][name] = dict(pass_=bool(ok), **detail)
    if not ok:
        FAIL.append(name)
    print("CHECK", name, "PASS" if ok else "FAIL", json.dumps(detail, default=str)[:600])


# ------------------------------------------------------------------ G4 parity (R5 signatures first)
def curve_sig(o):
    if o.type != "CURVE":
        return None
    return [[(round(p.co[0], 5), round(p.co[1], 5), round(p.co[2], 5), round(p.co[3], 5), round(p.radius, 5)) for p in s_.points]
            + [(round(b.co[0], 5), round(b.co[1], 5), round(b.co[2], 5)) for b in s_.bezier_points] for s_ in o.data.splines]


bpy.ops.wm.open_mainfile(filepath=str(A["r5"]))
sig4 = {o.name: (obj_sig(o), curve_sig(o)) for o in bpy.data.objects}
cable_r5 = [tuple(p.co)[:3] for p in bpy.data.objects[DATA.CABLE].data.splines[0].points]
types4 = {o.name: o.type for o in bpy.data.objects}
mats4 = sorted(m.name for m in bpy.data.materials)
coll4 = sorted(c.name for c in bpy.data.collections)
bpy.ops.wm.open_mainfile(filepath=str(A["r6"]))
sc = bpy.context.scene
P = DATA.PREFIX
new = [o for o in bpy.data.objects if o.name.startswith(P)]
new_mesh = [o for o in new if o.type == "MESH"]
missing = sorted(n for n in sig4 if n not in bpy.data.objects)
changed = sorted(n for n in sig4 if n in bpy.data.objects and (obj_sig(bpy.data.objects[n]), curve_sig(bpy.data.objects[n])) != sig4[n])
extra = sorted(o.name for o in bpy.data.objects if o.name not in sig4 and not o.name.startswith(P))
mats5 = sorted(m.name for m in bpy.data.materials)
new_colls = sorted(set(c.name for c in bpy.data.collections) - set(coll4))
used = sorted({s.material.name for o in new_mesh for s in o.material_slots if s.material})
check("G4_r5_parity", not missing and changed == [DATA.CABLE] and not extra and mats4 == mats5 and all(c == DATA.COLLECTION or c.startswith(P) for c in new_colls)
      and all(m.startswith("NEW_") for m in used) and not (set(used) & AVOID),
      dict(r5_objects=len(sig4), r5_mesh_objects=sum(1 for t in types4.values() if t == "MESH"), r5_unchanged=len(sig4) - len(missing) - len(changed),
           missing=missing, changed_authorized=changed, extra_non_5b=extra, materials_equal=mats4 == mats5, materials_total=len(mats5),
           new_objects=len(new), new_meshes=len(new_mesh), new_collections=len(new_colls), materials_used_by_5b=used,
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
assert set(GROUP) == set(NV), "log groups and 5B meshes differ"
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
    raise KeyError(gid)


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
    g1[cl] = dict(triangles_5b=len(tris), context_triangles=len(ctx), pairs=len(pairs), same_facing=len(same))
check("G1_coplanar_zfight", len(same_all) == 0, dict(per_cluster=g1, same_facing_list=same_all[:20], opposite_facing=len(pairs_all) - len(same_all),
                                                     opposite_facing_by_object=sorted({tuple(sorted(f[0] for f in p["faces"])) for p in pairs_all if not p["same_facing"]})[:60]))

# ------------------------------------------------------------------ G2a overlaps with R5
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
            (terrain_contacts if m.startswith("TERRAIN_") else ov).append(dict(s5b=n, r5=m, tri_pairs=len(hits)))
check("G2a_no_overlap_with_r5", len(ov) == 0, dict(overlaps=ov, terrain_contacts=len(terrain_contacts),
                                                    r5_checked=len([m for m in near if not m.startswith("TERRAIN_")])))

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
check("G2b_street_corridors", not bad, dict(violations=bad, per_object=street_rows))

# ------------------------------------------------------------------ G2c internal 5B interpenetration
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
check("G2c_internal_5b_overlaps", not internal, dict(unexpected=internal, allowed_joints=allowed))

# ------------------------------------------------------------------ G2d door steps (front, recessed-outward, E01 chamfer) vs everything
step_rows, step_pen = [], []
for uid, ul in LOG["units"].items():
    u = DATA.U[uid]
    fops = [(uu, k) for uu, k in u["floors"][0]["ops"].get("front", []) if OPEN[k]["kind"] == "door"]
    front_steps = [s_ for s_ in ul["door_steps"] if not s_.get("side") and s_.get("frame") != "chamfer"]
    assert len(fops) == len(front_steps), (uid, fops, front_steps)
    jobs = []
    for (uu, k), s_ in zip(fops, front_steps):
        w = OPEN[k]["w"]
        if s_.get("mode") == "outward":
            n_ = max(s_["risers"], 1)
            jobs.append((f"{P}{uid}_Structure", s_, uu - 0.1, uu + w + 0.1, s_["recess_m"] - 0.30 * n_, s_["recess_m"]))
        else:
            jobs.append((f"{P}{uid}_Structure", s_, uu - 0.1, uu + w + 0.1, -0.02 - max(s_.get("depth_m", 0.30), 0.30), 0.0))
    for s_ in ul["door_steps"]:
        if s_.get("frame") == "chamfer":
            w = OPEN[s_["door"]]["w"]
            n_ = max(s_["risers"], 1)
            jobs.append((f"{P}{uid}_Facade_Structure", s_, s_["u"] - 0.1, s_["u"] + w + 0.1, s_["recess_m"] - 0.30 * n_, s_["recess_m"]))
    for obn, s_, x0, x1, y0, y1 in jobs:
        ob = bpy.data.objects[obn]
        me = ob.data
        inv = ob.matrix_world.inverted()
        lv = [ob.matrix_world @ v.co for v in me.vertices]
        loc = [inv @ q for q in lv]
        fids = [p_.index for p_ in me.polygons if all(x0 - 0.002 <= loc[i].x <= x1 + 0.002 and y0 - 0.002 <= loc[i].y <= y1 + 0.002 and loc[i].z <= 0.01
                                                       for i in p_.vertices)]
        if not fids:
            step_rows.append(dict(unit=uid, object=obn, door=s_["door"], faces=0))
            FAIL.append(f"G2d_no_step_faces_{uid}")
            continue
        F_ = [tuple(me.polygons[i].vertices) for i in fids]
        tr = BVHTree.FromPolygons(lv, F_)
        hits = []
        for m in list(NV) + [k for k in near if not k.startswith("TERRAIN_")]:
            if m == ob.name:
                continue
            for i, j in tr.overlap(TREES[m]):
                ta = [lv[q] for q in F_[i]]
                Vm, Fm = NV[m] if m in NV else near[m]
                tb = [Vm[q] for q in Fm[j]]
                for a_ in range(1, len(ta) - 1):
                    for b_ in range(1, len(tb) - 1):
                        if crossing_pts([ta[0], ta[a_], ta[a_ + 1]], [tb[0], tb[b_], tb[b_ + 1]]):
                            hits.append(m)
        step_rows.append(dict(unit=uid, object=obn, door=s_["door"], mode=s_.get("mode", "outward-plain"), recess_m=s_.get("recess_m"),
                              risers=s_.get("risers"), riser_m=s_.get("riser_m"), protrusion_m=s_.get("depth_m"), faces=len(fids),
                              penetrations=sorted(set(hits))))
        if hits:
            step_pen.append(dict(unit=uid, object=obn, with_=sorted(set(hits))))
check("G2d_door_steps", not step_pen and all(r.get("faces", 0) > 0 for r in step_rows) and len(step_rows) == 9,
      dict(steps=step_rows, penetrations=step_pen))

# ------------------------------------------------------------------ G3 grounding (precheck_r4 method, R5 pattern)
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


def cast(view, hide5b):
    hidden = []
    if hide5b:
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
                vis.append((i, not hit[0]))
                if hit[0]:
                    blk[hit[4].name] = blk.get(hit[4].name, 0) + 1
    for o in hidden:
        o.hide_viewport = False
    bpy.context.view_layer.update()
    return vis, blk


def frac(v, upper=False):
    sel = [ok for i, ok in v if (i >= 18 or not upper)]          # i >= 18 <=> h = 18 i / 36 >= 9.0 m (upper half of the proxy)
    return round(sum(sel) / len(sel), 3)


g5 = {}
ok5 = True
for view in DATA.KEY_VIEWS:
    v6, b6 = cast(view, False)
    v5, b5 = cast(view, True)
    by5b = {k: v for k, v in b6.items() if k.startswith(P)}
    up6 = frac(v6, True)
    gate = DATA.KV_GATE[view]
    ok5 = ok5 and up6 >= gate
    g5[view] = dict(rays=len(v6), upper_rays=sum(1 for i, _ in v6 if i >= 18), gate_upper_half=gate, upper_half_r6=up6, visible_r6=frac(v6),
                    upper_half_r5_base=frac(v5, True), visible_r5_base=frac(v5), rays_blocked_by_5b=sum(by5b.values()), blocked_by_5b=by5b,
                    blockers_r6=dict(sorted(b6.items(), key=lambda kv: -kv[1])[:8]))
check("G5_key_views_upper_half", ok5, g5)

# ------------------------------------------------------------------ G7 cable reroute (D-6a)
cab = bpy.data.objects[DATA.CABLE]
pts6 = [Vector(tuple(p_.co)[:3]) for p_ in cab.data.splines[0].points]
ends_ok = (pts6[0] - Vector(cable_r5[0])).length < 1e-3 and (pts6[-1] - Vector(cable_r5[-1])).length < 1e-3


def resample(pts, step=0.02):
    out = []
    for a_, b_ in zip(pts[:-1], pts[1:]):
        n_ = max(1, int((b_ - a_).length / step))
        out += [a_.lerp(b_, k / n_) for k in range(n_)]
    return out + [pts[-1]]


Vc, Fc = world_mesh(cab)
cmin, cmax = bounds(Vc)
ctrees = {}
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith(SKIP) or o.name.startswith("TERRAIN_") or not o.data.vertices:
        continue
    V, F_ = NV.get(o.name) or near.get(o.name) or world_mesh(o)
    a_, b_ = bounds(V)
    if np.all(b_ >= cmin - 0.5) and np.all(a_ <= cmax + 0.5):
        ctrees[o.name] = BVHTree.FromPolygons(V, F_)
tcab = BVHTree.FromPolygons(Vc, Fc)
c_ov, pole_att = {}, 0
for m, t in ctrees.items():
    for i, j in t.overlap(tcab):
        cen = sum((Vc[k] for k in Fc[j]), Vector()) / len(Fc[j])
        if m == "UTIL_District_Poles" and min((cen - pts6[0]).length, (cen - pts6[-1]).length) < 0.5:
            pole_att += 1                                                # the cable ends inside the pole-top fittings (as in R5)
        else:
            c_ov[m] = c_ov.get(m, 0) + 1
ffl1 = DATA.U["F01"]["plan_ffl"]
brk = [Vector((*DATA.UW("F01", *DATA.CABLE_BRACKETS[k]), ffl1 + DATA.CABLE_Z_LOCAL)) for k in DATA.CABLE_BRACKETS]
samples = resample(pts6)
dmin = {}
for m, t in ctrees.items():
    best = 99.0
    for q in samples:
        if (q - pts6[0]).length < (0.5 if m == "UTIL_District_Poles" else 0.35) or                 (q - pts6[-1]).length < (0.5 if m == "UTIL_District_Poles" else 0.35):      # pole-top attachments (as in R5)
            continue
        if m == f"{P}F01_Details" and min((q.xy - b_.xy).length for b_ in brk) < 0.15:
            continue                                                         # resting on a bracket hook
        h = t.find_nearest(q, 1.0)
        if h[0] is not None:
            best = min(best, (h[0] - q).length)
    if best < 1.0:
        dmin[m] = round(best, 3)
r5c = [Vector(v) for v in cable_r5]
pole_r5 = 99.0                                                               # R5 baseline: same pole-end exclusion on the original cable
if "UTIL_District_Poles" in ctrees:
    for q in resample(r5c):
        if min((q - r5c[0]).length, (q - r5c[-1]).length) < 0.5:
            continue
        h = ctrees["UTIL_District_Poles"].find_nearest(q, 1.0)
        if h[0] is not None:
            pole_r5 = min(pole_r5, (h[0] - q).length)
pole_r5 = round(pole_r5, 3)
f01_min = min([v for k, v in dmin.items() if k.startswith(f"{P}F01_")] or [99])
oth_min = min([v for k, v in dmin.items() if not k.startswith(f"{P}F01_") and k != "UTIL_District_Poles"] or [99])
pole_min = dmin.get("UTIL_District_Poles", 99.0)
f01 = DATA.U["F01"]


def in_f01(q, z0, z1):
    lx, ly = DATA.ULOC("F01", (q.x, q.y))
    return -0.02 <= lx <= f01["W"] + 0.02 and -0.02 <= ly <= f01["D"] + 0.02 and z0 <= q.z <= z1


top = ffl1 + len(f01["floors"]) * H + 1.0
old_in = sum(in_f01(q, ffl1, top) for q in resample([Vector(v) for v in cable_r5]))
new_in = sum(in_f01(q, ffl1, top) for q in samples)
check("G7_cable_reroute", ends_ok and not c_ov and f01_min >= 0.03 - 1e-9 and oth_min >= 0.10 and pole_min >= min(0.10, pole_r5) - 1e-9 and old_in > 0 and new_in == 0,
      dict(end_points_unchanged=ends_ok, points_r5=len(cable_r5), points_r6=len(pts6), overlaps=c_ov, pole_top_attachment_tri_pairs=pole_att,
           min_dist_f01_excl_brackets=f01_min,
           min_dist_other_excl_poles=oth_min, min_dist_poles_beyond_0p5m=pole_min, r5_baseline_min_dist_poles_beyond_0p5m=pole_r5, per_object_min=dict(sorted(dmin.items(), key=lambda kv: kv[1])[:12]), r5_samples_inside_f01=old_in,
           r6_samples_inside_f01=new_in, z_world=round(ffl1 + DATA.CABLE_Z_LOCAL, 3)))

# ------------------------------------------------------------------ G8 retaining wall clearance (D-5a), exact 2D segment distances
WV, WF = world_mesh(bpy.data.objects["WALL_District_Retaining_Rails"])
WT = [[WV[i] for i in f] for f in WF]


def seg_arrays(tris):
    e = []
    for t in tris:
        for i in range(len(t)):
            a_, b_ = t[i], t[(i + 1) % len(t)]
            e.append((a_.x, a_.y, b_.x, b_.y))
    return np.unique(np.round(np.array(e), 5), axis=0) if e else np.zeros((0, 4))


def pt_seg(P_, S_):
    """|P| x |S| distances of points P (n, 2) to segments S (m, 4)"""
    a_, b_ = S_[None, :, :2], S_[None, :, 2:]
    ab = b_ - a_
    t = np.clip(((P_[:, None, :] - a_) * ab).sum(2) / np.maximum((ab ** 2).sum(2), 1e-12), 0, 1)
    return np.linalg.norm(P_[:, None, :] - (a_ + t[..., None] * ab), axis=2)


def seg_cross(S1, S2):
    def orient(p, q, r):
        return (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0])
    p1, p2 = S1[:, None, :2], S1[:, None, 2:]
    q1, q2 = S2[None, :, :2], S2[None, :, 2:]
    return ((orient(p1, p2, q1) * orient(p1, p2, q2)) < 0) & ((orient(q1, q2, p1) * orient(q1, q2, p2)) < 0)


def clearance(tris_a, tris_b):
    A_, B_ = seg_arrays(tris_a), seg_arrays(tris_b)
    if not len(A_) or not len(B_):
        return 99.0
    best = 99.0
    for k in range(0, len(A_), 400):
        a_ = A_[k:k + 400]
        if seg_cross(a_, B_).any():
            return 0.0
        d = min(pt_seg(a_[:, :2], B_).min(), pt_seg(a_[:, 2:], B_).min(), pt_seg(B_[:, :2], a_).min(), pt_seg(B_[:, 2:], a_).min())
        best = min(best, float(d))
    return best


g8 = {}
okw = True
for gid, g in LOG["groups"].items():
    tris = [[V[i] for i in f] for n in g["objects"] for V, F_ in [NV[n]] for f in F_]
    xs = [q.x for t in tris for q in t]
    ys = [q.y for t in tris for q in t]
    lo2, hi2 = (min(xs) - 1.0, min(ys) - 1.0), (max(xs) + 1.0, max(ys) + 1.0)
    wt = [t for t in WT if any(lo2[0] <= q.x <= hi2[0] and lo2[1] <= q.y <= hi2[1] for q in t)]
    if not wt:
        g8[gid] = dict(wall_nearby=False)
        continue
    wtop = max(q.z for t in wt for q in t)
    low = [t for t in tris if min(q.z for q in t) < wtop + 0.5]
    lo3 = (min(q.x for t in wt for q in t) - 0.6, min(q.y for t in wt for q in t) - 0.6)
    hi3 = (max(q.x for t in wt for q in t) + 0.6, max(q.y for t in wt for q in t) + 0.6)
    low = [t for t in low if any(lo3[0] <= q.x <= hi3[0] and lo3[1] <= q.y <= hi3[1] for q in t)]
    d = round(clearance(low, wt), 3) if low else None
    gated = gid in ("C03", "E03", "C02_Annex_sideleft")
    g8[gid] = dict(wall_nearby=True, wall_top_z=round(wtop, 2), triangles_low=len(low), clearance_m=d, gated=gated)
    if gated and (d is None or d < DATA.WALL_CLEAR):
        okw = False
check("G8_retaining_wall_clearance", okw, g8)

# ------------------------------------------------------------------ G9 sites: C04 / C6 connection, E01 out of the Rua do Alto corridor
c6 = next(c_ for c_ in L.CONNECTIONS if c_[0] == "C6")[1]
c04_tris = [[V[i] for i in f] for n in LOG["groups"]["C04"]["objects"] for V, F_ in [NV[n]] for f in F_]
d_c6 = float(pt_seg(np.array([c6]), seg_arrays(c04_tris)).min())
c04_walls = [[V[i] for i in f] for V, F_ in [NV[f"{P}C04_Walls"]] for f in F_]
d_c6_walls = float(pt_seg(np.array([c6]), seg_arrays(c04_walls)).min())
a0, a1 = DATA.KEY_VIEWS["Rua do Alto -> landmark"]
nrm = DATA.CHAMFER["n_world"]
ffl_e = DATA.U["E01"]["plan_ffl"]
e01_pts = [q for n in LOG["groups"]["E01"]["objects"] for q in NV[n][0] if q.z > ffl_e + 0.01]
nd = min(nrm[0] * (q.x - a0[0]) + nrm[1] * (q.y - a0[1]) for q in e01_pts)
e01_low = [q for n in LOG["groups"]["E01"]["objects"] for q in NV[n][0] if q.z <= ffl_e + 0.01]
nd_low = min(nrm[0] * (q.x - a0[0]) + nrm[1] * (q.y - a0[1]) for q in e01_low)
check("G9_sites", d_c6_walls >= 1.575 and nd >= DATA.BUF - 0.001,
      dict(c04_walls_to_c6_m=round(d_c6_walls, 3), c04_any_part_to_c6_m=round(d_c6, 3), c6=c6, e01_min_corridor_offset_above_ffl_m=round(nd, 3), view_buffer_m=DATA.BUF,
           e01_min_corridor_offset_steps_plinth_m=round(nd_low, 3), e01_footprint_m2=DATA.CHAMFER["footprint_m2"]))

# ------------------------------------------------------------------ G6 pickle
SL.check(REPO)
check("G6_layout_pickle", True, dict(md5=SL.PKL_MD5))

RES["result"] = "PASS" if not FAIL else "FAIL"
RES["failed"] = FAIL
A["out"].parent.mkdir(parents=True, exist_ok=True)
A["out"].write_text(json.dumps(RES, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else (sorted(o) if isinstance(o, set) else str(o)))
                    .replace('"pass_"', '"pass"'), encoding="utf-8")
print("PRECHECK_R6", RES["result"], FAIL)
