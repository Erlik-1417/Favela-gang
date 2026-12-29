# Criteria 4 (colour), 5 (files and shapes) and 6 (smoothness). blender -b --factory-startup --python check_joint.py -- maps|shapes CORNER_WORKTREE THIS_WORKTREE
import bpy, sys, os, json, filecmp, numpy as np
MODE, T, N = sys.argv[sys.argv.index("--") + 1:]; A = "/unity/FavelaURPTest/Assets/Favela/"; X = A + "Textures/Scene1/"; ok = True; sys.path.insert(0, N + "/src")
from favela_res import worn_lane as W
read = lambda p: json.load(open(p, encoding="utf8")); V = N + "/verification/"; L = W.LowerLane(read(V + "A-SCENE1-LANE-01/data/lane_low_layout.json"), read(V + "A-SCENE1-CORNER-01/data/corner_layout.json"), read(V + "A-SCENE1-MOCKUP-09/data/mockup_layout.json"), None); ENDS = ((10.75, 41.4), (10.45, 43.3)); R = (8.0, 32.4, 15.6, 48.0)
def say(good, t):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t)
def pic(p): i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color"; i.alpha_mode = "CHANNEL_PACKED"; w, h = i.size; a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); return (a.reshape(h, w, 4) * 255).round().astype("i2")      # row 0 is the south border
def allowed(x, y): e = np.minimum(*(np.hypot(x - a, y - b) for a, b in ENDS)); d = L.joint(x, y); return d, e, (d <= 1.2) | (e <= .6)
if MODE == "maps":
    for d in ("Materials/Scene1/", "Textures/Scene1/", "Shaders/", "Models/Scene1CornerR1/"):
        old = sorted(os.listdir(T + A + d)); diff = [f for f in old if not os.path.exists(N + A + d + f) or not filecmp.cmp(T + A + d + f, N + A + d + f, False)]; new = [f for f in os.listdir(N + A + d) if f not in old]; may = {"T_S1_Lane_BaseSmooth.png", "T_S1_Lane_Normal.png", "favela_scene1_corner_r1.fbx", "favela_scene1_corner_r1.json"}; say(set(diff) <= may, f"5 {d}: {len(old)} files of the corner, not byte-equal: {diff}; new here: {len(new)}")
    for f in ("BaseSmooth", "Normal"):
        a, b = pic(f"{T}{X}T_S1_Lane_{f}.png"), pic(f"{N}{X}T_S1_Lane_{f}.png"); h, w = b.shape[:2]; y, x = np.nonzero((a != b).any(2)); x, y = R[0] + (x + .5) * .005, R[1] + (y + .5) * .005; d, e, good = allowed(x, y); say(len(x) and good.all(), f"5 T_S1_Lane_{f}: {len(x) / w / h * 100:.2f} % of the pixels changed, {(~good).sum()} outside the allowed zones; farthest {d[d < e].max():.3f} m from the shared edges, {e[e <= d].max():.3f} m from the two corrected crack ends")
    low, up = pic(f"{N}{X}T_S1_LaneLow_BaseSmooth.png"), pic(f"{N}{X}T_S1_Lane_BaseSmooth.png"); say(low[..., 3].max() <= 128, f"6 smoothness of T_S1_LaneLow_BaseSmooth: highest {low[..., 3].max()} of 255, {low.shape[1]} x {low.shape[0]}")
    def square(im, x0, y0, ox, oy):                              # average of a 0.5 m square, without houses and steps
        i, j = round((x0 - ox) / .005), round((y0 - oy) / .005); q = im[j:j + 100, i:i + 100, :3]; x, y = np.meshgrid(x0 + (np.arange(q.shape[1]) + .5) * .005, y0 + (np.arange(q.shape[0]) + .5) * .005); t, p = L.up.local(x, y); m = ~((t > -.03) & (np.abs(p) < .98))
        for P in L.walls: m &= ~W.inside(x, y, P)
        return q[m].mean(0) if m.mean() > .3 else None, m.mean()
    worst = 0; rows = []
    for name, near, far in [(f"y 32.4, x {x:.2f}", (x, 31.9), (x, 32.4)) for x in np.arange(13.1, 15.11, .1)] + [(f"x 15.6, y {y:.2f}", (15.6, y), (15.1, y)) for y in np.arange(32.4, 33.81, .1)]:
        (a, ma), (b, mb) = square(low, *near, L.rect[0], L.rect[1]), square(up, *far, R[0], R[1])
        if a is None or b is None: rows.append(f"{name}: not enough open ground ({ma:.2f}, {mb:.2f})"); continue
        d = np.abs(a - b).max(); worst = max(worst, d); rows.append(f"{name}: {a.round(1)} {b.round(1)} difference {d:.1f}")
    say(worst <= 8, f"4 average colour of 0.5 m squares on both sides of the shared edges, {sum('difference' in r for r in rows)} pairs, largest difference of a channel {worst:.1f} of 255"); print("CHK     ", "\nCHK      ".join(rows))
    f = lambda im, x, y, o: im[round((y - o[1]) / .005), round((x - o[0]) / .005), :3].astype(float); a = np.array([f(low, x, 32.3975, L.rect) for x in np.arange(13.15, 15.55, .005)]); b = np.array([f(up, x, 32.4025, R) for x in np.arange(13.15, 15.55, .005)]); c = np.array([f(low, x, 32.3925, L.rect) for x in np.arange(13.15, 15.55, .005)]); say(None, f"4 neighbouring pixels across y = 32.4 differ by {np.abs(a - b).mean():.2f} on average, two neighbouring rows inside the new map by {np.abs(a - c).mean():.2f}")
    s = {f: os.path.getsize(N + X + f) for f in os.listdir(N + X) if f.endswith((".png", ".jpg"))}; n = sum(v for f, v in s.items() if "LaneLow" in f); say(n <= 10e6 and sum(s.values()) <= 26e6, f"8 new images {n:,} bytes, all of Textures/Scene1 {sum(s.values()):,} bytes"); r = read(N + "/blend/active/favela_scene1_lane_low_r1.report.json")["triangles"]; say(r["five_houses"] <= 60000 and r["visible_lane"] <= 45000, f"8 five houses {r['five_houses']:,} triangles, visible lane {r['visible_lane']:,}, crack strips {r['cracks']:,}")
else:
    def get(c, n, k, t="f4"): v = np.empty(len(c) * k, t); c.foreach_get(n, v); return v
    def load(p):
        bpy.ops.wm.open_mainfile(filepath=p + "/blend/active/favela_scene1_corner_r1.blend"); d = {}
        for o in bpy.data.objects:
            if o.type == "MESH": m = o.data; d[o.name] = dict(co=get(m.vertices, "co", 3).reshape(-1, 3), idx=get(m.loops, "vertex_index", 1, "i4"), tot=get(m.polygons, "loop_total", 1, "i4"), mi=get(m.polygons, "material_index", 1, "i4"), nor=get(m.corner_normals, "vector", 3), uv=np.concatenate([get(u.data, "uv", 2) for u in m.uv_layers] or [np.zeros(0)]), mats=np.array([q.name for q in m.materials]), mw=np.array(o.matrix_world))
        return d
    a, b = load(T), load(N); assert set(a) == set(b); bad = sorted(n for n in a if any(not np.array_equal(a[n][k], b[n][k]) for k in a[n])); say(set(bad) <= {"S1_Lane", "S1_Lane_Walk"}, f"5 {len(a)} mesh objects of the corner, same names; different: {bad}")
    def uvs(p, q): u, v = (np.zeros((len(r['co']), 2), 'f4') for r in (p, q)); u[p['idx']] = p['uv'].reshape(-1, 2); v[q['idx']] = q['uv'].reshape(-1, 2); return bool(np.abs(u - v).max() < 1e-6)
    for n in bad:
        p, q = a[n], b[n]
        if p["co"].shape != q["co"].shape or not np.array_equal(p["tot"], q["tot"]): say(False, f"5 {n}: number of points or faces differs"); continue
        e = q["co"] - p["co"]; m = np.abs(e).max(1) > 1e-6; d, c, good = allowed(p["co"][m, 0], p["co"][m, 1]); turned = np.unique(p["idx"][np.abs(p["nor"] - q["nor"]).reshape(-1, 3).max(1) > .002]); d2, c2, good2 = allowed(p["co"][turned, 0], p["co"][turned, 1])
        say(good.all() and np.abs(e[:, :2]).max() < 1e-4, f"5 {n}: {m.sum()} of {len(m)} points moved, height {e[:, 2].min() * 100:+.2f} to {e[:, 2].max() * 100:+.2f} cm, farthest {d[d < c].max(initial=0):.3f} m from the shared edges, {c[c <= d].max(initial=0):.3f} m from the crack ends, {(~good).sum()} outside the zones; {np.any(p['idx'] != q['idx']) and 'some squares are split along the other diagonal; ' or ''}{len(turned)} points with a turned normal, {(~good2).sum()} of them outside; map coordinates and materials equal: {all(np.array_equal(p[k], q[k]) for k in ('mi', 'mats', 'mw')) and uvs(p, q)}")
print("CHK_OK" if ok else "CHK_FAIL")
