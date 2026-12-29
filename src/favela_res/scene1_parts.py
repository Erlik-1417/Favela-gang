"""Shared pieces of the Scene 1 generators from A-SCENE1-LOT-01 on (lot and market). Taken from build_scene1_lane_up_r1.py, which keeps its own copies and does not change.

    ragged_layer(...)   a thin coat of plaster with a torn edge: flat paint in front, a rim of grey undercoat one step lower, closed sides
    doorstep(...)       one worn, chipped concrete block in front of a door, and its plain collider
    soft_box(...)       box with rounded, slightly irregular edges: old bricks, packets
    export(...)         .blend, FBX + JSON pair and report, with the settings every Scene 1 model has used

Frame: Blender metres, +X east, +Y north, +Z up. Everything is deterministic.
"""
import json
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

from . import polyhouse as H
from . import worn_lane as W


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def turned(P, build):
    """Lets build work with x and y exchanged, so that the waves of a sheet run down a roof that slopes along y."""
    Q = H.Part("turned"); build(Q); k = len(P.v); P.v += [(y, x, z) for x, y, z in Q.v]; P.f += [tuple(i + k for i in f[::-1]) for f in Q.f]; P.m += Q.m; P.smooth += Q.smooth


def swap(P):
    return [(y, x) for x, y in P][::-1]


def posts(S, poly, z0, z1, w=.2, skip=()):
    """Concrete columns in the corners of a polygon."""
    n = len(poly); C = [np.array(p, float) for p in poly]
    for i in range(n):
        if i not in skip:
            a, b, c = C[i - 1], C[i], C[(i + 1) % n]; u, v = (a - b) / np.linalg.norm(a - b) * w, (c - b) / np.linalg.norm(c - b) * w; H.prism(S, "Concrete", [b, b + v, b + u + v, b + u], z0, z1, top=False, bottom=False)


def washing_line(D, p, q, z, seed):
    """washing_line of polyhouse; both sides of a cloth split along the same diagonal, so that they never cross."""
    T = H.Part("line"); H.washing_line(T, p, q, z, seed, hem=True); front = False
    for f, m, s in zip(T.f, T.m, T.smooth):
        v = [T.v[i] for i in f]
        if not m.startswith("Cloth_") or not s:
            D.face(m, v, s); continue
        front = not front
        for t in ((0, 1, 2), (0, 2, 3)) if front else ((0, 1, 3), (1, 2, 3)):
            D.face(m, [v[i] for i in t], s)


def underlay(Q, poly, height):
    """Closed board 7 cm under a sheet roof, inside the walls. Never seen: the thin sheet alone lets stripes of sun through in the shadow map."""
    t = [np.array((x, y, height(x, y) - .07)) for x, y in H.offset(poly, -.05)]; d = np.array([0, 0, .05]); Q.face("Concrete", t); Q.face("Concrete", [p - d for p in t][::-1])
    for p, q in zip(t, t[1:] + t[:1]):
        Q.face("Concrete", [p, p - d, q - d, q])


def shed_roof(R, Wa, P, over, look, height, z0, along="y"):
    """Sheet roof with the wall strips up to its waves. height: of one number, y (or x); over: how far the sheet stands out."""
    sheet = [tuple(p) for p in H.offset(P, over)]
    if along == "x":
        h = lambda x, y: height(x); H.sheet_roof(R, sheet, h); underlay(R, P, h); [H.gable(Wa, look, f, z0, h) for f in H.ring(P)]; return
    h = lambda y, x: height(y); turned(R, lambda Q: H.sheet_roof(Q, swap(sheet), h)); turned(R, lambda Q: underlay(Q, swap(P), h)); turned(Wa, lambda Q: [H.gable(Q, look, f, z0, h) for f in H.ring(swap(P))])


def pole(D, x, y, z0, z1, r=.025, mat="Metal_Dark", n=8):
    """Upright steel tube with a lid."""
    H.lathe(D, mat, x, y, [(r, z0), (r, z1), (r, z1), (.0005, z1)], n)


# ================================================================================================ torn edges
def outline(g, X, Y, level):
    """Closed lines g = level on a grid, inside on the left; points in the units of X and Y, thinned out to 1.5 mm."""
    ny, nx = g.shape; nxt = {}; cut = lambda p, q: tuple(np.round((lambda t: (X[p[1]] + (X[q[1]] - X[p[1]]) * t, Y[p[0]] + (Y[q[0]] - Y[p[0]]) * t))((level - g[p]) / (g[q] - g[p])), 7)); up = g > level
    mixed = (up[:-1, :-1].astype(int) + up[1:, :-1] + up[:-1, 1:] + up[1:, 1:]) % 4 != 0
    for j, i in zip(*(v.tolist() for v in np.where(mixed))):
        for t in (((j, i), (j, i + 1), (j + 1, i + 1)), ((j, i), (j + 1, i + 1), (j + 1, i))):
            s = [bool(up[p]) for p in t]
            if 0 < sum(s) < 3:
                a, b = [cut(*(sorted((t[k], t[(k + 1) % 3])))) for k in range(3) if s[k] and not s[(k + 1) % 3]][0], [cut(*(sorted((t[k], t[(k + 1) % 3])))) for k in range(3) if not s[k] and s[(k + 1) % 3]][0]; nxt[a] = b
    loops = []
    while nxt:
        p, q = nxt.popitem(); L = [p]
        while q != p and q in nxt:
            L.append(q); q = nxt.pop(q)
        L = np.array(L)
        if len(L) < 6:
            continue

        def thin(a, b):                                           # Douglas-Peucker
            if b - a < 2:
                return [a]
            e = L[b % len(L)] - L[a]; d = L[a + 1:b] - L[a]; r = np.abs(e[0] * d[:, 1] - e[1] * d[:, 0]) / max(np.hypot(*e), 1e-9) if np.hypot(*e) > 1e-6 else np.hypot(*d.T); k = int(r.argmax()); return [a] if r[k] < .0015 else thin(a, a + 1 + k) + thin(a + 1 + k, b)
        half = int(np.hypot(*(L - L[0]).T).argmax()); L = L[thin(0, half) + thin(half, len(L))]
        if len(L) > 3 and abs(area(L)) > 1.2e-4:
            loops.append(L)
    return loops


def area(L):
    return sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(L, np.roll(L, -1, 0))) / 2


def fill(P, mat, loops, wall, n):
    """Flat faces between outer lines and holes, one island at a time. wall: (u, z) -> point; n: the way the faces must look."""
    hit = lambda p, O: bool(W.inside(np.array([p[0]]), np.array([p[1]]), O)[0]); outer = [L for L in loops if area(L) > 0]; holes = [L for L in loops if area(L) < 0]
    for O in outer:
        mine = [h for h in holes if hit(h[0], O) and not any(o is not O and abs(area(o)) < abs(area(O)) and hit(h[0], o) for o in outer)]; pts = np.concatenate([O, *mine])
        for t in tessellate_polygon([[Vector((*p, 0)) for p in L] for L in [O, *mine]]):
            q = [pts[i] for i in t]; a = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])
            if abs(a) < 1e-9:
                continue
            q = [wall(p) for p in q]; P.face(mat, q if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 else q[::-1])


def ragged_layer(P, f, U, Z, g, rim, coat, under, front, step, straight=()):
    """A coat of plaster on the wall frame f with a torn outline. U, Z: grid lines along the wall and up. g: field, the coat lies where g > rim, the undercoat where g > 0.
    front, step: metres the coat and the undercoat stand in front of the wall. straight: sides of the grid ('s0', 's1', 'z0', 'z1') where the coat goes on around a corner or behind something; its side there has the colour of the coat."""
    e = 1e-5; Ue, Ze = np.concatenate([[U[0] - e], U, [U[-1] + e]]), np.concatenate([[Z[0] - e], Z, [Z[-1] + e]]); pad = lambda a: np.pad(a, 1, constant_values=-.05); A, B = outline(pad(g), Ue, Ze, 0.0), outline(pad(g - rim), Ue, Ze, 0.0)
    fill(P, coat, B, lambda p: f.at(p[0], front, p[1]), f.n); fill(P, under, A + [L[::-1] for L in B], lambda p: f.at(p[0], step, p[1]), f.n); lim = dict(s0=(0, U[0]), s1=(0, U[-1]), z0=(1, Z[0]), z1=(1, Z[-1]))
    for L, hi, lo, mat in [(L, front, step, coat) for L in B] + [(L, step, 0.0, under) for L in A]:
        for p, q in zip(L, np.roll(L, -1, 0)):
            on = [k for k, (ax, v) in lim.items() if abs(p[ax] - v) < 1e-4 and abs(q[ax] - v) < 1e-4]; m = coat if on and on[0] in straight else under
            P.face(m, [f.at(p[0], lo, p[1]), f.at(q[0], lo, q[1]), f.at(q[0], hi, q[1]), f.at(p[0], hi, p[1])])


def wrapped_edge(P, corner, along, out, z0, z1, wide, seed, coat, under, front=.009, step=.005):
    """The front paint of a house that wraps around its corner and breaks off unevenly (A-SCENE1-LOT-01, approved_paint_edge.jpg). corner: the corner of the wall; along, out: directions on the side wall and away from it; wide: [(z, metres)], the drawn width of the paint."""
    a = np.array(along, float); a /= np.linalg.norm(a); o = np.array(out, float); f = H.Frame(corner, np.array(corner) + a); n = W.noise
    if f.n[:2] @ o < 0:                                           # the frame looks into the house: measure from the other end
        f = H.Frame(np.array(corner) + a, corner); at = f.at; f.at = lambda s, d, z: at(f.L - s, d, z); f.back = True
    U, Z = np.arange(0, .78, .006), np.linspace(z0, z1, int(round((z1 - z0) / .006)) + 1); u, z = np.meshgrid(U, Z); w = np.interp(z, *zip(*wide)); q = seed
    w = w + .11 * (W.fbm(z * 0 + 3, z, .30, q, 3) - .5) * 2 + .055 * (n(u + 7, z, .11, q + 5) - .5) * 2 + .034 * (n(u + 7, z, .045, q + 6) - .5) * 2 + .015 * (n(u + 7, z, .018, q + 7) - .5) * 2; w = np.maximum(w, .014 + .075 * n(u * 0 + 9, z, .075, q + 11) + .020 * n(u * 0 + 9, z, .021, q + 12)); g = w - u; hole = (n(u + 3, z, .13, q + 8) - .80) * .35; g = np.where(u > .04, np.minimum(g, np.where(hole > 0, -hole, 1)), g)
    rim = .006 + .036 * W.smooth(.45, .78, n(u + 3, z, .10, q + 9)); mark = len(P.f); ragged_layer(P, f, U, Z, g, rim, coat, under, front, step, straight=("s0", "z0", "z1"))
    if getattr(f, "back", False):                                 # the mirrored frame turns the narrow sides inside out
        for k in range(mark, len(P.f)):
            v = [np.array(P.v[i]) for i in P.f[k]]; m = np.cross(v[1] - v[0], v[2] - v[0]); P.f[k] = P.f[k] if abs(m @ f.n) > .5 * np.linalg.norm(m) else P.f[k][::-1]


# ================================================================================================ blocks
def doorstep(P, C, f, s0, s1, deep, top, foot, seed, mat="Step", even=False):
    """One worn concrete block in front of a door, its foot in the ground, chipped along the edges. f: frame of the wall; C: part that gets the plain collider. even: the worn front edge moves the rows behind it as well, so that nothing folds."""
    n = W.noise; X = np.linspace(s0, s1, max(20, int((s1 - s0) / .02)) + 1); Y = np.concatenate([np.linspace(deep, deep - .06, 6), np.linspace(deep - .08, 0, 11)]); s, d = np.meshgrid(X, Y); w = seed * 3.1
    e = np.minimum(deep - d, np.minimum(s - s0, s1 - s)); soft = n(s + w, d, .14, 1501); chip = W.smooth(.60, .80, n(s + w, d, .085, 1502)) * W.smooth(.45, .62, n(s + w, d, .23, 1503)); wear = .007 * np.exp(-((s - (s0 + s1) / 2) / .24) ** 2) * np.clip(1 - (deep - d) / .26, 0, 1)
    z = top - (.006 + .010 * soft) * np.clip(1 - e / .022, 0, 1) ** 1.6 - .026 * chip * np.clip(1 - e / .045, 0, 1) ** 1.2 - wear + .0022 * (n(s + w, d, .06, 1504) - .5) - .0012 * n(s + w, d, .021, 1505); z = np.minimum(z, top)
    ds = .005 * (n(s + w, d, .11, 1506) - .5) * (e < .03); dd = (.009 * (n(s + w, d, .13, 1507) - .5) - .012 * chip) * (np.clip((d - deep + .16) / .16, 0, 1) if even else d > deep - .03); T = np.array([[f.at(s[j, i] + ds[j, i], d[j, i] + dd[j, i], z[j, i]) for i in range(len(X))] for j in range(len(Y))]); ny, nx = s.shape
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, c, q = T[j, i], T[j, i + 1], T[j + 1, i + 1], T[j + 1, i]
            for t in ((a, b, c), (a, c, q)) if abs(a[2] - c[2]) <= abs(b[2] - q[2]) else ((a, b, q), (b, c, q)):
                P.face(mat, t if np.cross(t[1] - t[0], t[2] - t[0])[2] > 0 else t[::-1], True)
    ring = [T[j, 0] for j in range(ny - 1, 0, -1)] + [T[0, i] for i in range(nx)] + [T[j, nx - 1] for j in range(1, ny)]; out = [-f.a] * (ny - 1) + [f.n] * nx + [f.a] * (ny - 1); rows = []
    for k, h in enumerate((0, .012, .035, None)):
        rows.append([p + o * (.006 * float(n(np.array(p[0] + p[1]), np.array(k * 1.0), .09, 1509)) if k else 0) - np.array([0, 0, p[2] - foot if h is None else h]) for p, o in zip(ring, out)])
    turn = None
    for a, b in zip(rows, rows[1:]):
        for i in range(len(ring) - 1):
            for t in ((a[i], b[i], b[i + 1]), (a[i], b[i + 1], a[i + 1])):
                m = np.cross(t[1] - t[0], t[2] - t[0]); P.face(mat, t if m @ (out[i] + out[i + 1]) >= 0 else t[::-1], True)
    H.box(C, "Collider", f, s0, s1, 0, deep, foot, top, skip=("z0", "n0"))


def soft_box(size, cut, seed=0, wob=0.0, chips=0.0, div=(3, 2, 2)):
    """Box around the origin with rounded edges as (points, faces, smooth normals not included). size: three lengths; cut: radius of the edges; wob: metres of slow unevenness; chips: metres that broke off corners and edges."""
    half = np.array(size) / 2; ax = [np.unique(np.round(np.concatenate([[-h, -h + cut * .4, -h + cut], np.linspace(-h + cut, h - cut, d + 1), [h - cut, h - cut * .4, h]]), 6)) for h, d in zip(half, div)]; pts, faces, idx = [], [], {}

    def at(i, j, k):
        if (i, j, k) not in idx:
            p = np.array([ax[0][i], ax[1][j], ax[2][k]]); c = np.clip(p, -half + cut, half - cut); d = p - c; r = np.linalg.norm(d); p = c + d / r * cut if r > cut else p
            if wob:
                q = p + seed * 1.7; p = p + wob * (np.array([float(W.noise(np.array(q[1] + 5 * q[2]), np.array(q[0] + a), .05, 2200 + a)) for a in range(3)]) - .5) * 2
            if chips:
                e = np.sort(half - np.abs(np.clip(p, -half, half))); edge = max(0, 1 - e[1] / .018); s = float(W.noise(np.array(p[0] * 1.3 + p[2] + seed), np.array(p[1] * 1.7 - p[2] + seed * 2.3), .030, 2210)); p = p * (1 - edge * chips * max(0, s - .45) / np.linalg.norm(half))
            idx[i, j, k] = len(pts); pts.append(p)
        return idx[i, j, k]
    n = [len(a) - 1 for a in ax]
    for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        for side in (0, n[c]):
            for u in range(n[a]):
                for v in range(n[b]):
                    q = []
                    for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        t = [0, 0, 0]; t[a], t[b], t[c] = u + du, v + dv, side; q.append(at(*t))
                    faces.append((tuple(q) if side else tuple(q[::-1]), (c, 1 if side else -1)))
    return np.array(pts), faces


def break_maps(folder):
    """The two shared textures of the plaster shader as arrays, row 0 at the bottom."""
    out = []
    for n in ("T_S1_BreakNoise", "T_S1_BreakCells"):
        im = bpy.data.images.load(str(folder / f"{n}.png")); im.colorspace_settings.name = "Non-Color"; a = np.empty(im.size[0] * im.size[1] * im.channels, "f4"); im.pixels.foreach_get(a); a = np.round(a.reshape(im.size[1], im.size[0], im.channels) * 255); out.append(a[..., 0] if n.endswith("Noise") else a[..., :3]); bpy.data.images.remove(im)
    return out


# ================================================================================================ file
def link_all(coll, parts, mats):
    return [p.build(coll, mats) for p in parts if p.f]


def preview(parts, looks, extra=()):
    """Flat preview colours; the real materials are made in Unity."""
    mats = {}
    for n in sorted({m for p in parts for m in p.m} | set(extra)):
        m = mats[n] = bpy.data.materials.new("S1_" + n); c = looks.get(n) or {"Brick": (.32, .12, .07), "Crack": (.05, .045, .04), "Weed": (.12, .19, .05), "Glass": (.05, .07, .08), "Tank_Blue": (.06, .2, .5)}.get(n, (.3, .29, .27)); m.diffuse_color = (*c, 1)
    return mats


def describe(obs, colliders=("_Walk", "_Col")):
    out = []
    for o in obs:
        role = "collider" if o.name.endswith(colliders) else "visual"; o["role"] = role; o.data.validate(); v = np.array([o.matrix_world @ v.co for v in o.data.vertices]); out.append(dict(name=o.name, role=role, triangles=sum(len(p.vertices) - 2 for p in o.data.polygons), materials=[m.name for m in o.data.materials], bbox_min=v.min(0).round(4).tolist(), bbox_max=v.max(0).round(4).tolist()))
    return out


def export(blend, fbx, report, keys):
    blend.parent.mkdir(parents=True, exist_ok=True); fbx.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str(fbx), use_selection=False, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0, axis_forward="-Z", axis_up="Y", use_space_transform=True, bake_space_transform=True, mesh_smooth_type="FACE", use_mesh_modifiers=True, use_custom_props=False, colors_type="LINEAR", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    fbx.with_suffix(".json").write_text(json.dumps({k: report[k] for k in keys}, indent=1) + "\n", encoding="utf-8", newline="\n")
    blend.with_suffix(".report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n"); bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
