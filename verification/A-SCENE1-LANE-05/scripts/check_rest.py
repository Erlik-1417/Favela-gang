# A-SCENE1-LANE-05, criteria 8 and 10: everything not named in the brief equals A-SCENE1-LANE-04. Parts that run side by side.
# blender -b --factory-startup --python-exit-code 1 --python check_rest.py -- files|blend|dump|joint LAST_WORKTREE THIS_WORKTREE LAST_DUMP THIS_DUMP THIS_UNITY_COPY
import bpy, collections, csv, filecmp, json, math, os, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MODE, T, N, D0, D1, COPY = sys.argv[sys.argv.index("--") + 1:]; A = "/unity/FavelaURPTest/Assets/Favela/"; ok = True


def say(good, t):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t)


def pixels(p):
    i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color"; w, h = i.size; a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)


def guid(p): return next(l.split()[1] for l in open(p, encoding="utf8") if l.startswith("guid:"))


def drawn(p): t = open(p, encoding="utf8").read(); return sorted(l.strip() for l in t.splitlines() if l.strip() and not l.strip().startswith(("stringTagMap", "RenderType", "disabledShaderPasses", "- MOTIONVECTORS", "- _Color:")))     # without the old colour field and the motion pass, which this shader does not draw with


def files():
    may = {"Models/Scene1CornerR1/": ("favela_scene1_corner_r1.",), "Models/Scene1LaneLowR1/": ("favela_scene1_lane_low_r1.",), "Models/Scene1LaneUpR1/": ("favela_scene1_lane_up_r1.",), "Materials/Scene1/": ("M_S1_LaneUp_D.mat",), "Textures/Scene1/": ("T_S1_Lane_BaseSmooth.png", "T_S1_Lane_Normal.png", "T_S1_LaneLow_BaseSmooth.png", "T_S1_LaneLow_Normal.png", "T_S1_LaneUp_A_", "T_S1_LaneUp_B_BaseSmooth.png", "T_S1_LaneUp_D_", "T_S1_LaneUp_GroundHeightMap.png")}; new_ok = {"Materials/Scene1/": ("M_S1_Gate_", "M_S1_DoorStep."), "Textures/Scene1/": "T_S1_Gates_"}; gone_ok = {"Materials/Scene1/": {"M_S1_PlasterInc_Blue_C01.mat", "M_S1_PlasterInc_Blue_C01.mat.meta"}}; dirs = ("Materials/Scene1/", "Textures/Scene1/", "Shaders/", "Models/Scene1CornerR1/", "Models/Scene1LaneLowR1/", "Models/Scene1LaneUpR1/")
    for d in dirs:
        old, now = set(os.listdir(T + A + d)), set(os.listdir(N + A + d)); assert old; bad = sorted(f for f in old & now if not filecmp.cmp(T + A + d + f, N + A + d + f, False)); gone, new = sorted(old - now), sorted(now - old)
        say(all(f.startswith(may.get(d, ("-",))) and (not f.endswith(".meta") or f == "favela_scene1_lane_up_r1.fbx.meta" and guid(T + A + d + f) == guid(N + A + d + f)) for f in bad) and set(gone) == gone_ok.get(d, set()) and all(f.startswith(new_ok.get(d, "-")) for f in new), f"8 {d}: {len(old)} files of the last delivery, not byte-equal {bad}, not here {gone}, new {len(new)}: {new}")
    for d in (*dirs, "Models/Scene1GatesR1/"):
        c = COPY + "/Assets/Favela/" + d; e = [f for f in os.listdir(N + A + d) if not os.path.exists(c + f) or not filecmp.cmp(N + A + d + f, c + f, False)]; m = [f for f in os.listdir(c) if not os.path.exists(N + A + d + f)]; nometa = [f for f in os.listdir(N + A + d) if not f.endswith(".meta") and not os.path.exists(N + A + d + f + ".meta")]; re_ = [f for f in e if f == "M_S1_GatePaint_Dark.mat" and drawn(N + A + d + f) == drawn(c + f)]; e = [f for f in e if f not in re_]; say(not e and not m and not nometa, f"8 {d}: {len(os.listdir(N + A + d))} files of this worktree against the Unity copy, different {e}, written again by the Editor without a change that is drawn {re_}, only in the copy {m}, without .meta {nometa}")
    tx = N + A + "Textures/Scene1/"; f = [k for k in os.listdir(tx) if k.endswith((".png", ".jpg"))]; new = [k for k in f if k.startswith("T_S1_Gates_")]; mb = lambda q: sum(os.path.getsize(tx + k) for k in q) / 1048576; side = {k: max(pixels(tx + k).shape[:2]) for k in new}; say(len(new) == 2 and max(side.values()) <= 2048 and mb(f) <= 48, f"10 new images {side}, {mb(new):.2f} MB; all {len(f)} images {mb(f):.2f} MB of 48")


def blend():
    get = lambda c, n, k, t="f4": (lambda v: (c.foreach_get(n, v), v)[1])(np.empty(len(c) * k, t))
    def load(p):
        bpy.ops.wm.open_mainfile(filepath=p); d = {}
        for o in bpy.data.objects:
            if o.type == "MESH": m = o.data; d[o.name] = dict(points=get(m.vertices, "co", 3), corners=get(m.loops, "vertex_index", 1, "i4"), faces=get(m.polygons, "loop_total", 1, "i4"), slots=get(m.polygons, "material_index", 1, "i4"), normals=get(m.corner_normals, "vector", 3), colours=np.concatenate([get(c.data, "color", 4) for c in m.color_attributes] or [np.zeros(0)]), uv=np.concatenate([get(u.data, "uv", 2) for u in m.uv_layers] or [np.zeros(0)]), materials=np.array([q.name for q in m.materials]), place=np.array(o.matrix_world))
        return d
    two = lambda *h: {f"{k}_{p}" for k in h for p in ("Walls", "Openings")}; surf = {}
    for k, want, new, gone in (("corner", two("S1_E1", "S1_E2", "S1_C3"), set(), set()), ("lane_low", two("S1_A2", "S1_C4") | {"S1_LaneLow"}, set(), set()), ("lane_up", two("S1_C1", "S1_C2") | {"S1_LaneUp", "S1_LaneUp_Walk", "S1_LaneUp_Weeds", "S1_Stair3", "S1_Stair3_Walk"}, {"S1_C2_Step", "S1_C2_Step_Walk", "S5B_C03_Bricks"}, {"S5B_C01_Cracks"})):
        a, b = (load(f"{p}/blend/active/favela_scene1_{k}_r1.blend") for p in (T, N)); surf[k] = (a, b); diff = {n: [q for q in a[n] if not np.array_equal(a[n][q], b[n][q])] for n in a if n in b}; diff = {n: v for n, v in diff.items() if v}
        say(len(a) > 20 and set(diff) <= want and set(b) - set(a) == new and set(a) - set(b) == gone, f"8 {k}: {len(a)} mesh objects before, {len(set(a) & set(b)) - len(diff)} exactly equal; different, all of them named in the brief: {diff}; new {sorted(new)}; gone {sorted(gone)}")
        for n in sorted(set(diff) & {n for n in want if n.endswith(("_Walls", "_Openings"))}):      # only the door may have moved, straight up
            p, q = a[n]["points"].reshape(-1, 3), b[n]["points"].reshape(-1, 3); same = p.shape == q.shape; d = (q - p) if same else np.ones((1, 3)); m = np.abs(d).max(1) > 1e-6; say(same and np.abs(d[:, :2]).max() < 2e-6 or n == "S1_A2_Walls", f"8 {n}: {m.sum()} of {len(p)} points moved, sideways at most {np.abs(d[:, :2]).max() * 1000:.3f} mm, upwards {d[m, 2].min() * 100:.1f} to {d[m, 2].max() * 100:.1f} cm")
    E2 = next(h for h in json.load(open(T + "/verification/A-SCENE1-CORNER-01/data/corner_layout.json", encoding="utf8"))["houses"] if h["id"] == "S1_E2")["polygon_xy"]
    def inside(q, P): return sum((a[1] > q[1]) != (b[1] > q[1]) and q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(P, P[1:] + P[:1])) % 2 == 1
    def tree(d): v, c, f = d["points"].reshape(-1, 3), d["corners"], d["faces"]; o = np.concatenate([[0], np.cumsum(f)]); return BVHTree.FromPolygons(v.tolist(), [c[i:j].tolist() for i, j in zip(o, o[1:])])
    for k, n, box in (("lane_up", "S1_LaneUp", (8, 36.9, 31.4, 53.6)), ("lane_up", "S1_LaneUp_Walk", (8, 36.9, 31.4, 53.6)), ("lane_up", "S1_Stair3", (15.9, 47.3, 20.6, 51.0)), ("lane_up", "S1_Stair3_Walk", (15.9, 47.3, 20.6, 51.0)), ("lane_low", "S1_LaneLow", (13, 15.4, 19.7, 36.6))):
        a, b = (tree(d[n]) for d in surf[k]); worst, where, cnt, lost, near, strip = 0, None, 0, [], 0, 0
        for x in np.arange(box[0] + .013, box[2], .05):
            for y in np.arange(box[1] + .011, box[3], .05):
                p, q = (t.ray_cast(Vector((x, y, 12)), Vector((0, 0, -1)))[0] for t in (a, b)); head = 15.3 < x < 16.45 and 47.25 < y < 51.0
                if p is None: continue
                if head: near = max(near, abs(p.z - q.z) if q else 0); continue
                cnt += 1
                if q is None: lost.append((float(x), float(y))); continue
                if k == "lane_up" and y < 39.5: strip = max(strip, abs(p.z - q.z)); continue      # the ground was continued to the lower lane here (brief: painted up to the border), so its mesh was cut anew
                if abs(p.z - q.z) > worst: worst, where = abs(p.z - q.z), (round(x, 2), round(y, 2))
        under = sum(inside(q, E2) for q in lost); say(cnt > 500 and under == len(lost) and worst < .0011 and strip < .0125, f"8 heights of {n}: {cnt} points outside the notch and the landing line, largest change {worst * 1000:.2f} mm at {where}; in the strip next to the lower lane, y < 39.5, up to {strip * 1000:.1f} mm; ground that no longer reaches under the wall of S1_E2: {len(lost)} points, {under} of them inside its outline; at the stair head up to {near * 1000:.0f} mm")


def dump():
    def load(d):
        X = np.fromfile(d + "/tris.bin", "<f4").reshape(-1, 3, 3)[:, ::-1]; o = collections.defaultdict(list)
        for r in csv.reader(open(d + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE): o[r[0]].append((r[1], r[2], r[5], r[8], r[6], X[int(r[3]):int(r[3]) + int(r[4])]))
        return o
    a, b = load(D0), load(D1); short = lambda n: n.split("/")[-1]; two = {f"{k}_{p}" for k in ("S1_E1", "S1_E2", "S1_C3", "S1_A2", "S1_C4", "S1_C1", "S1_C2") for p in ("Walls", "Openings")}; named = two | {"S1_LaneLow", "S1_LaneUp", "S1_LaneUp_Walk", "S1_LaneUp_Weeds", "S1_Stair3", "S1_Stair3_Walk"}; box = {"S1_Closure_i", "S1_GateLeaf"}
    def strip(p, q): s = [{tuple(np.round(t, 3).ravel()) for t in v.astype(float)} for v in (p, q)]; d = np.array(list(s[0] ^ s[1])).reshape(-1, 3); return len(d) and d[:, 1].min() > 36.44 and d[:, 1].max() < 36.91      # only triangles of the strip between lower and upper lane
    gone, new = sorted(short(n) for n in set(a) - set(b)), sorted(short(n) for n in set(b) - set(a)); allowed = {"S1_Gates_R1", "S1_YardGate", "S1_PassageGate_Frame", "S1_PassageGate_Leaf", "S1_C2_Step", "S1_C2_Step_Walk", "S5B_C03_Bricks"}; why, odd = collections.defaultdict(list), []; cut = [n for n in gone + new if n.startswith("TERRAIN_")]
    say(set(new) - set(cut) == allowed and set(gone) - set(cut) == {"S5B_C01_Cracks"}, f"8 scene: {len(a)} object paths before, {len(b)} now; gone {gone}; new {new}")
    for n in sorted(set(a) & set(b)):
        k, x, y = short(n), a[n], b[n]; same = len(x) == len(y) and all(p[:5] == q[:5] and p[5].shape == q[5].shape and np.array_equal(p[5], q[5]) for p, q in zip(x, y))
        if same: continue
        p, q = x[0], y[0]; one = len(x) == len(y) == 1; shape = one and p[5].shape == q[5].shape and np.array_equal(p[5], q[5])
        if k in named and one and p[:4] == q[:4]: why["model of the brief"].append(k)
        elif k in box and shape and p[2] == q[2] and (p[3], q[3]) == ("1", "0"): why["renderer off, shape and collider equal"].append(k)
        elif k.startswith("S5B_C01_") and shape and p[:4] == q[:4] and "PlasterInc_Blue" in p[4] and "PlasterInc_Blue" not in q[4]: why["blue plaster to brick"].append(k)
        elif k.startswith("TERRAIN_District_Zones") and one and p[3] == q[3] and strip(p[5], q[5]): why["old strip at the passage gate cut"].append(k)
        else: odd.append((k, p[:5], q[:5], p[5].shape, q[5].shape))
    say(len(why["model of the brief"]) >= 15 and len(why["renderer off, shape and collider equal"]) == 2 and why["blue plaster to brick"] and not odd, f"8 changed objects: {dict(why)}; not expected {odd[:8]}; everything else equal in shape, place, material, collider and renderer: {len(set(a) & set(b)) - sum(map(len, why.values())) - len(odd)} paths")


def joint():                                                      # the lines y = 36.6 (lower against upper lane), y = 36.9 and x = 21.0 (old strips and hard edge), as strips 5 cm wide on both sides, against the same distance inside the maps
    tx = N + A + "Textures/Scene1/"; LJ = json.load(open(N + A + "Models/Scene1LaneLowR1/favela_scene1_lane_low_r1.json", encoding="utf8")); UJ = json.load(open(N + A + "Models/Scene1LaneUpR1/favela_scene1_lane_up_r1.json", encoding="utf8")); R = LJ["lane_uv_rect"]; low = pixels(tx + "T_S1_LaneLow_BaseSmooth.png"); r = next(p["uv_rect"] for p in UJ["lane_pieces"] if p["name"] == "D"); up = pixels(tx + "T_S1_LaneUp_D_BaseSmooth.png")
    def cell(a, r, x0, y0, x1, y1): h, w = a.shape[:2]; i = lambda v, lo, hi, n: int(round((v - lo) / (hi - lo) * n)); return a[max(i(y0, r[1], r[3], h), 0):i(y1, r[1], r[3], h), max(i(x0, r[0], r[2], w), 0):i(x1, r[0], r[2], w)][..., :3].mean((0, 1)) * 255
    d = lambda p, q: float(np.abs(p - q).max()); xs = np.arange(17.75, 19.35, .1); a = [d(cell(low, R, x, 36.55, x + .1, 36.6), cell(up, r, x, 36.6, x + .1, 36.65)) for x in xs]; b = [d(cell(up, r, x, 36.85, x + .1, 36.9), cell(up, r, x, 36.9, x + .1, 36.95)) for x in np.arange(17.9, 21.4, .1)]; c = [d(cell(up, r, 20.95, y, 21.0, y + .1), cell(up, r, 21.0, y, 21.05, y + .1)) for y in np.arange(37.0, 38.2, .1)]
    e = [d(cell(low, R, x, y, x + .1, y + .05), cell(low, R, x, y + .05, x + .1, y + .1)) for y in (36.1, 36.2, 36.3, 36.4) for x in xs] + [d(cell(up, r, x, y, x + .1, y + .05), cell(up, r, x, y + .05, x + .1, y + .1)) for y in (37.1, 37.4, 37.7, 38.0) for x in np.arange(18.6, 21.6, .1)]
    f = lambda v: f"mean {np.mean(v):.1f}, largest {max(v):.1f}"; say(np.mean(a) < np.mean(e) * 1.6 + 1 and np.mean(b) < np.mean(e) * 1.6 + 1 and np.mean(c) < np.mean(e) * 1.6 + 1, f"3 change of colour across the old lines, of 255: y = 36.6 {f(a)}; y = 36.9 {f(b)}; x = 21.0 {f(c)}; between two such strips elsewhere in the lane {f(e)}")


{"files": files, "blend": blend, "dump": dump, "joint": joint}[MODE](); print("CHK_OK" if ok else "CHK_FAIL")
