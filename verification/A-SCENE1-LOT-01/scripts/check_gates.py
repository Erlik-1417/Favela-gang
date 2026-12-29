# From A-SCENE1-LANE-05 (criteria 4, 5 and 2, doors). LAST_DUMP is A-SCENE1-LANE-05 now, so what it had changed must be the same in both. On the dump of the built scene. blender -b --factory-startup --python-exit-code 1 --python check_gates.py -- gates|doors THIS_DUMP LAST_DUMP
# gates: place of the yard gate, gaps beside the posts, the whole swing of the leaf in steps of 1 degree against everything visible except its own hinge pins, colliders. doors: sills above the visible ground, S5B_C01, brick patches.
import bpy, csv, json, math, os, sys, collections, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); MODE, D1, D0 = sys.argv[sys.argv.index("--") + 1:]; FIX = json.load(open(H + "/../../A-SCENE1-LANE-05/data/lane_fix.json", encoding="utf8")); GJ = json.load(open(H + "/../../../unity/FavelaURPTest/Assets/Favela/Models/Scene1GatesR1/favela_scene1_gates_r1.json", encoding="utf8")); ok = True


def say(t, good=None):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t)


class Dump:
    def __init__(s, d):
        s.T = np.fromfile(d + "/tris.bin", "<f4").reshape(-1, 3, 3)[:, ::-1].astype(float); s.R = {}
        for r in csv.reader(open(d + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE):
            if r[1] == "1" and int(r[4]): s.R.setdefault(r[0].split("/")[-1], []).append(dict(path=r[0], col=r[5], see=r[8] == "1", mats=r[6], t=s.T[int(r[3]):int(r[3]) + int(r[4])]))

    def one(s, n): assert n in s.R and len(s.R[n]) == 1, f"{n}: {len(s.R.get(n, []))} objects in the dump"; return s.R[n][0]

    def near(s, box, test):                                      # visible triangles that touch a box, with their names
        tr, nm = [], []
        for n, rows in s.R.items():
            for r in rows:
                if r["see"] and test(n):
                    t = r["t"]; k = (t[:, :, 0].max(1) > box[0]) & (t[:, :, 0].min(1) < box[2]) & (t[:, :, 1].max(1) > box[1]) & (t[:, :, 1].min(1) < box[3]); tr.append(t[k]); nm += [n] * int(k.sum())
        return np.concatenate(tr), nm


tree = lambda T: BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), np.arange(len(T) * 3).reshape(-1, 3).tolist())
N, O = Dump(D1), Dump(D0)


def samples(T, step=.012):                                       # points on every triangle, at most step apart
    out = []
    for t in T:
        n = max(1, int(math.ceil(max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0]), np.linalg.norm(t[2] - t[1])) / step))); i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); k = i + j <= n; u, v = i[k] / n, j[k] / n; out.append(t[0] + u[:, None] * (t[1] - t[0]) + v[:, None] * (t[2] - t[0]))
    q = np.concatenate(out); k = np.unique((q / step).round().astype(int), axis=0, return_index=True)[1]; return np.concatenate([np.unique(T.reshape(-1, 3).round(5), axis=0), q[k]])      # every corner, and one point in every cell between


def gates():
    for n in ("S1_Closure_i", "S1_GateLeaf"):
        a, b = N.one(n), O.one(n); say(f"4 {n}: collider {b['col']} before, {a['col']} now, the same {len(a['t'])} triangles {np.array_equal(a['t'], b['t'])}, renderer {b['see']} -> {a['see']}", a["col"] == b["col"] and "MeshCollider" in a["col"] and np.array_equal(a["t"], b["t"]) and not b["see"] and not a["see"])
    c = np.array(FIX["yard_gate"]["corners_xy"]); p, q = (c[2] + c[3]) / 2, (c[0] + c[1]) / 2; L = np.linalg.norm(q - p); a = (q - p) / L; n = np.array((a[1], -a[0])); Y = N.one("S1_YardGate"); v = Y["t"].reshape(-1, 3); s, o = (v[:, :2] - p) @ a, (v[:, :2] - p) @ n; say(f"4 yard gate: {o.min() * 100:.2f} to {o.max() * 100:.2f} cm from the middle plane of the old box, s {s.min():.3f} to {s.max():.3f} of {L:.3f}; {len(Y['t'])} triangles, no collider {Y['col'] == ''}", abs(o).max() <= .06 and not Y["col"])
    box = (7, 32, 12, 37); T, nm = N.near(box, lambda k: k not in ("S1_YardGate", "S1_LaneUp_Weeds", "S1_Lane_Weeds") and not k.endswith("_Shadow")); B = tree(T); G = tree(Y["t"])
    def gap(B, p, a, L, n, ends, zs, offs):                      # free width between the outer face of a post and the wall beside it, at its narrowest over the thickness of the gate
        worst = {}
        for side, s0, d in ends:
            w = []
            for z in zs:
                g = []
                for off in offs:
                    e = p + a * (s0 - d * .04) + n * off; h = B.ray_cast(Vector((*e, z)), Vector((*(d * a), 0)), .5); g.append(h[3] - .04 if h[0] else 9)      # from inside the post; less than 0: the post stands in the wall
                w.append((min(g), round(z, 2)))
            worst[side] = (round(max(w)[0] * 1000, 1), max(w)[1])
        return worst
    g = gap(B, p, a, L, n, (("S1_E1", -.033, -1), ("S5B_C02", L + .015, 1)), np.arange(4.12, 6.15, .04), np.arange(-.055, .021, .015)); say(f"4 yard gate, widest gap between post and wall, mm (height): {g}", max(x[0] for x in g.values()) <= 20)
    hole = 0; cnt = 0                                            # can anything be seen through it?
    for z in np.arange(4.12, 5.88, .01):
        for s in np.arange(.004, L - .004, .004):
            for off in ((0, 0), (.35, .1), (-.35, -.1)):
                e = p + a * s + n * .30 - a * off[0] * .30; dv = Vector((*(-n + a * off[0]), off[1])).normalized(); cnt += 1; hole += G.ray_cast(Vector((*e, z - off[1] * .3)), dv, .6)[0] is None and B.ray_cast(Vector((*e, z - off[1] * .3)), dv, .42)[0] is None
    say(f"4 yard gate: {cnt} rays from the lane in three directions, through a gap {hole}", hole == 0)
    # the passage gate
    ax = np.array(GJ["hinge_axis_xy"]); d = np.array(GJ["leaf_direction_xy"]); L = GJ["leaf_length_m"]; n = np.array((d[1], -d[0])); leaf = N.one("S1_PassageGate_Leaf"); fr = N.one("S1_PassageGate_Frame"); say(f"4 passage gate: leaf at {leaf['path']}, frame at {fr['path']}; no colliders {leaf['col'] == fr['col'] == ''}", "/Hinge/" in leaf["path"] and "Hinge" not in fr["path"] and leaf["col"] == fr["col"] == "")
    skip = lambda k: k not in ("S1_PassageGate_Leaf",) and not k.endswith(("_Weeds", "_Grass", "_Cracks", "_Shadow")); box = (15.2, 34, 19, 37.6); T, nm = N.near(box, skip); f = np.array([k == "S1_PassageGate_Frame" for k in nm]); s = (T[:, :, :2] - ax) @ d; o = (T[:, :, :2] - ax) @ n; pin = f & (s.min(1) > .0700 - .004) & (s.max(1) < .105) & (np.abs(o).max(1) < .0096); W = T[~f]; WN = [k for k, b in zip(nm, f) if not b]; Fr = T[f & ~pin]; B, BF = tree(W), tree(Fr); G = tree(np.concatenate([T[f]]))
    P = samples(leaf["t"]); r = np.hypot(*(P[:, :2] - ax).T); say(f"4 leaf: {len(leaf['t'])} triangles, {len(P)} points on them, reaches {r.max():.3f} m from the axis; against {len(W)} triangles of walls, windows, sills and ground, and {len(Fr)} of posts, beam and stops ({pin.sum()} triangles of the fixed hinge pins left out, the leaf turns on them)", len(P) > 5000 and len(W) > 500 and len(Fr) > 100 and pin.sum() == 216)
    def turned(g): g = -math.radians(g); R = np.array(((math.cos(g), -math.sin(g)), (math.sin(g), math.cos(g)))); return np.concatenate([(P[:, :2] - ax) @ R.T + ax, P[:, 2:]], 1)
    def least(Q, B, names=None):
        m = (9, None, None)
        for i, q in enumerate(Q):
            h = B.find_nearest(Vector(q), min(m[0], .5))
            if h[0] is not None and h[3] < m[0]: m = (h[3], names[h[2]] if names else "", tuple(np.round(q, 3).tolist()))
        return m
    OPEN = GJ["open_angle_deg"]; rows = []; wallT = [(i, k) for i, k in enumerate(WN)]
    for g in sorted({*range(0, 78, 3), *range(0, 78, 5), OPEN, OPEN - 1, OPEN + 1, OPEN + 2, OPEN - 2}):
        Q = turned(g); Q = Q if g else Q; rows.append((g, least(Q, B, WN), least(Q[(P[:, :2] - ax) @ d > .0 ], BF)))
    for g, w, h in rows: print("CHK     ", f"  {g:5.1f} deg: to walls, window, sills and ground {w[0] * 1000:6.1f} mm ({w[1]} at {w[2]}); to posts, beam and stops {h[0] * 1000:5.1f} mm")
    sw = [r for r in rows if r[0] <= OPEN]; full = next(r for r in rows if r[0] == OPEN); say(f"4 swing 0 to {OPEN} degrees: nearest {min(r[1][0] for r in sw) * 1000:.1f} mm to the surroundings, {min(r[2][0] for r in sw) * 1000:.1f} mm to the frame; fully open {full[1][0] * 1000:.1f} mm", OPEN >= 60 and full[1][0] >= .02 and min(r[1][0] for r in sw) > .002 and min(r[2][0] for r in sw) > .0005)
    g = gap(B, ax, d, L, n, (("S1_E2", -.018, -1), ("S1_C4", L, 1)), np.arange(2.90, 4.98, .04), np.arange(-.029, .031, .0145)); say(f"4 passage gate, widest gap between post and wall, mm (height): {g}", max(x[0] for x in g.values()) <= 20)
    say(f"10 triangles of both gates together: {len(Y['t']) + len(leaf['t']) + len(fr['t'])} of 12,000", len(Y["t"]) + len(leaf["t"]) + len(fr["t"]) <= 12000)


def doors():
    V = H + "/../../"; HS = {h["id"]: h for f in ("A-SCENE1-CORNER-01/data/corner_layout", "A-SCENE1-LANE-01/data/lane_low_layout", "A-SCENE1-LANE-04/data/lane_up_layout") for h in json.load(open(V + f + ".json", encoding="utf8"))["houses"]}; ground = [k for k in N.R if k.startswith(("S1_Lane", "S1_Wedge", "S1_Stair", "TERRAIN_")) and not k.endswith(("_Weeds", "_Grass", "_Walk", "_Wires"))]; seen = 0
    for hid, h in HS.items():
        for w in h["walls"]:
            for o in w["openings"]:
                if (o.get("k") or o.get("kind")) != "door": continue
                fix = FIX["doors"].get(hid) if hid not in FIX["doors"]["unchanged"] else None; seen += 1; a, b = np.array(w["wall_from"], float), np.array(w["wall_to"], float); l = np.linalg.norm(b - a); d = (b - a) / l; n = np.array((d[1], -d[0])); at = lambda s, q: a + d * s + n * q; z0, z1 = (fix["z0"], fix["z1"]) if fix else (o["z0"], o["z1"]); box = (*(at((o["s0"] + o["s1"]) / 2, 0) - 1.6), *(at((o["s0"] + o["s1"]) / 2, 0) + 1.6)); T, nm = N.near(box, lambda k: k in ground); G = tree(T); T2, nm2 = N.near(box, lambda k: k.startswith((hid + "_Openings", hid + "_Structure", hid + "_Walls"))); S = tree(T2)
                mid = (o["s0"] + o["s1"]) / 2; down = lambda B, x, y, z: (lambda q: q[0].z if q[0] else math.nan)(B.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)), 4)); front = 0.0                   # the sill: from the middle outwards, how far does it reach in front of the wall, and how high is it
                sill = [(q, down(S, *at(mid, q), z0 + .5)) for q in np.arange(-.10, .16, .005)]; front = max((q for q, z in sill if abs(z - z0) < .03), default=None); assert front is not None, hid + ": sill not found"; top = {s: max(down(S, *at(s, front - e), z0 + .5) for e in (.004, .02, .04)) for s in np.arange(o["s0"] + .001, o["s1"], .05).tolist() + [o["s1"] - .001]}; opening = [down(tree(T2[[k.endswith("_Walls") for k in nm2]]), *at(mid, -.02), z) for z in (z0 + 1, )][0]
                hs = [(top[s] - down(G, *at(s, front + q), z0 + 1.0), round(s, 2), round(q, 2)) for s in top for q in np.arange(.002, .101, .014)]; hs = [q for q in hs if not math.isnan(q[0])]; lim = .03 if fix else .015; T3 = N.R[hid + "_Openings"][0]["t"].reshape(-1, 3); e = (T3[:, :2] - a) @ n; s = (T3[:, :2] - a) @ d; k = (s > o["s0"] - .02) & (s < o["s1"] + .02); hid_z = "" if opening is None else f", wall opening from {opening:.3f}"
                line = f"2 {hid}: sill top {min(top.values()):.3f} to {max(top.values()):.3f} (data {z0:.2f}{hid_z}), front {front * 100:.1f} cm before the wall; {len(hs)} places of ground in front of it: sill above ground {min(hs)[0] * 100:.1f} to {max(hs)[0] * 100:.1f} cm"
                if hid == "S1_C2":                               # the ground in front of this door is the step
                    say(line + " (the step lies in front)"); q = FIX["step_S1_C2"]; st = tree(N.one("S1_C2_Step")["t"]); X = np.arange(q["x"][0] + .03, q["x"][1] - .02, .05); f = [(down(st, x, q["y_front"] + .06, 6.5) - down(G, x, q["y_front"] - e, 6.5), round(x, 2), e) for x in X for e in (.012, .05, .10)]; u = [(z0 - .0 - down(st, x, 50.29, 6.5), round(x, 2)) for x in np.arange(9.52, 10.29, .05)]; c = N.one("S1_C2_Step_Walk"); t = [down(st, x, y, 6.5) for x in X for y in np.arange(50.16, 50.27, .02)]
                    say(f"2 S1_C2 step: top {min(t):.3f} to {max(t):.3f} (data {q['top_z']}), front above the ground {min(f)[0] * 100:.1f} to {max(f)[0] * 100:.1f} cm; sill above the step {min(u)[0] * 100:.1f} to {max(u)[0] * 100:.1f} cm; collider {c['col']}, renderer {c['see']}, {len(c['t'])} triangles, z {c['t'][..., 2].min():.3f} to {c['t'][..., 2].max():.3f}", len(f) > 50 and min(f)[0] >= .03 and max(f)[0] <= .18 and abs(max(t) - q["top_z"]) < .01 and c["col"] == "MeshCollider" and not c["see"]); continue
                say(line, len(hs) >= 60 and min(hs)[0] >= lim and max(hs)[0] <= .18 and abs(np.median(list(top.values())) - z0) < .012)
    say(f"2 {seen} doors found", seen == 10)
    n = [(k, r["mats"]) for k, rows in N.R.items() if k.startswith("S5B_C01_") for r in rows if r["see"]]; blue = [q for q in n if "Blue" in q[1]]; old = [(k, r["mats"]) for k, rows in O.R.items() if k.startswith("S5B_C01_") for r in rows if "Blue" in r["mats"]]
    say(f"5 S5B_C01: {len(n)} visible objects, with blue material {[k for k, _ in blue]} (before: {[k for k, _ in old]}); crack objects now {sum('Crack' in k for k in N.R if k.startswith('S5B_C01'))}, before {sum('Crack' in k for k in O.R if k.startswith('S5B_C01'))}; {dict(n)}", len(n) >= 1 and not blue and not old and "S5B_C01_Cracks" not in N.R and "S5B_C01_Cracks" not in O.R)
    b = N.one("S5B_C03_Bricks"); t = b["t"]; w = tree(N.near((11, 46.8, 17, 48.2), lambda k: k.startswith("S5B_C03_") and not k.endswith(("_Cracks", "_Bricks")))[0]); dist = []
    for q in t: m = q.mean(0); h = w.find_nearest(Vector(m), .2); dist.append(h[3] if h[0] else 9)
    c = t.mean(1); area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; big = c[:, 2] > 6.87; f = lambda k: f"{area[k].sum():.3f} m2, x {t[k][..., 0].min():.2f} to {t[k][..., 0].max():.2f}, y {t[k][..., 1].min():.2f} to {t[k][..., 1].max():.2f}, z {t[k][..., 2].min():.2f} to {t[k][..., 2].max():.2f}"; say(f"5 brick patches on S5B_C03: large {f(big)}; small {f(~big)}; {min(dist) * 1000:.2f} to {max(dist) * 1000:.2f} mm in front of the wall; {b['mats']}", area[big].sum() > .15 and area[~big].sum() > .02 and min(dist) > .002 and max(dist) < .0055)


{"gates": gates, "doors": doors}[MODE](); print("CHK_OK" if ok else "CHK_FAIL")
