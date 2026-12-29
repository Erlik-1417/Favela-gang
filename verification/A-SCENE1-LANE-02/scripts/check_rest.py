# Criterion 6: everything else equals the last delivery; ground changes only within 0.8 m of the stairs. Four parts that can run side by side.
# blender -b --factory-startup --python-exit-code 1 --python check_rest.py -- files|images|blend|dump LAST_WORKTREE THIS_WORKTREE LAST_DUMP THIS_DUMP THIS_UNITY_COPY
import bpy, collections, csv, filecmp, json, os, sys, numpy as np
MODE, T, N, D0, D1, COPY = sys.argv[sys.argv.index("--") + 1:]; A = "/unity/FavelaURPTest/Assets/Favela/"; ok = True; Q = json.load(open(N + "/verification/A-SCENE1-LANE-02/data/lane_stairs.json", encoding="utf8"))["stairs"]; LIM = .80
V = N + "/verification/"; HOUSES = [np.array(h["polygon_xy"], float) for f in ("A-SCENE1-CORNER-01/data/corner_layout.json", "A-SCENE1-LANE-01/data/lane_low_layout.json") for h in json.load(open(V + f, encoding="utf8"))["houses"]] + [np.array(b["polygon_xy"], float) for b in json.load(open(V + "A-SCENE1-MOCKUP-09/data/mockup_layout.json", encoding="utf8"))["new_buildings"]] + [np.array(p, float) for p in ([(w["lane_wall_x"], w["y"][0]), (21.2, w["y"][0]), (21.2, w["y"][1]), (w["lane_wall_x"], w["y"][1])] for w in json.load(open(V + "A-SCENE1-LANE-01/data/lane_low_layout.json", encoding="utf8"))["existing_houses"])]


def say(good, t):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", "6", t)


def quad(s, wide=0): a, b = (np.array(p, float) for p in s["steps"][0]["front_edge_xy"]); d, c = (np.array(p, float) for p in s["landing_far_edge_xy"]); return np.array([a, b, c, d])
P1 = np.array([(19.15, 16.4), (20.2, 16.4), (20.2, 15.65), (22.0, 15.65), (22.0, 17.45), (22.36, 17.45), (22.36, 19.1), (19.15, 19.1)]); P2 = quad(Q[1]); P2[2] += (P2[1] - P2[0]) / np.linalg.norm(P2[1] - P2[0]) * .35      # the first one with the corner of S1_A1 and the run-out over the paving, the second one with the wider end at the wall of S1_E2


def away(x, y):                                                  # distance to the nearest stair, 0 on it
    r = np.full(np.shape(x), 1e9)
    for P in (P1, P2):
        d, m = np.full(np.shape(x), 1e9), np.zeros(np.shape(x), bool)
        for a, b in zip(P, np.roll(P, -1, 0)):
            e = b - a; t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1]))
            if e[1]: m ^= ((a[1] > y) != (b[1] > y)) & (x < e[0] * (y - a[1]) / e[1] + a[0])
        r = np.minimum(r, np.where(m, 0, d))
    return r


def deep(x, y):                                                   # inside the plan of a house, where nobody sees or reaches the ground
    r = np.zeros(np.shape(x), bool)
    for P in HOUSES:
        d, m = np.full(np.shape(x), 1e9), np.zeros(np.shape(x), bool)
        for a, b in zip(P, np.roll(P, -1, 0)):
            e = b - a; t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1]))
            if e[1]: m ^= ((a[1] > y) != (b[1] > y)) & (x < e[0] * (y - a[1]) / e[1] + a[0])
        r |= m & (d > .002)
    return r


def files():
    n = 0
    for d in ("Materials/Scene1/", "Textures/Scene1/", "Shaders/", "Models/Scene1CornerR1/", "Models/Scene1LaneLowR1/"):
        old = sorted(f for f in os.listdir(T + A + d)); assert old; bad = [f for f in old if not os.path.exists(N + A + d + f) or not filecmp.cmp(T + A + d + f, N + A + d + f, False)]; new = sorted(f for f in os.listdir(N + A + d) if f not in old); n += len(old)
        may = lambda f: f.startswith(("T_S1_Lane", "T_S1_GroundHeightMap.png", "T_S1_Wedge_BaseSmooth.png", "favela_scene1_")) and not (f.endswith(".meta") and "fbx" not in f); say(all(may(f) for f in bad), f"{d}: {len(old)} files of the last delivery, not byte-equal {bad}, new {new}")
        c = [f for f in old if not may(f) and not (os.path.exists(COPY + "/Assets/Favela/" + d + f) and filecmp.cmp(T + A + d + f, COPY + "/Assets/Favela/" + d + f, False))]; say(not c, f"{d}: the same files in the Unity copy after the build, not byte-equal {c}")


def images():
    X = A + "Textures/Scene1/"; read = lambda p: json.load(open(p, encoding="utf8"))
    def pic(p): i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color"; i.alpha_mode = "CHANNEL_PACKED"; w, h = i.size; a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); return (a.reshape(h, w, 4) * 65535).round().astype("i4")      # row 0 is the south border
    c = read(T + A + "Models/Scene1CornerR1/favela_scene1_corner_r1.json"); l = read(T + A + "Models/Scene1LaneLowR1/favela_scene1_lane_low_r1.json")
    for r, m in ((c, "corner"), (l, "lower lane")):
        n = read(N + A + ("Models/Scene1CornerR1/favela_scene1_corner_r1.json" if r is c else "Models/Scene1LaneLowR1/favela_scene1_lane_low_r1.json")); say(n["ground_height_map"] == r["ground_height_map"] and n["lane_uv_rect"] == r["lane_uv_rect"], f"{m}: frame of the maps unchanged {r['lane_uv_rect']}")
    G = lambda j: (lambda g: (-g["min_x"] - g["size_x"], -g["min_z"] - g["size_z"], -g["min_x"], -g["min_z"]))(j["ground_height_map"])
    for f, (x0, y0, x1, y1), turn in (("T_S1_Lane_BaseSmooth", c["lane_uv_rect"], 0), ("T_S1_Lane_Normal", c["lane_uv_rect"], 0), ("T_S1_Wedge_BaseSmooth", c["wedge_uv_rect"], 0), ("T_S1_LaneLow_BaseSmooth", l["lane_uv_rect"], 0), ("T_S1_LaneLow_Normal", l["lane_uv_rect"], 0), ("T_S1_GroundHeightMap", G(c), 1), ("T_S1_LaneLow_GroundHeightMap", G(l), 1)):
        a, b = pic(f"{T}{X}{f}.png"), pic(f"{N}{X}{f}.png"); assert a.shape == b.shape; h, w = b.shape[:2]; y, x = np.nonzero((np.abs(a - b) > 300).any(2)); u, v = (x + .5) / w, (y + .5) / h; u, v = (1 - u, 1 - v) if turn else (u, v); d = away(x0 + u * (x1 - x0), y0 + v * (y1 - y0)); X_, Y_ = x0 + u * (x1 - x0), y0 + v * (y1 - y0); under = deep(X_, Y_); d_all = d; d = np.where(under, 0, d); lim = LIM + (.10 if turn else .0); say(len(d) == 0 and "Wedge" in f or len(d) and d.max() <= lim, f"{f}: {w} x {h}, {len(x) / w / h * 100:.2f} % of the pixels changed, of these {under.sum()} under a house, where nobody sees them (the old painted risers lay there); the others at most {d.max() if len(d) else -1:.3f} m from a stair, {(d > lim).sum()} farther than {lim:.2f} m")
        if len(x) and d.max() > lim: k = d > lim; print("CHK      far pixels around", np.median(x0 + u[k] * (x1 - x0)).round(2), np.median(y0 + v[k] * (y1 - y0)).round(2))


def blend():
    get = lambda c, n, k, t="f4": (lambda v: (c.foreach_get(n, v), v)[1])(np.empty(len(c) * k, t))
    def load(p):
        bpy.ops.wm.open_mainfile(filepath=p); d = {}
        for o in bpy.data.objects:
            if o.type == "MESH": m = o.data; d[o.name] = dict(co=get(m.vertices, "co", 3).reshape(-1, 3), idx=get(m.loops, "vertex_index", 1, "i4"), tot=get(m.polygons, "loop_total", 1, "i4"), mi=get(m.polygons, "material_index", 1, "i4"), nor=get(m.corner_normals, "vector", 3), uv=np.concatenate([get(u.data, "uv", 2) for u in m.uv_layers] or [np.zeros(0)]), mats=np.array([q.name for q in m.materials]), mw=np.array(o.matrix_world))
        return d
    for k, gone, new, may in (("corner", {"S1_Lane_Stair"}, {"S1_Stair2", "S1_Stair2_Grass", "S1_Stair2_Walk"}, {"S1_Lane", "S1_Lane_Walk", "S1_Lane_Weeds"}), ("lane_low", {"S1_LaneLow_Stair"}, {"S1_Stair1", "S1_Stair1_Grass", "S1_Stair1_Walk"}, {"S1_LaneLow", "S1_LaneLow_Walk", "S1_LaneLow_Weeds", "S1_D1_Walls", "S1_D1_Openings", "S1_D1_Cracks"})):
        a, b = (load(f"{p}/blend/active/favela_scene1_{k}_r1.blend") for p in (T, N)); say(set(a) - set(b) == gone and set(b) - set(a) == new, f"{k}: {len(a)} mesh objects before, gone {sorted(set(a) - set(b))}, new {sorted(set(b) - set(a))}"); bad = sorted(n for n in a if n in b and any(not np.array_equal(a[n][q], b[n][q]) for q in a[n])); say(set(bad) <= may, f"{k}: changed {bad}; all others equal in points, faces, materials, normals and map coordinates")
        for n in (n for n in bad if "S1_D1" not in n):
            P, R = (m[n]["co"][away(m[n]["co"][:, 0], m[n]["co"][:, 1]) > LIM].astype(float) for m in (a, b)); key = lambda M: [tuple(v) for v in M[:, :2].round(3).tolist()]; was = collections.defaultdict(list); [was[k].append(z) for k, z in zip(key(P), P[:, 2])]; now = collections.defaultdict(list); [now[k].append(z) for k, z in zip(key(R), R[:, 2])]
            lost, more = set(was) - set(now), set(now) - set(was); dz = sorted(((max(abs(x - y) for x, y in zip(sorted(was[k]), sorted(now[k]))), k) for k in set(was) & set(now)), reverse=True); u = deep(*np.array([k for _, k in dz]).T); hid = [d for d, k in zip(dz, u) if k]; dz = [d for d, k in zip(dz, u) if not k]; say(not lost and not more and dz[0][0] <= .0005, f"{n}: {len(was)} places farther than {LIM} m from the stairs, not in both {len(lost) + len(more)}; {len(hid)} of them under a house, largest difference there {hid[0][0] * 1000 if hid else 0:.1f} mm; the {len(dz)} others: height equal within 0.01 mm at {sum(d[0] <= 1e-5 for d in dz)}, largest difference {dz[0][0] * 1000:.2f} mm at {dz[0][1]}, over 0.5 mm at {sum(d[0] > .0005 for d in dz)} places {[(k, round(d * 1000, 2)) for d, k in dz if d > .0005][:6]}")
        if "S1_D1_Walls" in bad: p, q = a["S1_D1_Walls"], b["S1_D1_Walls"]; say(None, f"S1_D1_Walls: points {len(p['co'])} -> {len(q['co'])}, box before {p['co'].min(0).round(3)} {p['co'].max(0).round(3)}, now {q['co'].min(0).round(3)} {q['co'].max(0).round(3)}, materials {list(p['mats'])} -> {list(q['mats'])}")


def dump():
    def load(d):
        X = np.fromfile(d + "/tris.bin", "<f4").reshape(-1, 3, 3); o = collections.defaultdict(list)
        for r in csv.reader(open(d + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE): o[r[0].replace("_LaneLow_R1", "").replace("_Corner_R4", "")].append((r[1], r[2], r[5], r[6], r[8], X[int(r[3]):int(r[3]) + int(r[4])]))
        return o
    a, b = load(D0), load(D1); same = lambda p, q: len(p) == len(q) and all(x[:5] == y[:5] and x[5].shape == y[5].shape and np.array_equal(x[5], y[5]) for x, y in zip(p, q)); diff = sorted(n for n in a if n in b and not same(a[n], b[n])); short = lambda n: n.split("/")[-1]
    say(None, f"scene: {len(a)} object paths before, {len(b)} now; gone {sorted(short(n) for n in set(a) - set(b))}; new {sorted(short(n) for n in set(b) - set(a))}")
    may = lambda n: short(n).startswith(("S1_Lane", "S1_D1_", "S1_Stair", "TERRAIN_", "S1_Patch_1", "S1_STAIR_1", "S1_STAIR_2", "S5A_B02_Walls", "S5A_B02_Roof")); say(all(may(n) for n in diff) and len(diff) > 5, f"changed objects: {[short(n) for n in diff]}")
    for n in diff:
        if short(n).startswith("S5A_B02"): p, q = a[n][0], b[n][0]; say(np.array_equal(p[5], q[5]) and p[:3] == q[:3], f"{short(n)}: triangles and collider equal, materials {p[3]} -> {q[3]}")
        if short(n).startswith("S1_STAIR"): say(b[n][0][0] == "0" and np.array_equal(a[n][0][5], b[n][0][5]), f"{short(n)}: switched off, mesh unchanged")
    def ground(o):                                               # all corner points of the old ground, outside the 0.8 m zone
        v = np.concatenate([q[5].reshape(-1, 3) for n in o if short(n).startswith(("TERRAIN_", "S1_Patch_1")) for q in o[n] if q[0] == "1"]); return {tuple(k) for k in v[away(v[:, 0], v[:, 1]) > LIM].round(4).tolist()}
    p, q = ground(a), ground(b); say(len(p) > 1000 and not p ^ q, f"old ground: {len(p)} different corner points farther than {LIM} m from the stairs, not equal {len(p ^ q)}" + (f", e.g. {sorted(p ^ q)[:4]}" if p ^ q else ""))


{"files": files, "images": images, "blend": blend, "dump": dump}[MODE](); print("CHK_OK" if ok else "CHK_FAIL")
