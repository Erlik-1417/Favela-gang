"""A-STAGEB-TERRAIN-01: read-only probe of the protected R7 source (Blender 5.3, background, never saves).

Reports what Stage B3 needs to know about R7 before the splat map / foliage are generated:
  * TERRAIN_District_Zones: bounds, vertex / face counts, material slots, faces per slot, and a per-face material raster
    (0.15 m cells) so gen_splat can measure how far the per-face IDs deviate from the continuous analytical field;
  * PROP_Plaza_TreeBench: per-material vertex bounds (trunk / leaf sphere / bench) so the canopy can be seated on the trunk;
  * every other mesh object: world bounds (building / stair / wall / door keep-outs for the foliage precheck), plus 2D convex hulls
    of buildings;
  * a 0.10 m top-surface height raster of the ground objects (TERRAIN_*, STAIR_District_Platforms, WALL_District_Retaining_Rails)
    and of the whole scene (for "is there something above the ground here" = building cover).

    blender -b --factory-startup --python-exit-code 1 --python probe_r7_terrain.py -- --r7 <r7.blend> --out <json> --npz <npz>
"""
import hashlib, json, sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
r7 = Path(argv[argv.index("--r7") + 1]).resolve()
out = Path(argv[argv.index("--out") + 1]).resolve()
npz = Path(argv[argv.index("--npz") + 1]).resolve()
md5 = hashlib.md5(r7.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(r7))
dg = bpy.context.evaluated_depsgraph_get()

rep = {"r7": r7.name, "r7_md5": md5}
objs = [o for o in bpy.data.objects if o.type == "MESH"]


def wbounds(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [[round(min(p[i] for p in pts), 3) for i in range(3)], [round(max(p[i] for p in pts), 3) for i in range(3)]]


def hull2d(pts):
    pts = sorted(set((round(p[0], 3), round(p[1], 3)) for p in pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


# ------------------------------------------------------------------ terrain
t = bpy.data.objects["TERRAIN_District_Zones"]
me = t.data
mw = t.matrix_world
slots = [s.material.name if s.material else None for s in t.material_slots]
fmat = np.zeros(len(me.polygons), dtype=np.int32)
me.polygons.foreach_get("material_index", fmat)
fc = np.zeros(len(me.polygons) * 3, dtype=np.float32)
me.polygons.foreach_get("center", fc)
fc = fc.reshape(-1, 3)
fn = np.zeros(len(me.polygons) * 3, dtype=np.float32)
me.polygons.foreach_get("normal", fn)
fn = fn.reshape(-1, 3)
M = np.array(mw)
fcw = fc @ M[:3, :3].T + M[:3, 3]
rep["terrain"] = {
    "name": t.name, "matrix_world_identity": bool(np.allclose(M, np.eye(4), atol=1e-6)), "bounds": wbounds(t),
    "verts": len(me.vertices), "faces": len(me.polygons), "slots": slots,
    "faces_per_slot": {slots[i]: int((fmat == i).sum()) for i in range(len(slots))},
    "uv_layers": [u.name for u in me.uv_layers],
    "wall_face_normal_z_max": float(np.abs(fn[fmat == slots.index("BO_Wall_Concrete")][:, 2]).max()) if "BO_Wall_Concrete" in slots else None,
}
# per-face material raster at 0.15 m (face-centre rule). Faces that are steep (|nz| < 0.5) are skipped (walls).
GF = 0.15
N = 400
raster = np.full((N, N), -1, dtype=np.int8)
flat = np.abs(fn[:, 2]) >= 0.5
ii = np.clip((fcw[:, 0] / GF).astype(int), 0, N - 1)
jj = np.clip((fcw[:, 1] / GF).astype(int), 0, N - 1)
inside = (fcw[:, 0] >= 0) & (fcw[:, 0] < 60) & (fcw[:, 1] >= 0) & (fcw[:, 1] < 60) & flat
raster[ii[inside], jj[inside]] = fmat[inside]

# ------------------------------------------------------------------ plaza tree
pt = bpy.data.objects.get("PROP_Plaza_TreeBench")
if pt:
    pm = pt.data
    pw = np.array(pt.matrix_world)
    v = np.zeros(len(pm.vertices) * 3, dtype=np.float32)
    pm.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3) @ pw[:3, :3].T + pw[:3, 3]
    per = {}
    for p in pm.polygons:
        mn = pt.material_slots[p.material_index].material.name if pt.material_slots[p.material_index].material else "None"
        per.setdefault(mn, set()).update(p.vertices)
    rep["plaza_tree"] = {"bounds": wbounds(pt), "verts": len(pm.vertices), "faces": len(pm.polygons), "location": list(pt.location),
                         "parts": {k: {"verts": len(s), "min": [round(float(x), 3) for x in v[list(s)].min(0)], "max": [round(float(x), 3) for x in v[list(s)].max(0)]}
                                   for k, s in per.items()},
                         "has_children": [c.name for c in pt.children]}

# ------------------------------------------------------------------ all meshes (bounds + 2D hulls for buildings)
allb = {}
for o in objs:
    b = wbounds(o)
    e = {"bounds": b, "type": o.type, "hide_render": o.hide_render, "visible": o.visible_get(), "collection": o.users_collection[0].name if o.users_collection else None,
         "materials": sorted({s.material.name for s in o.material_slots if s.material})}
    if o.name.startswith(("BLD_", "S5", "CL", "V2_", "H1", "H2", "H3", "H4")) or "Residential" in o.name or "Kiosk" in o.name:
        ev = o.evaluated_get(dg)
        m2 = ev.to_mesh()
        mw2 = o.matrix_world
        e["hull"] = hull2d([mw2 @ vv.co for vv in m2.vertices])
        ev.to_mesh_clear()
    allb[o.name] = e
rep["objects"] = allb
rep["collections"] = {c.name: [o.name for o in c.objects][:400] for c in bpy.data.collections}

# ------------------------------------------------------------------ height rasters (0.10 m), ground-only and whole scene top surface
ground_names = [o.name for o in objs if o.name.startswith(("TERRAIN_", "STAIR_District_Platforms"))]
rep["ground_objects"] = ground_names


def bvh_of(names):
    verts, polys = [], []
    for n in names:
        o = bpy.data.objects[n]
        ev = o.evaluated_get(dg)
        m2 = ev.to_mesh()
        base = len(verts)
        mw2 = o.matrix_world
        verts.extend([tuple(mw2 @ vv.co) for vv in m2.vertices])
        polys.extend([tuple(base + i for i in p.vertices) for p in m2.polygons])
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys, all_triangles=False, epsilon=0.0)


S = 0.10
R = 601
gb = bvh_of(ground_names)
vis = [o.name for o in objs if not o.hide_render and o.visible_get() and not o.name.startswith(("FX_", "FIG_"))]
ab = bvh_of(vis)
hg = np.full((R, R), np.nan, dtype=np.float32)
ha = np.full((R, R), np.nan, dtype=np.float32)
for i in range(R):
    x = i * S
    for j in range(R):
        y = j * S
        h = gb.ray_cast(Vector((x, y, 200.0)), Vector((0, 0, -1)))
        if h[0] is not None:
            hg[i, j] = h[0].z
        h = ab.ray_cast(Vector((x, y, 200.0)), Vector((0, 0, -1)))
        if h[0] is not None:
            ha[i, j] = h[0].z
# which ground object is topmost (0 none, 1 terrain district, 2 stair platforms, 3 stage1 terrains) - stairs are keep-out cells
top_id = np.zeros((R, R), dtype=np.int8)
stair = bvh_of(["STAIR_District_Platforms"])
for i in range(R):
    for j in range(R):
        if np.isnan(hg[i, j]):
            continue
        h = stair.ray_cast(Vector((i * S, j * S, 200.0)), Vector((0, 0, -1)))
        top_id[i, j] = 2 if (h[0] is not None and abs(h[0].z - hg[i, j]) < 0.02) else 1

# door / shutter / entrance points: clusters of faces whose material is a door, shutter or the Mercadinho opening
DOOR_KW = ("Door", "Shutter")
pts = []
for o in objs:
    if o.hide_render or not o.visible_get():
        continue
    mats = [s.material.name if s.material else "" for s in o.material_slots]
    if not any(any(k in m for k in DOOR_KW) for m in mats):
        continue
    mw2 = o.matrix_world
    for p in o.data.polygons:
        if any(k in mats[p.material_index] for k in DOOR_KW) and p.area > 0.02:
            c = mw2 @ p.center
            pts.append((c.x, c.y, c.z, o.name, mats[p.material_index]))
cl = {}
for x, y, z, on, mn in pts:
    k = (round(x / 0.8), round(y / 0.8))
    cl.setdefault(k, []).append((x, y, z, on, mn))
doors = []
for k, v in sorted(cl.items()):
    xs = [a[0] for a in v]
    ys = [a[1] for a in v]
    zs = [a[2] for a in v]
    doors.append({"x": round(sum(xs) / len(xs), 3), "y": round(sum(ys) / len(ys), 3), "zmin": round(min(zs), 3), "obj": v[0][3], "mat": v[0][4]})
rep["doors"] = doors

# retaining-wall faces of the terrain (BO_Wall_Concrete): top edges (x0, y0, x1, y1, z_top, z_bottom, nx, ny)
wi = slots.index("BO_Wall_Concrete")
walls = []
for p in me.polygons:
    if p.material_index != wi or abs(p.normal.z) > 0.3:
        continue
    vs = [mw @ me.vertices[k].co for k in p.vertices]
    zt = max(v.z for v in vs)
    zb = min(v.z for v in vs)
    top = sorted(vs, key=lambda v: -v.z)[:2]
    walls.append([round(top[0].x, 3), round(top[0].y, 3), round(top[1].x, 3), round(top[1].y, 3), round(zt, 3), round(zb, 3), round(p.normal.x, 3), round(p.normal.y, 3)])
rep["terrain_wall_faces"] = len(walls)

rep["height_raster"] = {"step": S, "res": R, "ground_nan": int(np.isnan(hg).sum()), "ground_min": float(np.nanmin(hg)), "ground_max": float(np.nanmax(hg)),
                        "covered_cells_gt_0p3m": int((np.nan_to_num(ha - hg) > 0.3).sum())}
np.savez_compressed(npz, face_raster=raster, slots=np.array(slots), h_ground=hg, h_all=ha, top_id=top_id, walls=np.array(walls, dtype=np.float32))
rep["r7_md5_after"] = hashlib.md5(r7.read_bytes()).hexdigest()
out.write_text(json.dumps(rep, indent=1))
print("PROBE_DONE", len(objs), "meshes", rep["terrain"]["faces_per_slot"])
