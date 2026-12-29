# A-SCENE1-LOT-01, criteria 2 to 4, 6 to 9 and 12, on the geometry dump of the built scene. Every part runs alone, so that they can run side by side (check_lot.sh).
# blender -b --factory-startup --python-exit-code 1 --python check_lot.py -- match|letters|doors|edges|facing K N|ground K N|joint|shots|limits DUMP REPO
import bpy, collections, csv, json, math, os, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); REPO = os.path.abspath(H + "/../../..").replace("\\", "/"); sys.path.insert(0, REPO + "/src"); A = sys.argv[sys.argv.index("--") + 1:]; MODE, DUMP = A[0], A[1]; PART, PARTS = (int(A[2]), int(A[3])) if len(A) > 3 else (0, 1)
from favela_res import lot_ground as G, polyhouse as ph, worn_lane as W
FAV = REPO + "/unity/FavelaURPTest/Assets/Favela/"; L = G.LAYOUT; HS = {h["id"]: h for h in L["houses"]}; ok = True


def say(t, good=None):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t, flush=True)


RAW = np.fromfile(DUMP + "/tris.bin", "<f4").reshape(-1, 3, 3)[:, ::-1]; ROWS = list(csv.reader(open(DUMP + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE))
LEAVE = ("Player", "Figure180", "StageB1_Backdrop", "StageB3_Foliage")


class Set:
    """Triangles of the scene with their object names. visible: renderers that are on; solid: colliders. later: which street state."""

    def __init__(self, visible=True, later=False, want=lambda path: True, box=(20, 22, 64, 62)):
        T, N, M = [], [], []
        for r in ROWS:
            on = later == ("/S1_Later/" in r[0]) if "/S1_Later/" in r[0] or "/S1_Age3/" in r[0] else r[1] == "1"
            if not on or not int(r[4]) or any(q in r[0] for q in LEAVE) or not (r[8] == "1" if visible else r[5]) or not want(r[0]): continue
            t = RAW[int(r[3]):int(r[3]) + int(r[4])]; names = [q.split(":")[1] for q in r[6].split(";") if q for _ in range(int(q.split(":")[0]))]; k = (t[:, :, 0].max(1) > box[0]) & (t[:, :, 0].min(1) < box[2]) & (t[:, :, 1].max(1) > box[1]) & (t[:, :, 1].min(1) < box[3]); T.append(t[k]); N += [r[0]] * int(k.sum()); M += [m for m, q in zip(names, k) if q]
        self.t = np.concatenate(T); self.n, self.m = N, M; self.b = BVHTree.FromPolygons(self.t.reshape(-1, 3).tolist(), np.arange(len(self.t) * 3).reshape(-1, 3).tolist())

    def ray(self, o, d, far=60.0):
        h = self.b.ray_cast(Vector(o), Vector(d), far); return (h[0], h[1], self.n[h[2]].split("/")[-1], h[3], h[2]) if h[0] else None

    def down(self, x, y, z, far=6.0): return self.ray((x, y, z), (0, 0, -1), far)


ours = lambda p: p.startswith(("S1_Lot_R1/", "S1_Market_R1/"))


def reach():
    """Cells a child or an adult can stand on, both street states: {(ix, iy): height}, 0.1 m."""
    out = {}
    for l in open(H + "/../data/safety_net.txt", encoding="utf8"):
        q = l.rstrip().split("\t")
        if q[0].startswith("reach"):
            for i, z in enumerate(q[3:]):
                if z not in ("", "nan"): out[int(q[2]) + i, int(q[1])] = int(z) / 100
    return out


def match():
    holes, worst = 0, 0.0
    for hid, h in HS.items():
        S = Set(want=lambda p: p.endswith("/" + hid + "_Walls") and ours(p)); P = h["polygon_xy"]; v = S.t.reshape(-1, 3); d = W.edge_distance(v[:, 0], v[:, 1], P); skin = d > -.04; inset = max(w["inset_m"] for w in h["walls"]); c = max(np.hypot(v[:, 0] - p[0], v[:, 1] - p[1]).min() for p in P); m = float(np.abs(d[skin]).max())
        for w in h["walls"]:
            f = ph.Frame(w["wall_from"], w["wall_to"]); n = -w["inset_m"]
            for o in w["openings"]:
                sm, zm = (o["s0"] + o["s1"]) / 2, (o["z0"] + o["z1"]) / 2; on = lambda s, z: (lambda q: q is not None and q[3] < .032)(S.ray(f.at(s, n + .03, z), -f.n, 1)); found = []
                for ds, dz, lim in ((-1, 0, o["s0"]), (1, 0, o["s1"]), (0, -1, o["z0"]), (0, 1, o["z1"])):
                    r = 0.0
                    while not on(sm + ds * r, zm + dz * r) and r < 3: r += .002
                    found.append(abs((sm + ds * r if ds else zm + dz * r) - lim))
                holes += 1; worst = max(worst, *found)
        say(f"2 {hid}: skin off the plan at most {m * 1000:.1f} mm, farthest plan corner {c * 1000:.1f} mm, inset {inset}", len(v) > 50 and m < .02 and c < .02 + inset)
    say(f"2 {holes} openings, largest difference of an edge {worst * 1000:.0f} mm", holes == 41 and worst < .02)


def load(blend, name):
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(f"{REPO}/blend/active/{blend}.blend") as (_, to): to.objects = [name]
    return to.objects[0]


def letters():
    """Every painted text: its ink in the picture, brought back to the wall through the corners of the quads."""
    got = json.load(open(FAV + "Models/Scene1MarketR1/favela_scene1_market_r1.json", encoding="utf8"))["letters"]; n = 0; want_accents = {"Ã": "tilde", "É": "acute", "Á": "acute", "Ó": "acute", "Ç": "cedilla"}
    def quads(blend, name, tex):
        me = load(blend, name).data; im = bpy.data.images.load(FAV + f"Textures/Scene1/{tex}.png"); w, h = im.size; a = np.empty(w * h * 4, "f4"); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., 3]; uv = me.uv_layers[0].data; return [(np.array([me.vertices[i].co[:] for i in p.vertices]), np.array([uv[i].uv[:] for i in p.loop_indices]), a) for p in me.polygons]
    Q = {"market": quads("favela_scene1_market_r1", "S1_mkt_Paint", "T_S1_Market_Paint"), "fretes": quads("favela_scene1_lot_r1", "S1_Fretes_Paint", "T_S1_Lot_Fretes")}; frames = {"S1_mkt east": ph.Frame((30.85, 29.16), (30.85, 36.92)), "S1_mkt north": ph.Frame((30.85, 36.92), (21.15, 36.92)), "BLD": ph.Frame((36.78, 28.80), (32.02, 28.80))}
    for t in L["letters"]:
        key = "BLD" if t["on"].startswith("BLD") else "S1_mkt east" if "east" in t["on"] else "S1_mkt north"; f = frames[key]; cap = t["cap_height_m"]; best = None
        for v, uv, a in Q["fretes" if key == "BLD" else "market"]:
            s, z = (v - f.p) @ f.a if len(f.a) == 3 else (v[:, :2] - np.array(f.p)[:2]) @ np.array(f.a)[:2], v[:, 2]; out = (v[:, :2] - np.array(f.p)[:2]) @ np.array(f.n)[:2]
            if np.abs(out).max() > .06 or not (s.min() < t["s"] + .2 < s.max() and z.min() < t["z"] + cap / 2 < z.max()): continue
            hh, ww = a.shape; x0, x1, y0, y1 = [int(round(q)) for q in (uv[:, 0].min() * ww, uv[:, 0].max() * ww, uv[:, 1].min() * hh, uv[:, 1].max() * hh)]; best = (a[y0:y1, x0:x1], s.min(), s.max(), z.min(), z.max())
        if best is None: say(f"2 text {t['text']}: no picture on its wall", False); continue
        a, s0, s1, z0, z1 = best; px, pz = (s1 - s0) / a.shape[1], (z1 - z0) / a.shape[0]; body = a[max(0, int((t["z"] - .02 - z0) / pz)):int((t["z"] + cap + .02 - z0) / pz)] > .5; ys, xs = np.where(body); left = s0 + xs.min() * px; low = t["z"] - .02 + ys.min() * pz if t["z"] - .02 > z0 else z0 + ys.min() * pz; rows = np.where(body.mean(1) > .02)[0]; top = max(z0, t["z"] - .02) + (rows.max() + 1) * pz
        above = a[int((t["z"] + cap * 1.06 - z0) / pz):int((t["z"] + cap * 1.36 - z0) / pz)] > .4; acc = [want_accents[c] for c in t["text"] if c in want_accents]; runs = int(((above.any(0)[1:]) & ~(above.any(0)[:-1])).sum()) if above.size else 0; below = (a[max(0, int((t["z"] - cap * .30 - z0) / pz)):max(1, int((t["z"] - cap * .06 - z0) / pz))] > .4).any(); n += 1
        say(f"2 text \"{t['text']}\": left edge off by {(left - t['s']) * 1000:.0f} mm, foot {(low - t['z']) * 1000:.0f} mm, cap height {top - max(low, t['z'] - .02):.3f} for {cap}; accents wanted {acc}, marks above the letters {runs}, below {bool(below)}", abs(left - t["s"]) < .025 and abs(low - t["z"]) < .025 and abs(top - t["z"] - cap) < .03 and (not [q for q in acc if q != 'cedilla'] or runs >= len([q for q in acc if q != 'cedilla'])) and ("cedilla" not in acc or below))
    say(f"2 {n} painted texts found", n == 9); assert len(got) == 7


def doors():
    S = Set(want=lambda p: p.split("/")[-1].startswith(("S1_LotGround", "S1_Lot_Steps", "TERRAIN")) and "Crumbs" not in p); n = 0
    for hid, h in HS.items():
        for w in h["walls"]:
            f = ph.Frame(w["wall_from"], w["wall_to"])
            for o in w["openings"]:
                if o.get("k") != "door" or o["z0"] > 6: continue
                gr, st = [], []
                for s in np.arange(o["s0"] + .01, o["s1"], .02):
                    for q in (.05, .085, .12): r = S.down(*f.at(s, q, 0)[:2], o["z0"] + .5); st.append(o["z0"] - r[0].z)
                    r = S.down(*f.at(s, .46, 0)[:2], o["z0"] + .5); gr.append(r[0].z)
                    top = S.down(*f.at(s, .12, 0)[:2], o["z0"] + .5)
                    if "Steps" in top[2]: gr[-1] = top[0].z - gr[-1]
                    else: gr[-1] = 0
                n += 1; say(f"3 {hid}: sill {min(st) * 100:.1f} to {max(st) * 100:.1f} cm above ground or step; step {min(gr) * 100:.1f} to {max(gr) * 100:.1f} cm high", .03 <= min(st) and max(st) <= .18 and max(gr) <= .18)
    say(f"3 {n} street doors", n == 9)


def edges():
    S = Set(want=lambda p: "CL08_D02" in p or "CL08_D04" in p)
    for name, corner, along, out, z0, z1, coat in (("CL08_D02", (24.357, 48.423), (.9519, -.3075), (-.307, -.952), 4.49, 7.27, "Sage"), ("CL08_D04 west", (24.884, 45.179), (.9180, .3966), (-.397, .918), 3.78, 6.56, "White"), ("CL08_D04 south", (27.505, 39.122), (.9180, .3966), (.397, -.918), 3.78, 6.56, "White")):
        zs = np.arange(z0, z1, .01); prof = []
        for z in zs:
            far = 0.0
            for s in np.arange(.006, .80, .004):
                p = np.array(corner) + np.array(along) * s + np.array(out) * .05; r = S.ray((*p, z), (-out[0], -out[1], 0), .3)
                if r and coat in S.m[r[4]] and "PaintEdge" in r[2] or r and coat in S.m[r[4]] and "_Walls" in r[2]: far = s
            prof.append(far)
        prof = np.array(prof); best = 0
        for i in range(len(zs)):
            j = max(i + 2, i + best + 1)
            while j < len(zs):
                a = np.polyfit(zs[i:j + 1], prof[i:j + 1], 1); 
                if np.abs(np.polyval(a, zs[i:j + 1]) - prof[i:j + 1]).max() > .006: break
                best = j - i; j += 1
        say(f"4 {name}: paint on the side wall {prof.min():.2f} to {prof.max():.2f} m wide, mean {prof.mean():.2f}; longest straight piece {best * 1:.0f} cm", prof.max() > .1 and best <= 30)
    F = json.load(open(H + "/../data/flicker_fix.json", encoding="utf8"))["parts"]; every = Set(box=(-2, 8, 64, 62)); seen = 0
    for p in F:
        k = p["obj"].split("/")[-1]
        if p["metres"] < .02 or k not in ("CL08_D04_Roof", "S5B_C01_Roof", "S5B_C02_Details"): continue
        own = np.array([q for q, n in zip(every.t, every.n) if n == p["obj"]]).reshape(-1, 3); gaps = []; mate = Set(want=lambda q: q.split("/")[-1].startswith(k.rsplit("_", 1)[0]) and q != p["obj"], box=(-2, 8, 64, 62))
        for q in p["points"]:
            a, d = np.array(q["p"]), np.array(q["d"]); at = a + d; assert np.linalg.norm(own - at, axis=1).min() < .0016, (k, q); u = d / np.linalg.norm(d); c = np.mean([np.array(e["p"]) + np.array(e["d"]) for e in p["points"] if np.linalg.norm(np.array(e["p"]) - a) < .4 and np.dot(np.array(e["d"]), d) > 0], 0); inner = at + (c - at) * .1; r = mate.ray(inner + u * .001, -u, .2)
            if r: gaps.append(r[3] - .001)
        seen += 1; say(f"4 {k}: {len(p['points'])} corner points stand forward, {len(gaps)} of them over a wall, {min(gaps) * 100:.1f} to {max(gaps) * 100:.1f} cm in front of it", gaps and .02 <= min(gaps) and max(gaps) <= .04)
    say(f"4 {seen} named parts with ends that stand forward", seen == 3); B = Set(box=(8, 26, 18, 36)); bad = collections.Counter(); n = 0
    for x in np.arange(12.61, 12.95, .02):
        for y in np.arange(30.41, 31.0, .02):
            r = B.down(x, y, 5.0, 5); n += 1
            if r and r[2].startswith("TERRAIN"): bad[r[2]] += 1
    say(f"4 beside the doorstep of S1_E1: {n} points, old ground on top at {dict(bad)}", n > 400 and not bad)


def eye_points():
    R = reach(); out = [(x * .1, y * .1, z + e) for (x, y), z in sorted(R.items()) if x % 9 == 0 and y % 9 == 0 and 30.4 < x * .1 < 55 and 26 < y * .1 < 44.5 for e in (.92, 1.62)]; out += [(x * .1, y * .1, z + e) for (x, y), z in sorted(R.items()) if x % 9 == 0 and y % 9 == 0 and 21 < x * .1 < 30.9 and 31.6 < y * .1 < 41 for e in (.92, 1.62)]; return out + [(x, y, z) for x, y, z in ((30.9, 37.4, 3.6), (32.2, 30.3, 3.5), (33.6, 32.6, 4.3), (30.5, 37.0, 4.0), (26.4, 37.6, 3.9), (48.6, 40.9, 4.2), (52.6, 40.2, 4.3))]


def facing():
    S = Set(box=(8, 14, 70, 70)); eyes = eye_points(); every = len(eyes); eyes = eyes[PART::PARTS]; k = np.arange(2600) + .5; p_ = np.arccos(1 - 2 * k / 2600); t = math.pi * (1 + 5 ** .5) * k; D = [Vector(v) for v in np.stack([np.cos(t) * np.sin(p_), np.sin(t) * np.sin(p_), np.cos(p_)], 1)]; wrong, slip, two, inside, n = collections.defaultdict(list), 0, 0, collections.defaultdict(list), 0
    both = ("Weeds", "Paint", "Shop_Glass"); shrunk = {h: ph.offset(q["polygon_xy"], -.30) for h, q in HS.items() if h != "S1_mkt"}; tops = {h: q["grey_top_z"] for h, q in HS.items()}; box = {h: (np.min(P, 0), np.max(P, 0)) for h, P in shrunk.items()}

    def edge(o, d):
        s = d.cross(Vector((0, 0, 1))).normalized() * .0005; u = s.cross(d); b = [(lambda h: h[0] is not None and h[1].dot(d) > 1e-4)(S.b.ray_cast(o + q, d, 60)) for q in (s, -s, u, -u)]; return not (b[0] or b[1]) or not (b[2] or b[3])
    for e in eyes:
        o = Vector(e)
        for d in D:
            p, nn, i, r = S.b.ray_cast(o, d, 60); n += 1
            if p is None: continue
            if nn.dot(d) > 1e-4 and ours(S.n[i]) and not any(q in S.n[i] or q in S.m[i] for q in both):
                if any(m.dot(d) < -1e-4 for _, m, _, _ in S.b.find_nearest_range(p, 2e-5)): two += 1      # leaves of the tomatoes: a face on either side of the same sheet
                elif edge(o, d): slip += 1
                else: wrong[S.n[i].split("/")[-1]].append((tuple(round(c, 2) for c in e), tuple(round(c, 2) for c in p)))
            for h, (a, b) in box.items():
                if a[0] < p.x < b[0] and a[1] < p.y < b[1] and p.z < tops[h] - .3 and W.edge_distance(np.array([p.x]), np.array([p.y]), shrunk[h])[0] < 0 and p.z > 3.0: inside[h].append((tuple(round(c, 2) for c in e), tuple(round(c, 2) for c in p), S.n[i].split("/")[-1]))
    say(f"6 {len(eyes)} of {every} eye points, {n} rays: wrong-facing first hits on new parts {({k: (len(v), v[:3]) for k, v in wrong.items() if "_Int_" not in k})}; {slip} rays slipped along an edge, {two} hit a sheet with two sides", len(eyes) > 20 and not any("_Int_" not in k for k in wrong)); say(f"6 the same on the turned copies of the approved interior, whose meshes had to stay {({k: (len(v), v[:3]) for k, v in wrong.items() if '_Int_' in k})}"); say(f"6 rays that end inside a closed house {({k: (len(v), v[:3]) for k, v in inside.items()})}", not inside)


def ground():
    R = reach(); V = {q: Set(later=q) for q in (False, True)}; C = {q: Set(False, q) for q in (False, True)}; X = np.arange(30.80, 54.8, .05)[PART::PARTS]; Y = np.arange(25.95, 44.6, .05); houses = [np.array(q["polygon_xy"]) for q in HS.values()]; walk = [k for k in R]; near = np.zeros((620, 620), bool)
    for x, y in walk: near[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = True
    solid = [np.array(p) for p in G.WALLS]
    tot = collections.Counter(); ex = collections.defaultdict(list); dz = []
    for x in X:
        for y in Y:
            if not any(a <= x <= c and b <= y <= d for a, b, c, d in G.RECTS) or not near[int(round(y * 10)), int(round(x * 10))]: continue
            for later in (False, True):
                if later and not (x < 32.4 and y < 29.6): continue      # the two street states only differ there
                v = [h for h in down_all(V[later], x, y) if not h[1].startswith(("S1_Goal", "S1_Tape", "S1_Sign"))]; c = down_all(C[later], x, y); tot["points"] += 1; low = [h for h in v if h[0] < 4.35 and h[1].startswith(("S1_LotGround", "TERRAIN", "S1_LaneUp", "S1_LotSurface", "S1_EarthSlope", "S1_LotSteps", "S1_Later", "S1_StreetTop", "S1_Lot_Steps", "S1_mkt_Room", "S1_Street")) and "Crumbs" not in h[1] and "Weeds" not in h[1]]
                if not low and (v and any(h[1].startswith(("S1_Closure", "S1_YardWall", "S1_Climbing")) for h in v)): tot["inside a wall"] += 1; continue
                if not low: tot["no visible ground"] += 1; ex["no visible ground"].append((round(x, 2), round(y, 2), later, v[:2])); continue
                z, n = low[0][:2]; tot["top " + n] += 1; col = [h for h in c if abs(h[0] - z) < .12 and not h[1].startswith("S1_Goal")]
                if not n.startswith(("S1_LotGround", "S1_Lot_Steps", "S1_LaneUp")) and not (x < 32.3 and y < 29.4): tot["other ground on top"] += 1; ex["other ground on top"].append((round(x, 2), round(y, 2), n))
                if any(h[1].startswith(("TERRAIN", "S1_LotSurface")) and z - h[0] < .30 for h in low[1:]) and not (x < 32.3 and y < 29.4): tot["old ground close under it"] += 1; ex["old ground close under it"].append((round(x, 2), round(y, 2), low[:3]))
                if not col: tot["no walking surface"] += 1; ex["no walking surface"].append((round(x, 2), round(y, 2), n, c[:2])); continue
                if n == "S1_LotGround":
                    q = [h for h in col if h[1] == "S1_LotGround_Walk"]
                    if q: dz.append(z - q[0][0])
                    # the borders are tucked 3 cm down over 6 cm, slope .89: such a strip is no second surface
                    if sum(h[1].endswith(("LotGround_Walk", "LaneUp_Walk")) and h[2] > .93 for h in col) > 1: tot["two walking surfaces"] += 1; ex["two walking surfaces"].append((round(x, 2), round(y, 2), [h for h in col]))
    dz = np.array(dz); far = int((np.abs(dz) > .02).sum()); say(f"7 {tot['points']} points of a 5 cm grid where a player can stand or look down: {dict(tot)}"); say(f"7 visible minus walking height {dz.min() * 100:.2f} to {dz.max() * 100:.2f} cm over {len(dz)} points, more than 2 cm: {far}", len(dz) > 500 and far == 0)
    for k in ("no visible ground", "no walking surface", "other ground on top", "old ground close under it", "two walking surfaces"): say(f"7 {k}: {tot[k]} {ex[k][:6]}", tot[k] == 0)


def down_all(S, x, y, z=4.6, far=2.6):
    x, y = x + .00037, y + .00053                                  # never exactly on a grid line of the mesh
    out, top, last = [], z, -1
    for _ in range(80):
        h = S.b.ray_cast(Vector((x, y, top)), Vector((0, 0, -1)), far)
        if h[0] is None: break
        if h[2] != last: out.append((h[0].z, S.n[h[2]].split("/")[-1], abs(h[1].z)))
        far -= h[3] + 1e-5; top = h[0].z - 1e-5; last = h[2]
    return out


def bare():
    rep = json.load(open(REPO + "/blend/active/favela_scene1_lot_r1.report.json", encoding="utf8"))["ground"]; s = .02; x, y = np.meshgrid(np.arange(32.4, 42.4, s), np.arange(28.2, 35.4, s)); q = G.earth_field(x, y)[1]; free = np.min([W.edge_distance(x, y, P) for P in G.WALLS], 0) > 0; a = float(((q > 0) & free).sum()) * s * s; say(f"7 bare earth of the lot {a:.1f} m2 (with the pixels of the pictures {rep['bare_earth_m2']})", 36 <= a <= 44); top = 0
    for k in list("ABCDF"):
        im = bpy.data.images.load(FAV + f"Textures/Scene1/T_S1_Lot_{k}_BaseSmooth.png"); w, h = im.size; p = np.empty(w * h * 4, "f4"); im.pixels.foreach_get(p); top = max(top, int(round(p[3::4].max() * 255)))
    say(f"7 smoothness of the lot images at most {top} of 255", top <= 128)


def pixels(name):
    im = bpy.data.images.load(FAV + f"Textures/Scene1/{name}.png"); im.colorspace_settings.name = "Non-Color"; w, h = im.size; p = np.empty(w * h * 4, "f4"); im.pixels.foreach_get(p); return p.reshape(h, w, 4)


def joint():
    V, C = Set(want=lambda p: p.endswith(("/S1_LaneUp", "/S1_LotGround"))), Set(False, want=lambda p: p.endswith(("/S1_LaneUp_Walk", "/S1_LotGround_Walk"))); e = 2e-4; worst = {}; n = 0
    for tag, S in (("visible", V), ("walking", C)):
        a = []
        for p, q in [((31.4 - e, y), (31.4 + e, y)) for y in np.arange(36.94, 39.38, .01)] + [((x, 36.9 + e), (x, 36.9 - e)) for x in np.arange(30.88, 31.39, .01)]:
            u, v = S.down(*p, 6), S.down(*q, 6); a.append(abs(u[0].z - v[0].z) if u and v else 9); n += 1
        worst[tag] = max(a)
    say(f"8 height step over the joint at {n} points: visible {worst['visible'] * 100:.3f} cm, walking {worst['walking'] * 100:.3f} cm", worst["visible"] < .005 and worst["walking"] < .005)
    up = json.load(open(FAV + "Models/Scene1LaneUpR1/favela_scene1_lane_up_r1.json", encoding="utf8"))["lane_pieces"]; lo = json.load(open(FAV + "Models/Scene1LotR1/favela_scene1_lot_r1.json", encoding="utf8"))["ground_pieces"]; P = [("T_S1_LaneUp_" + q["name"], q["uv_rect"]) for q in up if q["name"] == "E"] + [("T_S1_Lot_" + q["name"], q["uv_rect"]) for q in lo if q["name"] in "AB"]; I = {n: (pixels(n + "_BaseSmooth")[..., :3] * 255, r) for n, r in P}

    def mean(name, x0, y0, x1, y1):
        a, r = I[name]; h, w = a.shape[:2]; i = [int(round((q - r[0]) / (r[2] - r[0]) * w)) for q in (x0, x1)]; j = [int(round((q - r[1]) / (r[3] - r[1]) * h)) for q in (y0, y1)]; return a[j[0]:j[1], i[0]:i[1]].reshape(-1, 3).mean(0)
    d = []
    for y in np.arange(36.95, 39.0, .25): d.append((round(float(np.abs(mean("T_S1_LaneUp_E", 30.9, y, 31.4, y + .4) - mean("T_S1_Lot_B", 31.4, y, 31.9, y + .4)).max()), 1), round(y, 2)))
    say(f"8 average colour of 0.5 m squares on both sides of x = 31.4 differs by at most {max(d)[0]} of 255: {d}", max(d)[0] <= 8)


def shots():
    """All of the open lot, and the play field of the director's estimate (the bare earth); aimed between the inner faces of the piles."""
    r = np.random.default_rng(1); line = np.array(L["goal"]["piles_xy"]); u = (line[1] - line[0]) / np.linalg.norm(line[1] - line[0]); width = np.linalg.norm(line[1] - line[0]); n = np.array([u[1], -u[0]]); open_ = [tuple(p) for p in L["ground"]["open_ground_polygon_xy"]]; base = {q: Set(False, q) for q in (False, True)}

    def points(P):
        out = []; x, y = zip(*P)
        while len(out) < 500:
            p = np.array([r.uniform(min(x), max(x)), r.uniform(min(y), max(y))])
            if (p - line[0]) @ n > 1.8 and W.edge_distance(p[:1], p[1:], P)[0] < 0 and all(W.edge_distance(p[:1], p[1:], q)[0] > .2 for q in G.WALLS): out.append(p)
        return out
    for field, P in (("from the bare earth", G.EARTH), ("from the whole open lot", open_)):
        pts = points(P); goals = [line[0] + u * t for t in r.uniform(.11, width - .11, 500)]
        for later in (False, True):
            S = base[later]; total = collections.Counter(); behind = collections.Counter(); part = []
            for h in (.15, .5, 1.0):
                got = collections.Counter()
                for p, g in zip(pts, goals):
                    z = S.down(p[0], p[1], 5.0, 3)[0].z + h; d = np.array([*(g - p), 0]); d /= np.linalg.norm(d); q = S.ray((*p, z), d, 40); name = q[2] if q else "nothing"; end = q[0] if q else None
                    kind = "market" if name.startswith("S1_mkt") else "goal pile" if name.startswith("S1_Goal") else "gap" if end is None or end.x < 32.25 and end.y < 29.7 else name; got[kind] += 1
                    if kind == "gap": behind[name] += 1
                part.append(f"{h} m: " + ", ".join(f"{k} {v / 5:.1f} %" for k, v in got.most_common())); total += got
            state = "finished street" if later else "roadworks"; say(f"9 {field}, {state}, market {total['market'] / 15:.1f} %, gap {total['gap'] / 15:.1f} %, stopped in the gap by {dict(behind.most_common())}", total["market"] / 15 > 60 if P is G.EARTH else None); say("9    " + "; ".join(part))


def shop():
    """Criterion 10: the cells of the safety net inside the market: the shop is reachable, the store room behind it is not, in both street states."""
    x0, y0, x1, y1 = L["market"]["room_inner_xy"]; P = np.array(HS["S1_mkt"]["polygon_xy"]); per = collections.defaultdict(lambda: [0, 0])
    for l in open(H + "/../data/safety_net.txt", encoding="utf8"):
        q = l.rstrip().split("\t")
        if not q[0].startswith("reach"): continue
        for i, z in enumerate(q[3:]):
            x, y = (int(q[2]) + i) * .1, int(q[1]) * .1
            if z in ("", "nan") or W.edge_distance(np.array([x]), np.array([y]), P)[0] > -.05: continue
            room = x0 - .02 < x < x1 + .30 and y0 - .02 < y < y1 + .30; per[q[0]][0 if room else 1] += 1
    say(f"10 cells of 0.1 m a player reaches inside the market, [shop with its door, store room behind]: {dict(per)}", len(per) >= 2 and all(a > 300 and b == 0 for a, b in per.values()))


def limits():
    n = collections.Counter()
    for r in ROWS:
        if r[1] == "1" and r[8] == "1" and ours(r[0]): k = r[0].split("/")[-1]; n["ground" if k in ("S1_LotGround",) else "market" if r[0].startswith("S1_Market_R1") else "houses"] += int(r[4])
    say(f"12 triangles that are drawn: houses, closures, goal and crumbs {n['houses']}, market with goods {n['market']}, visible ground {n['ground']}", 0 < n["houses"] <= 140000 and 0 < n["market"] <= 60000 and 0 < n["ground"] <= 70000)
    d = FAV + "Textures/Scene1/"; f = [k for k in os.listdir(d) if k.endswith((".png", ".jpg"))]; new = [k for k in f if k.startswith(("T_S1_Lot_", "T_S1_Market_"))]; mb = lambda q: sum(os.path.getsize(d + k) for k in q) / 1048576; big = 0
    for k in new: im = bpy.data.images.load(d + k); big = max(big, *im.size)
    say(f"12 {len(new)} new images, {mb(new):.2f} MB, longest side {big}; all of Textures/Scene1 {mb(f):.2f} MB", len(new) == 16 and mb(new) <= 24 and big <= 2048 and mb(f) <= 80); ev = sum(os.path.getsize(os.path.join(a, q)) for a, _, c in os.walk(H + "/..") for q in c) / 1048576; say(f"12 evidence of this task {ev:.2f} MB", ev < 15)


{"match": match, "letters": letters, "doors": doors, "edges": edges, "facing": facing, "ground": ground, "bare": bare, "joint": joint, "shots": shots, "shop": shop, "limits": limits}[MODE](); print("CHK_OK" if ok else "CHK_FAIL", MODE)
