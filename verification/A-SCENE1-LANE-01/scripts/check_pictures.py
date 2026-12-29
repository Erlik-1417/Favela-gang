# Criterion 5: the six old corner views against the fourth delivery. blender -b --factory-startup --python check_pictures.py -- FOURTH_CAPTURES NOW_CAPTURES DUMP_NOW LAYOUT_PARAMS
# Pixels of the 1440 x 810 picture, origin top left. DUMP_NOW: triangles of the built scene (S1Dump), to name what stands behind a changed place.
import bpy, collections, csv, math, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S, N, DUMP, PAR = sys.argv[sys.argv.index("--") + 1:]; ok = True
MAY = ("S1_LaneLow", "S1_A1", "S1_A2", "S1_D0", "S1_D1", "S1_C4", "NEW_W1", "NEW_W2", "S1_IronGate_a", "S1_Closure_b", "S1_GateLeaf", "S1_Joint_C4_W2")       # the objects this task may change; S1_Lane is judged by its allowed zones
def pic(p): i = bpy.data.images.load(p); w, h = i.size; assert (w, h) == (1440, 810), p; a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)[::-1, :, :3] * 255
def say(good, t):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t)
T = np.fromfile(DUMP + "/tris.bin", "<f4").reshape(-1, 3, 3)[:, ::-1]; tr, own = [], []
for r in csv.reader(open(DUMP + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE):
    if r[1] == "1" and int(r[4]) and r[8] == "1": tr.append(T[int(r[3]):int(r[3]) + int(r[4])]); own += [r[0].split("/")[-1]] * int(r[4])
T = np.concatenate(tr); B = BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), np.arange(len(T) * 3).reshape(-1, 3).tolist()); C = {l.split("\t")[1]: [float(v) for v in l.split("\t")[2:9]] for l in open(PAR, encoding="utf8") if l.startswith("cornerview\t")}
def behind(v, px, py):                                            # name and place of what is visible behind a pixel
    c = C[v]; e, at = Vector(c[:3]), Vector(c[3:6]); f = (at - e).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f); t = math.tan(math.radians(c[6]) / 2); h = B.ray_cast(e, (f + r * ((px + .5 - 720) / 405 * t) + u * ((405 - py - .5) / 405 * t)).normalized(), 200); return (own[h[2]], h[0]) if h[0] else ("sky", None)
def allowed(n, p):
    if n.startswith(MAY): return True
    if not n.startswith("S1_Lane") or p is None: return False
    south, east = p.y - 32.4 if p.x <= 15.6 else 9, 15.6 - p.x if p.y >= 32.4 else 9; return min(south, east) <= 1.25 or min(math.hypot(p.x - a, p.y - b) for a, b in ((10.75, 41.4), (10.45, 43.3))) <= .65
views = ["road", "stair", "top", "lane", "back", "over2"]; assert all(v in C for v in views)
for v in views:
    a, b = pic(f"{S}/{v}.jpg"), pic(f"{N}/{v}.jpg"); d = np.abs(a - b).mean(2); y, x = np.nonzero(d > 12); pick = np.random.default_rng(1).permutation(len(x))[:6000]; good, bad = collections.Counter(), collections.Counter(); places = []
    for i in pick:
        n, p = behind(v, x[i], y[i]); (good if allowed(n, p) else bad)[n] += 1
        if not allowed(n, p): places.append((x[i], y[i], n))
    share = len(x) / d.size; other = sum(bad.values()) / max(len(pick), 1) * share
    say(None, f"5 {v}: average difference {d.mean():.2f}; {share * 100:.2f} % of the pixels differ by more than 12; on objects this task may change {dict(good.most_common(6))}; on others {other * 100:.3f} % of the picture {dict(bad.most_common(6))}"); say(other < .002, f"5 {v}: other objects changed on less than 0.2 % of the picture")
    if other >= .002: q = np.array([p[:2] for p in places], float); print("CHK          median place", np.median(q, 0), "spread", q.std(0).round())
print("CHK_OK" if ok else "CHK_FAIL")
