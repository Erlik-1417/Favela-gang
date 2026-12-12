"""A-STAGEB-ATMOS-01: read-only site probe of the protected R7 source (Blender 5.3, background, never saves).
Reports the world bounds of every visible mesh, the terrain / ground objects, the sun, and a perimeter height profile (scene ray cast
straight down on a ring just inside the block edge) so the Stage B1 backdrop can be placed strictly outside the playable block.

    blender -b --factory-startup --python-exit-code 1 --python probe_r7_site.py -- --r7 <r7.blend> --out <json>
"""
import hashlib, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
r7 = Path(argv[argv.index("--r7") + 1]).resolve()
out = Path(argv[argv.index("--out") + 1]).resolve()
md5 = hashlib.md5(r7.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(r7))
dg = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene

objs = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT") and not o.hide_render and o.visible_get()]
lo = Vector((1e9, 1e9, 1e9)); hi = -lo
per = {}
for o in objs:
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    a = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    b = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    per[o.name] = [list(map(lambda v: round(v, 3), a)), list(map(lambda v: round(v, 3), b))]
    lo = Vector(map(min, lo, a)); hi = Vector(map(max, hi, b))

ground_kw = ("TERRAIN", "Terrain", "GROUND", "Ground", "ROAD", "Road", "STREET", "Street", "DIRT", "Dirt", "SLOPE", "Slope", "WALL_District", "PLAZA", "Plaza", "RUA", "Rua")
ground = {n: v for n, v in per.items() if any(k in n for k in ground_kw)}
# largest-footprint objects
big = sorted(per.items(), key=lambda kv: -(kv[1][1][0] - kv[1][0][0]) * (kv[1][1][1] - kv[1][0][1]))[:25]

hide = [o for o in bpy.data.objects if o.name.startswith(("FX_", "FIG_"))]
for o in hide:
    o.hide_viewport = True
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def hit(x, y):
    ok, loc, nrm, idx, ob, mw = sc.ray_cast(dg, Vector((x, y, hi.z + 50)), Vector((0, 0, -1)))
    return (round(loc.z, 3), ob.name) if ok else (None, None)


# ring profile at the bbox edge (inset 0.05 m) every 1 m
prof = {}
inset = 0.05
for side in ("S", "N", "W", "E"):
    rows = []
    if side in ("S", "N"):
        y = lo.y + inset if side == "S" else hi.y - inset
        xs = [lo.x + inset + i for i in range(int(hi.x - lo.x))] + [hi.x - inset]
        for x in xs:
            z, n = hit(x, y); rows.append([round(x, 2), round(y, 2), z, n])
    else:
        x = lo.x + inset if side == "W" else hi.x - inset
        ys = [lo.y + inset + i for i in range(int(hi.y - lo.y))] + [hi.y - inset]
        for y in ys:
            z, n = hit(x, y); rows.append([round(x, 2), round(y, 2), z, n])
    prof[side] = rows

# coarse height grid (2 m) for the whole block
grid = []
for j in range(int((hi.y - lo.y) / 2) + 1):
    row = []
    for i in range(int((hi.x - lo.x) / 2) + 1):
        z, n = hit(lo.x + 0.05 + 2 * i, lo.y + 0.05 + 2 * j)
        row.append(z)
    grid.append(row)

sun = bpy.data.objects.get("SUN_Warm")
sd = (sun.matrix_world.to_quaternion() @ Vector((0, 0, -1))) if sun else None
res = {"r7": str(r7.name), "md5": md5, "objects": len(objs), "bbox": [list(map(lambda v: round(v, 3), lo)), list(map(lambda v: round(v, 3), hi))],
       "ground_objects": ground, "largest_footprints": big, "sun_dir_blender": [round(v, 5) for v in sd] if sd else None,
       "collections": sorted(c.name for c in bpy.data.collections), "perimeter_profile": prof, "grid_2m": {"origin": [lo.x + 0.05, lo.y + 0.05], "rows_y": grid}}
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(res, indent=1), encoding="utf-8")
print("PROBE_DONE", json.dumps({"md5": md5, "bbox": res["bbox"], "n_ground": len(ground)}))

# --- rim profile on TERRAIN_District_Zones alone (BVH, 0.5 m step, 0.02 m inset) + tallest object near each edge ---
from mathutils.bvhtree import BVHTree
ter = bpy.data.objects["TERRAIN_District_Zones"]
tev = ter.evaluated_get(dg)
tm = tev.to_mesh()
tb = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in tm.vertices], [list(p.vertices) for p in tm.polygons])
rim = {}
for side in ("S", "N", "W", "E"):
    rows = []
    for i in range(121):
        t = i * 0.5
        x, y = {"S": (t, 0.02), "N": (t, 59.98), "W": (0.02, t), "E": (59.98, t)}[side]
        loc, n, idx, d = tb.ray_cast(Vector((x, y, 100)), Vector((0, 0, -1)))
        rows.append([x, y, round(loc.z, 3) if loc else None])
    rim[side] = rows
near = {}
for side in ("S", "N", "W", "E"):
    best = []
    for nme, (a, b) in per.items():
        if nme.startswith(("FIG_", "FX_")):
            continue
        touch = {"S": a[1] < 1.0, "N": b[1] > 59.0, "W": a[0] < 1.0, "E": b[0] > 59.0}[side]
        if touch:
            best.append([nme, a, b])
    near[side] = sorted(best, key=lambda r: -r[2][2])[:12]
res["terrain_rim"] = rim
res["objects_touching_edges"] = near
res["terrain_verts_outside_0_60"] = sum(1 for v in tm.vertices if not (-0.001 <= (ter.matrix_world @ v.co).x <= 60.001 and -0.001 <= (ter.matrix_world @ v.co).y <= 60.001))
out.write_text(json.dumps(res, indent=1), encoding="utf-8")
print("RIM_DONE")
