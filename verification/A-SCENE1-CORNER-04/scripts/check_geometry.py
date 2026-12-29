# Criteria 2 and 3. blender -b blend/active/favela_scene1_corner_r1.blend --python check_geometry.py -- match|facing|overlap DUMP_NEW DUMP_NINTH
# match: houses against corner_layout.json and c02_door_materials.obj. facing: rays from eye height, wrong-facing faces and gaps compared with the ninth mockup.
# overlap: coplanar pairs between everything visible in the corner of the built scene, as far as a new part is involved.
import bpy, csv, json, math, os, sys, collections, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); D = H + "/../data/"; D1 = H + "/../../A-SCENE1-CORNER-01/data/"; sys.path.insert(0, H + "/../../../src"); A = sys.argv[sys.argv.index("--") + 1:]
from favela_res import polyhouse as ph, zfix
L = json.load(open(D1 + "corner_layout.json", encoding="utf8")); HS = {h["id"]: h for h in L["houses"]}; G = np.load(D1 + "old_ground.npz"); ok = True


def say(t, good=None):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "" if good is None else "PASS" if good else "FAIL", t)


def dist(x, y, P):                                               # distance to a polygon, negative inside
    d = np.full(np.shape(x), 1e9); m = np.zeros(np.shape(x), bool)
    for a, b in zip(np.array(P, float), np.roll(np.array(P, float), -1, 0)):
        e = b - a; t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1]))
        if e[1]: m ^= ((a[1] > y) != (b[1] > y)) & (x < e[0] * (y - a[1]) / e[1] + a[0])
    return np.where(m, -d, d)


def tree(*names):
    V, F = [], []
    for n in names:
        me = bpy.data.objects[n].data; k = len(V); V += [v.co[:] for v in me.vertices]; F += [[i + k for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(V, F)


def match():
    worst = holes = 0; W = 0.0
    for hid, h in HS.items():
        T = tree(hid + "_Walls"); v = np.array([q.co for q in bpy.data.objects[hid + "_Walls"].data.vertices]); d = dist(v[:, 0], v[:, 1], h["polygon_xy"]); skin = d > -0.10
        for w in h["walls"]:
            f = ph.Frame(w["wall_from"], w["wall_to"])
            for o in w["openings"]:                              # walk from the middle of the opening to the wall skin on all four sides
                n = -w["inset_m"]; sm, zm = (o["s0"] + o["s1"]) / 2, (o["z0"] + o["z1"]) / 2; found = []
                on = lambda s, z: (lambda q: q[0] is not None and q[3] < .032)(T.ray_cast(Vector(f.at(s, n + .03, z)), Vector(-f.n)))
                for ds, dz, lim in ((-1, 0, o["s0"]), (1, 0, o["s1"]), (0, -1, o["z0"]), (0, 1, o["z1"])):
                    r = 0.0
                    while not on(sm + ds * r, zm + dz * r) and r < 3: r += .002
                    found.append(abs((sm + ds * r if ds else zm + dz * r) - lim))
                holes += 1; W = max(W, *found)
        # corners of the plan
        v = np.concatenate([v, [q.co for q in bpy.data.objects[hid + "_Structure"].data.vertices]])      # columns stand in the corners of S1_E2
        c = max(min(np.hypot(v[:, 0] - p[0], v[:, 1] - p[1])) for p in h["polygon_xy"]); worst = max(worst, float(np.abs(d[skin]).max()) if hid != "S1_C3" else 0); say(f"{hid}: wall skin off the polygon at most {np.abs(d[skin]).max() * 1000:.1f} mm (C3 includes the projecting room), farthest plan corner {c * 1000:.1f} mm", c < .021)
        pr = collections.Counter(); x0, y0, s = G["wide_origin"]
        for part in ("Structure", "Openings", "Roof", "Details"):
            me = bpy.data.objects[f"{hid}_{part}"].data; q = np.array([a.co for a in me.vertices]); g = G["wide"][np.clip(((q[:, 1] - y0) / s).round().astype(int), 0, 287), np.clip(((q[:, 0] - x0) / s).round().astype(int), 0, 225)]
            dd = dist(q[:, 0], q[:, 1], h["polygon_xy"]); low = q[:, 2] < np.nan_to_num(g, nan=-99) + 2.2
            for p in me.polygons:
                for i in p.vertices:
                    if low[i]: pr[me.materials[p.material_index].name] = max(pr[me.materials[p.material_index].name], round(float(dd[i]), 3))
        say(f"{hid}: farthest out below 2.2 m: {dict(pr)}", max(pr.values(), default=0) <= .15)
    say(f"{holes} openings, largest difference of an edge {W * 1000:.0f} mm", holes == 23 and W < .02)
    V, F, g = [], collections.defaultdict(set), None
    for l in open(D1 + "c02_door_materials.obj", encoding="utf8"):
        a = l.split()
        if a[:1] == ["v"]: V.append([float(x) for x in a[1:4]])
        elif a[:1] == ["g"]: g = a[1]
        elif a[:1] == ["f"]: F[g] |= {int(x) - 1 for x in a[1:]}
    m = 0
    for g, i in F.items():
        from mathutils.kdtree import KDTree
        A1, B1 = np.array(V)[sorted(i)], np.array([q.co for q in bpy.data.objects[g].data.vertices])
        for P, Q in ((A1, B1), (B1, A1)):
            k = KDTree(len(P)); [k.insert(p, j) for j, p in enumerate(P)]; k.balance(); m = max(m, max(k.find(q)[2] for q in Q))
    say(f"S5B_C02: {len(F)} groups, farthest vertex {m * 1000:.4f} mm", m < .001)


def dump(d):
    T = np.fromfile(d + "/tris.bin", "<f4").reshape(-1, 3, 3)[:, ::-1]; R = [r for r in csv.reader(open(d + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE)]; tr, nm = [], []
    for r in R:
        if r[1] == "1" and int(r[4]) and r[8] == "1":
            t = T[int(r[3]):int(r[3]) + int(r[4])]; c = (t.min(1).max(0), 0); k = (t[:, :, 0].max(1) > 2) & (t[:, :, 0].min(1) < 22) & (t[:, :, 1].max(1) > 26) & (t[:, :, 1].min(1) < 54); tr.append(t[k]); nm += [r[0].split("/")[-1] if "S1_Corner_R4" not in r[0] else "NEW:" + r[0].split("/")[-1]] * int(k.sum())
    return np.concatenate(tr), nm


def bvh(T): return BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), np.arange(len(T) * 3).reshape(-1, 3).tolist())


def facing():
    T, N = dump(A[1]); T0, N0 = dump(A[2]); TOPZ = dict(S1_E1=8.3, S1_E2=8.8, S1_E3=10.5, S1_C3=10.4); a, b = bvh(T), bvh(T0); eyes = []; lane = tree("S1_Lane", "S1_Wedge", "S1_Lane_Stair")
    for l in open(D + "safety_net.txt", encoding="utf8"):
        q = l.rstrip().split("\t")
        if q[0] == "reach0_1" and 328 <= int(q[1]) <= 476 and int(q[1]) % 6 == 0:
            for i, z in enumerate(q[3:]):
                x, y = (int(q[2]) + i) * .1, int(q[1]) * .1
                if (int(q[2]) + i) % 6 == 0 and 5.5 <= x <= 15.5 and z not in ("", "nan"): eyes += [(x, y, int(z) / 100 + e) for e in (.92, 1.62)]
    k = np.arange(3000) + .5; ph_ = np.arccos(1 - 2 * k / 3000); th = math.pi * (1 + 5 ** .5) * k; dirs = [Vector(v) for v in np.stack([np.cos(th) * np.sin(ph_), np.sin(th) * np.sin(ph_), np.cos(ph_)], 1)]; wrong, gap, n, r10 = collections.Counter(), [], 0, 0

    def leak(p, d, far):                                         # does the deeper ray run through the inside of a new house, or past a joint piece?
        t = np.arange(.02, min(far, 6), .05); q = np.array(p) + np.outer(t, np.array(d)); return any(((dist(q[:, 0], q[:, 1], h["polygon_xy"]) < -.16) & (q[:, 2] < TOPZ[k])).any() for k, h in HS.items())
    for e in eyes:
        o = Vector(e)
        for d in dirs:
            p, nn, i, r = a.ray_cast(o, d, 60); n += 1
            if p is not None and nn.dot(d) > 1e-4 and "NEW:S5B_C02" in N[i]: r10 += 1
            elif p is not None and nn.dot(d) > 1e-4 and N[i].startswith("NEW:") and "Weeds" not in N[i]: wrong[N[i]] += 1; wrong_at.setdefault(N[i], []).append((tuple(round(c, 2) for c in e), tuple(round(c, 2) for c in p)))
            p0, _, j, r0 = b.ray_cast(o, d, 60)
            if p0 is not None and (N0[j].startswith(("S1_E1", "S1_E2", "S1_E3", "S1_C3", "S5B_C02", "S5C_Edge_C02", "S1_Joint", "S1_Projection"))) and (p is None or r > r0 + .45) and leak(o + d * r0, d, (r if p else 40) - r0): gap.append((tuple(round(c, 2) for c in p0), N0[j], N[i] if p else "sky", round((r if p else 99) - r0, 2)))
    say(f"{len(eyes)} eye points, {n} rays: {r10} back faces of S5B_C02 as supplied in the OBJ; wrong-facing first hits on new parts {sum(wrong.values())} {dict(wrong)} {dict((k, v[:6]) for k, v in wrong_at.items())}", not wrong); c = collections.Counter((g[1], g[2]) for g in gap); say(f"rays that get into a new house or past a joint piece (more than 0.45 m deeper than in the ninth mockup): {len(gap)} {dict(c.most_common(12))}", not gap)
    seen = set()
    for g in gap:
        if g[1:3] not in seen: seen.add(g[1:3]); print("CHK   ", g)


def overlap():
    T, N = dump(A[1]); by = collections.defaultdict(list); [by[n].append(t) for t, n in zip(T, N)]; obs = []; near = lambda t: (t[:, :, 0].max() > 7.5) & (t[:, :, 0].min() < 19.5) & (t[:, :, 1].max() > 30) & (t[:, :, 1].min() < 48.5)
    for n, t in by.items():
        t = np.array(t); t = t[(t[:, :, 0].max(1) > 5) & (t[:, :, 0].min(1) < 19.5) & (t[:, :, 1].max(1) > 30) & (t[:, :, 1].min(1) < 48.5)]
        if len(t) == 0: continue
        me = bpy.data.meshes.new("chk"); me.from_pydata(t.reshape(-1, 3).tolist(), [], np.arange(len(t) * 3).reshape(-1, 3).tolist()); o = bpy.data.objects.new("CHK_" + n, me); bpy.context.scene.collection.objects.link(o); obs.append(o)
    new = [o for o in obs if "NEW:" in o.name]; old = [o for o in obs if "NEW:" not in o.name]; P = zfix.same_facing_pairs(new, old); c = collections.Counter(); ex = {}
    for (p, q), v in P.items():
        k = tuple(sorted((p[0][4:], q[0][4:]))); r10 = all("S5" in s for s in k); c[("R10 " if r10 else "") + " / ".join(k)] += 1; f = bpy.data.objects[p[0]].data.polygons[p[1]]; ex.setdefault(k, [round(x, 2) for x in f.center])
    mine = {k: v for k, v in c.items() if not k.startswith("R10 ")}; say(f"coplanar overlapping pairs with a new part: {sum(mine.values())} {mine} {({str(k): v for k, v in ex.items() if not all('S5' in s for s in k)})}; inside or between the existing houses' own parts (as in R10, unchanged): {sum(c.values()) - sum(mine.values())}", not mine)


wrong_at = {}; {"match": match, "facing": facing, "overlap": overlap}[A[0]](); print("CHK_OK" if ok else "CHK_FAIL")
