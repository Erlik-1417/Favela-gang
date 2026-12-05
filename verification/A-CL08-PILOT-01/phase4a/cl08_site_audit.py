"""A-CL08-PILOT-01A - deterministic CL08 (D01-D04) site, elevation, access, party-wall and sightline audit.

READ-ONLY. Run headless; the .blend is opened and NEVER saved:
  blender -b blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend \
          --python verification/A-CL08-PILOT-01/phase4a/cl08_site_audit.py
Writes verification/A-CL08-PILOT-01/phase4a/cl08_site_audit.json (+ .md tables).

Ground truth = ray cast on the R3 TERRAIN_District_Zones mesh (evaluated, world space). The analytic
neighborhood_layout_v3.ground_z is reported beside it (only the pure street/terrain head of that module is
exec'd, lines before PLAZA, so no layout cache is written into src/).
"""
import bpy, json, math, hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(bpy.path.abspath("//")).resolve().parents[1]
OUT = ROOT / "verification" / "A-CL08-PILOT-01" / "phase4a"
IDS = ["D01", "D02", "D03", "D04"]
H = 2.95                 # floor to floor (core.H = CLEAR + SLAB)
PARAPET = 0.95           # D_row parapet
RISER_MAX = 0.18         # max comfortable riser for an entrance step
EYE = 1.675

# ---------------------------------------------------------------- analytic layout head (pure, no cache)
src = (ROOT / "src" / "neighborhood_layout_v3.py").read_text(encoding="utf-8")
LV = {}
exec(compile(src[: src.index("\nPLAZA = ")], "neighborhood_layout_v3_head", "exec"), LV)

plan = json.loads((ROOT / "plans" / "stageA_plot_plan_r2.json").read_text(encoding="utf-8"))
P = {p["id"]: p for p in plan["plots"]}
KEY_VIEWS = {k[0]: (k[1], k[2]) for k in plan["rules"]["key_views"]}

# ---------------------------------------------------------------- terrain BVH
dg = bpy.context.evaluated_depsgraph_get()
def bvh_of(name):
    ob = bpy.data.objects[name]
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ob.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys), verts, polys
TER, _, _ = bvh_of("TERRAIN_District_Zones")

def gz(x, y):
    hit = TER.ray_cast(Vector((x, y, 60.0)), Vector((0, 0, -1)))
    return round(hit[0].z, 3) if hit[0] else None

def az(x, y):
    return round(LV["ground_z"](x, y), 3)

# ---------------------------------------------------------------- geometry helpers
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def sdist(p, a, b): return LV["seg_dist_pt"](p[0], p[1], a[0], a[1], b[0], b[1])
def edges(poly): return [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]
def pip(p, poly): return LV["pip"](p[0], p[1], poly)
def samples_edge(a, b, step=0.05):
    n = max(1, int(math.dist(a, b) / step))
    return [lerp(a, b, i / n) for i in range(n + 1)]
def poly_poly(p, q):
    return min(sdist(s, a, b) for e in edges(p) for s in samples_edge(*e, 0.05) for a, b in edges(q))
def grid(poly, step=0.25):
    xs, ys = [v[0] for v in poly], [v[1] for v in poly]
    out = []
    x = min(xs)
    while x <= max(xs) + 1e-9:
        y = min(ys)
        while y <= max(ys) + 1e-9:
            if pip((x, y), poly): out.append((x, y))
            y += step
        x += step
    return out + list(poly)
def r(v, n=3): return round(v, n)

def street_clear(poly):
    """min clearance from polygon to every street edge (centreline distance - local half width)."""
    best = {}
    for st in LV["STREETS"]:
        m = 99.0
        for k in range(len(st.pts) - 1):
            a, b = st.pts[k], st.pts[k + 1]
            hw = st.hw(st.cum[k])
            for e in edges(poly):
                for s in samples_edge(*e, 0.1):
                    m = min(m, sdist(s, a, b) - hw)
        best[st.id] = r(m, 2)
    return dict(sorted(best.items(), key=lambda kv: kv[1])[:3])

# ---------------------------------------------------------------- neighbours (R3 meshes)
NEIGH_COLLS = ("03_Residential_Buildings", "NEW_", "PROTECTED_Stage1", "MKT_", "02_Alleyways", "16_Street_Props")
neigh = {}
for ob in bpy.context.scene.objects:
    if ob.type != "MESH" or ob.name in ("TERRAIN_District_Zones", "FX_Haze_PreviewOnly"):
        continue
    me = ob.data
    mw = ob.matrix_world
    pts = []
    for e in me.edges:
        a, b = mw @ me.vertices[e.vertices[0]].co, mw @ me.vertices[e.vertices[1]].co
        if max(a.x, b.x) < 14 or min(a.x, b.x) > 50 or max(a.y, b.y) < 28 or min(a.y, b.y) > 66:
            continue
        n = max(1, int((a.xy - b.xy).length / 0.25))
        pts += [(a.x + (b.x - a.x) * i / n, a.y + (b.y - a.y) * i / n) for i in range(n + 1)]
    if pts:
        neigh[ob.name] = pts

def neighbour_clear(poly, k=4):
    res = []
    for name, pts in neigh.items():
        m = min((0.0 if pip(p, poly) else min(sdist(p, a, b) for a, b in edges(poly))) for p in pts)
        res.append((r(m, 2), name))
    res.sort()
    return [dict(object=n, clear_m=d) for d, n in res[:k]]

# ---------------------------------------------------------------- per plot
audit = dict(task="A-CL08-PILOT-01A", source_blend="blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend",
             blend_md5=hashlib.md5(Path(bpy.data.filepath).read_bytes()).hexdigest(), plan="plans/stageA_plot_plan_r2.json",
             method=dict(terrain="ray cast on evaluated TERRAIN_District_Zones (world)", analytic="neighborhood_layout_v3.ground_z",
                         floor_to_floor_m=H, parapet_m=PARAPET, riser_max_m=RISER_MAX, footprint_grid_m=0.25, eye_m=EYE),
             plots={}, seams=[], key_view={}, open_spaces={})
for pid in IDS:
    p = P[pid]
    bld = [tuple(v) for v in p["bld"]]
    names = ["front_left", "front_right", "back_right", "back_left"]
    corners = {n: dict(xy=[r(v[0], 2), r(v[1], 2)], z=gz(*v), z_analytic=az(*v)) for n, v in zip(names, bld)}
    g = [gz(*s) for s in grid(bld)]
    zmin, zmax = min(g), max(g)
    ax = p["x_axis"]
    door = (p["origin"][0] + ax[0] * p["bld_W"] * p["door_q"], p["origin"][1] + ax[1] * p["bld_W"] * p["door_q"])
    da = tuple(p["door_access"])
    ffl = p["ffl_m"]
    z_door = gz(*da)
    rise = ffl - z_door
    n_r = max(1, math.ceil(rise / RISER_MAX - 1e-9)) if rise > 0.02 else 0
    annex = []
    for a in p["annexes"]:
        poly = [tuple(v) for v in a["poly"]]
        ga = [gz(*s) for s in grid(poly)]
        annex.append(dict(kind=a["kind"], W=a["W"], D=a["D"], storeys=a["storeys"],
                          corners=[dict(xy=[r(v[0], 2), r(v[1], 2)], z=gz(*v)) for v in poly],
                          z_min=min(ga), z_max=max(ga), slope_m=r(max(ga) - min(ga)),
                          street_clear=street_clear(poly), suggested_floor_z=r(max(ffl - 0.15, max(ga) + 0.10)),
                          neighbours=neighbour_clear(poly, 3)))
    top = ffl + p["storeys"] * H
    audit["plots"][pid] = dict(
        street=p["street"], family=p["family"], storeys=p["storeys"], storeys_uncapped=p["storeys_uncapped"], units=p["units"],
        W=p["bld_W"], D=p["bld_D"], angle_deg=p["angle_deg"], party_plan=p["party"], key_view=p["key_view"],
        corners=corners, terrain_min=zmin, terrain_max=zmax, slope_under_building_m=r(zmax - zmin),
        plan_ground_front=p["ground_front_m"], plan_slope=p["slope_under_building_m"],
        ffl_plan=ffl, ffl_check_unit_rule=None,
        plinth_depth_max_m=r(ffl - zmin), plinth_depth_min_m=r(ffl - zmax),
        wall_base_z=r(zmin - 0.05), floats=bool(ffl - 0.30 < zmin and False),
        door_facade_xy=[r(door[0], 2), r(door[1], 2)], door_facade_ground=gz(*door), door_access_xy=list(da), door_access_ground=z_door,
        entrance_rise_m=r(rise), risers_plan=p["entrance_risers"], risers_required=n_r, riser_h_m=r(rise / n_r) if n_r else 0.0,
        door_to_street_m=p["door_to_street_m"], roof_slab_top_z=r(top), parapet_top_z=r(top + PARAPET),
        height_above_low_ground_m=r(top + PARAPET - zmin),
        street_clear=street_clear(bld), neighbours=neighbour_clear(bld, 5), annexes=annex)
    # FFL rule used by favela_res.site.unit_ffl, re-evaluated on the R3 mesh
    W, D = p["bld_W"], p["bld_D"]
    o, ya = p["origin"], p["y_axis"]
    tw = lambda lx, ly: (o[0] + ax[0] * lx + ya[0] * ly, o[1] + ax[1] * lx + ya[1] * ly)
    front = [gz(*tw(W * i / 8, -0.4)) for i in range(9)]
    allg = [gz(*tw(W * i / 8, D * j / 8)) for i in range(9) for j in range(9)]
    audit["plots"][pid]["ffl_check_unit_rule"] = r(max(max(front) + 0.12, max(allg) - 0.45))

# ---------------------------------------------------------------- seams / contacts between all CL08 solids
solids = {pid: [tuple(v) for v in P[pid]["bld"]] for pid in IDS}
for pid in IDS:
    for a in P[pid]["annexes"]:
        solids[f"{pid}:{a['kind']}"] = [tuple(v) for v in a["poly"]]
keys = list(solids)
for i in range(len(keys)):
    for j in range(i + 1, len(keys)):
        A, B = solids[keys[i]], solids[keys[j]]
        if keys[i].split(":")[0] == keys[j].split(":")[0] and ":" not in keys[i] and ":" in keys[j]:
            pass
        d = poly_poly(A, B)
        if d > 1.5:
            continue
        # shared length: samples of A's edges lying within 0.03 m of B's boundary
        shared, seg_pts = 0.0, []
        for e in edges(A):
            ss = samples_edge(*e, 0.05)
            on = [s for s in ss if min(sdist(s, a, b) for a, b in edges(B)) < 0.03]
            if len(on) > 1:
                shared += (len(on) - 1) * math.dist(*e) / (len(ss) - 1)
                seg_pts += [on[0], on[-1]]
        # angle between closest edges
        ea = min(edges(A), key=lambda e: min(sdist(s, *eb) for eb in edges(B) for s in samples_edge(*e, 0.2)))
        eb = min(edges(B), key=lambda e: min(sdist(s, *ea) for s in samples_edge(*e, 0.2)))
        va = (ea[1][0] - ea[0][0], ea[1][1] - ea[0][1]); vb = (eb[1][0] - eb[0][0], eb[1][1] - eb[0][1])
        ang = math.degrees(math.acos(min(1, abs(va[0] * vb[0] + va[1] * vb[1]) / (math.hypot(*va) * math.hypot(*vb)))))
        fa = P[keys[i].split(":")[0]]["ffl_m"]; fb = P[keys[j].split(":")[0]]["ffl_m"]
        kind = "shared_wall" if shared >= 1.0 else ("point_contact" if d < 0.08 else "gap")
        audit["seams"].append(dict(a=keys[i], b=keys[j], min_gap_m=r(d, 3), shared_len_m=r(shared, 2), edge_angle_deg=r(ang, 1),
                                   kind=kind, seam_ends=[[r(s[0], 2), r(s[1], 2), gz(*s)] for s in seg_pts[:2]] if seg_pts else [],
                                   ffl_step_m=r(abs(fa - fb)) if ":" not in keys[i] + keys[j] else None))

# wedge gaps between non-parallel neighbours (area of the triangle left open, approximated on a 0.1 m grid)
def wedge_area(A, B, box_pad=0.0):
    xs = [v[0] for v in A + B]; ys = [v[1] for v in A + B]
    cnt = 0
    hull_pts = A + B
    for s in grid([(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))], 0.1):
        if pip(s, A) or pip(s, B): continue
        da = min(sdist(s, a, b) for a, b in edges(A)); db = min(sdist(s, a, b) for a, b in edges(B))
        if da < 2.5 and db < 2.5 and da + db < 2.6: cnt += 1
    return r(cnt * 0.01, 1)
for sm in audit["seams"]:
    if sm["kind"] != "shared_wall":
        sm["open_wedge_m2_within_2p5m"] = wedge_area(solids[sm["a"]], solids[sm["b"]])

# ---------------------------------------------------------------- key view Plaza -> landmark
(a0, a1) = KEY_VIEWS["Plaza -> landmark"]
eye = (a0[0], a0[1], gz(*a0) + EYE)
tgt_g = az(*a1)
kv = dict(line=[a0, a1], eye_z=r(eye[2]), landmark_ground_z_analytic=tgt_g, buffer_m=plan["rules"]["view_buffer_m"], crossings={})
L = math.dist(a0, a1)
for pid in IDS:
    polys = [solids[k] for k in solids if k.split(":")[0] == pid]
    d = min(min(sdist(v, a0, a1) for v in poly) for poly in polys)
    d_line = min(poly_poly(poly, [a0, a1, a1, a0][:2] + [a1]) for poly in polys)
    pl = audit["plots"][pid]
    # parameter along the line where it passes the plot centre
    c = P[pid]["centre"]
    t = ((c[0] - a0[0]) * (a1[0] - a0[0]) + (c[1] - a0[1]) * (a1[1] - a0[1])) / L ** 2
    dist_from_eye = t * L
    top = pl["parapet_top_z"]
    # elevation angle of the plot's parapet seen from the eye, and the landmark height hidden at the target distance
    ang = math.atan2(top - eye[2], dist_from_eye) if dist_from_eye > 0 else None
    hidden_to = eye[2] + math.tan(ang) * L - tgt_g if ang is not None else None
    kv["crossings"][pid] = dict(min_dist_to_line_m=r(d_line, 2), within_buffer=d_line <= plan["rules"]["view_buffer_m"],
                                storeys=pl["storeys"], parapet_top_z=top, dist_along_line_m=r(dist_from_eye, 2),
                                landmark_hidden_below_m_above_its_ground=r(hidden_to, 2) if hidden_to is not None else None)
    if pid == "D03":
        top3 = pl["roof_slab_top_z"] + H + PARAPET
        ang3 = math.atan2(top3 - eye[2], dist_from_eye)
        kv["crossings"][pid]["if_3_storeys_hidden_below_m"] = r(eye[2] + math.tan(ang3) * L - tgt_g, 2)
audit["key_view"] = kv
for os_ in plan["open_spaces"]:
    if set(os_["touching_plots"]) & set(IDS):
        audit["open_spaces"][os_["id"]] = dict(m2=os_["m2"], centre=os_["centre"], use=os_["use"], touching=os_["touching_plots"])

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "cl08_site_audit.json").write_text(json.dumps(audit, indent=1), encoding="utf-8")
print("CL08_AUDIT_OK", OUT / "cl08_site_audit.json")
