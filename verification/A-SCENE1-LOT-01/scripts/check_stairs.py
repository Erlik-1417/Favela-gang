# A-SCENE1-LANE-05, criterion 6 (all other steps equal, measured against the data), from A-SCENE1-LANE-04, criteria 3 and 4, on the dump of the built scene. blender -b --factory-startup --python-exit-code 1 --python check_stairs.py -- DUMP
# Everything is measured against data/lane_up_layout.json, not against numbers of the generator. t: metres uphill from the first riser, p: metres to the north from the south end of the first riser.
import bpy, csv, json, math, os, sys, collections, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + "/../../A-SCENE1-LANE-04/data/lane_up_layout.json", encoding="utf8")); DUMP = sys.argv[-1]; ok = True


def say(t, good=None):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t)


T = np.fromfile(DUMP + "/tris.bin", "<f4").reshape(-1, 3, 3).astype(float); R = [r for r in csv.reader(open(DUMP + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE) if r[1] == "1" and int(r[4])]


class Tree:
    def __init__(s, rows):
        tr, s.n = [], []
        for r in rows:
            t = T[int(r[3]):int(r[3]) + int(r[4])]; k = (t[:, :, 0].max(1) > 13) & (t[:, :, 0].min(1) < 23) & (t[:, :, 1].max(1) > 45) & (t[:, :, 1].min(1) < 53); tr.append(t[k]); s.n += [r[0].split("/")[-1]] * int(k.sum())
        t = np.concatenate(tr); s.b = BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t) * 3).reshape(-1, 3).tolist())

    def ray(s, o, d, far):                                       # (distance, name) of the first hit
        h = s.b.ray_cast(Vector(o), Vector(d), far); return (h[3], s.n[h[2]]) if h[0] else None

    def down(s, x, y, z, far=2.0):                               # all heights below a point, top first
        out, top = [], z
        while (h := s.ray((x, y, z), (0, 0, -1), far - (top - z))): z -= h[0] + 1e-4; out.append((z + 1e-4, h[1]))
        return out


name = lambda r: r[0].split("/")[-1]; see = [r for r in R if r[8] == "1" and not name(r).endswith("_Shadow")]; WALLS = ("S1_C1_", "S1_E4_", "S1_E5_"); names = {name(r) for r in R}
for n in ("S1_Stair3", "S1_Stair3_Grass", "S1_Stair3_Walk", "S1_LaneUp", "S1_LaneUp_Walk"): assert n in names, n + " is not in the dump"
for n in ("S1_STAIR_3",): assert n not in names, n + " is still active"
wall = Tree([r for r in see if name(r).startswith(WALLS) and name(r).endswith(("_Walls", "_Structure"))]); floor = Tree([r for r in see if name(r).startswith(("S1_Stair", "S1_Lane", "TERRAIN_", "S1_Patch")) and not name(r).endswith(("_Grass", "_Weeds"))]); body = Tree([r for r in R if r[5] and name(r).startswith(("S1_Stair", "S1_Lane", "TERRAIN_", "S1_STAIR"))])
Q3 = D["stair"]; FOOT = np.array((20.0, 49.0))                # the cracks in the data are measured from the middle line, which starts here
for q, new in ((Q3, "S1_Stair3"),):
    S = q["steps"]; o = np.array(S[0]["front_edge_xy"][0]); e = np.array(S[0]["front_edge_xy"][1]) - o; e /= np.linalg.norm(e); d = np.array([-e[1], e[0]]); d = d if (np.array(S[-1]["front_edge_xy"][0]) - o) @ d > 0 else -d; loc = lambda xy: ((np.array(xy) - o) @ d, (np.array(xy) - o) @ e); at = lambda t, p: o + d * t + e * p
    nose = [loc(s["front_edge_xy"][0])[0] for s in S]; end = nose[-1] + .30; CR = {int(k): [c[0] + loc(FOOT)[1] for c in v] for k, v in q["cracks"].items()}; tops = [s["top_z"] for s in S]; ends = [(loc(s["front_edge_xy"][0])[1], loc(s["front_edge_xy"][1])[1]) for s in S]; br = collections.defaultdict(list); [br[b["step"]].append((loc(b["centre_xy"])[1], b["half_width_m"], b["depth_m"])) for b in q["broken_places"]]
    broken = lambda n, p, m=.03: any(abs(p - c) < w * 1.12 + m for c, w, _ in br[n]); cracked = lambda n, p: any(abs(p - c) < .16 for c in CR.get(n, []))
    CORNER = loc((16.4, 47.9))[0]                               # corner of S1_E4: past it the south end stands free, as the brief says
    # 2: walking surface: riser heights over the whole width, tops, places of the risers
    hs, tz, tp = [], [], []; low = lambda x, y, z: body.down(x, y, z + .6)[0]
    for n, s in enumerate(S, 1):
        for p in np.arange(ends[n - 1][0] + .06, ends[n - 1][1] - .05, .10):
            a, b = low(*at(nose[n - 1] - .02, p), s["top_z"]), low(*at(nose[n - 1] + .02, p), s["top_z"]); hs.append((b[0] - a[0], n, round(p, 2), a[1])); tz.append(abs(b[0] - s["top_z"])); f = body.ray((*at(nose[n - 1] - .2, p), s["top_z"] - .05), (*d, 0), .5); tp.append(abs(f[0] - .2) if f else 9)
    say(f"2 {new} walking surface: {len(hs)} places, risers {min(hs)[0] * 100:.1f} to {max(hs)[0] * 100:.1f} cm (first riser {min(h for h in hs if h[1] == 1)[0] * 100:.1f} to {max(h for h in hs if h[1] == 1)[0] * 100:.1f}), tops off the data at most {max(tz) * 1000:.1f} mm, risers off the data at most {max(tp) * 1000:.1f} mm; lowest {min(hs)}, highest {max(hs)}", min(hs)[0] >= .14 and max(hs)[0] <= .18 and max(tz) < .01 and max(tp) < .01)
    # 2: visible surface outside broken places and cracks
    vt, vz, left = [], [], 0
    for n, s in enumerate(S, 1):
        t1 = nose[n] if n < len(S) else end
        for p in np.arange(ends[n - 1][0] + .05, ends[n - 1][1] - .04, .05):
            if broken(n, p) or cracked(n, p): left += 1; continue
            for z in (.4, .75): h = floor.ray((*at(nose[n - 1] - .2, p), s["top_z"] - q["rise_m"] * (1 - z)), (*d, 0), .5); vt.append((abs(h[0] - .2) if h else 9, n, round(p, 2)))
            for f in (.45, .8): h = floor.down(*at(nose[n - 1] + (t1 - nose[n - 1]) * f, p), s["top_z"] + .3)[0]; vz.append((abs(h[0] - s["top_z"]), n, round(p, 2), h[1]))
    say(f"2 {new} visible: {len(vt)} places on risers off the data at most {max(vt)[0] * 1000:.1f} mm, {len(vz)} on treads at most {max(vz)[0] * 1000:.1f} mm; {left} places in broken places or at cracks left out", max(vt)[0] < .01 and max(vz)[0] < .01 and len(vt) > 200)
    # 3 and 4: 5 cm grid from wall to wall
    bad = collections.defaultdict(list); cnt = collections.Counter(); gap = []; out_, in_ = [], []; tt = np.arange(.0125, end - .01, .05)
    for t in tt:
        n = sum(t >= v for v in nose); z = tops[n - 1]; mid = (ends[n - 1][0] + ends[n - 1][1]) / 2; lim = []
        for sg, edge in ((-1, ends[n - 1][0]), (1, ends[n - 1][1])):
            h = wall.ray((*at(t, mid), z + .04), (*(e * sg), 0), 6); w = abs(edge - mid); free = sg < 0 and t > CORNER or sg > 0 and at(t, mid + w)[0] < 16.21; beside = bool(h and h[0] < w + .12) and not free; lim.append(h[0] if beside else w)      # farther away: a free end in the data
            cnt["wall" if beside else "open"] += 1
            if beside:                                           # how far from the wall does the stair end?
                g = next((k for k in np.arange(.002, .2, .002) if (lambda f: f and f[0][1] == new and f[0][0] > z - .16)(floor.down(*at(t, mid + sg * (h[0] - k)), z + .1))), .2); gap.append((g, round(t, 2), sg))
        for p in np.arange(mid - lim[0] + .012, mid + lim[1] - .011, .05):
            x, y = at(t, p)
            if x < 16.2 and y > 50.4: cnt["inside S1_C2"] += 1; continue
            v, b = floor.down(x, y, z + .3), body.down(x, y, z + .3); cnt["points"] += 1
            if n == len(S) and v and v[0][1] == "S1_LaneUp" and any(k[1] == new for k in v) and v[0][0] - next(k[0] for k in v if k[1] == new) < .0101: cnt["lane concrete over the landing"] += 1; v = [k for k in v if k[1] != "S1_LaneUp"]
            if not v or v[0][1] != new: bad["not the stair on top"].append((round(x, 2), round(y, 2), v[:1])); continue
            if not b or b[0][1] != new + "_Walk": bad["not the walking surface on top"].append((round(x, 2), round(y, 2), b[:1])); continue
            if any(k[1] not in (new, "S1_LaneUp") for k in v): bad["other ground below"].append((round(x, 2), round(y, 2), [k for k in v if k[1] not in (new, "S1_LaneUp")][:1]))
            if len([k for k in b if b[0][0] - k[0] > .001]) > 0: bad["second walking surface"].append((round(x, 2), round(y, 2), b[:2]))
            if min(abs(t - k) for k in nose) < .012: cnt["on a front edge"] += 1; continue
            c = v[0][0] - b[0][0]; hurt = broken(n, p) and t - nose[n - 1] < max(k[2] for k in br[n]) * 1.6 + .03; (in_ if hurt else out_).append((c, round(x, 2), round(y, 2)))
    say(f"3 {new}: {cnt['points']} grid points, {cnt['lane concrete over the landing']} of them under the thin layer of lane concrete, {cnt['wall']} row ends at a wall, {cnt['open']} open; " + ("; ".join(f"{k}: {len(v)} e.g. {v[:4]}" for k, v in bad.items()) or "no hole, no other ground below, one walking surface everywhere"), not bad and cnt["points"] > 2000)
    say(f"3 {new}: largest gap to a wall {max(gap)[0] * 1000:.0f} mm (t, side {max(gap)[1:]}), over 10 mm at {sum(g[0] > .0101 for g in gap)} of {len(gap)} row ends", max(gap)[0] <= .0101)
    say(f"4 {new}: outside broken places {len(out_)} points, visible minus walking {min(out_)[0] * 100:.2f} to {max(out_)[0] * 100:.2f} cm; in broken places {len(in_)} points, {min(in_)[0] * 100:.2f} to {max(in_)[0] * 100:.2f} cm; {cnt['on a front edge']} points within 1.2 cm of a front edge left out; extremes {min(out_)} {max(in_)}", min(out_)[0] >= -.02 and max(out_)[0] <= .02 and max(in_)[0] <= .01)
# the ground in front of the first riser, the head of the stair, and the place of the old wall piece
S = Q3["steps"]; g = lambda x, y, z=6.4: body.down(x, y, z)[0]; v = lambda x, y, z=6.4: floor.down(x, y, z)[0]; a, b = (np.array(k) for k in S[0]["front_edge_xy"]); u = (b - a) / np.linalg.norm(b - a); f = np.array([u[1], -u[0]])
for nm, h in (("walking", g), ("visible", v)): w = [(h(*(a + u * s + f * .05), 4.7)[0], round(s, 2)) for s in np.arange(.05, np.linalg.norm(b - a) - .04, .05)]; say(f"3 {nm} ground in front of the first riser: {min(w)[0]:.3f} to {max(w)[0]:.3f} (4.00 wanted)", min(w)[0] > 3.97 and max(w)[0] < 4.03)
a, b = (np.array(k) for k in S[-1]["front_edge_xy"]); u = (b - a) / np.linalg.norm(b - a); f = np.array([u[1], -u[0]])       # f looks down the stair
for nm, h in (("walking", g), ("visible", v)):
    rows = [[h(*(a + u * s - f * t))[0] for t in np.arange(.02, 1.2, .01)] for s in np.arange(.08, np.linalg.norm(b - a) - .75, .05)]; w = max(abs(np.diff(r)).max() for r in rows); say(f"3 {nm} ground from step 10 to the landing: largest step over 1 cm {w * 100:.2f} cm", w < .02); w = max(abs(h(*(a + u * s - f * t))[0] - h(*(a + u * s - f * (t + .002)))[0]) for t in np.arange(.02, 1.2, .002) for s in np.arange(.08, np.linalg.norm(b - a) - .75, .05)); say(f"6 {nm} ground at the landing: highest step, over 2 mm {w * 1000:.1f} mm", w <= .0101)
# the head of the stair: 2 cm grid of the brief
X, Y = np.arange(15.80, 16.801, .02), np.arange(47.20, 48.801, .02); solid = Tree(see); out = np.zeros((len(Y), len(X)), bool); todo = [(int(round((48.6 - 47.2) / .02)), int(round((16.6 - 15.8) / .02)))]; out[todo[0]] = True
while todo:                                                       # everything that can be reached from the lane at (16.6, 48.6) without going through a wall, 25 cm above the landing, is outside
    j, i = todo.pop()
    for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        q = (j + dj, i + di)
        if 0 <= q[0] < len(Y) and 0 <= q[1] < len(X) and not out[q] and not solid.ray((X[i] + .0007, Y[j] + .0003, 5.80), (di, dj, 0), .02) and not solid.ray((X[q[1]] + .0007, Y[q[0]] + .0003, 5.80), (-di, -dj, 0), .02): out[q] = True; todo.append(q)
for nm, tr in (("visible", floor), ("walking", body)):
    Z = np.full((len(Y), len(X)), np.nan); hole, old = [], []
    for j, i in np.argwhere(out):
        x, y = X[i] + .0007, Y[j] + .0003; a_ = tr.down(x, y, 5.80)
        if not a_: hole.append((round(x, 2), round(y, 2))); continue
        Z[j, i] = a_[0][0]
        if a_[0][1].startswith(("TERRAIN", "WALL")): old.append((round(x, 2), round(y, 2)))
    d = np.concatenate([np.abs(np.diff(Z, axis=0)).ravel(), np.abs(np.diff(Z, axis=1)).ravel()]); d = d[~np.isnan(d)]; N_ = Z[np.ix_(np.where(Y < 47.9)[0], np.where((X > 15.99) & (X < 16.42))[0])]; n_ = N_[~np.isnan(N_)]
    say(f"6 {nm} ground, x 15.8 to 16.8, y 47.2 to 48.8: {Z.size} points, {out.sum()} outside the houses, heights {np.nanmin(Z):.3f} to {np.nanmax(Z):.3f}, holes {len(hole)} {hole[:4]}, old ground or wall on top {len(old)} {old[:3]}; largest rise between points 2 cm apart {d.max() * 100:.1f} cm", not hole and not old and d.max() <= .18 and out.sum() > 1500); say(f"6 {nm}: the filled notch slopes from {n_.max():.3f} to {n_.min():.3f} (landing 5.55, step 9 {tops[8]:.3f}), {len(n_)} points", len(n_) > 100 and n_.min() < tops[8] + .02)
print("CHK_OK" if ok else "CHK_FAIL")
