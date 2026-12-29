# A-SCENE1-LOT-01: heights of the old ground around the lot, from the geometry dump of A-SCENE1-LANE-05 -> data/old_ground_lot.npz
# blender -b --factory-startup --python extract_lot_ground.py -- DUMP OUT.npz       top: highest TERRAIN_* surface on a 0.1 m grid (nan: none), origin: x0, y0, step
import sys, csv, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
T = np.fromfile(D + "/tris.bin", "<f4").reshape(-1, 3, 3); V = []
for r in csv.reader(open(D + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE):
    if r[1] == "1" and r[8] == "1" and r[0].split("/")[-1].startswith("TERRAIN_"): V.append(T[int(r[3]):int(r[3]) + int(r[4])])
V = np.concatenate(V); V = V[(V[:, :, 0].max(1) > 27) & (V[:, :, 0].min(1) < 61) & (V[:, :, 1].max(1) > 23) & (V[:, :, 1].min(1) < 57)]; B = BVHTree.FromPolygons(V.reshape(-1, 3).tolist(), np.arange(len(V) * 3).reshape(-1, 3).tolist())
s = .1; xs, ys = 28 + s * np.arange(321), 24 + s * np.arange(321); Z = np.array([[(lambda h: h[0].z if h[0] else np.nan)(B.ray_cast(Vector((x, y, 8.0)), Vector((0, 0, -1)), 12)) for x in xs] for y in ys], "f4")
np.savez_compressed(OUT, top=Z, origin=np.array([28, 24, s])); print("LOTGROUND", Z.shape, "none:", int(np.isnan(Z).sum()))
for y in (43.9, 43, 42.2, 41, 39.5, 38, 36, 34, 31, 29.4, 29.2, 29.0, 28.6, 27, 26):
    j = round((y - 24) / s); print("%5.1f" % y, " ".join("%4d" % round(100 * Z[j, round((x - 28) / s)]) if not np.isnan(Z[j, round((x - 28) / s)]) else "   -" for x in (29, 30, 30.5, 31, 31.5, 32, 32.5, 33, 34, 36, 38, 40, 41, 42, 44, 46, 46.6, 47.5, 49, 50.6, 52, 53, 54, 54.5, 56)))
