# A-SCENE1-LOT-01, criterion 5: every pair of different materials among ALL visible surfaces within 60 m of the lot that face the same way, overlap, and lie less than 1 mm apart.
# blender -b --factory-startup --python check_flicker.py -- DUMP [LIST_OUT.json [PAIRS_OUT.npz]]     DUMP: folder with tris.bin and objects.tsv of the built scene
# Then rays from eye points in the lot and the lanes (child 0.92 m, adult 1.62 m) decide which pairs a player can see.
import sys, csv, json, math, os, collections, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); C = np.array([38.0, 36.0]); FAR, NEAR, CELL = 60.0, .001, 2.0
GROUPS = ("S1_Lot_R1/", "S1_Market_R1/"); NEW = ("S1_Lot_R1/", "S1_Market_R1/", *{p["obj"] for p in json.load(open(H + "/../data/flicker_fix.json", encoding="utf8"))["parts"]}, *("CompositionV2_IntegratedR7StageAFinal/CL08_D0" + k for k in ("2_Walls", "4_Walls")))      # new parts, and the old ones whose mesh was changed here
ok = True


def say(t, good=None):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "" if good is None else "PASS" if good else "FAIL", t)


T0 = np.fromfile(A[0] + "/tris.bin", "<f4").reshape(-1, 3, 3)[:, ::-1].astype("f8"); T, N, M = [], [], []; names, mats = [], []      # the dump lists the corners clockwise
for r in csv.reader(open(A[0] + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE):
    if r[1] == "1" and r[8] == "1" and int(r[4]) and not r[0].endswith("_Shadow"):
        o = int(r[3]); names.append(r[0])
        for s in r[6].split(";"):
            if s:
                n, m = s.split(":")
                if m not in mats: mats.append(m)
                t = T0[o:o + int(n)]; o += int(n); T.append(t); N += [len(names) - 1] * len(t); M += [mats.index(m)] * len(t)
T = np.concatenate(T); N, M = np.array(N), np.array(M); every = T; everyN = N
q = np.clip(C, T[:, :, :2].min(1), T[:, :, :2].max(1)); k = np.hypot(*(q - C).T) < FAR; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); k &= a > 2e-6; T, N, M, n, a = T[k], N[k], M[k], n[k] / a[k, None], a[k] / 2
say(f"{len(names)} visible objects, {len(T)} triangles within {FAR:.0f} m of the lot, {len(set(M))} materials", len(T) > 400000)
# every triangle into the 2 m cells it passes through
lo, hi = np.floor(T.min(1) / CELL - 1e-6).astype(int), np.floor(T.max(1) / CELL + 1e-6).astype(int); lo[:, :2] = np.maximum(lo[:, :2], np.floor((C - FAR - 2) / CELL).astype(int)); hi[:, :2] = np.minimum(hi[:, :2], np.ceil((C + FAR + 2) / CELL).astype(int)); s = np.maximum(hi - lo + 1, 0); cnt = s.prod(1); I = np.repeat(np.arange(len(T)), cnt); j = np.arange(len(I)) - np.repeat(np.cumsum(cnt) - cnt, cnt)
c = lo[I] + np.stack([j % s[I, 0], j // s[I, 0] % s[I, 1], j // (s[I, 0] * s[I, 1])], 1); mid = (c + .5) * CELL; d = ((mid - T[I, 0]) * n[I]).sum(1); k = np.abs(d) < CELL * .9; I, c, mid, d = I[k], c[k], mid[k], d[k]
pairs = set(); cell = ((c - c.min(0)) @ np.array([1, 4000, 16000000])).astype("i8")
for off in (0, .5):                                              # normals into coarse classes, twice, so that a pair on a class border is found as well
    g = np.floor(n[I] * 6 + off + 1e-3).astype("i8") + 8; key = cell * 4096 + g[:, 0] * 256 + g[:, 1] * 16 + g[:, 2]; o = np.lexsort((d, key)); K, D, J = key[o], d[o], I[o]; h = 1
    while True:
        same = (K[h:] == K[:-h]) & (D[h:] - D[:-h] < .004)
        if not same.any(): break
        u, v = J[:-h][same], J[h:][same]; m = (M[u] != M[v]) & ((n[u] * n[v]).sum(1) > .9995); pairs.update(zip(np.minimum(u, v)[m].tolist(), np.maximum(u, v)[m].tolist())); h += 1
P = np.array(sorted(pairs), int).reshape(-1, 2); P = np.where((a[P[:, 0]] > a[P[:, 1]])[:, None], P[:, ::-1], P)      # the smaller triangle first
near = [np.zeros((0, 2), int)]
for Q in np.array_split(P, max(1, len(P) // 200000)):            # away with pairs whose planes or boxes do not come close
    s_ = ((T[Q[:, 0]] - T[Q[:, 1], :1]) * n[Q[:, 1], None]).sum(2); k = ~((s_ > NEAR).all(1) | (s_ < -NEAR).all(1)); k &= ((T[Q[:, 0]].min(1) < T[Q[:, 1]].max(1) + NEAR) & (T[Q[:, 1]].min(1) < T[Q[:, 0]].max(1) + NEAR)).all(1); near.append(Q[k])
print("CHK  candidates", len(P), end=" "); P = np.concatenate(near); print("close", len(P))


def clip(a, b):                                                  # overlap polygon of two triangles in the plane (counter-clockwise)
    out = a
    for i in range(3):
        p, q = b[i], b[(i + 1) % 3]; e = q - p; s = [e[0] * (r[1] - p[1]) - e[1] * (r[0] - p[0]) for r in out]; new = []
        for r, t, sr, st in zip(out, out[1:] + out[:1], s, s[1:] + s[:1]):
            if sr >= 0: new.append(r)
            if (sr > 0 > st) or (sr < 0 < st): new.append(r + (t - r) * (sr / (sr - st)))
        out = new
        if len(out) < 3: return []
    return out


def triangles(folder):                                           # object -> its triangles, corners in a fixed order
    X = np.fromfile(folder + "/tris.bin", "<f4").reshape(-1, 3, 3); out = collections.defaultdict(set)
    for r in csv.reader(open(folder + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r[0].startswith(NEW) and int(r[4]): out[r[0]] |= {tuple(sorted(map(tuple, t))) for t in np.round(X[int(r[3]):int(r[3]) + int(r[4])].astype("f8"), 4).tolist()}
    return out


was = triangles(os.path.dirname(A[0]) + "/base_dump")            # A-SCENE1-LANE-05: a triangle that is not in it was made or moved here
fresh = lambda i: names[N[i]].startswith(GROUPS) or names[N[i]].startswith(NEW) and tuple(sorted(map(tuple, np.round(T[i], 4).tolist()))) not in was.get(names[N[i]], set())
found = []
for u, v in P:
    e = T[u, 1] - T[u, 0]; e = e / np.linalg.norm(e); f = np.cross(n[u], e); o = T[u, 0]; flat = lambda t: [np.array([(p - o) @ e, (p - o) @ f]) for p in t]; w = clip(flat(T[u]), flat(T[v]))
    if not w: continue
    w = np.array(w); area = abs(sum(p[0] * r[1] - p[1] * r[0] for p, r in zip(w, np.roll(w, -1, 0)))) / 2
    if area < 2e-5: continue
    p = o + e * w[:, :1] + f * w[:, 1:]; off = np.abs((p - T[v, 0]) @ n[v])
    if off.min() < NEAR and off.mean() < NEAR * 1.5: found.append((u, v, area, p.mean(0), off.mean()))
B = BVHTree.FromPolygons(every.reshape(-1, 3).tolist(), np.arange(len(every) * 3).reshape(-1, 3).tolist()); eyes = []
for l in open(H + "/../data/safety_net.txt", encoding="utf8"):
    q = l.rstrip().split("\t")
    if q[0] == "reach0_1" and int(q[1]) % 5 == 0:
        for i, z in enumerate(q[3:]):
            if (int(q[2]) + i) % 5 == 0 and z not in ("", "nan"): eyes += [((int(q[2]) + i) * .1, int(q[1]) * .1, int(z) / 100 + e) for e in (.92, 1.62)]
eyes = np.array(eyes); eyes = eyes[(eyes[:, 1] > 16)]; say(f"{len(eyes)} eye points in the lot and the lanes", len(eyes) > 400)


def seen(p, m):
    s = p + m * .004; d = eyes - s; r = np.linalg.norm(d, axis=1); k = np.where((d @ m) / r > .02)[0]; k = k[np.argsort(r[k])]
    for i in k:
        if B.ray_cast(Vector(s), Vector(d[i] / r[i]), r[i] - .02)[0] is None: return i
    return None


tries = collections.defaultdict(list); G = collections.defaultdict(lambda: [0, 0.0, 9., 0, None, False]); short = lambda i: names[i]
for u, v, area, p, off in found:
    k = tuple(sorted((f"{short(N[u])}:{mats[M[u]]}", f"{short(N[v])}:{mats[M[v]]}"))); g = G[k]; g[0] += 1; g[1] += area; g[2] = min(g[2], off); g[5] = g[5] or fresh(u) or fresh(v)
    g[3] or tries[k].append((area, u, p))
for k, L in tries.items():                                       # up to 24 places of every pair, the largest and some spread over the rest
    L.sort(key=lambda q: -q[0]); g = G[k]; g[4] = (np.round(L[0][2], 2).tolist(), None)
    for _, u, p in L[:12] + L[12::max(1, len(L) // 12)][:12]:
        e = seen(p, n[u])
        if e is not None: g[3] = 1; g[4] = (np.round(p, 2).tolist(), np.round(eyes[e], 1).tolist()); break
rows = [dict(pair=k, triangles=g[0], area_m2=round(g[1], 4), nearest_mm=round(g[2] * 1000, 3), seen=bool(g[3]), example=g[4], new=g[5]) for k, g in sorted(G.items(), key=lambda q: (-q[1][3], -q[1][1]))]
say(f"pairs on new and changed parts: {sum(r['new'] for r in rows)}", not any(r["new"] for r in rows)); say(f"pairs only on old parts that a player can see from the lot or the lanes: {sum(r['seen'] and not r['new'] for r in rows)}", not any(r["seen"] and not r["new"] for r in rows)); say(f"pairs only on old parts that cannot be seen: {sum(not r['seen'] and not r['new'] for r in rows)}")
for r in rows: print("CHK   ", "SEEN  " if r["seen"] else "hidden", "NEW" if r["new"] else "old", " | ".join(s.split("/")[-1] for s in r["pair"]), r["triangles"], f"{r['area_m2']} m2", f"{r['nearest_mm']} mm", r["example"])
if len(A) > 1: json.dump(rows, open(A[1], "w", encoding="utf8", newline="\n"), indent=1)
if len(A) > 2:                                                  # input of make_flicker_fix.py: every pair of the seen kinds, triangle by triangle
    f = [q for q in found if G[tuple(sorted((f"{short(N[q[0]])}:{mats[M[q[0]]]}", f"{short(N[q[1]])}:{mats[M[q[1]]]}")))][3]]; I = np.array([q[:2] for q in f], int).reshape(-1, 2); np.savez(A[2], tri=T[I], normal=n[I], obj=np.array(names)[N[I]], mat=np.array(mats)[M[I]])
print("CHK_OK" if ok else "CHK_FAIL")
