"""A-CL08-PILOT-01 revision (Owner Play Mode): D04 quintal yard door check (Blender 5.3, background, read-only, never saves).
precheck_r4.py G2a tests CL08 only against R3, so this adds the CL08-internal test around the new door: BVH triangle overlap of
the yard-step faces of CL08_D04_Structure against every other CL08 mesh (D04 walls, openings and details included), plus the plan clearance of the
yard steps to the quintal wall's inner face and to the D03 left wall.

    blender -b <r4 blend> --factory-startup --python-exit-code 1 --python check_quintal_door.py -- --out ../data/quintal_door_check.json
"""
import json, sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "src"))
from favela_res.data import cl08_pilot as DATA  # noqa: E402
from favela_res.annex import project, sub, dot  # noqa: E402

out = Path(sys.argv[sys.argv.index("--out") + 1]).resolve()
dg = bpy.context.evaluated_depsgraph_get()


def bvh(ob):
    me = ob.evaluated_get(dg).to_mesh()
    mw = ob.matrix_world
    t = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    ob.evaluated_get(dg).to_mesh_clear()
    return t


u = DATA.U["D04"]
p = DATA.P["D04"]
door = next((uu, k) for uu, k in u["floors"][0]["ops"]["right"] if k.startswith("door"))
W = u["W"]
host = bpy.data.objects["CL08_D04_Structure"]


def to_local(q):
    d = (q[0] - p["origin"][0], q[1] - p["origin"][1])
    return dot(d, p["x_axis"]), dot(d, p["y_axis"])


# only the yard-step faces of CL08_D04_Structure: every vertex outside the D04 plinth (x > W + 0.015) beside the door
me = host.evaluated_get(dg).to_mesh()
vw = [host.matrix_world @ v.co for v in me.vertices]
vl = [to_local(q) for q in vw]
uu0, k0 = door
step_polys = [tuple(pg.vertices) for pg in me.polygons
              if all(vl[i][0] > W + 0.015 and uu0 - 0.15 < vl[i][1] < uu0 + 0.95 for i in pg.vertices)]
th = BVHTree.FromPolygons(vw, step_polys)
host.evaluated_get(dg).to_mesh_clear()
overlaps = []
for ob in bpy.data.objects:
    if ob.type != "MESH" or not ob.name.startswith("CL08_") or ob.name == host.name:
        continue
    hits = th.overlap(bvh(ob))
    if hits:
        overlaps.append(dict(object=ob.name, pairs=len(hits)))


def world(x, y):
    o, X, Y = p["origin"], p["x_axis"], p["y_axis"]
    return (o[0] + x * X[0] + y * Y[0], o[1] + x * X[1] + y * Y[1])


uu, k = door
from favela_res.core import OPEN  # noqa: E402
w = OPEN[k]["w"]
log = json.loads((HERE.parent / "data" / "r4_source_log.json").read_text(encoding="utf-8"))
depth = next(s["depth_m"] for s in log["units"]["D04"]["door_steps"] if s.get("side") == "right")
corners = [world(x, y) for x in (W + 0.02, W + 0.02 + depth) for y in (uu - 0.1, uu + w + 0.1)]
qa, qb = DATA.QUINTAL_WALL["a"], DATA.QUINTAL_WALL["b"]
d = sub(qb, qa)
L = dot(d, d) ** 0.5
n = (-d[1] / L, d[0] / L)                                    # wall thickness side (yard side)
wall_inner = min(dot(sub(c, qa), n) - 0.15 for c in corners)  # >0 : steps inside the yard, clear of the wall's inner face
d03 = [tuple(v) for v in DATA.P["D03"]["bld"]]
d03_clear = min(((c[0] - project(c, d03[0], d03[3])[0]) ** 2 + (c[1] - project(c, d03[0], d03[3])[1]) ** 2) ** 0.5 for c in corners)
res = dict(door=dict(side="right", u=uu, key=k, w=w), step_faces=len(step_polys), cl08_overlaps_with_yard_steps=overlaps,
           step_clear_to_quintal_wall_inner_m=round(wall_inner, 3), step_clear_to_d03_left_wall_m=round(d03_clear, 3))
res["passed"] = bool(step_polys) and not overlaps and wall_inner > 0.3 and d03_clear > 0.05
out.write_text(json.dumps(res, indent=1), encoding="utf-8")
print("QUINTAL_DOOR_CHECK", json.dumps(res))
