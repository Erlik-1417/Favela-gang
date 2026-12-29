# Criterion 2: both stairs and their walking surfaces keep every point, and everything else equals the last delivery; only the ground in the dent changes. Three parts that can run side by side.
# blender -b --factory-startup --python-exit-code 1 --python check_rest.py -- files|blend|dump LAST_WORKTREE THIS_WORKTREE LAST_DUMP THIS_DUMP THIS_UNITY_COPY
import bpy, collections, csv, filecmp, os, sys, numpy as np
MODE, T, N, D0, D1, COPY = sys.argv[sys.argv.index("--") + 1:]; A = "/unity/FavelaURPTest/Assets/Favela/"; ok = True; STAIRS = ("S1_Stair1", "S1_Stair2")


def say(good, t):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", "2", t)


def files():
    for d in ("Materials/Scene1/", "Textures/Scene1/", "Shaders/", "Models/Scene1CornerR1/", "Models/Scene1LaneLowR1/"):
        old = sorted(f for f in os.listdir(T + A + d)); assert old; bad = [f for f in old if not os.path.exists(N + A + d + f) or not filecmp.cmp(T + A + d + f, N + A + d + f, False)]; new = sorted(f for f in os.listdir(N + A + d) if f not in old)
        say(all(f.startswith("favela_scene1_") for f in bad) and all(f.startswith(("T_S1_Stair", "M_S1_Stair")) for f in new), f"{d}: {len(old)} files of the last delivery, not byte-equal {bad}, new {new}")
        c = [f for f in old if not f.startswith("favela_scene1_") and not (os.path.exists(COPY + "/Assets/Favela/" + d + f) and filecmp.cmp(T + A + d + f, COPY + "/Assets/Favela/" + d + f, False))]; say(not c, f"{d}: the same files in the Unity copy after the build, not byte-equal {c}")
        e = [f for f in os.listdir(N + A + d) if not filecmp.cmp(N + A + d + f, COPY + "/Assets/Favela/" + d + f, False)]; say(not e, f"{d}: all {len(os.listdir(N + A + d))} files of this worktree equal those in the Unity copy, different {e}")


def blend():
    get = lambda c, n, k, t="f4": (lambda v: (c.foreach_get(n, v), v)[1])(np.empty(len(c) * k, t))
    def load(p):
        bpy.ops.wm.open_mainfile(filepath=p); d = {}
        for o in bpy.data.objects:
            if o.type == "MESH": m = o.data; d[o.name] = dict(points=get(m.vertices, "co", 3), corners=get(m.loops, "vertex_index", 1, "i4"), faces=get(m.polygons, "loop_total", 1, "i4"), slots=get(m.polygons, "material_index", 1, "i4"), normals=get(m.corner_normals, "vector", 3), colours=np.concatenate([get(c.data, "color", 4) for c in m.color_attributes] or [np.zeros(0)]), uv=np.concatenate([get(u.data, "uv", 2) for u in m.uv_layers] or [np.zeros(0)]), materials=np.array([q.name for q in m.materials]), place=np.array(o.matrix_world))
        return d
    for k, s in (("corner", "S1_Stair2"), ("lane_low", "S1_Stair1")):
        a, b = (load(f"{p}/blend/active/favela_scene1_{k}_r1.blend") for p in (T, N)); assert {s, s + "_Walk", s + "_Grass"} <= set(a) and set(a) == set(b), "objects differ: " + str(set(a) ^ set(b)); diff = {n: [q for q in a[n] if not np.array_equal(a[n][q], b[n][q])] for n in a}; diff = {n: v for n, v in diff.items() if v}
        say(set(diff) == {s} and set(diff[s]) <= {"slots", "uv", "materials", "colours"}, f"{k}: {len(a)} mesh objects, {sum(len(v['points']) // 3 for v in a.values())} points; different: {diff}; {s}: {len(a[s]['points']) // 3} points, corners, faces and normals equal, {s}_Walk: {len(a[s + '_Walk']['points']) // 3} points equal in everything")


def dump():
    def load(d):
        X = np.fromfile(d + "/tris.bin", "<f4").reshape(-1, 3, 3); o = collections.defaultdict(list)
        for r in csv.reader(open(d + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE): o[r[0]].append((r[1], r[2], r[5], r[8], r[6], X[int(r[3]):int(r[3]) + int(r[4])]))
        return o
    a, b = load(D0), load(D1); short = lambda n: n.split("/")[-1]; shape = lambda p, q: len(p) == len(q) and all(x[:4] == y[:4] and x[5].shape == y[5].shape and np.array_equal(x[5], y[5]) for x, y in zip(p, q)); same = lambda p, q: shape(p, q) and all(x[4] == y[4] for x, y in zip(p, q)); diff = sorted(n for n in a if n in b and not same(a[n], b[n])); gone, new = sorted(short(n) for n in set(a) - set(b)), sorted(short(n) for n in set(b) - set(a))
    may = lambda n: n.startswith(("TERRAIN_", "S1_Patch_1")); say(set(gone) == {s + "_Shadow" for s in STAIRS} and all(may(n) for n in new), f"scene: {len(a)} object paths before, {len(b)} now; gone {gone}; new {new}"); say(all(may(short(n)) or short(n) in STAIRS for n in diff), f"changed objects: {[short(n) for n in diff]}")
    def order(o): t = o[0][5]; q = np.sort(t.copy().view([("", t.dtype)] * 3).reshape(len(t), 3), 1); return np.sort(q.view(np.float32).reshape(len(t), 9).view([("", np.float32)] * 9).ravel())      # one slot instead of two: Unity writes the same triangles in another order
    for s in STAIRS:
        for n in [n for n in a if short(n) in (s, s + "_Walk")]: say(len(a[n]) == len(b[n]) == 1 and a[n][0][:4] == b[n][0][:4] and len(a[n][0][5]) == len(b[n][0][5]) > 50 and np.array_equal(order(a[n]), order(b[n])), f"{short(n)}: {len(a[n][0][5])} triangles, all points of each, renderer and collider equal (in any order), materials {a[n][0][4]} -> {b[n][0][4]}")
    def ground(o):                                               # all corner points of the old ground outside the dent
        v = np.concatenate([q[5].reshape(-1, 3) for n in o if may(short(n)) for q in o[n] if q[0] == "1"]); k = (v[:, 0] < 20.6995) | (v[:, 0] > 21.6005) | (v[:, 1] < 15.1995) | (v[:, 1] > 15.7005); return v[k]
    p, q = ground(a), ground(b); P, Q = ({tuple(k) for k in v.round(4).tolist()} for v in (p, q)); lost, more = P - Q, Q - P
    say(len(P) > 1000 and not lost, f"ground outside x 20.7 to 21.6, y 15.2 to 15.7: {len(P)} different corner points, lost {len(lost)} {sorted(lost)[:4]}, added on the border of the cut {len(more)} {sorted(more)[:4]} (heights there: check_dent.py)")


{"files": files, "blend": blend, "dump": dump}[MODE](); print("CHK_OK" if ok else "CHK_FAIL")
