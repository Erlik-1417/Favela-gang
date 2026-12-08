"""A-STAGEA-PLAN-01 - Stage A massing preview, landmark key-view ray casts, master plan + eye-level renders.

READ-ONLY on production data. Temporary massing is created in memory on the opened R4 scene; the file is NEVER saved.
  blender -b blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend --factory-startup --python-exit-code 1 \
          --python verification/A-STAGEA-PLAN-01/scripts/stagea_preview.py [-- norender]
Inputs : plans/stageA_plot_plan_r2.json, data/stagea_site_audit.json (from stagea_site_audit.py)
Outputs: data/stagea_landmark_raycast.json, captures/*.png
Key-view method = Phase 4A (cl08_preview.visible_frac): eye 1.675 m above the ground under the key-view start, rays to an 18 m
landmark proxy (6 x 6 m) at the key-view end; extended here to 5 eyes (start +/- 1 m along and across the line) x 3 target columns.
Existing R4 occlusion = scene.ray_cast with the temporary collection excluded; planned massing = BVH prisms (plinth .. parapet top).
"""
import bpy, bmesh, json, math, sys, hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(bpy.path.abspath("//")).resolve().parents[1]
assert bpy.data.filepath.endswith("favela_neighborhood_composition_v2_integrated_r4_cl08.blend")
BASE = ROOT / "verification" / "A-STAGEA-PLAN-01"
OUT, CAP = BASE / "data", BASE / "captures"
NORENDER = "norender" in sys.argv
sys.path.insert(0, str(ROOT / "verification" / "A-CL08-PILOT-01" / "phase4b" / "scripts"))
import _safe_layout as SL  # noqa: E402
L = SL.install(ROOT)
blend_md5 = hashlib.md5(Path(bpy.data.filepath).read_bytes()).hexdigest()

H, PAR, EYE, LM_H = 2.95, 0.95, 1.675, 18.0
plan = json.loads((ROOT / "plans" / "stageA_plot_plan_r2.json").read_text(encoding="utf-8"))
P = {p["id"]: p for p in plan["plots"]}
A = json.loads((OUT / "stagea_site_audit.json").read_text(encoding="utf-8"))
IDS = list(A["plots"])
BATCH = {k: v["batch"] for k, v in A["plots"].items()}
KV = {k[0]: (tuple(k[1]), tuple(k[2])) for k in plan["rules"]["key_views"]}
BUF = plan["rules"]["view_buffer_m"]
ROUTE = [(25.45, 19.2), (27.6, 16.3), (28.5, 16.3), (23.4, 16.3), (22.6, 16.3), (21.45, 16.0), (21.45, 13.5), (21.5, 10.6),
         (34.0, 10.4), (39.5, 10.6), (42.9, 10.6), (42.9, 12.15), (42.9, 13.4), (41.6, 13.9), (42.9, 12.4), (42.9, 10.5),
         (47.2, 10.9), (48.5, 11.0), (53.6, 12.6), (53.9, 16.0), (53.9, 18.2), (52.0, 18.2), (49.6, 18.2), (48.0, 18.2)]   # = audit ROUTE

sc = bpy.context.scene
vl = bpy.context.view_layer
for o in bpy.data.objects:
    if o.name.startswith(("FX_", "FIG_")):
        o.hide_viewport = True; o.hide_render = True
tmp = bpy.data.collections.new("TMP_STAGEA_MASSING_UNSAVED")
sc.collection.children.link(tmp)
lc_tmp = vl.layer_collection.children[tmp.name]

# ---------------------------------------------------------------- helpers
_mats = {}
COL = dict(plinth=(0.45, 0.45, 0.43, 1), b5A=(0.20, 0.45, 0.85, 1), b5B=(0.95, 0.55, 0.15, 1), b5C=(0.80, 0.20, 0.70, 1),
           annex=(0.85, 0.80, 0.65, 1), landmark=(0.15, 0.75, 0.85, 1), black=(0.02, 0.02, 0.02, 1), wht=(1, 1, 1, 1),
           red=(0.90, 0.05, 0.05, 1), yellow=(1.0, 0.85, 0.05, 1), green=(0.10, 0.60, 0.20, 1), grey=(0.80, 0.80, 0.78, 1),
           cl08=(0.55, 0.62, 0.55, 1), v2=(0.66, 0.66, 0.70, 1), mag=(0.85, 0.10, 0.80, 1), orange=(1.0, 0.45, 0.0, 1),
           step=(0.30, 0.30, 0.30, 1))
def mat(name):
    if name not in _mats:
        m = bpy.data.materials.new("TMP_" + name); m.diffuse_color = COL[name]; _mats[name] = m
    return _mats[name]

def prism(name, poly, z0, z1, col, coll=tmp):
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in poly]; hi = [bm.verts.new((x, y, z1)) for x, y in poly]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    n = len(poly)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat(col))
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    return ob

def prism_bvh(poly, z0, z1):
    n = len(poly)
    verts = [Vector((x, y, z0)) for x, y in poly] + [Vector((x, y, z1)) for x, y in poly]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return BVHTree.FromPolygons(verts, faces)

def frame(p):
    o, ax, ay = p["origin"], p["x_axis"], p["y_axis"]
    return lambda lx, ly: (o[0] + ax[0] * lx + ay[0] * ly, o[1] + ax[1] * lx + ay[1] * ly)

def pip(pt, poly): return L.pip(pt[0], pt[1], poly)

def scene_ground(x, y):
    hit = sc.ray_cast(dg_scene(), Vector((x, y, 80.0)), Vector((0, 0, -1)))
    return hit[1].z if hit[0] else L.ground_z(x, y)

_dg = [None]
def dg_scene():
    if _dg[0] is None:
        _dg[0] = bpy.context.evaluated_depsgraph_get()
    return _dg[0]

# ---------------------------------------------------------------- massing solids (plain plan: plinth from low ground, body to parapet top)
def clip_half(poly, a, n, c):
    """Sutherland-Hodgman: keep the part of poly where n . (p - a) >= c."""
    f = lambda p: n[0] * (p[0] - a[0]) + n[1] * (p[1] - a[1]) - c
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = f(p), f(q)
        if fp >= 0: out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out

def poly_area(poly):
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))) / 2 if len(poly) > 2 else 0.0

def off_corridor(poly, views):
    """footprint minus every key-view corridor (line +/- BUF) it touches: the larger remaining side of each corridor."""
    for v in views:
        a0, a1 = KV[v]
        dx, dy = a1[0] - a0[0], a1[1] - a0[1]; Ln = math.hypot(dx, dy); nrm = (-dy / Ln, dx / Ln)
        s1 = clip_half(poly, a0, nrm, BUF); s2 = clip_half(poly, a0, (-nrm[0], -nrm[1]), BUF)
        poly = max((s1, s2), key=poly_area)
    return poly

def views_touching(pid):
    return [v for v in KV if line_dist(pid, v) <= BUF]

def plot_solids(pid, storeys=None, rear_set=None, top_off_corridor=False, bld_off_corridor=False):
    """list of (poly, z0, z1, kind). rear_set=(depth_m): top storey set back from the front by depth_m (front roof terrace).
    top_off_corridor: the top storey only outside the key-view corridors; bld_off_corridor: the whole house cut back out of them."""
    p, a = P[pid], A["plots"][pid]
    st = p["storeys"] if storeys is None else storeys
    ffl = p["ffl_m"]; W, D = p["bld_W"], p["bld_D"]; tw = frame(p)
    full = [tuple(v) for v in p["bld"]]
    if bld_off_corridor:
        full = off_corridor(full, views_touching(pid))
    out = [(full, a["terrain_min"] - 0.05, ffl, "plinth")]
    if top_off_corridor and st >= 2:
        out.append((full, ffl, ffl + (st - 1) * H + PAR, "body"))
        out.append((off_corridor(full, views_touching(pid)), ffl + (st - 1) * H, ffl + st * H + PAR, "body"))
    elif rear_set and st >= 2:
        out.append((full, ffl, ffl + (st - 1) * H + PAR, "body"))            # lower storeys + terrace parapet
        back = [tw(0, rear_set), tw(W, rear_set), tw(W, D), tw(0, D)]
        out.append((back, ffl + (st - 1) * H, ffl + st * H + PAR, "body"))
    else:
        out.append((full, ffl, ffl + st * H + PAR, "body"))
    for an in a["annexes"]:
        poly = [tuple(v["xy"]) for v in an["corners"]]
        out.append((poly, an["z_min"] - 0.05, an["suggested_floor_z"] + an["storeys"] * H + 0.3, "annex"))
    return out

# ---------------------------------------------------------------- key-view ray casts
LM_XY = KV["Plaza -> landmark"][1]
LM_G = L.ground_z(*LM_XY)
def eyes_for(a0, a1):
    dx, dy = a1[0] - a0[0], a1[1] - a0[1]; Ln = math.hypot(dx, dy); ux, uy = dx / Ln, dy / Ln; nx, ny = -uy, ux
    pts = [a0, (a0[0] + nx, a0[1] + ny), (a0[0] - nx, a0[1] - ny), (a0[0] + ux, a0[1] + uy), (a0[0] - ux, a0[1] - uy)]
    return pts, (nx, ny)

def targets_for(perp, n=37):
    out = []
    for off in (-2.5, 0.0, 2.5):
        for i in range(n):
            h = LM_H * i / (n - 1)
            out.append((Vector((LM_XY[0] + perp[0] * off, LM_XY[1] + perp[1] * off, LM_G + h)), h, off))
    return out

def cast_all(view, bvhs):
    """returns per-ray records: eye index, target height, blocked_by (None, 'R4:<obj>' or plot id)."""
    a0, a1 = KV[view]
    eyes, perp = eyes_for(a0, a1)
    recs = []
    dg = dg_scene()
    for ei, (ex, ey) in enumerate(eyes):
        e = Vector((ex, ey, scene_ground(ex, ey) + EYE))
        for t, h, off in targets_for(perp):
            d = t - e; dist = d.length - 0.3; dn = d.normalized()
            hit = sc.ray_cast(dg, e, dn, distance=dist)
            blk = ("R4:" + hit[4].name) if hit[0] else None
            best = (hit[1] - e).length if hit[0] else dist
            for k, bv in bvhs.items():
                hh = bv.ray_cast(e, dn, dist)
                if hh[0] is not None and hh[3] < best:
                    best, blk = hh[3], k
            recs.append(dict(eye=ei, h=round(h, 2), off=off, blocked=blk, e=e, t=t))
    return recs

def summarize(recs, ids=None):
    n = len(recs); vis = [r for r in recs if r["blocked"] is None]
    by = {}
    for r in recs:
        if r["blocked"]:
            k = r["blocked"].split(":")[0] if r["blocked"].startswith("R4:") else r["blocked"]
            k = r["blocked"] if r["blocked"].startswith("R4:") else k
            by[k] = by.get(k, 0) + 1
    centre_eye0 = [r for r in recs if r["eye"] == 0 and r["off"] == 0.0]
    vis0 = [r["h"] for r in centre_eye0 if r["blocked"] is None]
    upper = [r for r in recs if r["h"] >= 9.0]
    return dict(rays=n, visible_frac=round(len(vis) / n, 3), upper_half_visible_frac=round(sum(1 for r in upper if r["blocked"] is None) / len(upper), 3),
                eye0_centre_lowest_visible_h=min(vis0) if vis0 else None,
                blocked_by=dict(sorted(by.items(), key=lambda kv: -kv[1])[:8]))

def safe_top(pid, recs, hmin=0.0):
    """lowest z of the eye->target rays (not blocked by R4) where they pass over this plot's footprint: the plot (incl. parapet)
    must stay below it to keep those rays clear."""
    poly = [tuple(v) for v in P[pid]["bld"]]
    xs = [v[0] for v in poly]; ys = [v[1] for v in poly]
    zmin = None
    for r in recs:
        if r["h"] < hmin or (r["blocked"] or "").startswith("R4:"): continue
        e, t = r["e"], r["t"]
        n = int((t - e).length / 0.1)
        for i in range(n + 1):
            q = e.lerp(t, i / n)
            if min(xs) <= q.x <= max(xs) and min(ys) <= q.y <= max(ys) and pip((q.x, q.y), poly):
                zmin = q.z if zmin is None else min(zmin, q.z)
    return None if zmin is None else round(zmin, 2)

def line_dist(pid, view):
    a0, a1 = KV[view]
    polys = [[tuple(v) for v in P[pid]["bld"]]] + [[tuple(v["xy"]) for v in an["corners"]] for an in A["plots"][pid]["annexes"]]
    best = 99.0
    for poly in polys:
        for i in range(len(poly)):
            pa, pb = poly[i], poly[(i + 1) % len(poly)]
            for k in range(41):
                q = (pa[0] + (pb[0] - pa[0]) * k / 40, pa[1] + (pb[1] - pa[1]) * k / 40)
                best = min(best, L.seg_dist_pt(q[0], q[1], a0[0], a0[1], a1[0], a1[1]))
        # a crossing line has distance 0
        for k in range(101):
            q = (a0[0] + (a1[0] - a0[0]) * k / 100, a0[1] + (a1[1] - a0[1]) * k / 100)
            if pip(q, poly): best = 0.0
    return round(best, 2)

def bvh_set(variant=None, only=None):
    out = {}
    for pid in IDS:
        if only is not None and pid not in only: continue
        kw = (variant or {}).get(pid, {})
        polys = plot_solids(pid, **kw)
        verts, faces = [], []
        for poly, z0, z1, _ in polys:
            n = len(poly); b = len(verts)
            verts += [Vector((x, y, z0)) for x, y in poly] + [Vector((x, y, z1)) for x, y in poly]
            faces += [tuple(b + i for i in range(n))[::-1], tuple(b + n + i for i in range(n))] + \
                     [(b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i) for i in range(n)]
        out[pid] = BVHTree.FromPolygons(verts, faces)
    return out

lc_tmp.exclude = True
_dg[0] = None
res = dict(task="A-STAGEA-PLAN-01", blend_md5=blend_md5, landmark=dict(xy=LM_XY, ground_z=round(LM_G, 3), height_m=LM_H, size_m=6.0),
           method=__doc__.strip().splitlines()[-3:], key_views={})
for view in KV:
    a0, a1 = KV[view]
    vr = dict(line=[a0, a1], eye_ground_z=round(scene_ground(*a0), 3), buffer_m=BUF)
    base = cast_all(view, {})
    vr["R4_only"] = summarize(base)
    allp = cast_all(view, bvh_set())
    vr["R4_plus_all20_plain"] = summarize(allp)
    per = {}
    for pid in IDS:
        d = line_dist(pid, view)
        rr = cast_all(view, bvh_set(only=[pid]))
        s = summarize(rr)
        lost = round(vr["R4_only"]["visible_frac"] - s["visible_frac"], 3)
        if d <= 6.0 or lost > 0:
            per[pid] = dict(dist_to_line_m=d, within_buffer=d <= BUF, storeys=P[pid]["storeys"], parapet_top_z=A["plots"][pid]["parapet_top_z"],
                            visible_frac_R4_plus_this=s["visible_frac"], lost_vs_R4=lost,
                            upper_half_lost=round(vr["R4_only"]["upper_half_visible_frac"] - s["upper_half_visible_frac"], 3),
                            safe_top_z_full=safe_top(pid, base), safe_top_z_upper_half=safe_top(pid, base, 9.0))
    vr["per_plot"] = per
    res["key_views"][view] = vr

# variants for plots that infringe a key view (any lost fraction) - E03 explicitly
var_ids = sorted({pid for v in res["key_views"].values() for pid, d in v["per_plot"].items() if d["lost_vs_R4"] > 0} | {"E03"})
res["variants"] = {}
for pid in var_ids:
    vv = {}
    st = P[pid]["storeys"]
    opts = {"plain": {}, f"{st - 1}F": {"storeys": st - 1}} if st > 1 else {"plain": {}}
    if st >= 2:
        for dpt in (2.0, 3.0):
            opts[f"rear_set_top_floor_{dpt:.0f}m"] = {"rear_set": dpt}
        opts["top_floor_off_corridor"] = {"top_off_corridor": True}
    opts["house_off_corridor"] = {"bld_off_corridor": True}
    full = [tuple(v) for v in P[pid]["bld"]]
    rest = off_corridor(full, views_touching(pid))
    for name, kw in opts.items():
        vv[name] = {view: summarize(cast_all(view, bvh_set(variant={pid: kw}, only=[pid]))) for view in KV}
    vv["_footprint"] = dict(views_within_buffer=views_touching(pid), full_m2=round(poly_area(full), 1),
                            outside_corridor_m2=round(poly_area(rest), 1), outside_corridor_poly=[[round(x, 2), round(y, 2)] for x, y in rest])
    res["variants"][pid] = vv

# combined scenarios (all 20 plots present; only the key-view plots change)
SCEN = {"plain_plan": {},
        "E01_E02_E03_1F": {"E01": {"storeys": 1}, "E02": {"storeys": 1}, "E03": {"storeys": 1}},
        "top_floors_off_corridor": {k: {"top_off_corridor": True} for k in ("E01", "E02", "E03")},
        "E01_E03_houses_off_corridor_E02_top_off": {"E01": {"bld_off_corridor": True}, "E03": {"bld_off_corridor": True}, "E02": {"top_off_corridor": True}},
        "E01_E03_houses_off_corridor_1F_E02_top_off": {"E01": {"bld_off_corridor": True, "storeys": 1}, "E03": {"bld_off_corridor": True, "storeys": 1},
                                                        "E02": {"top_off_corridor": True}},
        "RECOMMENDED_E01_off_corridor_2F_E02_1F_E03_1F": {"E01": {"bld_off_corridor": True}, "E02": {"storeys": 1}, "E03": {"storeys": 1}},
        "ALT_E01_off_corridor_2F_E02_1F_E03_open_laje": {"E01": {"bld_off_corridor": True}, "E02": {"storeys": 1}, "E03": {"storeys": 0}}}
res["scenarios"] = {name: {view: summarize(cast_all(view, bvh_set(variant=var))) for view in KV} for name, var in SCEN.items()}
lc_tmp.exclude = False
_dg[0] = None

# ---------------------------------------------------------------- renders
renders = []
def setup_workbench(flat=False):
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "FLAT" if flat else "STUDIO"; sh.color_type = "MATERIAL"
    sh.show_shadows = not flat; sh.show_cavity = not flat
    sh.show_object_outline = True; sh.object_outline_color = (0.05, 0.05, 0.05)
    sc.display.shadow_focus = 0.2
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"; sc.render.image_settings.compression = 95
    sc.render.film_transparent = False; sc.render.resolution_percentage = 100
    sh.background_type = "VIEWPORT"; sh.background_color = (0.70, 0.78, 0.86)

def cam(name, loc, look, lens=24, ortho=None):
    cd = bpy.data.cameras.new(name); cd.clip_start, cd.clip_end = 0.1, 400
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    else: cd.lens = lens
    co = bpy.data.objects.new(name, cd); tmp.objects.link(co); co.location = loc
    co.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return co

def text(body, x, y, z, size, col, face=None, rot=0.0):
    cu = bpy.data.curves.new("T_" + body[:10], "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.materials.append(mat(col))
    ob = bpy.data.objects.new("T_" + body[:10], cu); ob.location = (x, y, z); ob.rotation_euler = (0, 0, rot); tmp.objects.link(ob)
    ob.visible_shadow = False
    if face is not None:
        c = ob.constraints.new("TRACK_TO"); c.target = face; c.track_axis = "TRACK_Z"; c.up_axis = "UP_Y"
    return ob

def strip(name, a, b, w, z, col):
    dx, dy = b[0] - a[0], b[1] - a[1]; Ln = math.hypot(dx, dy); nx, ny = -dy / Ln * w / 2, dx / Ln * w / 2
    return prism(name, [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], z, z + 0.05, col)

def disc(name, x, y, z, rad, col, seg=16):
    return prism(name, [(x + rad * math.cos(2 * math.pi * i / seg), y + rad * math.sin(2 * math.pi * i / seg)) for i in range(seg)], z, z + 0.05, col)

def build_massing():
    for pid in IDS:
        for i, (poly, z0, z1, kind) in enumerate(plot_solids(pid)):
            prism(f"M_{pid}_{i}_{kind}", poly, z0, z1, "plinth" if kind == "plinth" else ("annex" if kind == "annex" else "b" + BATCH[pid]))
        a = A["plots"][pid]
        if a["risers_required"]:
            p = P[pid]; tw = frame(p); dq = p["bld_W"] * p["door_q"]; run = a["step_run_m"]
            dep = min(run, a["recess_depth_m"]) if a["needs_recessed_entrance"] else 0.0
            box = [tw(dq - 0.5, dep), tw(dq + 0.5, dep), tw(dq + 0.5, dep - run), tw(dq - 0.5, dep - run)]
            prism(f"M_{pid}_steps", box, a["door_access_ground"] - 0.05, p["ffl_m"], "step")
    prism("LANDMARK_PROXY_18m", [(LM_XY[0] - 3, LM_XY[1] - 3), (LM_XY[0] + 3, LM_XY[1] - 3), (LM_XY[0] + 3, LM_XY[1] + 3), (LM_XY[0] - 3, LM_XY[1] + 3)],
          LM_G - 0.5, LM_G + LM_H, "landmark")

if not NORENDER:
    CAP.mkdir(parents=True, exist_ok=True)
    build_massing()
    # flat category colours for the existing scene in the master plan: R4 terrain keeps materials, every other R4 mesh grey/green/lilac
    saved = {}
    def recolour():
        for o in bpy.data.objects:
            if o.type != "MESH" or o.name.startswith(("TERRAIN_", "M_", "LANDMARK_", "PLAN_", "T_")) or o.users_collection[0] == tmp: continue
            col = "cl08" if o.name.startswith("CL08_") else ("v2" if o.name.startswith("NEW_") else "grey")
            saved[o.name] = [(s.link, s.material) for s in o.material_slots]
            for s in o.material_slots:
                s.link = "OBJECT"; s.material = mat(col)
    def restore():
        for n, sl in saved.items():
            o = bpy.data.objects[n]
            for s, (lk, m) in zip(o.material_slots, sl):
                s.material = m if lk == "OBJECT" else None; s.link = lk
    recolour()
    setup_workbench(flat=True)
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1600
    ZT = 24.0
    lab = []
    for pid in IDS:
        p, a = P[pid], A["plots"][pid]
        c = p["centre"]
        flags = []
        if a["needs_recessed_entrance"]: flags.append(f"RECESS {a['recess_depth_m']:.2f}")
        if a["terrain_cut"]["max_cut_m"] > 0.15: flags.append(f"CUT {a['terrain_cut']['max_cut_m']:.2f}")
        if any("points_inside_footprint" in e for e in a["clearances"]["retaining_wall"]): flags.append("RET.WALL IN")
        if any("points_inside_footprint" in e for e in a["clearances"]["cable"]): flags.append("CABLE THRU")
        if a["route_flag"] != "ok": flags.append("ROUTE " + a["route_flag"].split("<")[0])
        if a["risers_required"] != a["risers_plan"]: flags.append(f"RISERS {a['risers_plan']}>{a['risers_required']}")
        lab.append(text(f"{pid} {p['storeys']}F", c[0], c[1] + 0.45, ZT, 0.85, "black"))
        lab.append(text(f"FFL {p['ffl_m']:.2f} R{a['risers_required']}", c[0], c[1] - 0.45, ZT, 0.5, "black"))
        for i, fl in enumerate(flags):
            lab.append(text(fl, c[0], c[1] - 1.1 - 0.6 * i, ZT, 0.5, "red"))
    for sm in A["seams"]:
        pa = [tuple(v) for v in (P[sm["a"].split(":")[0]]["bld"])]
        if sm["kind"] == "shared_wall" and sm["seam_ends"]:
            a_, b_ = sm["seam_ends"]; strip(f"PLAN_SEAM_{sm['a']}_{sm['b']}", a_[:2], b_[:2], 0.35, ZT - 1, "red")
            if sm["ffl_step_m"]:
                lab.append(text(f"dFFL {sm['ffl_step_m']:.2f}", (a_[0] + b_[0]) / 2 + 1.0, (a_[1] + b_[1]) / 2 + 0.8, ZT, 0.45, "red"))
        elif sm["kind"].startswith("sliver"):
            ca = P[sm["a"].split(":")[0]]["centre"]; cb = P[sm["b"].split(":")[0]]["centre"]
            mx, my = (ca[0] + cb[0]) / 2, (ca[1] + cb[1]) / 2
            disc(f"PLAN_WEDGE_{sm['a']}_{sm['b']}", mx, my, ZT - 1.2, 0.45, "orange")
            lab.append(text(f"sliver {sm['min_gap_m']:.2f}m", mx, my - 0.8, ZT, 0.42, "orange"))
    for view, (a0, a1) in KV.items():
        strip(f"PLAN_KV_{view[:4]}", a0, a1, 0.18, ZT - 1, "yellow")
        dx, dy = a1[0] - a0[0], a1[1] - a0[1]; Ln = math.hypot(dx, dy)
        for s_ in (-1, 1):
            nx, ny = -dy / Ln * BUF * s_, dx / Ln * BUF * s_
            strip(f"PLAN_KVB_{view[:4]}{s_}", (a0[0] + nx, a0[1] + ny), (a1[0] + nx, a1[1] + ny), 0.06, ZT - 1, "yellow")
        lab.append(text(view.replace("->", "to"), a0[0] + dx * 0.35 + 1.2, a0[1] + dy * 0.35 - 0.8, ZT, 0.5, "black", rot=math.atan2(dy, dx)))
    for i in range(len(ROUTE) - 1):
        strip(f"PLAN_ROUTE_{i}", ROUTE[i], ROUTE[i + 1], 0.22, ZT - 1.1, "green")
        disc(f"PLAN_WP_{i}", ROUTE[i][0], ROUTE[i][1], ZT - 1.0, 0.28, "green")
    lab.append(text("route self-test (39 checks)", 33.0, 12.0, ZT, 0.5, "green"))
    for cid, (cx, cy), _, _ in L.CONNECTIONS:
        disc(f"PLAN_C_{cid}", min(max(cx, 0.6), 59.4), min(max(cy, 0.6), 59.4), ZT - 1.0, 0.5, "black")
        lab.append(text(cid, min(max(cx, 1.6), 58.4), min(max(cy, 1.6), 58.4), ZT, 0.5, "black"))
    lab.append(text("Blue 5A  Orange 5B  Magenta 5C  Green-grey CL08  Lilac V2  Grey R1/R4  Cyan landmark proxy", 30.0, -1.2, ZT, 0.62, "black"))
    strip("PLAN_SCALE", (1.0, 61.0), (11.0, 61.0), 0.3, ZT - 1, "black"); lab.append(text("10 m", 6.0, 61.8, ZT, 0.6, "black"))
    lab.append(text("N ^", 58.0, 61.6, ZT, 0.7, "black"))
    co = cam("CAM_top", (30.0, 30.3, 80.0), (30.0, 30.3, 0.0), ortho=65.0)
    sc.camera = co
    sc.render.filepath = str(CAP / "stagea_01_master_plan_60x60.png")
    bpy.ops.render.render(write_still=True); renders.append(sc.render.filepath)
    for ob in lab: bpy.data.objects.remove(ob, do_unlink=True)
    for ob in list(tmp.objects):
        if ob.name.startswith("PLAN_"): bpy.data.objects.remove(ob, do_unlink=True)
    restore()
    # --- eye-level / overview previews
    setup_workbench(flat=False)
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    def cen(ids): return (sum(P[i]["centre"][0] for i in ids) / len(ids), sum(P[i]["centre"][1] for i in ids) / len(ids))
    c3 = cen(["B03", "B04"]); c10 = cen(["D05", "D06", "E03", "E02"])
    views = [("stagea_02_eye_RuaPrincipal_east_CL03_kiosks.png", (1.5, 9.4), (20.0, 9.6, 2.6), 16, IDS),
             ("stagea_03_eye_RuaS4_north_CL10_E02_E03.png", (42.7, 43.0), (44.5, 54.0, 6.5), 14, IDS),
             ("stagea_04_eye_RuaDoAlto_to_landmark_keyview.png", KV["Rua do Alto -> landmark"][0], (LM_XY[0], LM_XY[1], LM_G + 9.0), 14, IDS)]
    for fname, (ex, ey), look, lens, ids in views:
        co = cam("CAM_" + fname[7:16], (ex, ey, scene_ground(ex, ey) + EYE), look, lens=lens)
        sc.camera = co
        tl = [text(pid, P[pid]["centre"][0], P[pid]["centre"][1], A["plots"][pid]["parapet_top_z"] + 0.9, 0.55, "black", face=co) for pid in ids]
        tl.append(text("landmark 18 m", LM_XY[0], LM_XY[1], LM_G + LM_H + 1.0, 0.9, "black", face=co))
        sc.render.filepath = str(CAP / fname)
        bpy.ops.render.render(write_still=True); renders.append(sc.render.filepath)
        for ob in tl: bpy.data.objects.remove(ob, do_unlink=True)
    co = cam("CAM_overview", (-14.0, -16.0, 42.0), (31.0, 31.0, 2.0), lens=26)
    sc.camera = co
    tl = [text(pid, P[pid]["centre"][0], P[pid]["centre"][1], A["plots"][pid]["parapet_top_z"] + 1.2, 1.0, "black", face=co) for pid in IDS]
    sc.render.filepath = str(CAP / "stagea_05_overview_southwest_elevated.png")
    bpy.ops.render.render(write_still=True); renders.append(sc.render.filepath)
    for ob in tl: bpy.data.objects.remove(ob, do_unlink=True)

res["renders"] = [dict(file=str(Path(r_).relative_to(ROOT)).replace("\\", "/"), bytes=Path(r_).stat().st_size) for r_ in renders]
SL.check(ROOT)
assert hashlib.md5(Path(bpy.data.filepath).read_bytes()).hexdigest() == blend_md5   # in-memory changes only; never saved
(OUT / "stagea_landmark_raycast.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
print("STAGEA_PREVIEW_OK", len(renders))
