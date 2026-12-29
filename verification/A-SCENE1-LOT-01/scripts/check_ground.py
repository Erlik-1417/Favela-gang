# From A-SCENE1-LANE-05, criterion 3, now with the lot (A-SCENE1-LOT-01, criterion 7): unpainted ground. blender -b --factory-startup --python-exit-code 1 --python check_ground.py -- DUMP ASSETS_FAVELA [old]
# Reads the three lane images straight in world metres (1 cm grid, sRGB values as in the file), finds flat points (channels within .012 of each other, at most .008 from the mean of the 7 x 7 points around) and 10 cm squares that are more than 80 % flat (2 cm squares beside S5B_C03).
# A square counts as open when the lane is the first ground there and at least one eye (0.6, 0.9, 1.65 or 2.4 m over a cell the player can reach, both street states not needed here) sees it. Old terrain: the same eyes on a 5 cm grid.
import bpy, collections, csv, json, os, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); A = sys.argv[sys.argv.index("--") + 1:]; DUMP, FAV = A[:2]; OLD = "old" in A; ok = True; D = json.load(open(H + "/../../A-SCENE1-LANE-05/data/lane_fix.json", encoding="utf8"))["unpainted_ground_xy"]
def say(t, good=None):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t, flush=True)
T = np.fromfile(DUMP + "/tris.bin", "<f4").reshape(-1, 3, 3); V, N, G, GN = [], [], [], []
for r in csv.reader(open(DUMP + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE):
    if r[1] != "1" or not int(r[4]) or r[8] != "1": continue
    k = r[0].split("/")[-1]; t = T[int(r[3]):int(r[3]) + int(r[4])]; t = t[(t[:, :, 0].max(1) > 4) & (t[:, :, 0].min(1) < 57) & (t[:, :, 1].max(1) > 12) & (t[:, :, 1].min(1) < 60)]
    if "Weeds" in k or "Grass" in k or "Player" in r[0] or "Figure" in r[0]: continue
    V.append(t); N += [k] * len(t)
    if k.startswith(("TERRAIN", "S1_Lane", "S1_Wedge", "S1_Stair", "S1_LotGround")) and "Crumbs" not in k: G.append(t); GN += [k] * len(t)
bvh = lambda t: BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t) * 3).reshape(-1, 3).tolist()); ALL, GR = bvh(np.concatenate(V)), bvh(np.concatenate(G)); assert "S1_LotGround" in GN and "S1_LaneUp" in GN and "S1_LaneLow" in GN and "S1_Lane" in GN
eyes = []
for l in open(H + "/../data/safety_net.txt", encoding="utf8"):
    q = l.rstrip().split("\t")
    if q[0] in ("reach0_1", "reach1_1") and int(q[1]) % 4 == 0:
        eyes += [((int(q[2]) + i) * .1, int(q[1]) * .1, int(z) / 100) for i, z in enumerate(q[3:]) if (int(q[2]) + i) % 4 == 0 and z not in ("", "nan")]
eyes = np.array(sorted(set(eyes))); assert len(eyes) > 500
def ground(x, y, z=9.0):                                           # first ground from above: height, name
    h = GR.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)), 30); return (h[0].z, GN[h[2]]) if h[0] else (None, "none")
def seen(x, y, z):
    d = np.hypot(eyes[:, 0] - x, eyes[:, 1] - y); i = np.argsort(d); i = i[(d[i] < 9)][::2][:260]; p = Vector((x, y, z + .004))
    for k in i:
        for e in (2.4, 1.65, .9, .6):
            q = Vector((*eyes[k, :2], eyes[k, 2] + e)); v = q - p; L = v.length
            if ALL.ray_cast(p, v / L, L)[0] is None: return True
    return False
def img(n):
    i = bpy.data.images.load(f"{FAV}/Textures/Scene1/T_S1_{n}_BaseSmooth.png"); i.colorspace_settings.name = "Non-Color"; w, h = i.size; a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); bpy.data.images.remove(i); a = a.reshape(h, w, 4)[..., :3]; return a[::2, ::2] if not n.startswith("Lot_") else a[(np.arange(int(h * .67)) / .67).astype(int)][:, (np.arange(int(w * .67)) / .67).astype(int)]      # 1 cm a point; the lot has 6.7 mm a pixel
def flat(a):
    c = np.pad(a, ((4, 3), (4, 3), (0, 0)), mode="edge").astype("f8").cumsum(0).cumsum(1); m = (c[7:, 7:] - c[:-7, 7:] - c[7:, :-7] + c[:-7, :-7]) / 49; return (np.ptp(a, axis=2) <= .012) & (np.abs(a - m[:a.shape[0], :a.shape[1]]).max(2) <= .008)
J = lambda n: json.load(open(f"{FAV}/Models/{n}", encoding="utf8")); P = [("LaneLow", J("Scene1LaneLowR1/favela_scene1_lane_low_r1.json")["lane_uv_rect"], "S1_LaneLow"), ("Lane", J("Scene1CornerR1/favela_scene1_corner_r1.json")["lane_uv_rect"], "S1_Lane")] + [("LaneUp_" + q["name"], q["uv_rect"], "S1_LaneUp") for q in J("Scene1LaneUpR1/favela_scene1_lane_up_r1.json")["lane_pieces"]]
P += [("Lot_" + q["name"], q["uv_rect"], "S1_LotGround") for q in J("Scene1LotR1/favela_scene1_lot_r1.json")["ground_pieces"]]; assert sum(q[2] == "S1_LotGround" for q in P) == 5
IN = lambda x, y, b, m=0: b[0] - m <= x <= b[2] + m and b[1] - m <= y <= b[3] + m
AREAS = [("passage_gate", D["passage_gate"]), ("yard_gate", D["yard_gate"])] + [(f"small_{i + 1}", b) for i, b in enumerate(D["small"])]; hits = collections.defaultdict(list); total = 0
for n, R, ob in P:
    F = flat(img(n)); s = .01; c3 = D["beside_S5B_C03"]
    for size, only in ((10, None), (2, c3)):
        h, w = F.shape[0] // size, F.shape[1] // size; q = F[:h * size, :w * size].reshape(h, size, w, size).mean((1, 3))
        for j, i in zip(*np.where(q > .8)):
            x, y = R[0] + (i + .5) * size * s, R[1] + (j + .5) * size * s
            if only and not IN(x, y, only) or not only and IN(x, y, c3): continue
            z, g = ground(x, y, 7.4)
            if g != ob: continue
            total += 1; a = next((k for k, b in AREAS if IN(x, y, b, .05)), "beside_S5B_C03" if only else "next_package" if IN(x, y, D["next_package_leave_as_is"][0], .06) else "elsewhere"); hits[a, seen(x, y, z)].append((round(x, 2), round(y, 2)))
for (a, v), L in sorted(hits.items()): xy = np.array(L); say(f"{a}: {len(L)} flat squares, {'SEEN by the player' if v else 'hidden'}, x {xy[:, 0].min()} to {xy[:, 0].max()}, y {xy[:, 1].min()} to {xy[:, 1].max()}, e.g. {L[:6]}", None if not v or OLD else False)
say(f"{total} flat squares on the lanes in all; {len(eyes)} places to look from")
b = D["passage_gate"]; bad = collections.defaultdict(list); n = 0
for x in np.arange(b[0] + .025, b[2], .05):
    for y in np.arange(b[1] + .025, b[3], .05):
        z, g = ground(x, y, 7.4); n += 1
        if g.startswith("TERRAIN") and seen(x, y, z): bad[g].append((round(x, 2), round(y, 2)))
say(f"old terrain the player can see at the passage gate, {n} points: {({k: (len(v), v[:3], v[-1]) for k, v in bad.items()})}", None if OLD else not bad)
# for information only: slivers of old ground between lane and house elsewhere in the three lanes (not part of the brief)
cells = {}
for x in np.arange(8.05, 31.0, .1):
    for y in np.arange(15.55, 53.0, .1):
        z, g = ground(x, y, 7.4)
        if g.startswith("TERRAIN") and any(ground(x + i, y + j, 7.4)[1].startswith("S1_Lane") for i, j in ((.3, 0), (-.3, 0), (0, .3), (0, -.3))) and seen(x, y, z): cells[round(x * 10), round(y * 10)] = z
while cells:
    todo = [next(iter(cells))]; L = []
    while todo:
        c = todo.pop()
        if c in cells: L.append((c[0] / 10, c[1] / 10, cells.pop(c))); todo += [(c[0] + i, c[1] + j) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)]
    q = np.array(L); say(f"not in the brief, old ground beside a lane that the player can see: {len(L)} points of 10 cm, x {q[:, 0].min():.2f} to {q[:, 0].max():.2f}, y {q[:, 1].min():.2f} to {q[:, 1].max():.2f}, z {q[:, 2].min():.2f} to {q[:, 2].max():.2f}")
print("CHK_OK" if ok else "CHK_FAIL")
