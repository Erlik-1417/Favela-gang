# What a puddle shows without box projection: the ray leaves the PROBE in the direction of the mirrored view ray. blender -b --factory-startup BLEND --python probe_rays.py
import bpy, numpy as np, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
V, F, M = [], [], []
for o in bpy.data.objects:
    if o.type == "MESH" and o.name != "S1_Lane_Walk": k = len(V); V += [v.co[:] for v in o.data.vertices]; F += [[i + k for i in p.vertices] for p in o.data.polygons]; M += [o.name + " " + o.data.materials[p.material_index].name for p in o.data.polygons]
T = BVHTree.FromPolygons(V, F); hit = lambda a, d: (lambda q: "sky or a house outside the corner" if q[0] is None else M[q[2]])(T.ray_cast(a + d * .02, d))
VIEWS = {"stair (house.jpg)": (12.65, 35.45, 5.0), "road (road.jpg)": None}
import json, os
L = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/../../A-SCENE1-CORNER-01/data/corner_layout.json", encoding="utf8")); VIEWS["road (road.jpg)"] = next(v["position"] for v in L["views"] if v["name"] == "road")
for name, eye in VIEWS.items():
    for part, xs in (("left half", (9.75, 10.2)), ("right half", (10.3, 10.75))):
        for who, probe in (("probe of the second delivery (10.6, 41.2, 5.9)", (10.6, 41.2, 5.9)), ("probe at the near puddle (10.25, 38.5, 4.75)", (10.25, 38.5, 4.75)), ("true mirror", None)):
            c = collections.Counter()
            for x in np.linspace(*xs, 12):
                for y in np.linspace(38.35, 38.65, 8): p = Vector((x, y, 4.545)); d = (p - Vector(eye)).normalized(); d.z = -d.z; c[hit(Vector(probe) if probe else p, d)] += 1
            print("RAY", name, "|", part, "|", who, "|", ", ".join(f"{k} {100 * n // 96}%" for k, n in c.most_common(3)))
