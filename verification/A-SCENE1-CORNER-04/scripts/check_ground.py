# Criteria 1, 2 and 4 (files only). blender -b --factory-startup --python check_ground.py -- maps|shapes THIRD_WORKTREE NOW_WORKTREE
# maps: smoothness and changed pixels of the lane and wedge images. shapes: every mesh object of the two blends.
import bpy, sys, os, json, numpy as np
MODE, T, N = sys.argv[sys.argv.index("--") + 1:]; X = "/unity/FavelaURPTest/Assets/Favela/Textures/Scene1/"; ok = True
PUDDLES = ((10.25, 38.5, .62, .30, .25), (10.75, 41.15, .30, .80, .1), (10.15, 43.5, .40, .55, .2), (9.95, 46.2, .5, .4, .1))      # of the third delivery: centre, half axes, turn. The old recipe lets the wet ring reach (.42 + .175 + .625) of a half axis outside, at most 0.98 m
def say(good, t):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t)
def pic(p): i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color"; i.alpha_mode = "CHANNEL_PACKED"; w, h = i.size; a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); return (a.reshape(h, w, 4) * 255).round().astype("i2")      # row 0 is the south border
def out(x, y):                                                   # metres outside the nearest puddle ellipse, and which one
    d = []
    for cx, cy, rx, ry, an in PUDDLES:
        c, s = np.cos(an), np.sin(an); u, v = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c; r = np.hypot(u / rx, v / ry); d.append(np.hypot(u, v) * (1 - 1 / np.maximum(r, 1e-6)))
    return np.maximum(np.min(d, 0), 0), np.argmin(d, 0) + 1
if MODE == "maps":
    J = json.load(open(N + "/unity/FavelaURPTest/Assets/Favela/Models/Scene1CornerR1/favela_scene1_corner_r1.json"))
    for name, R in (("Lane", J["lane_uv_rect"]), ("Wedge", J["wedge_uv_rect"])):
        a, b = pic(f"{T}{X}T_S1_{name}_BaseSmooth.png"), pic(f"{N}{X}T_S1_{name}_BaseSmooth.png"); h, w = b.shape[:2]; say(b[..., 3].max() <= 128, f"1 smoothness of T_S1_{name}_BaseSmooth: highest {b[..., 3].max()} (third delivery {a[..., 3].max()}), {w} x {h}")
        m = (a != b).any(2); y, x = np.nonzero(m)
        if not len(x): say(True, f"2 {name}: no pixel changed"); continue
        d, k = out(R[0] + (x + .5) / w * (R[2] - R[0]), R[1] + (y + .5) / h * (R[3] - R[1])); say(m.mean() <= .06 and d.max() < 1.0, f"2 {name}: {m.mean() * 100:.2f} % of the pixels changed; farthest {d.max():.2f} m outside a puddle outline, 99 % within {np.quantile(d, .99):.2f} m; pixels per puddle {np.bincount(k, minlength=5)[1:].tolist()}")
        a, b = pic(f"{T}{X}T_S1_{name}_Normal.png"), pic(f"{N}{X}T_S1_{name}_Normal.png"); m = (a != b).any(2); y, x = np.nonzero(m); d, k = out(R[0] + (x + .5) / w * (R[2] - R[0]), R[1] + (y + .5) / h * (R[3] - R[1])); say(None, f"  {name} normal map: {m.mean() * 100:.2f} % changed, farthest {d.max() if len(d) else 0:.2f} m outside a puddle outline")
    s = sum(os.path.getsize(N + X + f) for f in os.listdir(N + X) if f.endswith((".png", ".jpg"))); say(s <= 16e6, f"7 image files together {s:,} bytes; T_S1_Lane_DetailMask present: {os.path.exists(N + X + 'T_S1_Lane_DetailMask.png')}")
else:
    def get(c, n, k, t="f4"): v = np.empty(len(c) * k, t); c.foreach_get(n, v); return v
    def load(p):
        bpy.ops.wm.open_mainfile(filepath=p + "/blend/active/favela_scene1_corner_r1.blend"); d = {}
        for o in bpy.data.objects:
            if o.type == "MESH": m = o.data; d[o.name] = dict(co=get(m.vertices, "co", 3).reshape(-1, 3), idx=get(m.loops, "vertex_index", 1, "i4"), tot=get(m.polygons, "loop_total", 1, "i4"), mi=get(m.polygons, "material_index", 1, "i4"), nor=get(m.corner_normals, "vector", 3), uv=np.concatenate([get(u.data, "uv", 2) for u in m.uv_layers] or [np.zeros(0)]), mats=np.array([q.name for q in m.materials]), mw=np.array(o.matrix_world))
        return d
    a, b = load(T), load(N); assert set(a) == set(b); bad = sorted(n for n in a if any(not np.array_equal(a[n][k], b[n][k]) for k in a[n])); may = {"S1_Lane", "S1_Lane_Walk", "S1_Lane_Weeds", "S1_Wedge"}; say(set(bad) <= may, f"4 {len(a)} mesh objects, same names; different: {bad}")
    for n in bad:
        p, q = a[n], b[n]; parts = [k for k in p if not np.array_equal(p[k], q[k])]
        if p["co"].shape != q["co"].shape: say(False, f"4 {n}: number of vertices differs"); continue
        e = q["co"] - p["co"]; m = np.abs(e).max(1) > 1e-6; d, _ = out(p["co"][m, 0], p["co"][m, 1]); big = np.abs(e[:, 2]) > .001; db, _ = out(p["co"][big, 0], p["co"][big, 1]); side = np.abs(e[:, :2]).max()
        say(np.abs(e[:, 2]).max() <= .03 and side < 1e-4 and d.max(initial=0) < 1, f"4 {n}: differs in {parts}; {m.sum()} of {len(m)} vertices moved, height {e[:, 2].min() * 100:+.2f} to {e[:, 2].max() * 100:+.2f} cm, sideways {side * 1000:.3f} mm; farthest moved vertex {d.max(initial=0):.2f} m outside a puddle outline (more than 1 mm: {db.max(initial=0):.2f} m)")
print("CHK_OK" if ok else "CHK_FAIL")
