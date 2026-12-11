"""A-STAGEA-B3-01: read-only site probe for the Batch 5C kiosk plots A01-A05 on the R6 blend (Blender 5.3, background, never saves).
Also lists the Street Edge R2 reference objects (blend/approved/favela_street_edge_prototype_r2.blend, read-only).

    blender -b --factory-startup --python-exit-code 1 --python site_probe_5c.py -- --out verification/A-STAGEA-B3-01/data/site_probe_5c.json
"""
import json, math, sys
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

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(argv[argv.index("--out") + 1]).resolve()
PLAN = json.loads((REPO / "plans" / "stageA_plot_plan_r2.json").read_text(encoding="utf-8"))
P = {p["id"]: p for p in PLAN["plots"] if p["id"] in ("A01", "A02", "A03", "A04", "A05")}
RES = {"streets": {}, "plots": {}}

# ---------------------------------------------------------------- Street Edge R2 reference (read-only)
bpy.ops.wm.open_mainfile(filepath=str(REPO / "blend" / "approved" / "favela_street_edge_prototype_r2.blend"))
ref = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    V = [o.matrix_world @ v.co for v in o.data.vertices]
    if not V:
        continue
    a = np.array([tuple(v) for v in V])
    ref.append(dict(name=o.name, verts=len(V), mats=[s.material.name for s in o.material_slots if s.material],
                    lo=a.min(0).round(2).tolist(), hi=a.max(0).round(2).tolist()))
RES["street_edge_r2_objects"] = sorted(ref, key=lambda r: r["name"])

# ---------------------------------------------------------------- R6
bpy.ops.wm.open_mainfile(filepath=str(REPO / "blend" / "active" / "favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend"))
RES["materials"] = sorted(m.name for m in bpy.data.materials)
RES["materials_used_by_meshes"] = sorted({s.material.name for o in bpy.data.objects if o.type == "MESH" for s in o.material_slots if s.material})
RES["collections"] = sorted(c.name for c in bpy.data.collections)
dg = bpy.context.evaluated_depsgraph_get()
MESH = {}
for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVE") or o.name.startswith(("FX_", "FIG_")):
        continue
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    V = [o.matrix_world @ v.co for v in me.vertices]
    F = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    if V and F:
        MESH[o.name] = (V, F, o.type)
TER = BVHTree.FromPolygons(*MESH["TERRAIN_District_Zones"][:2])


def ter_z(x, y):
    h = TER.ray_cast(Vector((x, y, 80.0)), Vector((0, 0, -1)))
    return round(h[0].z, 3) if h[0] else None


for st in L.STREETS:
    RES["streets"][st.id] = dict(pts=[[round(c, 2) for c in p] for p in st.pts], hw=[round(st.hw(c), 2) for c in st.cum[:-1]])


def W(p, lx, ly):
    o, X, Y = p["origin"], p["x_axis"], p["y_axis"]
    return (o[0] + lx * X[0] + ly * Y[0], o[1] + lx * X[1] + ly * Y[1])


for pid, p in P.items():
    Wd, Dd = p["bld_W"], p["bld_D"]
    grid = {}
    for i in range(-4, int(Wd / 0.5) + 5):
        for j in range(-4, int(Dd / 0.5) + 5):
            lx, ly = i * 0.5, j * 0.5
            x, y = W(p, lx, ly)
            grid[f"{lx:.1f},{ly:.1f}"] = [ter_z(x, y), round(L.ground_z(x, y), 3)]
    cx, cy = p["centre"]
    near = []
    for n, (V, F, t) in MESH.items():
        if n.startswith("TERRAIN_"):
            continue
        a = np.array([tuple(v)[:2] for v in V])
        d = np.hypot(a[:, 0] - cx, a[:, 1] - cy)
        if d.min() < 7.0:
            # 2D min distance from the plan footprint polygon to the vertices (approx, vertex based) + z range of those vertices
            poly = [W(p, 0, 0), W(p, Wd, 0), W(p, Wd, Dd), W(p, 0, Dd)]
            loc = []
            for v in V:
                dx, dy = v.x - p["origin"][0], v.y - p["origin"][1]
                loc.append((dx * p["x_axis"][0] + dy * p["x_axis"][1], dx * p["y_axis"][0] + dy * p["y_axis"][1], v.z))
            la = np.array(loc)
            ox = np.maximum(np.maximum(-la[:, 0], la[:, 0] - Wd), 0)
            oy = np.maximum(np.maximum(-la[:, 1], la[:, 1] - Dd), 0)
            dd = np.hypot(ox, oy)
            k = int(dd.argmin())
            near.append(dict(object=n, type=t, min_d_vert=round(float(dd.min()), 3), at_local=la[k].round(2).tolist(),
                             local_bbox=[la.min(0).round(2).tolist(), la.max(0).round(2).tolist()] if dd.min() < 2.5 else None))
    near.sort(key=lambda r: r["min_d_vert"])
    RES["plots"][pid] = dict(origin=p["origin"], x_axis=p["x_axis"], y_axis=p["y_axis"], W=Wd, D=Dd, ffl=p["ffl_m"], street=p["street"],
                             angle=p["angle_deg"], near=near[:14], grid=grid)

cab = bpy.data.objects.get("CABLE_S4_Service")
if cab:
    RES["CABLE_S4_Service"] = dict(type=cab.type, splines=[dict(type=s.type, order=s.order_u, res=s.resolution_u,
                                                                  pts=[[round(c, 4) for c in p.co] for p in s.points],
                                                                  bez=[[round(c, 4) for c in b.co] for b in s.bezier_points],
                                                                  radius=[round(p.radius, 3) for p in s.points]) for s in cab.data.splines],
                                   bevel=cab.data.bevel_depth, mw_identity=cab.matrix_world == cab.matrix_world.Identity(4),
                                   users=cab.data.users, mats=[s.material.name for s in cab.material_slots if s.material])
RES["cables"] = sorted(o.name for o in bpy.data.objects if o.type == "CURVE")
SL.check(REPO)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(RES, indent=1), encoding="utf-8")
print("SITE_PROBE_DONE", len(RES["materials"]), len(RES["materials_used_by_meshes"]))
