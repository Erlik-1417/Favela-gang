"""A-STAGEA-B3-01: read-only footprint fit for the 5 kiosks on R6 (Blender 5.3, background, never saves).
For candidate (shift_x, shift_y, W, D) per kiosk: 2D clearance of the footprint (+0.02 plinth) to every non-terrain mesh part within the
kiosk z band, to the 39-check route polyline, to the street carriageways (signed), and to named protected objects.

    blender -b --factory-startup --python-exit-code 1 --python fit_kiosks_5c.py -- --out verification/A-STAGEA-B3-01/data/fit_kiosks_5c.json
"""
import json, sys
from pathlib import Path
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402
L = SL.install(REPO)
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(argv[argv.index("--out") + 1]).resolve()
PLAN = json.loads((REPO / "plans" / "stageA_plot_plan_r2.json").read_text(encoding="utf-8"))
P = {p["id"]: p for p in PLAN["plots"] if p["id"] in ("A01", "A02", "A03", "A04", "A05")}
ROUTE = [(25.45, 19.2), (27.6, 16.3), (28.5, 16.3), (23.4, 16.3), (22.6, 16.3), (21.45, 16.0), (21.45, 13.5), (21.5, 10.6),
         (34.0, 10.4), (39.5, 10.6), (42.9, 10.6), (42.9, 12.15), (42.9, 13.4), (41.6, 13.9), (42.9, 12.4), (42.9, 10.5),
         (47.2, 10.9), (48.5, 11.0), (53.6, 12.6), (53.9, 16.0), (53.9, 18.2), (52.0, 18.2), (49.6, 18.2), (48.0, 18.2)]
RSEG = np.array([(a[0], a[1], b[0], b[1]) for a, b in zip(ROUTE[:-1], ROUTE[1:])])

bpy.ops.wm.open_mainfile(filepath=str(REPO / "blend" / "active" / "favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend"))
dg = bpy.context.evaluated_depsgraph_get()
OBJ = {}
for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVE") or o.name.startswith(("FX_", "FIG_", "TERRAIN_")):
        continue
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    V = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices]) if len(me.vertices) else np.zeros((0, 3))
    E = np.array([tuple(e.vertices) for e in me.edges]) if len(me.edges) else np.zeros((0, 2), int)
    ev.to_mesh_clear()
    if len(V) and len(E):
        OBJ[o.name] = (V, E)


def pt_seg(Pt, S):
    a, b = S[None, :, :2], S[None, :, 2:]
    ab = b - a
    t = np.clip(((Pt[:, None, :] - a) * ab).sum(2) / np.maximum((ab ** 2).sum(2), 1e-12), 0, 1)
    return np.linalg.norm(Pt[:, None, :] - (a + t[..., None] * ab), axis=2)


def cross(S1, S2):
    def orient(p, q, r):
        return (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0])
    p1, p2 = S1[:, None, :2], S1[:, None, 2:]
    q1, q2 = S2[None, :, :2], S2[None, :, 2:]
    return ((orient(p1, p2, q1) * orient(p1, p2, q2)) < 0) & ((orient(q1, q2, p1) * orient(q1, q2, p2)) < 0)


def inside(pts, poly):
    x, y = pts[:, 0], pts[:, 1]
    c = np.zeros(len(pts), bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        m = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1)
        c ^= m
    return c


def clear2d(poly, S):
    if not len(S):
        return 99.0
    PS = np.array([(poly[i][0], poly[i][1], poly[(i + 1) % 4][0], poly[(i + 1) % 4][1]) for i in range(4)])
    if cross(PS, S).any() or inside(S[:, :2], poly).any():
        return 0.0
    return float(min(pt_seg(PS[:, :2], S).min(), pt_seg(S[:, :2], PS).min(), pt_seg(S[:, 2:], PS).min()))


SEG = []
for st in L.STREETS:
    pts = np.array(st.pts)
    hw = np.array([st.hw(c) for c in st.cum[:-1]])
    SEG.append((st.id, pts[:-1], pts[1:], hw))


def street_sd(poly):
    best, who = 99.0, None
    xy = []
    for i in range(4):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % 4])
        for t in np.linspace(0, 1, 21):
            xy.append(a + (b - a) * t)
    xy = np.array(xy)
    for sid, a, b, hw in SEG:
        ab = b - a
        L2 = np.maximum((ab ** 2).sum(1), 1e-12)
        t = np.clip(((xy[:, None, :] - a[None]) * ab[None]).sum(2) / L2[None], 0, 1)
        d = (np.linalg.norm(xy[:, None, :] - (a[None] + t[..., None] * ab[None]), axis=2) - hw[None]).min()
        if d < best:
            best, who = float(d), sid
    return round(best, 3), who


def frame(p, sx, sy, Wd, Dd, pad=0.02):
    o, X, Y = p["origin"], p["x_axis"], p["y_axis"]
    w = lambda lx, ly: (o[0] + lx * X[0] + ly * Y[0], o[1] + lx * X[1] + ly * Y[1])  # noqa: E731
    return [w(sx - pad, sy - pad), w(sx + Wd + pad, sy - pad), w(sx + Wd + pad, sy + Dd + pad), w(sx - pad, sy + Dd + pad)]


ZB = {}
CAND = dict(
    A01=dict(sx=[-0.3, -0.15, 0.0], sy=[0.0, 0.1, 0.2], W=[3.0], D=[3.4, 3.2, 3.0]),
    A02=dict(sx=[-0.4, -0.3, -0.2, 0.0, 0.2, 0.3, 0.4], sy=[0.0, 0.1, 0.2], W=[3.6, 3.4, 3.2], D=[3.4, 3.2, 3.0]),
    A03=dict(sx=[-0.2, 0.0, 0.2], sy=[0.0, 0.1], W=[4.2, 4.0, 3.8], D=[4.2, 4.0, 3.8]),
    A04=dict(sx=[-0.2, -0.3, -0.4, -0.5, 0.0], sy=[0.0, 0.1], W=[3.6, 3.4, 3.2], D=[3.4, 3.2, 3.0]),
    A05=dict(sx=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0], sy=[0.4, 0.5, 0.6, 0.7, 0.8, 0.9], W=[3.0, 2.8], D=[3.0, 2.8]),
)
RES = {}
for pid, p in P.items():
    ffl = p["ffl_m"]
    zlo, zhi = ffl - 1.2, ffl + 4.2
    near = {}
    cx, cy = p["centre"]
    for n, (V, E) in OBJ.items():
        if np.hypot(V[:, 0] - cx, V[:, 1] - cy).min() > 9.0:
            continue
        zz = V[E][:, :, 2]
        keep = (zz.max(1) >= zlo) & (zz.min(1) <= zhi)
        S = np.concatenate([V[E[keep, 0], :2], V[E[keep, 1], :2]], 1) if keep.any() else np.zeros((0, 4))
        if len(S):
            near[n] = S
    rows = []
    c = CAND[pid]
    for sx in c["sx"]:
        for sy in c["sy"]:
            for Wd in c["W"]:
                for Dd in c["D"]:
                    poly = frame(p, sx, sy, Wd, Dd)
                    cl = {n: clear2d(poly, S) for n, S in near.items()}
                    worst = sorted(cl.items(), key=lambda kv: kv[1])[:5]
                    rows.append(dict(sx=sx, sy=sy, W=Wd, D=Dd, route=round(clear2d(poly, RSEG), 3), street=street_sd(poly),
                                     worst=[(k, round(v, 3)) for k, v in worst]))
    RES[pid] = rows
SL.check(REPO)
OUT.write_text(json.dumps(RES, indent=1), encoding="utf-8")
for pid, rows in RES.items():
    print("==", pid)
    for r in rows:
        print(" ", r["sx"], r["sy"], r["W"], r["D"], "route", r["route"], "street", r["street"], r["worst"][:3])
