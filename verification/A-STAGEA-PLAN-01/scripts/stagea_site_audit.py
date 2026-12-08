"""A-STAGEA-PLAN-01 - deterministic site / elevation / riser / seam / clearance audit of the 20 remaining Plot Plan R2 plots.

READ-ONLY. Run headless; the .blend is opened and NEVER saved:
  blender -b blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend --factory-startup --python-exit-code 1 \
          --python verification/A-STAGEA-PLAN-01/scripts/stagea_site_audit.py
Writes verification/A-STAGEA-PLAN-01/data/stagea_site_audit.{json,csv,md}.

Ground truth = ray cast (top-most hit) on the evaluated TERRAIN_* meshes of R4 (world space); the analytic
neighborhood_layout_v3.ground_z is reported beside it. The layout module is loaded through the A-CL08-PILOT-01B
_safe_layout guard, so the tracked src/_layout_v3.pkl can never be rewritten (asserted before and after).
Methods reuse verification/A-CL08-PILOT-01/phase4a/cl08_site_audit.py (seams, wedge area, street clearance, unit FFL rule).
"""
import bpy, json, math, hashlib, sys, csv
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = Path(bpy.path.abspath("//")).resolve().parents[1]
assert bpy.data.filepath.endswith("favela_neighborhood_composition_v2_integrated_r4_cl08.blend")
OUT = ROOT / "verification" / "A-STAGEA-PLAN-01" / "data"
sys.path.insert(0, str(ROOT / "verification" / "A-CL08-PILOT-01" / "phase4b" / "scripts"))
import _safe_layout as SL  # noqa: E402
L = SL.install(ROOT)

IDS_HOME = ["B01", "B02", "B03", "B04", "C01", "C02", "C03", "C04", "D05", "D06", "E01", "E02", "E03", "F01", "F02"]
IDS_KIOSK = ["A01", "A02", "A03", "A04", "A05"]
IDS = IDS_HOME + IDS_KIOSK
BATCH = {**{k: "5A" for k in ("B01", "B02", "B03", "B04", "D05", "D06")},
         **{k: "5B" for k in ("C01", "C02", "C03", "C04", "E01", "E02", "E03", "F01", "F02")},
         **{k: "5C" for k in IDS_KIOSK}}
CLUSTERS = {"CL01": ["B01", "B02"], "CL03": ["B03", "B04"], "CL10": ["D05", "D06"]}
SPECIAL = {"B02": "4.6 m through-block, 3F", "F02": "4.6 m through-block", "D06": "4.6 x 5.6 m attached",
           "C03": "wide-shallow", "E01": "wide-shallow", "A01": "3.0 m kiosk on ~1.03 m fall"}
H, PARAPET, RISER_MAX, TREAD, EYE = 2.95, 0.95, 0.18, 0.30, 1.675
DOOR_W = 1.0
ROUTE = [(25.45, 19.2), (27.6, 16.3), (28.5, 16.3), (23.4, 16.3), (22.6, 16.3), (21.45, 16.0), (21.45, 13.5), (21.5, 10.6),
         (34.0, 10.4), (39.5, 10.6), (42.9, 10.6), (42.9, 12.15), (42.9, 13.4), (41.6, 13.9), (42.9, 12.4), (42.9, 10.5),
         (47.2, 10.9), (48.5, 11.0), (53.6, 12.6), (53.9, 16.0), (53.9, 18.2), (52.0, 18.2), (49.6, 18.2), (48.0, 18.2)]
ROUTE_SRC = "unity/FavelaURPTest/Assets/Favela/Scripts/PlayableSelfTestCompV2R1.cs (Steer/Visit waypoints, Blender x,y; 39 checks)"

plan = json.loads((ROOT / "plans" / "stageA_plot_plan_r2.json").read_text(encoding="utf-8"))
P = {p["id"]: p for p in plan["plots"]}
blend_md5 = hashlib.md5(Path(bpy.data.filepath).read_bytes()).hexdigest()

def r(v, n=3): return None if v is None else round(float(v), n)

# ---------------------------------------------------------------- terrain BVHs (top-most hit over all TERRAIN_* meshes)
dg = bpy.context.evaluated_depsgraph_get()
def bvh_of(ob):
    ev = ob.evaluated_get(dg); me = ev.to_mesh(); mw = ob.matrix_world
    verts = [mw @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys)
TERRAINS = {o.name: bvh_of(o) for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith("TERRAIN_")}

def gz_src(x, y):
    best = (None, None)
    for n, t in TERRAINS.items():
        hit = t.ray_cast(Vector((x, y, 80.0)), Vector((0, 0, -1)))
        if hit[0] is not None and (best[0] is None or hit[0].z > best[0]):
            best = (hit[0].z, n)
    return best
def gz(x, y):
    z = gz_src(x, y)[0]
    return round(z, 3) if z is not None else None
def az(x, y): return round(L.ground_z(x, y), 3)

# ---------------------------------------------------------------- 2D helpers (python, as Phase 4A) + numpy versions
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def sdist(p, a, b): return L.seg_dist_pt(p[0], p[1], a[0], a[1], b[0], b[1])
def edges(poly): return [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]
def pip(p, poly): return L.pip(p[0], p[1], poly)
def samples_edge(a, b, step=0.05):
    n = max(1, int(math.dist(a, b) / step))
    return [lerp(a, b, i / n) for i in range(n + 1)]
def poly_poly(p, q):
    return min(sdist(s, a, b) for e in edges(p) for s in samples_edge(*e, 0.05) for a, b in edges(q))
def grid(poly, step=0.25):
    xs, ys = [v[0] for v in poly], [v[1] for v in poly]
    out, x = [], min(xs)
    while x <= max(xs) + 1e-9:
        y = min(ys)
        while y <= max(ys) + 1e-9:
            if pip((x, y), poly): out.append((x, y))
            y += step
        x += step
    return out + list(poly)

def np_poly_dist(pts, poly):
    """pts (N,2) -> distance to polygon boundary, 0 inside."""
    pts = np.asarray(pts, float)
    if len(pts) == 0: return np.zeros(0)
    P0 = np.array(poly, float); P1 = np.roll(P0, -1, axis=0)
    d = np.full(len(pts), np.inf)
    inside = np.zeros(len(pts), bool)
    for a, b in zip(P0, P1):
        ab = b - a; t = np.clip(((pts - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
        d = np.minimum(d, np.linalg.norm(pts - (a + t[:, None] * ab), axis=1))
        cond = ((a[1] > pts[:, 1]) != (b[1] > pts[:, 1]))
        xint = a[0] + (pts[:, 1] - a[1]) * (b[0] - a[0]) / np.where(b[1] - a[1] == 0, 1e-12, b[1] - a[1])
        inside ^= cond & (pts[:, 0] < xint)
    np_poly_dist.last_inside_depth = np.where(inside, d, 0.0)   # depth of each inside point below the footprint boundary
    d[inside] = 0.0
    return d

def frame(p):
    o, ax, ay = p["origin"], p["x_axis"], p["y_axis"]
    return lambda lx, ly: (o[0] + ax[0] * lx + ay[0] * ly, o[1] + ax[1] * lx + ay[1] * ly)

def street_clear(poly, step=0.1):
    best = {}
    for st in L.STREETS:
        m = 99.0
        for k in range(len(st.pts) - 1):
            a, b = st.pts[k], st.pts[k + 1]
            hw = st.hw(st.cum[k])
            for e in edges(poly):
                for s in samples_edge(*e, step):
                    m = min(m, sdist(s, a, b) - hw)
        best[st.id] = r(m, 2)
    return dict(sorted(best.items(), key=lambda kv: kv[1])[:3])

def street_val_min(pt):
    """signed clearance of one point to the nearest street edge (negative = inside the carriageway) and that street id."""
    best = (99.0, None)
    for st in L.STREETS:
        for k in range(len(st.pts) - 1):
            v = sdist(pt, st.pts[k], st.pts[k + 1]) - st.hw(st.cum[k])
            if v < best[0]: best = (v, st.id)
    return best

# ---------------------------------------------------------------- neighbour point clouds (R4 scene, grouped by class)
def group_of(ob):
    n = ob.name
    cols = [c.name for c in ob.users_collection]
    if n.startswith(("TERRAIN_", "FX_", "FIG_", "ALLEY_Decals")): return None
    if ob.type == "CURVE" or n in ("PROP_Electrical_Cable_Black", "PROP_Passage_Cable_Black"): return ("cable", n)
    if n.startswith("STAIR_"): return ("stair", n)
    if n.startswith("WALL_"): return ("retaining_wall", n)
    if n.startswith("BLD_M1_") or "MKT_Interior_V2" in cols or n.startswith("SIGN_M1"): return ("building", "Mercadinho_V2/" + n)
    for c in cols:
        if c.startswith("NEW_") and c not in ("NEW_Service_Cables",): return ("building", "V2_" + c[4:] + "/" + n)
        if c.startswith("CL08_"): return ("building", "CL08/" + n)
    if n.startswith("BLD_Residential_"): return ("building", "R1_" + "_".join(n.split("_")[:3]) + "/" + n)
    if n.startswith(("PROP_", "SIGN_")): return ("prop", n)
    if ob.type == "MESH": return ("other", n)
    return None

def obj_points(ob, step=0.25):
    if ob.type == "CURVE":
        ev = ob.evaluated_get(dg); me = ev.to_mesh()
    elif ob.type == "MESH":
        ev = ob.evaluated_get(dg); me = ev.to_mesh()
    else:
        return np.zeros((0, 3))
    nv = len(me.vertices)
    if nv == 0:
        ev.to_mesh_clear(); return np.zeros((0, 3))
    co = np.empty(nv * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    ne = len(me.edges); ed = np.empty(ne * 2, int); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    ev.to_mesh_clear()
    M = np.array(ob.matrix_world)
    co = co @ M[:3, :3].T + M[:3, 3]
    pts = [co]
    if ne:
        a, b = co[ed[:, 0]], co[ed[:, 1]]
        n = np.maximum(1, np.ceil(np.linalg.norm((b - a)[:, :2], axis=1) / step).astype(int))
        idx = np.repeat(np.arange(ne), n)
        t = np.concatenate([np.arange(k) / k for k in n])
        pts.append(a[idx] + (b[idx] - a[idx]) * t[:, None])
    return np.vstack(pts)

GROUPS = {}
for ob in bpy.context.scene.objects:
    g = group_of(ob)
    if not g: continue
    pts = obj_points(ob)
    if len(pts):
        GROUPS.setdefault(g, []).append(pts)
GROUPS = {k: np.vstack(v) for k, v in GROUPS.items()}

def clearances(poly, top_z=None, pad=6.0):
    xs = [v[0] for v in poly]; ys = [v[1] for v in poly]
    res = {"building": [], "stair": [], "retaining_wall": [], "cable": [], "prop": [], "other": []}
    for (cls, name), pts in GROUPS.items():
        m = (pts[:, 0] > min(xs) - pad) & (pts[:, 0] < max(xs) + pad) & (pts[:, 1] > min(ys) - pad) & (pts[:, 1] < max(ys) + pad)
        if not m.any(): continue
        sub = pts[m]
        d = np_poly_dist(sub[:, :2], poly)
        e = dict(object=name, clear_m=r(d.min(), 2))
        ins = d == 0
        if ins.any():
            e["points_inside_footprint"] = int(ins.sum())
            e["inside_z_range"] = [r(sub[ins, 2].min(), 2), r(sub[ins, 2].max(), 2)]
            e["max_penetration_m"] = r(np_poly_dist.last_inside_depth.max(), 2)
        if cls == "cable":
            near = d < 0.6
            if near.any() and top_z is not None:
                e["min_cable_z_within_0p6m"] = r(sub[near, 2].min(), 2)
                e["cable_minus_parapet_top_m"] = r(sub[near, 2].min() - top_z, 2)
        res[cls].append(e)
    for k in res:
        res[k] = sorted(res[k], key=lambda e: e["clear_m"])[:6 if k == "building" else 4]
    return res

ROUTE_PTS = np.array([s for a, b in zip(ROUTE[:-1], ROUTE[1:]) for s in samples_edge(a, b, 0.1)])
def route_clear(poly):
    d = np_poly_dist(ROUTE_PTS, poly)
    i = int(np.argmin(d))
    return r(d[i], 2), [r(ROUTE_PTS[i][0], 2), r(ROUTE_PTS[i][1], 2)]

def conn_clear(poly):
    out = sorted(((r(np_poly_dist([c[1]], poly)[0], 2), c[0]) for c in L.CONNECTIONS))
    return [dict(id=c, clear_m=d) for d, c in out[:2]]

# ---------------------------------------------------------------- per plot
audit = dict(task="A-STAGEA-PLAN-01", source_blend="blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend",
             blend_md5=blend_md5, plan="plans/stageA_plot_plan_r2.json",
             method=dict(terrain="top-most ray hit on evaluated TERRAIN_* meshes of R4 (world)", analytic="neighborhood_layout_v3.ground_z",
                         floor_to_floor_m=H, parapet_m=PARAPET, riser_max_m=RISER_MAX, tread_m=TREAD, door_w_m=DOOR_W,
                         footprint_grid_m=0.25, eye_m=EYE, route_source=ROUTE_SRC,
                         neighbour_points="mesh vertices + edge samples every 0.25 m, grouped by object class"),
             plots={}, seams=[], v2_party_walls={}, special_plots=SPECIAL)
rows = []
for pid in IDS:
    p = P[pid]
    bld = [tuple(v) for v in p["bld"]]
    tw = frame(p)
    W, D = p["bld_W"], p["bld_D"]
    names = ["front_left", "front_right", "back_right", "back_left"]
    corners = {}
    for n, v in zip(names, bld):
        z, src = gz_src(*v)
        corners[n] = dict(xy=[r(v[0], 2), r(v[1], 2)], z=r(z), z_analytic=az(*v), terrain_obj=src)
    gpts = grid(bld)
    g = [gz(*s) for s in gpts]
    zmin, zmax = min(g), max(g)
    ffl = p["ffl_m"]
    cut_pts = [z for z in g if z > ffl]
    door = tw(W * p["door_q"], 0.0)
    da = tuple(p["door_access"])
    z_door = gz(*da)
    rise = ffl - z_door
    n_r = max(1, math.ceil(rise / RISER_MAX - 1e-9)) if rise > 0.02 else 0
    run = n_r * TREAD
    # outward steps: DOOR_W wide, from the facade (y=0) out to y=-run
    dq = W * p["door_q"]
    step_box = [tw(dq - DOOR_W / 2, 0.0), tw(dq + DOOR_W / 2, 0.0), tw(dq + DOOR_W / 2, -run), tw(dq - DOOR_W / 2, -run)] if run else None
    step_street = None
    if step_box:
        sv = [street_val_min(s) for e in edges(step_box) for s in samples_edge(*e, 0.05)]
        step_street = min(sv)
    # free depth in front of the door before the street carriageway (march along -y)
    free = None
    for k in range(0, 61):
        yy = -0.05 * k
        if street_val_min(tw(dq, yy))[0] < 0:
            free = r(-yy, 2); break
    step_cl = clearances(step_box) if step_box else None
    step_obstr = []
    if step_cl:
        for cls in ("building", "stair", "retaining_wall", "prop"):
            for e in step_cl[cls]:
                if e["clear_m"] < 0.05: step_obstr.append(dict(cls=cls, **e))
    intrudes_street = bool(step_street and step_street[0] < 0)
    needs_recess = intrudes_street or bool(step_obstr)
    recess_depth = r(min(run, max(0.0, run - (free or 0.0) + 0.10)) if intrudes_street else (run if step_obstr else 0.0), 2)
    top = ffl + p["storeys"] * H
    ann = []
    for a in p["annexes"]:
        poly = [tuple(v) for v in a["poly"]]
        ga = [gz(*s) for s in grid(poly)]
        ann.append(dict(kind=a["kind"], W=a["W"], D=a["D"], storeys=a["storeys"],
                        corners=[dict(xy=[r(v[0], 2), r(v[1], 2)], z=gz(*v)) for v in poly],
                        z_min=min(ga), z_max=max(ga), slope_m=r(max(ga) - min(ga)),
                        suggested_floor_z=r(max(ffl - 0.15, max(ga) + 0.10)),
                        street_clear=street_clear(poly), route_clear_m=route_clear(poly)[0],
                        clearances=clearances(poly, ffl + a["storeys"] * H + 0.3)))
    # FFL rule of favela_res.site.unit_ffl re-evaluated on the R4 terrain mesh
    front = [gz(*tw(W * i / 8, -0.4)) for i in range(9)]
    allg = [gz(*tw(W * i / 8, D * j / 8)) for i in range(9) for j in range(9)]
    ffl_rule = r(max(max(front) + 0.12, max(allg) - 0.45))
    rc, rc_at = route_clear(bld)
    cl = clearances(bld, top + PARAPET)
    pl = dict(
        batch=BATCH[pid], cluster=p["cluster"], street=p["street"], family=p["family"], use=p["use"], storeys=p["storeys"],
        storeys_uncapped=p["storeys_uncapped"], units=p["units"], W=W, D=D, angle_deg=p["angle_deg"], party_plan=p["party"],
        through_block=p["through_block"], key_view_plan=p["key_view"], flags_plan=p["flags"], special=SPECIAL.get(pid),
        corners=corners, terrain_min=zmin, terrain_max=zmax, slope_under_building_m=r(zmax - zmin),
        plan_ground_front=p["ground_front_m"], plan_slope=p["slope_under_building_m"],
        ffl_plan=ffl, ffl_unit_rule_r4=ffl_rule, ffl_delta_rule_minus_plan=r(ffl_rule - ffl),
        plinth_depth_max_m=r(ffl - zmin), plinth_depth_min_m=r(ffl - zmax),
        terrain_cut=dict(present=bool(cut_pts), max_cut_m=r(max(cut_pts) - ffl) if cut_pts else 0.0,
                         share_of_footprint=r(len(cut_pts) / len(g), 2)),
        door_facade_xy=[r(door[0], 2), r(door[1], 2)], door_facade_ground=gz(*door), door_access_xy=list(da), door_access_ground=z_door,
        entrance_rise_m=r(rise), risers_plan=p["entrance_risers"], risers_required=n_r, riser_h_m=r(rise / n_r) if n_r else 0.0,
        step_run_m=r(run, 2), free_depth_door_to_carriageway_m=free,
        step_street_clear_m=r(step_street[0], 2) if step_street else None, step_street=step_street[1] if step_street else None,
        step_obstructions=step_obstr, intrudes_street=intrudes_street, needs_recessed_entrance=needs_recess,
        recess_depth_m=recess_depth,
        door_to_street_m_plan=p["door_to_street_m"], roof_slab_top_z=r(top), parapet_top_z=r(top + PARAPET),
        height_above_low_ground_m=r(top + PARAPET - zmin),
        street_clear=street_clear(bld), route_clear_m=rc, route_nearest_xy=rc_at,
        route_flag=("CONFLICT" if rc < 0.05 else "camera-buffer<2.0m" if rc < 2.0 else "ok"),
        connections=conn_clear(bld), clearances=cl, annexes=ann)
    audit["plots"][pid] = pl
    b_min = f'{cl["building"][0]["clear_m"]} {cl["building"][0]["object"].split("/")[-1]}' if cl["building"] else None
    rows.append(dict(plot=pid, batch=pl["batch"], cluster=pl["cluster"], family=pl["family"], storeys=pl["storeys"], W=W, D=D,
                     z_fl=corners["front_left"]["z"], z_fr=corners["front_right"]["z"], z_br=corners["back_right"]["z"], z_bl=corners["back_left"]["z"],
                     terrain_min=zmin, terrain_max=zmax, slope=pl["slope_under_building_m"], ffl_plan=ffl, ffl_rule_r4=ffl_rule,
                     plinth_max=pl["plinth_depth_max_m"], plinth_min=pl["plinth_depth_min_m"], cut_max=pl["terrain_cut"]["max_cut_m"],
                     rise=pl["entrance_rise_m"], risers_plan=pl["risers_plan"], risers_req=n_r, riser_h=pl["riser_h_m"], step_run=pl["step_run_m"],
                     free_front=free, step_street_clear=pl["step_street_clear_m"], recess=needs_recess, recess_depth=recess_depth,
                     street_min=min(pl["street_clear"].values()), bld_clear_min=b_min,
                     stair_clear=cl["stair"][0]["clear_m"] if cl["stair"] else None,
                     wall_clear=cl["retaining_wall"][0]["clear_m"] if cl["retaining_wall"] else None,
                     cable_clear=cl["cable"][0]["clear_m"] if cl["cable"] else None,
                     route_clear=rc, conn=f'{pl["connections"][0]["id"]} {pl["connections"][0]["clear_m"]}', parapet_top=pl["parapet_top_z"]))

# ---------------------------------------------------------------- solids for seams: remaining plots + annexes, CL08 plan solids, V2 footprints
solids = {}
for pid in IDS + ["D01", "D02", "D03", "D04"]:
    solids[pid] = [tuple(v) for v in P[pid]["bld"]]
    for a in P[pid]["annexes"]:
        solids[f"{pid}:{a['kind']}"] = [tuple(v) for v in a["poly"]]
V2 = {}
for n in ("W1", "W2", "S1", "S2", "S3", "S4", "E1", "E2"):
    w = bpy.data.objects[f"NEW_{n}_Walls"]
    co = np.array([v.co[:] for v in w.data.vertices])
    x0, y0, x1, y1 = co[:, 0].min(), co[:, 1].min(), co[:, 0].max(), co[:, 1].max()
    mw = w.matrix_world
    V2[n] = dict(local=(x0, y0, x1, y1, co[:, 2].min(), co[:, 2].max()), mw=mw)
    solids[f"V2_{n}"] = [tuple((mw @ Vector((x, y, 0))).xy) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]

def wedge_area(A, B):
    xs = [v[0] for v in A + B]; ys = [v[1] for v in A + B]
    cnt = 0
    for s in grid([(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))], 0.1):
        if pip(s, A) or pip(s, B): continue
        da = min(sdist(s, a, b) for a, b in edges(A)); db = min(sdist(s, a, b) for a, b in edges(B))
        if da < 2.5 and db < 2.5 and da + db < 2.6: cnt += 1
    return r(cnt * 0.01, 1)

def bbox_gap(A, B):
    ax0, ay0 = min(v[0] for v in A), min(v[1] for v in A); ax1, ay1 = max(v[0] for v in A), max(v[1] for v in A)
    bx0, by0 = min(v[0] for v in B), min(v[1] for v in B); bx1, by1 = max(v[0] for v in B), max(v[1] for v in B)
    return max(bx0 - ax1, ax0 - bx1, by0 - ay1, ay0 - by1, 0)

keys = list(solids)
remaining = set(IDS)
for i in range(len(keys)):
    for j in range(i + 1, len(keys)):
        ka, kb = keys[i], keys[j]
        oa, ob_ = ka.split(":")[0], kb.split(":")[0]
        if oa not in remaining and ob_ not in remaining: continue
        if oa == ob_: continue
        A, B = solids[ka], solids[kb]
        if bbox_gap(A, B) > 1.5: continue
        d = poly_poly(A, B)
        if d > 1.5: continue
        shared, seg_pts = 0.0, []
        for e in edges(A):
            ss = samples_edge(*e, 0.05)
            on = [s for s in ss if min(sdist(s, a, b) for a, b in edges(B)) < 0.03]
            if len(on) > 1:
                shared += (len(on) - 1) * math.dist(*e) / (len(ss) - 1)
                seg_pts += [on[0], on[-1]]
        ea = min(edges(A), key=lambda e: min(sdist(s, *eb) for eb in edges(B) for s in samples_edge(*e, 0.2)))
        eb = min(edges(B), key=lambda e: min(sdist(s, *ea) for s in samples_edge(*e, 0.2)))
        va = (ea[1][0] - ea[0][0], ea[1][1] - ea[0][1]); vb = (eb[1][0] - eb[0][0], eb[1][1] - eb[0][1])
        ang = math.degrees(math.acos(min(1, abs(va[0] * vb[0] + va[1] * vb[1]) / (math.hypot(*va) * math.hypot(*vb)))))
        def fflof(k):
            k0 = k.split(":")[0]
            return P[k0]["ffl_m"] if k0 in P and ":" not in k else None
        fa, fb = fflof(ka), fflof(kb)
        kind = "shared_wall" if shared >= 1.0 else ("point_contact" if d < 0.08 else ("sliver_gap<0.9m" if d < 0.9 else "gap"))
        cl_ = next((c for c, m in CLUSTERS.items() if oa in m and ob_ in m), None)
        sm = dict(a=ka, b=kb, cluster=cl_, min_gap_m=r(d, 3), shared_len_m=r(shared, 2), edge_angle_deg=r(ang, 1), kind=kind,
                  seam_ends=[[r(s[0], 2), r(s[1], 2), gz(*s)] for s in seg_pts[:2]] if seg_pts else [],
                  ffl_step_m=r(abs(fa - fb)) if fa is not None and fb is not None else None)
        if kind != "shared_wall":
            sm["open_wedge_m2_within_2p5m"] = wedge_area(A, B)
        audit["seams"].append(sm)

# ---------------------------------------------------------------- V2 party walls: empirical blank check (horizontal ray grid on each party face)
def obj_bvh_local(ob):
    me = ob.data
    return BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
for n, info in V2.items():
    party = plan["v2_units_kept"][n]["party"]
    x0, y0, x1, y1, z0, z1 = info["local"]
    walls = bpy.data.objects[f"NEW_{n}_Walls"]
    bw = obj_bvh_local(walls)
    mw_inv = walls.matrix_world.inverted()
    others = {}
    for part in ("Openings", "Details", "Structure", "Roof"):
        ob = bpy.data.objects.get(f"NEW_{n}_{part}")
        if ob:
            others[part] = (BVHTree.FromPolygons([mw_inv @ (ob.matrix_world @ v.co) for v in ob.data.vertices],
                                                 [tuple(pp.vertices) for pp in ob.data.polygons]))
    res = {}
    for side in ("left", "right", "back", "front"):
        if side == "left":   o_, dirv, span = (lambda u, z: Vector((x0 - 0.6, u, z))), Vector((1, 0, 0)), (y0, y1)
        elif side == "right": o_, dirv, span = (lambda u, z: Vector((x1 + 0.6, u, z))), Vector((-1, 0, 0)), (y0, y1)
        elif side == "back": o_, dirv, span = (lambda u, z: Vector((u, y1 + 0.6, z))), Vector((0, -1, 0)), (x0, x1)
        else:                o_, dirv, span = (lambda u, z: Vector((u, y0 - 0.6, z))), Vector((0, 1, 0)), (x0, x1)
        reach = max(x1 - x0, y1 - y0) + 1.2
        n_tot = n_wall = n_none = n_setback = n_hole = n_struct_face = 0
        hits = {k: 0 for k in others}
        cols = {}
        u = span[0] + 0.25
        while u < span[1] - 0.25:
            z = max(z0, 0.0) + 0.25
            while z < z1 - 0.25:
                n_tot += 1
                h = bw.ray_cast(o_(u, z), dirv, reach)
                cls_ = "none" if h[0] is None else ("face" if h[3] <= 0.6 + 0.35 else "deeper")
                closed_by = None
                for k, t in others.items():
                    hh = t.ray_cast(o_(u, z), dirv, 0.6 + 0.30)
                    if hh[0] is not None and (h[0] is None or hh[3] <= h[3] + 0.02):
                        hits[k] += 1
                        if k in ("Structure", "Openings") and cls_ != "face": closed_by = k
                if cls_ != "face" and closed_by == "Structure":
                    n_struct_face += 1; cls_ = "face_structure"
                cols.setdefault(round(u, 2), []).append((z, cls_))
                z += 0.2
            u += 0.2
        for u_, zs in cols.items():
            fz = [z for z, c in zs if c in ("face", "face_structure")]
            for z, c in zs:
                if c in ("face", "face_structure"): n_wall += 1
                elif fz and min(fz) < z < max(fz): n_hole += 1      # open between closed rays above and below = a hole in the face
                elif c == "deeper": n_setback += 1
                else: n_none += 1
        res[side] = dict(party=side in party, rays=n_tot, wall_at_face=n_wall, setback_or_partial_floor=n_setback,
                         above_or_beside_wall=n_none, interior_holes=n_hole,
                         openings_hits=hits.get("Openings", 0), details_hits=hits.get("Details", 0),
                         structure_hits=hits.get("Structure", 0), face_closed_by_structure=n_struct_face,
                         blank=(hits.get("Openings", 0) == 0 and n_hole == 0))
    # what each party side faces in the plan (nearest remaining plot / CL08 solid)
    fac = {}
    for side in party:
        mid = {"left": ((x0 - 0.05), (y0 + y1) / 2), "right": ((x1 + 0.05), (y0 + y1) / 2), "back": ((x0 + x1) / 2, (y1 + 0.05)),
               "front": ((x0 + x1) / 2, (y0 - 0.05))}[side]
        wpt = (info["mw"] @ Vector((mid[0], mid[1], 0))).xy
        near = sorted((r(np_poly_dist([tuple(wpt)], poly)[0], 2), k) for k, poly in solids.items() if not k.startswith("V2_"))[:2]
        fac[side] = dict(face_mid_xy=[r(wpt.x, 2), r(wpt.y, 2)], nearest_plan_solids=[dict(solid=k, dist_m=d) for d, k in near])
    audit["v2_party_walls"][n] = dict(party_plan=party, family=plan["v2_units_kept"][n]["family"], sides=res, party_faces=fac)

# ---------------------------------------------------------------- write
OUT.mkdir(parents=True, exist_ok=True)
SL.check(ROOT)
(OUT / "stagea_site_audit.json").write_text(json.dumps(audit, indent=1), encoding="utf-8")
with open(OUT / "stagea_site_audit.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
md = ["# A-STAGEA-PLAN-01 site audit tables (generated)", "", f"Source: `{audit['source_blend']}` md5 `{blend_md5}`; plan `{audit['plan']}`.", "",
      "| Plot | Batch | Fam/F | Corner Z FL/FR/BR/BL | Terrain min/max | FFL plan / rule R4 | Plinth max/min | Cut | Rise / risers plan→req (h) | Steps run / free front | Street-step | Recess | Street min | Bldg min | Stair | Ret. wall | Cable | Route |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for rw in rows:
    pl = audit["plots"][rw["plot"]]
    md.append(f"| {rw['plot']} | {rw['batch']} | {rw['family']}/{rw['storeys']}F | {rw['z_fl']:.2f}/{rw['z_fr']:.2f}/{rw['z_br']:.2f}/{rw['z_bl']:.2f} | "
              f"{rw['terrain_min']:.2f}/{rw['terrain_max']:.2f} | {rw['ffl_plan']:.2f} / {rw['ffl_rule_r4']:.2f} | {rw['plinth_max']:.2f}/{rw['plinth_min']:.2f} | "
              f"{rw['cut_max']:.2f} | {rw['rise']:.2f} / {rw['risers_plan']}→{rw['risers_req']} ({rw['riser_h']:.3f}) | {rw['step_run']:.2f} / {rw['free_front']} | "
              f"{rw['step_street_clear']} {pl['step_street'] or ''} | {'**YES** ' + str(rw['recess_depth']) if rw['recess'] else 'no'} | {rw['street_min']:.2f} | {rw['bld_clear_min']} | "
              f"{rw['stair_clear']} | {rw['wall_clear']} | {rw['cable_clear']} | {rw['route_clear']:.2f} |")
md += ["", "## Seams and wedges (pairs within 1.5 m involving a remaining plot)", "",
       "| A | B | Cluster | Kind | Gap m | Shared m | Angle ° | ΔFFL | Open wedge m² |", "|---|---|---|---|---|---|---|---|---|"]
for sm in audit["seams"]:
    md.append(f"| {sm['a']} | {sm['b']} | {sm['cluster'] or ''} | {sm['kind']} | {sm['min_gap_m']:.3f} | {sm['shared_len_m']} | {sm['edge_angle_deg']} | {sm['ffl_step_m']} | {sm.get('open_wedge_m2_within_2p5m', '')} |")
md += ["", "## V2 party walls (empirical horizontal ray grid, 0.2 m, local frame of NEW_<unit>_Walls)", "",
       "| Unit | Side | Party (plan) | Rays | Wall at face | Setback / partial floor | Above / beside wall | Interior holes | Openings hits | Details hits | Structure hits | Blank (0 openings, 0 holes) |",
       "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for n, v in audit["v2_party_walls"].items():
    for side, s in v["sides"].items():
        if s["party"] or side in ("left", "right"):
            md.append(f"| {n} | {side} | {s['party']} | {s['rays']} | {s['wall_at_face']} | {s['setback_or_partial_floor']} | {s['above_or_beside_wall']} | "
                      f"{s['interior_holes']} | {s['openings_hits']} | {s['details_hits']} | {s['structure_hits']} | {s['blank']} |")
(OUT / "stagea_site_audit.md").write_text("\n".join(md) + "\n", encoding="utf-8")
assert hashlib.md5(Path(bpy.data.filepath).read_bytes()).hexdigest() == blend_md5
print("STAGEA_AUDIT_OK", OUT / "stagea_site_audit.json", len(rows), len(audit["seams"]))
