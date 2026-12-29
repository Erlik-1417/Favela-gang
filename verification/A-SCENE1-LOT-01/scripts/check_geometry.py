# A-SCENE1-LANE-05, criterion 7 (and the sizes of the four houses of the upper lane), from A-SCENE1-LANE-04. New here: raised doors, step, brick patches, gates, slope beside step 9, painted ground. blender -b blend/active/favela_scene1_lane_up_r1.blend --python check_geometry.py -- match|facing|overlap THIS_DUMP LAST_DUMP [part 0|1|2]
# match: the four houses against lane_up_layout.json. facing: rays from eye height in the upper lane, wrong-facing faces and gaps compared with the last delivery (grey houses).
# overlap: coplanar pairs between everything visible in the upper lane of the built scene, as far as a new part is involved, and the distance of every crack strip from its wall, measured at the strip.
import bpy, csv, json, math, os, sys, collections, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); D = H + "/../data/"; sys.path.insert(0, H + "/../../../src"); A = sys.argv[sys.argv.index("--") + 1:]
from favela_res import polyhouse as ph, zfix
L4D = H + "/../../A-SCENE1-LANE-04/data/"; FIX = json.load(open(H + "/../../A-SCENE1-LANE-05/data/lane_fix.json", encoding="utf8"))["doors"]; L = json.load(open(L4D + "lane_up_layout.json", encoding="utf8")); HS = {h["id"]: h for h in L["houses"]}; G = np.load(L4D + "old_ground_up.npz"); BOX = [(22.65, 41.0), (23.2, 41.0), (23.2, 45.2), (22.65, 45.2)]; ok = True; CHANGED = {f"{h}_{p}" for h in ("S1_E1", "S1_E2", "S1_C3", "S1_A2", "S1_C4") for p in ("Walls", "Openings")} | {"S1_Lane", "S1_LaneLow", "S1_YardGate", "S1_PassageGate_Frame", "S1_PassageGate_Leaf"}      # BOX: the upper floor of S1_C1 that leans over the lane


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


def opening_parts(hid):
    return [p for p in ("Structure", "Openings", "Roof", "Details") if f"{hid}_{p}" in bpy.data.objects]


def match():
    worst = holes = 0; W = 0.0
    for hid, h in HS.items():
        T = tree(hid + "_Walls"); v = np.array([q.co for q in bpy.data.objects[hid + "_Walls"].data.vertices]); d = dist(v[:, 0], v[:, 1], h["polygon_xy"]); d = np.where((hid == "S1_C1") & (v[:, 2] > 6.2), np.minimum(d, dist(v[:, 0], v[:, 1], BOX)), d); skin = d > -0.04
        for w in h["walls"]:
            f = ph.Frame(w["wall_from"], w["wall_to"])
            for o in w["openings"]:
                up = FIX[hid]["raise_m"] if hid in ("S1_C1", "S1_C2") and abs(o["z0"] + FIX[hid]["raise_m"] - FIX[hid]["z0"]) < 1e-6 and o["z1"] - o["z0"] > 1.8 else 0; o = dict(o, z0=o["z0"] + up, z1=o["z1"] + up); UPS.append(up)      # walk from the middle of the opening to the wall skin on all four sides
                n = -w["inset_m"]; sm, zm = (o["s0"] + o["s1"]) / 2, (o["z0"] + o["z1"]) / 2; found = []
                on = lambda s, z: (lambda q: q[0] is not None and q[3] < .032)(T.ray_cast(Vector(f.at(s, n + .03, z)), Vector(-f.n)))
                for ds, dz, lim in ((-1, 0, o["s0"]), (1, 0, o["s1"]), (0, -1, o["z0"]), (0, 1, o["z1"])):
                    r = 0.0
                    while not on(sm + ds * r, zm + dz * r) and r < 3: r += .002
                    found.append(abs((sm + ds * r if ds else zm + dz * r) - lim))
                holes += 1; W = max(W, *found)
        # corners of the plan
        c = max(min(np.hypot(v[:, 0] - p[0], v[:, 1] - p[1])) for p in h["polygon_xy"]); m = np.abs(d[skin]).max(); say(f"{hid}: {len(v)} points of the walls, skin off the plan at most {m * 1000:.1f} mm, farthest plan corner {c * 1000:.1f} mm", c < .021 and m < .02)
        pr = collections.Counter(); x0, y0, s = G["wide_origin"]
        for part in opening_parts(hid):
            me = bpy.data.objects[f"{hid}_{part}"].data; q = np.array([a.co for a in me.vertices]); g = G["wide"][np.clip(((q[:, 1] - y0) / s).round().astype(int), 0, G["wide"].shape[0] - 1), np.clip(((q[:, 0] - x0) / s).round().astype(int), 0, G["wide"].shape[1] - 1)]
            dd = dist(q[:, 0], q[:, 1], h["polygon_xy"]); low = q[:, 2] < np.nan_to_num(g, nan=-99) + 2.2
            for p in me.polygons:
                for i in p.vertices:
                    if low[i]: pr[me.materials[p.material_index].name] = max(pr[me.materials[p.material_index].name], round(float(dd[i]), 3))
        say(f"{hid}: farthest out below 2.2 m: {dict(pr)}", max(pr.values(), default=0) <= .15)
    say(f"{sum(u > 0 for u in UPS)} doors of these houses raised", sum(u > 0 for u in UPS) == 2); say(f"{holes} openings, largest difference of an edge {W * 1000:.0f} mm", holes == 26 and W < .02)


def dump(d):
    T = np.fromfile(d + "/tris.bin", "<f4").reshape(-1, 3, 3)[:, ::-1]; R = [r for r in csv.reader(open(d + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE)]; tr, nm = [], []
    for r in R:
        if r[1] == "1" and int(r[4]) and r[8] == "1":
            t = T[int(r[3]):int(r[3]) + int(r[4])]; c = (t.min(1).max(0), 0); k = (t[:, :, 0].max(1) > -2) & (t[:, :, 0].min(1) < 42) & (t[:, :, 1].max(1) > 26) & (t[:, :, 1].min(1) < 66); tr.append(t[k]); k &= not r[0].endswith("_Shadow"); tr[-1] = t[k]; nm += [r[0].split("/")[-1] if "S1_LaneUp_R1" not in r[0] and r[0].split("/")[-1] not in CHANGED else "NEW:" + r[0].split("/")[-1]] * int(k.sum())
    return np.concatenate(tr), nm


def bvh(T): return BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), np.arange(len(T) * 3).reshape(-1, 3).tolist())


def facing():
    T, N = dump(A[1]); T0, N0 = dump(A[2]); TOPZ = dict(S1_C2=8.3, S1_E4=7.6, S1_E5=7.6, S1_C1=9.0); a, b = bvh(T), bvh(T0); eyes = []; assert any("NEW:S1_LaneUp" == q for q in N) and all(any(q.startswith("NEW:" + h) for q in N) for h in (*HS, "S1_Stair3", "S5B_C03_Bricks", *CHANGED)), "new parts not found in the dump"
    for l in open(D + "safety_net.txt", encoding="utf8"):
        q = l.rstrip().split("\t")
        if q[0] == "reach0_1" and 372 <= int(q[1]) <= 536 and int(q[1]) % 8 == 0:
            for i, z in enumerate(q[3:]):
                x, y = (int(q[2]) + i) * .1, int(q[1]) * .1
                if (int(q[2]) + i) % 8 == 0 and (15.6 <= x <= 31.4 or y > 44 and 8 <= x <= 15.6) and z not in ("", "nan"): eyes += [(x, y, int(z) / 100 + e) for e in (.92, 1.62)]
    for x, y, z in ((9.9, 49.6, 5.7), (9.2, 49.9, 5.75), (10.8, 49.9, 5.68), (12.2, 48.4, 6.2), (11.2, 47.2, 5.9), (10.6, 35.7, 4.3), (10.0, 35.2, 4.2), (9.7, 34.9, 4.15), (17.1, 34.9, 2.7), (16.9, 35.3, 2.7), (18.2, 36.0, 2.9), (17.8, 36.2, 2.87), (16.6, 48.2, 5.3), (15.9, 48.1, 5.55), (18.3, 36.6, 3.0), (17.6, 36.4, 2.95), (13.7, 31.4, 2.35), (10.9, 39.7, 4.7), (15.0, 26.7, 1.95), (20.2, 38.4, 3.2)): eyes += [(x, y, z + e) for e in (.35, .92, 1.62)]      # close to every changed part, also from low down
    for q in (L["stair"],):                                     # low eye points over the stair, up to the landing
        for s in q["steps"][::2]:
            u, v = s["front_edge_xy"]; u, v = np.array(u) + (-.1, 0), np.array(v) + (-.1, 0); eyes += [(u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f, s["top_z"] + e) for f in (.12, .5, .88) for e in (.35, .92)]
    every = len(eyes); half = int(A[3]) if len(A) > 3 else None; eyes = eyes if half is None else eyes[half::3]      # three parts side by side
    k = np.arange(3000) + .5; ph_ = np.arccos(1 - 2 * k / 3000); th = math.pi * (1 + 5 ** .5) * k; dirs = [Vector(v) for v in np.stack([np.cos(th) * np.sin(ph_), np.sin(th) * np.sin(ph_), np.cos(ph_)], 1)]; wrong, gap, n, r10 = collections.Counter(), [], 0, 0

    def leak(p, d, far):                                         # does the deeper ray run through the inside of a new house, or past a joint piece?
        t = np.arange(.02, min(far, 6), .05); q = np.array(p) + np.outer(t, np.array(d)); return any(((dist(q[:, 0], q[:, 1], h["polygon_xy"]) < -.16) & (q[:, 2] < TOPZ[k])).any() for k, h in HS.items())

    def edge(o, d):                                              # a ray exactly along an edge can slip between two joined faces: it does not count if the rays 0.5 mm to both sides of that edge meet front faces. An open gap 1 mm wide would still count
        s = d.cross(Vector((0, 0, 1))).normalized() * .0005; u = s.cross(d); back = [(lambda h: h[0] is not None and h[1].dot(d) > 1e-4)(a.ray_cast(o + q, d, 60)) for q in (s, -s, u, -u)]; return not (back[0] or back[1]) or not (back[2] or back[3])
    edges = collections.Counter()
    for e in eyes:
        o = Vector(e)
        for d in dirs:
            p, nn, i, r = a.ray_cast(o, d, 60); n += 1
            if p is not None and nn.dot(d) > 1e-4 and "NEW:S5B_C02" in N[i]: r10 += 1
            elif p is not None and nn.dot(d) > 1e-4 and N[i].startswith("NEW:") and "Weeds" not in N[i] and "Grass" not in N[i] and edge(o, d): edges[N[i]] += 1
            elif p is not None and nn.dot(d) > 1e-4 and N[i].startswith("NEW:") and "Weeds" not in N[i] and "Grass" not in N[i]: wrong[N[i]] += 1; wrong_at.setdefault(N[i], []).append((tuple(round(c, 2) for c in e), tuple(round(c, 2) for c in p)))
            p0, _, j, r0 = b.ray_cast(o, d, 60)
            if p0 is not None and (N0[j].startswith(("S1_C1", "S1_C2", "S1_E4", "S1_E5", "S1_Joint_E4_C03", "S1_Joint_E5_C04", "S1_Closure_j", "S1_Projection_S1_C1", "WALL_District_Retaining_Rails"))) and (p is None or r > r0 + .45) and leak(o + d * r0, d, (r if p else 40) - r0): gap.append((tuple(round(c, 2) for c in p0), N0[j], N[i] if p else "sky", round((r if p else 99) - r0, 2)))
    say(f"{len(eyes)} of {every} eye points, {n} rays: {r10} back faces of S5B_C02 as supplied in the OBJ; rays that slipped along an edge {dict(edges)}; wrong-facing first hits on new parts {sum(wrong.values())} {dict(wrong)} {dict((k, v[:6]) for k, v in wrong_at.items())}", not wrong); c = collections.Counter((g[1], g[2]) for g in gap); say(f"rays that get into a new house or past a joint piece (more than 0.45 m deeper than in the last delivery): {len(gap)} {dict(c.most_common(12))}", not gap)
    seen = set()
    for g in gap:
        if g[1:3] not in seen: seen.add(g[1:3]); print("CHK   ", g)


def overlap():
    T, N = dump(A[1]); by = collections.defaultdict(list); [by[n].append(t) for t, n in zip(T, N)]; obs = []; O = np.array([20.0, 46.0, 5.0])      # planes are compared near the lane, not at the origin of the scene
    for n, t in by.items():
        t = np.array(t); t = t[(t[:, :, 0].max(1) > 0) & (t[:, :, 0].min(1) < 33) & (t[:, :, 1].max(1) > 34) & (t[:, :, 1].min(1) < 58)]
        if len(t) == 0: continue
        me = bpy.data.meshes.new("chk"); me.from_pydata((t.reshape(-1, 3) - O).tolist(), [], np.arange(len(t) * 3).reshape(-1, 3).tolist()); o = bpy.data.objects.new("CHK_" + n, me); bpy.context.scene.collection.objects.link(o); obs.append(o)
    by = {n: t for n, t in by.items() if not n.endswith("_Shadow")}; obs = [o for o in obs if not o.name.endswith("_Shadow")]; assert all("NEW:" + n in by for n in ("S1_C2_Step", "S5B_C03_Bricks", *CHANGED, "S1_Stair3", "S1_Stair3_Grass", "S1_LaneUp", "S1_LaneUp_Weeds", "S1_Lane")), "stairs not found"; low = [n for n in by if n.startswith("NEW:")]; say(f"{len(low)} new parts found in the dump, {sum(n.endswith('_Cracks') for n in low)} of them cracks", len(low) >= 28); new = [o for o in obs if o.name[4:] in low]; old = [o for o in obs if o.name[4:] not in low]; P = zfix.same_facing_pairs(new, old); c = collections.Counter(); ex = {}
    far = 0
    for (p, q), v in P.items():
        if "_Cracks" in p[0] + q[0]:                              # the strip stands 4 mm in front of the wall; measured from its own middle
            (a, b) = ((p, q) if "_Cracks" in p[0] else (q, p)); fa, mb = bpy.data.objects[a[0]].data.polygons[a[1]], bpy.data.objects[b[0]].data; fb = mb.polygons[b[1]]
            if "_Cracks" not in b[0] and abs((fa.center - mb.vertices[fb.vertices[0]].co).dot(fa.normal)) > .002: far += 1; continue
        k = tuple(sorted((p[0][4:], q[0][4:]))); r10 = all("S5" in s and "NEW:" not in s for s in k); c[("R10 " if r10 else "") + " / ".join(k)] += 1; f = bpy.data.objects[p[0]].data.polygons[p[1]]; ex.setdefault(k, [round(x + o, 2) for x, o in zip(f.center, O)])
    mine = {k: v for k, v in c.items() if not k.startswith("R10 ")}; say(f"pairs of a crack strip and its wall that are more than 2 mm apart at the strip, not counted: {far}"); say(f"coplanar overlapping pairs with a new part: {sum(mine.values())} {mine} {({str(k): v for k, v in ex.items() if not all("S5" in s and "NEW:" not in s for s in k)})}; inside or between the existing houses' own parts (as in R10, unchanged): {sum(c.values()) - sum(mine.values())}", not mine)

    A_ = [(t, n) for t, n in zip(T, N) if "_Cracks" not in n and "_Weeds" not in n and "_Grass" not in n and n != "NEW:S1_LaneUp"]; B = bvh(np.array([t for t, _ in A_])); gap = []
    for n in low:
        if n.endswith("_Cracks"):
            for t in by[n]:
                e = t.astype(float); m = Vector(e.mean(0)); k = np.cross(e[1] - e[0], e[2] - e[0]); h = B.ray_cast(m + Vector(k / np.linalg.norm(k)) * .001, Vector(-k / np.linalg.norm(k)), .2); gap.append(h[3] - .001 if h[0] else 9)
    say(f"{len(gap)} triangles of crack strips, distance to the wall behind them {min(gap) * 1000:.2f} to {max(gap) * 1000:.2f} mm", len(gap) > 3000 and min(gap) > .003 and max(gap) < .006)


wrong_at, UPS = {}, []; {"match": match, "facing": facing, "overlap": overlap}[A[0]](); print("CHK_OK" if ok else "CHK_FAIL")
