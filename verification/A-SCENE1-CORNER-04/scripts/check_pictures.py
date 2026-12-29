# Criteria 3 and 5. blender -b --factory-startup --python check_pictures.py -- THIRD_CAPTURES NOW_CAPTURES DUMP_NOW LAYOUT_PARAMS
# Pixels of the 1440 x 810 picture, origin top left. Values 0 to 255 as stored in the JPG. DUMP_NOW: triangles of the built scene (S1Dump), to name what stands behind a changed place.
import bpy, collections, csv, math, os, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S, N, DUMP, PAR = sys.argv[sys.argv.index("--") + 1:]; ok = True; GROUND = ("S1_Lane", "S1_Wedge", "TERRAIN_")
def pic(p): i = bpy.data.images.load(p); w, h = i.size; assert (w, h) == (1440, 810), p; a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)[::-1, :, :3] * 255
def say(good, t):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t)
n = pic(N + "/road.jpg")[610:670, 470:770]; o = pic(S + "/road.jpg")[610:670, 470:770]; q = n.mean((0, 1)); say(55 <= n.mean() <= 80 and 1.0 <= q[0] / q[1] <= 1.2, f"3 place of the near puddle from the road: average {n.mean():.1f} (third delivery {o.mean():.1f}, drawing 67), R/G {q[0] / q[1]:.3f} (drawing 1.08), RGB {q.round(1)}")
T = np.fromfile(DUMP + "/tris.bin", "<f4").reshape(-1, 3, 3)[:, ::-1]; tr, own = [], []
for r in csv.reader(open(DUMP + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE):
    if r[1] == "1" and int(r[4]) and r[8] == "1": tr.append(T[int(r[3]):int(r[3]) + int(r[4])]); own += [r[0].split("/")[-1]] * int(r[4])
T = np.concatenate(tr); B = BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), np.arange(len(T) * 3).reshape(-1, 3).tolist()); C = {l.split("\t")[1]: [float(v) for v in l.split("\t")[2:9]] for l in open(PAR, encoding="utf8") if l.startswith("cornerview\t")}
def behind(v, px, py):                                            # name of the visible object behind a pixel
    c = C[v]; e, at = Vector(c[:3]), Vector(c[3:6]); f = (at - e).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f); t = math.tan(math.radians(c[6]) / 2); h = B.ray_cast(e, (f + r * ((px + .5 - 720) / 405 * t) + u * ((405 - py - .5) / 405 * t)).normalized(), 200); return own[h[2]] if h[0] else "sky"
views = sorted(f[:-4] for f in os.listdir(N) if f[:-4] in C); say(len(views) == len(C), f"{len(views)} of {len(C)} views captured")
for v in views:                                                   # connected groups of 30 px squares that differ by more than 8, and the objects behind their clearly changed pixels
    a, b = pic(f"{S}/{v}.jpg"), pic(f"{N}/{v}.jpg"); d = np.abs(a - b).mean(2); k = d.reshape(27, 30, 48, 30).mean((1, 3)); todo = {tuple(q) for q in np.argwhere(k > 8)}; out = []; bad = False
    y, x = np.nonzero(d > 8); pick = np.random.default_rng(1).permutation(len(x))[:4000]; names = collections.Counter(behind(v, x[i], y[i]) for i in pick); off = {n: c for n, c in names.most_common() if not n.startswith(GROUND)}
    while todo:
        g = [todo.pop()]
        for y, x in g:
            for q in [(y + a, x + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]:
                if q in todo: todo.remove(q); g.append(q)
        c = collections.Counter(behind(v, x * 30 + i, y * 30 + j) for y, x in g for i in range(2, 30, 5) for j in range(2, 30, 5) if d[y * 30 + j, x * 30 + i] > 8); ground = sum(m for n, m in c.items() if n.startswith(GROUND)) / max(sum(c.values()), 1); bad |= ground < .9
        ys, xs = zip(*g); out.append(f"x {min(xs) * 30}-{max(xs) * 30 + 30} y {min(ys) * 30}-{max(ys) * 30 + 30} (up to {max(k[q] for q in g):.0f}; {ground * 100:.0f} % ground{'' if ground >= .9 else ' ' + str(dict(c.most_common(4)))})")
    say(not bad, f"5 {v}: average difference {d.mean():.2f}; changed places: {'; '.join(sorted(out)) or 'none'}; single changed pixels not on the ground {sum(off.values())} of {len(pick)} sampled {dict(list(off.items())[:4])}")
print("CHK_OK" if ok else "CHK_FAIL")
