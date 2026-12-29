# A-SCENE1-LANE-05: what changed between two sets of generator outputs. blender -b --factory-startup --python-exit-code 1 --python compare_outputs.py -- images OLD_TEXTURES NEW_TEXTURES | meshes OLD.blend NEW.blend
# images: every T_S1_* file: same bytes, same pixels, or the share and place (world metres for lane maps) of the changed pixels. meshes: every object by name: vertices, faces, materials, uv, colours, custom normals.
import bpy, sys, os, hashlib, numpy as np
from concurrent.futures import ThreadPoolExecutor
A = sys.argv[sys.argv.index("--") + 1:]
if A[0] == "images":
    R = {"T_S1_Lane_": (8.0, 32.4), "T_S1_Wedge_": (5.2, 37.2), "T_S1_LaneLow_": (13.0, 15.4), "T_S1_LaneUp_A_": (7.86, 47.31), "T_S1_LaneUp_B_": (19.66, 45.86), "T_S1_LaneUp_C_": (22.16, 39.41), "T_S1_LaneUp_D_": (16.96, 36.56), "T_S1_LaneUp_E_": (24.16, 36.86)}; sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    def px(p):
        i = bpy.data.images.load(p, check_existing=False); i.colorspace_settings.name = "Non-Color"; w, h = i.size; a = np.empty(w * h * i.channels, "f4"); i.pixels.foreach_get(a); a = a.reshape(h, w, i.channels); bpy.data.images.remove(i); return a
    for f in sorted({f for d in A[1:3] for f in os.listdir(d) if f.startswith("T_S1_") and not f.endswith(".meta")}):
        a, b = (os.path.join(d, f) for d in A[1:3])
        if not os.path.exists(a) or not os.path.exists(b): print("CMP", f, "only in", "new" if os.path.exists(b) else "old"); continue
        if sha(a) == sha(b): print("CMP", f, "same bytes"); continue
        p, q = px(a), px(b); o = next((v for k, v in R.items() if f.startswith(k) and "Height" not in f), None)
        if p.shape != q.shape: print("CMP", f, "size", p.shape, "->", q.shape, end=" "); q = q[-p.shape[0]:] if p.shape[1] == q.shape[1] and q.shape[0] > p.shape[0] else None
        if q is None: print(); continue
        d = np.abs(p - q).max(2) > .5 / 255; j, i = np.where(d); y0 = 36.86 if "LaneUp_D" in f else (o or (0, 0))[1]
        print("CMP", f, f"changed {d.mean() * 100:.3f} %, largest {np.abs(p - q).max():.3f}", "" if not len(j) else f"x {o[0] + i.min() * .005:.2f} to {o[0] + i.max() * .005:.2f}, y {y0 + j.min() * .005:.2f} to {y0 + j.max() * .005:.2f}" if o else f"pixels x {i.min()} to {i.max()}, y {j.min()} to {j.max()}")
else:
    S = []
    for p in A[1:3]:
        bpy.ops.wm.open_mainfile(filepath=p); out = {}
        for o in bpy.data.objects:
            if o.type != "MESH": continue
            m = o.data; v = np.empty(len(m.vertices) * 3, "f4"); m.vertices.foreach_get("co", v); l = np.empty(len(m.loops), "i4"); m.loops.foreach_get("vertex_index", l); k = np.empty(len(m.polygons), "i4"); m.polygons.foreach_get("material_index", k); u = np.empty(len(m.loops) * 2, "f4"); m.uv_layers[0].data.foreach_get("uv", u); n = np.empty(len(m.loops) * 3, "f4"); m.corner_normals.foreach_get("vector", n); c = np.zeros(1, "f4")
            if m.color_attributes: c = np.empty(len(m.loops) * 4, "f4"); m.color_attributes[0].data.foreach_get("color", c)
            out[o.name] = dict(points=v, corners=l, material=k, uv=u, normals=n, colours=c, names=np.array([q.name for q in m.materials]))
        S.append(out)
    a, b = S; same = []
    for n in sorted(set(a) | set(b)):
        if n not in a or n not in b: print("CMP", n, "only in", "new" if n in b else "old"); continue
        d = [k for k in a[n] if a[n][k].shape != b[n][k].shape or not np.array_equal(a[n][k], b[n][k])]
        if not d: same.append(n); continue
        p, q = a[n]["points"].reshape(-1, 3), b[n]["points"].reshape(-1, 3); t = ""
        if p.shape == q.shape: e = np.abs(p - q).max(1) > 1e-6; t = f"{e.sum()} points moved, up to {np.abs(p - q).max():.4f} m" + (f", x {q[e][:, 0].min():.2f} to {q[e][:, 0].max():.2f}, y {q[e][:, 1].min():.2f} to {q[e][:, 1].max():.2f}, z {q[e][:, 2].min():.2f} to {q[e][:, 2].max():.2f}" if e.any() else "")
        else:
            r = lambda w: {tuple(x) for x in np.round(w, 5).tolist()}; g, h = np.array(sorted(r(p) - r(q)) or [[0, 0, 0]]), np.array(sorted(r(q) - r(p)) or [[0, 0, 0]]); t = f"{len(p)} -> {len(q)} points; {len(g)} gone within {g.min(0).round(2).tolist()} {g.max(0).round(2).tolist()}, {len(h)} new within {h.min(0).round(2).tolist()} {h.max(0).round(2).tolist()}"
        print("CMP", n, "differs in", ", ".join(d), "|", t)
    print("CMP", len(same), "objects equal:", " ".join(same))
