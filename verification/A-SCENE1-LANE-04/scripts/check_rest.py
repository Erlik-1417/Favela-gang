# A-SCENE1-LANE-04, criteria 4, 6 (colour), 7, 8 (smoothness) and 10. Parts that run side by side.
# blender -b --factory-startup --python-exit-code 1 --python check_rest.py -- files|blend|dump|joint LAST_WORKTREE THIS_WORKTREE LAST_DUMP THIS_DUMP THIS_UNITY_COPY
import bpy, collections, csv, filecmp, json, os, sys, numpy as np
MODE, T, N, D0, D1, COPY = sys.argv[sys.argv.index("--") + 1:]; A = "/unity/FavelaURPTest/Assets/Favela/"; ok = True; EDGE = 46.8                      # item 7: within 1.2 m of y = 48
DELETED = {"Materials/Scene1/": {"M_S1_Stair.mat", "M_S1_Stair.mat.meta", "M_S1_StairBroken.mat", "M_S1_StairBroken.mat.meta"}}


def say(good, t):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t)


def pixels(p):
    i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color"; w, h = i.size; a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)


CJ = json.load(open(N + A + "Models/Scene1CornerR1/favela_scene1_corner_r1.json", encoding="utf8")); UJ = json.load(open(N + A + "Models/Scene1LaneUpR1/favela_scene1_lane_up_r1.json", encoding="utf8"))


def files():
    may = {"Models/Scene1CornerR1/": ("favela_scene1_corner_r1.",), "Models/Scene1LaneLowR1/": ("favela_scene1_lane_low_r1.",), "Textures/Scene1/": ("T_S1_Lane_BaseSmooth.png", "T_S1_Lane_Normal.png")}; new_ok = {"Materials/Scene1/": "M_S1_", "Textures/Scene1/": ("T_S1_LaneUp_", "T_S1_Stair3_", "T_S1_Facade_"), "Shaders/": ("FavelaTriplanarLitCoats.", "FavelaTriplanarLitTiles.")}
    for d in ("Materials/Scene1/", "Textures/Scene1/", "Shaders/", "Models/Scene1CornerR1/", "Models/Scene1LaneLowR1/"):
        old = sorted(set(os.listdir(T + A + d)) | DELETED.get(d, set()) if d not in DELETED else set(os.listdir(T + A + d)) - DELETED[d]); assert old; bad = [f for f in old if not os.path.exists(N + A + d + f) or not filecmp.cmp(T + A + d + f, N + A + d + f, False)]; new = sorted(f for f in os.listdir(N + A + d) if f not in old)
        say(all(f.startswith(may.get(d, ("-",))) and not f.endswith(".meta") for f in bad) and all(f.startswith(new_ok.get(d, "-")) for f in new), f"7 {d}: {len(old)} files of the last delivery, not byte-equal {bad}, new {len(new)}: {new}")
        c = [f for f in old if f not in bad and not (os.path.exists(COPY + "/Assets/Favela/" + d + f) and filecmp.cmp(T + A + d + f, COPY + "/Assets/Favela/" + d + f, False))]; say(not c, f"7 {d}: the same files in the Unity copy after the build, not byte-equal {c}")
    for d in ("Materials/Scene1/", "Textures/Scene1/", "Shaders/", "Models/Scene1CornerR1/", "Models/Scene1LaneLowR1/", "Models/Scene1LaneUpR1/"):
        e = [f for f in os.listdir(N + A + d) if not os.path.exists(COPY + "/Assets/Favela/" + d + f) or not filecmp.cmp(N + A + d + f, COPY + "/Assets/Favela/" + d + f, False)]; m = [f for f in os.listdir(COPY + "/Assets/Favela/" + d) if not os.path.exists(N + A + d + f)]; say(not e and not m, f"7 {d}: {len(os.listdir(N + A + d))} files of this worktree against the Unity copy, different {e}, only in the copy {m}")
    tx = N + A + "Textures/Scene1/"; f = [k for k in os.listdir(tx) if k.endswith((".png", ".jpg"))]; new = [k for k in f if k.startswith(("T_S1_LaneUp_", "T_S1_Stair3_", "T_S1_Facade_"))]; mb = lambda q: sum(os.path.getsize(tx + k) for k in q) / 1048576; side = {k: max(pixels(tx + k).shape[:2]) for k in new}
    say(len(new) >= 13 and max(side.values()) <= 2048 and mb(new) <= 18 and mb(f) <= 48, f"10 {len(new)} new images, largest side {max(side.values())}, {mb(new):.2f} MB of 18; all {len(f)} images {mb(f):.2f} MB of 48")


def blend():
    get = lambda c, n, k, t="f4": (lambda v: (c.foreach_get(n, v), v)[1])(np.empty(len(c) * k, t))
    def load(p):
        bpy.ops.wm.open_mainfile(filepath=p); d = {}
        for o in bpy.data.objects:
            if o.type == "MESH": m = o.data; d[o.name] = dict(points=get(m.vertices, "co", 3), corners=get(m.loops, "vertex_index", 1, "i4"), faces=get(m.polygons, "loop_total", 1, "i4"), slots=get(m.polygons, "material_index", 1, "i4"), normals=get(m.corner_normals, "vector", 3), colours=np.concatenate([get(c.data, "color", 4) for c in m.color_attributes] or [np.zeros(0)]), uv=np.concatenate([get(u.data, "uv", 2) for u in m.uv_layers] or [np.zeros(0)]), materials=np.array([q.name for q in m.materials]), place=np.array(o.matrix_world), tri=sum(len(q.vertices) - 2 for q in m.polygons))
        return d
    for k, want in (("corner", {"S1_Lane", "S1_Lane_Walk"}), ("lane_low", set())):
        a, b = (load(f"{p}/blend/active/favela_scene1_{k}_r1.blend") for p in (T, N)); diff = {n: [q for q in a[n] if not np.array_equal(a[n][q], b[n][q])] for n in a if n in b}; diff = {n: v for n, v in diff.items() if v}; where = {}
        for n in diff:
            u, v = (np.round(q[n]["points"].reshape(-1, 3), 5) for q in (a, b)); where[n] = round(min(q[1] for q in {tuple(q) for q in u.tolist()} ^ {tuple(q) for q in v.tolist()}), 3)
        say(len(a) > 20 and set(a) == set(b) and set(diff) == want and all(v >= EDGE for v in where.values()), f"7 {k}: {len(a)} mesh objects, {sum(len(v['points']) // 3 for v in a.values())} points; different: {diff}; first different point at y {where}, from {EDGE} on allowed")
    b = load(N + "/blend/active/favela_scene1_lane_up_r1.blend"); tri = lambda *p: sum(v["tri"] for n, v in b.items() if n.startswith(p)); h = {n: tri(n + "_") for n in ("S1_C1", "S1_C2", "S1_E4", "S1_E5")}; lane = b["S1_LaneUp"]["tri"] + b["S1_LaneUp_Weeds"]["tri"]; st = b["S1_Stair3"]["tri"] + b["S1_Stair3_Grass"]["tri"]
    say(min(h.values()) > 500 and sum(h.values()) <= 60000 and 10000 < lane <= 55000 and 5000 < st <= 30000, f"10 triangles: houses with their cracks {h} = {sum(h.values())} of 60,000; visible lane with grass {lane} of 55,000; stair with crumbs and grass {st} of 30,000; cracks on the existing houses {tri('S5B_', 'CL08_')}, wires {b['S1_LaneUp_Wires']['tri']}, walking surfaces {b['S1_LaneUp_Walk']['tri'] + b['S1_Stair3_Walk']['tri']}")


def dump():
    def load(d):
        X = np.fromfile(d + "/tris.bin", "<f4").reshape(-1, 3, 3)[:, ::-1]; o = collections.defaultdict(list)
        for r in csv.reader(open(d + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE): o[r[0]].append((r[1], r[2], r[5], r[8], r[6], X[int(r[3]):int(r[3]) + int(r[4])]))
        return o
    a, b = load(D0), load(D1); short = lambda n: n.split("/")[-1]; shape = lambda p, q: len(p) == len(q) and all(x[:4] == y[:4] and x[5].shape == y[5].shape and np.array_equal(x[5], y[5]) for x, y in zip(p, q)); mats = lambda p: [x[4] for x in p]
    old = {"S1_C1", "S1_C2", "S1_E4", "S1_E5"}; off = {k + "_Openings" for k in old} | {"S1_Projection_S1_C1", "S1_Spot_3"} | old; grey = {"S1_Closure_j", "S1_Joint_E4_C03", "S1_Joint_E5_C04"}; house = ("S5B_C01_", "S5B_C03_", "S5B_C04_", "CL08_D02_", "CL08_D04_", "CL08_Wedge_D02_D04_LeanTo_")
    ground = lambda n: n.startswith("TERRAIN_"); up = {n for n in b if "S1_LaneUp_R1" in n}; gone, new = sorted(short(n) for n in set(a) - set(b)), sorted(short(n) for n in set(b) - set(a) - up)
    say(len(up) > 30 and all(ground(n) for n in gone) and all(ground(n) or n == "Lit" for n in new), f"7 scene: {len(a)} object paths before, {len(b)} now, {len(up)} of them under S1_LaneUp_R1; gone {gone}; other new {new}")
    d = {n: (shape(a[n], b[n]), mats(a[n]) == mats(b[n])) for n in a if n in b}; d = {n: v for n, v in d.items() if v != (True, True)}; why = collections.Counter(); odd = []
    for n, (s, m) in d.items():
        k = short(n); one = len(a[n]) == len(b[n]) == 1; x, y = a[n][0], b[n][0]
        if ground(k): why["old ground cut"] += 1
        elif k in off and one and m and x[:3] == y[:3] and (x[3], y[3]) == ("1", "0") and np.array_equal(x[5], y[5]): why["renderer off, collider kept: " + k] += 1
        elif k in grey and s: why["cement render: " + k] += 1
        elif k.startswith(house) and s: why["plaster of " + next(h for h in house if k.startswith(h))[:-1]] += 1
        elif k in ("S1_Lane", "S1_Lane_Walk") and one: why["within 1.2 m of y = 48: " + k] += 1
        elif k == "WALL_District_Retaining_Rails": why["wall piece: " + k] += 1
        elif k == "S1_STAIR_3" and one and y[0] == "0": why["switched off: " + k] += 1
        elif k.startswith("S1_STAIR_3"): why["old stair: " + k] += 1
        else: odd.append((k, s, m, [q[:5] for q in a[n]][:1], [q[:5] for q in b[n]][:1]))
    say(not odd, f"7 changed objects {sum(why.values())}: {dict(why)}; not expected {odd[:12]}")
    n = [k for k in a if short(k) == "WALL_District_Retaining_Rails"]; assert len(n) == 1; x, y = a[n[0]][0], b[n[0]][0]; key = lambda t: collections.Counter(tuple(q) for q in np.sort(t.round(5).view(), 0).reshape(len(t), -1).tolist()); inside = lambda t: ((t[:, :, 0] > 15.9) & (t[:, :, 0] < 16.7) & (t[:, :, 1] > 47.3) & (t[:, :, 1] < 48.7)).all(1); p = x[5][~inside(x[5])]
    say(inside(x[5]).sum() == 61 and not inside(y[5]).any() and len(y[5]) == len(x[5]) - 61 and np.array_equal(p, y[5]) and x[:4] == y[:4] and x[2] == "MeshCollider", f"4 {short(n[0])}: {len(x[5])} triangles before, {inside(x[5]).sum()} of them the old wall piece; now {len(y[5])}, of the piece {inside(y[5]).sum()}; all other triangles equal {np.array_equal(p, y[5])}; renderer and collider ({y[2]}) use the same mesh")
    c = [(short(k), int(inside(q[5]).sum())) for k in b for q in b[k] if q[0] == "1" and "S1_LaneUp_R1" not in k and short(k) not in off and len(q[5]) and inside(q[5]).any()]; say(all(n.startswith(("TERRAIN_", "S5B_C03_", "S1_Joint_E4_C03")) for n, _ in c), f"4 other triangles in the box of the piece, all of the house S5B_C03 and of its joint to S1_E4, which stay: {c}")


def joint():
    R = CJ["lane_uv_rect"]; tx = N + A + "Textures/Scene1/"; low = pixels(tx + "T_S1_Lane_BaseSmooth.png"); P = {p["name"]: (p["uv_rect"], pixels(tx + f"T_S1_LaneUp_{p['name']}_BaseSmooth.png")) for p in UJ["lane_pieces"]}; seen = []
    def cell(a, r, x0, y0, x1, y1): h, w = a.shape[:2]; i = lambda v, lo, hi, n: int(round((v - lo) / (hi - lo) * n)); return a[max(i(y0, r[1], r[3], h), 0):i(y1, r[1], r[3], h), max(i(x0, r[0], r[2], w), 0):i(x1, r[0], r[2], w)]
    for x in np.arange(8.0, 15.59, .5):
        s = cell(low, R, x, 47.5, min(x + .5, 15.6), 48.0); n = [q for r, a in P.values() if r[0] <= x + .01 and r[2] >= min(x + .5, 15.6) - .01 and r[1] <= 48.01 and r[3] >= 48.49 for q in [cell(a, r, x, 48.0, min(x + .5, 15.6), 48.5)]]
        if not n: seen.append((x, None)); continue
        seen.append((round(float(x), 1), (np.abs(s[..., :3].mean((0, 1)) - n[0][..., :3].mean((0, 1))) * 255).max(), abs(s[..., 3].mean() - n[0][..., 3].mean()) * 255))
    hid = [q[0] for q in seen if q[1] is None]; good = [q for q in seen if q[1] is not None]; w = max(good, key=lambda q: q[1]); say(len(good) >= 8 and w[1] <= 8, f"6 colour in the maps, {len(good)} pairs of 0.5 m squares on both sides of y = 48 (squares without a piece of the lane, under houses: {hid}): largest difference {w[1]:.1f} of 255 at x {w[0]}, smoothness {max(q[2] for q in good):.1f}; all {[(q[0], round(float(q[1]), 1)) for q in good]}")
    d = lambda p, q: (np.abs(p[..., :3].mean((0, 1)) - q[..., :3].mean((0, 1))) * 255).max(); r, U = P["A"]; xs = np.arange(8.0, 15.55, .1); strip = [d(cell(low, R, x, 47.95, x + .1, 48.0), cell(U, r, x, 48.0, x + .1, 48.05)) for x in xs]; plain = [d(cell(low, R, x, 47.85, x + .1, 47.90), cell(low, R, x, 47.90, x + .1, 47.95)) for x in xs] + [d(cell(U, r, x, 48.05, x + .1, 48.10), cell(U, r, x, 48.10, x + .1, 48.15)) for x in xs]
    say(None, f"6 the same with squares that touch the line only: strips 5 cm deep and 10 cm long on both sides of y = 48: mean {np.mean(strip):.1f}, largest {max(strip):.1f} of 255; between two such strips inside one map, 5 to 15 cm from the line: mean {np.mean(plain):.1f}, largest {max(plain):.1f}")
    far = [d(cell(U, r, x, y, x + .5, y + .5), cell(U, r, x, y + .5, x + .5, y + 1.0)) for y in (48.5, 49.0, 49.5) for x in np.arange(9.0, 15.4, .5)]; say(None, f"6 for comparison, neighbouring 0.5 m squares inside the new lane, far from the line: mean {np.mean(far):.1f}, largest {max(far):.1f}, {sum(v > 8 for v in far)} of {len(far)} above 8; across the line {sum(q[1] > 8 for q in good)} of {len(good)}")
    m = {k: int(round(a[..., 3].max() * 255)) for k, (_, a) in P.items()}; say(len(m) == 5 and max(m.values()) <= 128, f"8 smoothness of the new lane, largest value of each map: {m}, 128 allowed")


{"files": files, "blend": blend, "dump": dump, "joint": joint}[MODE](); print("CHK_OK" if ok else "CHK_FAIL")
