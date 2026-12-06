"""A-CL08-PILOT-01B: deterministic pre-export gate for IntegratedR4 CL08 (Blender 5.3, background, read-only, never saves).

    blender -b --factory-startup --python-exit-code 1 --python precheck_r4.py -- \
        --r3 blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend \
        --r4 blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend --out verification/A-CL08-PILOT-01/phase4b/data/precheck_r4.json

G1 coplanar z-fighting: every pair of loop triangles (CL08 meshes + every R3 mesh whose bounds reach within 1 m of CL08) lying in one
   plane (|n1.n2| > 0.9999, plane distance < 0.1 mm) with overlap > 1e-6 m2 and at least one CL08 face. Same-facing = z-fighting (gate 0);
   opposite-facing = back-to-back contact (hidden, reported).
G2 overlaps with R3: world-space BVH triangle overlap of every CL08 mesh against every nearby R3 mesh and evaluated curve (service cables)
   except the terrain (gate 0 pairs),
   plus plan clearance of every CL08 vertex to the street corridors (centreline distance - local half width). A vertex inside a corridor
   is allowed only above 2.30 m headroom (eaves, awnings) or as D01's approved entrance risers; D02/D04 must have 0 vertices in S3.
   Quintal wall >= 0.20 m from every street.
G3 grounding: every loose part of the CL08 Structure/Walls meshes whose base is within 0.60 m of the terrain has each base corner
   (nudged 1 cm inward) either at/below the terrain or resting on another mesh (any object but its own) <= 0.02 m below it, or
   embedded inside another closed non-terrain solid (>= 6 of 8 horizontal rays exit through back faces) (0 floating).
G4 parity: every R3 object exists in R4 with an identical favela_res.site.obj_sig (mesh signature, materials, world matrix); materials equal.
G5 key view: Plaza eye (ground + 1.675 m) -> 18 m landmark proxy column at the target, 37 samples, scene ray cast (haze preview hidden),
   visible fraction >= 0.65.
G6 the protected layout pickle is unchanged.
"""
import hashlib, json, math, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402
L = SL.install(REPO)
from favela_res.site import obj_sig  # noqa: E402
from favela_res.data import cl08_pilot as DATA  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("r3", "out", "r4")}
R3_MD5 = "b452ed20fb2cf9a81355ce87c17cd3a2"
assert hashlib.md5(A["r3"].read_bytes()).hexdigest() == R3_MD5
R4_MD5 = hashlib.md5(A["r4"].read_bytes()).hexdigest()
RES = {"task": "A-CL08-PILOT-01B", "r3": {"file": A["r3"].name, "md5": R3_MD5}, "r4": {"file": A["r4"].name, "md5": R4_MD5}, "checks": {}}
FAIL = []


def check(name, ok, detail):
    RES["checks"][name] = dict(pass_=bool(ok), **detail)
    if not ok:
        FAIL.append(name)
    print("CHECK", name, "PASS" if ok else "FAIL", json.dumps(detail, default=str)[:400])


# ------------------------------------------------------------------ G4 parity (R3 signatures first)
bpy.ops.wm.open_mainfile(filepath=str(A["r3"]))
sig3 = {o.name: obj_sig(o) for o in bpy.data.objects}
mats3 = sorted(m.name for m in bpy.data.materials)
coll3 = sorted(c.name for c in bpy.data.collections)
bpy.ops.wm.open_mainfile(filepath=str(A["r4"]))
sc = bpy.context.scene
P = DATA.PREFIX
cl = [o for o in bpy.data.objects if o.name.startswith(P)]
cl_mesh = [o for o in cl if o.type == "MESH"]
missing = sorted(n for n in sig3 if n not in bpy.data.objects)
changed = sorted(n for n in sig3 if n in bpy.data.objects and obj_sig(bpy.data.objects[n]) != sig3[n])
extra = sorted(o.name for o in bpy.data.objects if o.name not in sig3 and not o.name.startswith(P))
mats4 = sorted(m.name for m in bpy.data.materials)
new_colls = sorted(set(c.name for c in bpy.data.collections) - set(coll3))
check("G4_r3_parity", not missing and not changed and not extra and mats3 == mats4 and all(c == DATA.COLLECTION or c.startswith(P) for c in new_colls),
      dict(r3_objects=len(sig3), missing=missing, changed=changed, extra_non_cl08=extra, materials_equal=mats3 == mats4,
           cl08_objects=len(cl), cl08_meshes=len(cl_mesh), new_collections=new_colls))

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


CLV = {o.name: world_mesh(o) for o in cl_mesh}
lo = np.min([bounds(v)[0] for v, f in CLV.values()], 0) - 1.0
hi = np.max([bounds(v)[1] for v, f in CLV.values()], 0) + 1.0
RES["cl08_bounds"] = dict(min=[round(x, 3) for x in lo + 1.0], max=[round(x, 3) for x in hi - 1.0])
SKIP = ("FX_Haze", "FIG_")
near = {}
for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVE") or o.name.startswith(P) or o.name.startswith(SKIP):
        continue
    V, F = world_mesh(o)
    if not V:
        continue
    a, b = bounds(V)
    if np.all(b >= lo) and np.all(a <= hi):
        near[o.name] = (V, F)
RES["context_objects"] = sorted(near)

# ------------------------------------------------------------------ G1 coplanar (MKT method)
sys.path.insert(0, str(REPO / "verification" / "A-MKT-INT-01" / "scripts"))


def tris_of(name, V, F):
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


src = (REPO / "verification" / "A-MKT-INT-01" / "scripts" / "precheck_mkt.py").read_text(encoding="utf-8")
NS = {"bpy": bpy, "Vector": Vector}
for fn in ("clip", "area", "tri_overlap", "coplanar"):
    i = src.index(f"\ndef {fn}(")
    j = src.index("\ndef ", i + 5)
    exec(compile(src[i:j], "precheck_mkt.py:" + fn, "exec"), NS)

tris = [t for n in CLV for t in tris_of(n, *CLV[n])]
ctx = []
for n, (V, F) in near.items():
    if bpy.data.objects[n].type != "MESH":
        continue
    for t in tris_of(n, V, F):
        p = np.array(t[2])
        if np.all(p.max(0) >= lo) and np.all(p.min(0) <= hi):
            ctx.append(t)
pairs = [p for p in NS["coplanar"](tris + ctx) if any(f[0].startswith(P) for f in p["faces"])]
same = [p for p in pairs if p["same_facing"]]
check("G1_coplanar_zfight", len(same) == 0,
      dict(cl08_triangles=len(tris), context_triangles=len(ctx), pairs=len(pairs), same_facing=len(same), same_facing_list=same,
           opposite_facing=len(pairs) - len(same),
           opposite_facing_by_object=sorted({tuple(sorted(f[0] for f in p["faces"])) for p in pairs if not p["same_facing"]})))

# ------------------------------------------------------------------ G2 overlaps with R3 + street corridors
TREES = {n: BVHTree.FromPolygons(V, F) for n, (V, F) in list(CLV.items()) + list(near.items())}
ov = []
terrain_contacts = []
for n in CLV:
    for m in near:
        hits = TREES[n].overlap(TREES[m])
        if hits:
            (terrain_contacts if m.startswith("TERRAIN_") else ov).append(dict(cl08=n, r3=m, tri_pairs=len(hits)))
check("G2a_no_overlap_with_r3", len(ov) == 0, dict(overlaps=ov, terrain_contacts=len(terrain_contacts),
                                                    r3_checked=sorted(m for m in near if not m.startswith("TERRAIN_"))))

SEG = []
for st in L.STREETS:
    pts = np.array(st.pts)
    hw = np.array([st.hw(c) for c in st.cum[:-1]])
    SEG.append((st.id, pts[:-1], pts[1:], hw))


def street_sd(xy):
    """xy (N,2) -> (sd (N,), street id) ; sd < 0 means inside the corridor"""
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


street_rows = {}
bad = []
for n, (V, F) in CLV.items():
    a = np.array([tuple(v) for v in V])
    sd, who = street_sd(a[:, :2])
    gz = np.array([L.ground_z(x, y) for x, y in a[:, :2]])
    rel = a[:, 2] - gz
    inside = sd < 0
    low = inside & (rel < 2.30)
    item = n[len(P):].rsplit("_", 1)[0]
    street_rows[n] = dict(min_sd=round(float(sd.min()), 3), street=str(who[sd.argmin()]), inside=int(inside.sum()), inside_below_2p3=int(low.sum()))
    if low.any():
        # D01 approved risers: Structure parts in front of the facade below FFL+0.01
        if item == "D01":
            ffl = DATA.U["D01"]["plan_ffl"]
            allowed = low & (a[:, 2] <= ffl + 0.01)
            if (low & ~allowed).any():
                bad.append(dict(object=n, n=int((low & ~allowed).sum()), sample=a[low & ~allowed][:3].round(3).tolist()))
            street_rows[n]["d01_riser_vertices_in_corridor"] = int(allowed.sum())
        else:
            bad.append(dict(object=n, n=int(low.sum()), street=sorted(set(who[low])), sample=a[low][:3].round(3).tolist(),
                            sd_min=round(float(sd[low].min()), 3)))
qw = [n for n in CLV if n.startswith(P + "Quintal")]
qmin = min(street_rows[n]["min_sd"] for n in qw)
check("G2b_street_corridors", not bad and qmin >= 0.20, dict(violations=bad, quintal_wall_min_clear=qmin, per_object=street_rows))

# ------------------------------------------------------------------ G3 grounding
ALL = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get() and not o.name.startswith(SKIP)]
allV, allF = [], []
for o in ALL:
    V, F = CLV.get(o.name) or near.get(o.name) or (None, None)
    if V is None:
        continue
    k = len(allV)
    allV += V
    allF += [tuple(i + k for i in f) for f in F]
SUP = BVHTree.FromPolygons(allV, allF)
SUPX = {}                     # support set for an object = every other visible mesh (its own base faces must not count as support)
for n0 in CLV:
    if n0.endswith("_Structure") or n0.endswith("_Walls"):
        vv, ff = [], []
        for o in ALL:
            if o.name == n0:
                continue
            V, F = CLV.get(o.name) or near.get(o.name) or (None, None)
            if V is None:
                continue
            k = len(vv)
            vv += V
            ff += [tuple(i + k for i in f) for f in F]
        SUPX[n0] = BVHTree.FromPolygons(vv, ff)
SOLX = {}                     # the same without the terrain (an open surface, not a solid)
for n0 in SUPX:
    vv, ff = [], []
    for o in ALL:
        if o.name == n0 or o.name.startswith("TERRAIN_"):
            continue
        V, F = CLV.get(o.name) or near.get(o.name) or (None, None)
        if V is None:
            continue
        k = len(vv)
        vv += V
        ff += [tuple(i + k for i in f) for f in F]
    SOLX[n0] = BVHTree.FromPolygons(vv, ff)
TER = BVHTree.FromPolygons(*near["TERRAIN_District_Zones"])


def embedded(n0, q):
    """8 horizontal rays (22.5 deg off the axes); q is inside another non-terrain closed solid when >= 6 of them leave through a back
    face (<= 20 m). Box-soup joints carry coincident opposite faces, so a ray along a joint may report the front one; a point in open
    air (rays escape) or inside a closed room (rays hit inner faces, front-facing) scores 0."""
    back = 0
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        d = Vector((math.cos(a), math.sin(a), 0))
        h = SOLX[n0].ray_cast(q, d, 20.0)
        if h[0] is not None and h[1].dot(d) > 0:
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
for n, (V, F) in CLV.items():
    if not (n.endswith("_Structure") or n.endswith("_Walls")):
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
            q = Vector((p.x + (c.x - p.x) * 0.01 / max((c.xy - p.xy).length, 1e-6), p.y + (c.y - p.y) * 0.01 / max((c.xy - p.xy).length, 1e-6), p.z))
            corners_checked += 1
            t = ter_z(q.x, q.y)
            if t is not None and q.z <= t + 0.001:
                embed.append(t - q.z)
                continue
            h = SUPX[n].ray_cast(q + Vector((0, 0, 0.001)), Vector((0, 0, -1)), 0.021)
            if h[0] is None:
                if embedded(n, q + Vector((0, 0, 0.005))):     # the corner sits inside another closed solid (host wall / plinth)
                    inside_solid.append(n)
                    continue
                floating.append(dict(object=n, xyz=[round(q.x, 3), round(q.y, 3), round(q.z, 3)], terrain=None if t is None else round(t, 3)))
check("G3_grounding", not floating, dict(parts_checked=parts_checked, base_corners_checked=corners_checked, floating=floating[:30], n_floating=len(floating), corners_inside_other_solid=len(inside_solid), inside_solid_objects=sorted(set(inside_solid)),
                                         embed_depth_min=round(min(embed), 3) if embed else None, embed_depth_max=round(max(embed), 3) if embed else None))

# ------------------------------------------------------------------ G5 key view
for o in bpy.data.objects:
    if o.name.startswith("FX_Haze"):
        o.hide_set(True)
        o.hide_viewport = True
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
KV = DATA.KEY_VIEW
EYE = 1.675


def visible_frac(hide_prefix=None):
    hidden = []
    if hide_prefix:
        for o in bpy.data.objects:
            if o.name.startswith(hide_prefix) and not o.hide_viewport:
                o.hide_viewport = True
                hidden.append(o)
        bpy.context.view_layer.update()
    d_ = bpy.context.evaluated_depsgraph_get()
    e = Vector((KV["eye"][0], KV["eye"][1], L.ground_z(*KV["eye"]) + EYE))
    g = L.ground_z(*KV["target"])
    n, vis, blockers = 37, 0, {}
    for i in range(n):
        t = Vector((KV["target"][0], KV["target"][1], g + KV["proxy_height"] * i / (n - 1)))
        d = t - e
        hit, loc, nor, idx, ob, mw = sc.ray_cast(d_, e, d.normalized(), distance=d.length - 0.3)
        if hit:
            blockers[ob.name] = blockers.get(ob.name, 0) + 1
        else:
            vis += 1
    for o in hidden:
        o.hide_viewport = False
    bpy.context.view_layer.update()
    return round(vis / n, 3), blockers


v4, b4 = visible_frac()
v0, b0 = visible_frac(P)
check("G5_key_view", v4 >= KV["min_visible"], dict(eye=KV["eye"], target=KV["target"], proxy_height=KV["proxy_height"], visible_r4=v4, visible_without_cl08=v0,
                                                  blockers_r4=b4, cl08_blocking_samples=sum(v for k, v in b4.items() if k.startswith(P))))

# ------------------------------------------------------------------ G6 pickle
SL.check(REPO)
check("G6_layout_pickle", True, dict(md5=SL.PKL_MD5))

RES["result"] = "PASS" if not FAIL else "FAIL"
RES["failed"] = FAIL
A["out"].parent.mkdir(parents=True, exist_ok=True)
A["out"].write_text(json.dumps(RES, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)).replace('"pass_"', '"pass"'), encoding="utf-8")
print("PRECHECK_R4", RES["result"], FAIL)
