"""Houses on hand-placed polygons: walls with real openings, slabs, roofs and fittings (A-SCENE1-CORNER-01).

The unit families of this package build rectangular houses from a spec. Scene 1 needs houses whose outer walls follow a given polygon
exactly and whose openings sit at given places, so this module works from plain data:

    P = Part("S1_E3_Walls")
    f = Frame((9.2, 39.2), (9.2, 45.9))                         # s runs along the wall, n points outward, z is up (metres)
    wall(P, f, bands=[(z0, z1, material), ...], openings=[dict(kind="win", s0=, s1=, z0=, z1=, ...)])
    fit_opening(Q, f, opening)                                  # frame, glass or leaf, sill, surround, grille, shutters
    ob = P.build(collection, materials)

Construction rules that keep the result free of z-fighting, so no resolver has to move anything afterwards:
  - a wall is one skin: panels around the holes plus the reveals; whatever closes the hole (glass, leaf) stands at its back
  - every other piece is a closed solid with its own vertices, and pieces that touch are offset or butt against each other
  - faces that nobody can see (backs on a wall) may be left out with skip=
Polygons are counter-clockwise. Everything is deterministic.
"""
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

REVEAL = 0.12                         # depth of an opening from the wall face to the back of its frame


class Part:
    """Faces of one object, grouped by material name. Vertices are never shared between solids."""

    def __init__(self, name):
        self.name, self.v, self.f, self.m, self.smooth = name, [], [], [], []

    def face(self, mat, pts, smooth=False):
        i = len(self.v)
        self.v += [tuple(float(c) for c in p) for p in pts]
        self.f.append(tuple(range(i, i + len(pts)))); self.m.append(mat); self.smooth.append(smooth)

    def convex(self, mat, pts, faces, smooth=()):
        """Closed convex solid (or part of one). Faces are turned outward, whatever order they come in."""
        pts = [np.array(p, float) for p in pts]; c = sum(pts) / len(pts); base = len(self.v)
        self.v += [tuple(p) for p in pts]
        for k, f in enumerate(faces):
            n = sum((np.cross(pts[f[i]] - pts[f[0]], pts[f[i + 1]] - pts[f[0]]) for i in range(1, len(f) - 1)), np.zeros(3))
            if n @ (sum(pts[i] for i in f) / len(f) - c) < 0:
                f = f[::-1]
            self.f.append(tuple(base + i for i in f)); self.m.append(mat); self.smooth.append(k in smooth)

    def build(self, coll, mats, uv=None):
        names = sorted(set(self.m)); me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        for n in names:
            me.materials.append(mats[n])
        me.polygons.foreach_set("material_index", [names.index(m) for m in self.m])
        me.polygons.foreach_set("use_smooth", self.smooth)
        co = np.array(self.v)[[i for f in self.f for i in f]]
        if uv is None:                # metres: along the face and up on walls, x and y on flat faces
            nrm = np.array([p.normal for p in me.polygons]); cnt = [len(f) for f in self.f]; nrm = np.repeat(nrm, cnt, 0)
            h = np.hypot(nrm[:, 0], nrm[:, 1]); side = (h > 0.4) & ~np.repeat([m == "Corrugated" for m in self.m], cnt);   # sheet waves are steep but lie flat
            h = np.maximum(h, 1e-9)
            uv = np.where(side[:, None], np.stack([(-nrm[:, 1] * co[:, 0] + nrm[:, 0] * co[:, 1]) / h, co[:, 2]], 1), co[:, :2])
        else:
            uv = np.array(uv)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype("f4").ravel())
        ob = bpy.data.objects.new(self.name, me); coll.objects.link(ob)
        return ob


class Frame:
    """Wall frame from p to q: s along the wall, n outward (to the right of p -> q), z up."""

    def __init__(self, p, q):
        self.p = np.array([p[0], p[1], 0.0]); d = np.array([q[0] - p[0], q[1] - p[1], 0.0])
        self.L = float(np.linalg.norm(d)); self.a = d / self.L; self.n = np.array([self.a[1], -self.a[0], 0.0])

    def at(self, s, n, z):
        return self.p + self.a * s + self.n * n + np.array([0, 0, z])


def ring(P):
    return [Frame(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]


def offset(P, d):
    """Counter-clockwise polygon grown outward by d, corners mitred."""
    P = [np.array(p, float) for p in P]; out = []
    for i, b in enumerate(P):
        a, c = P[i - 1], P[(i + 1) % len(P)]; u, v = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
        n1, n2 = np.array([u[1], -u[0]]), np.array([v[1], -v[0]]); out.append(b + (n1 + n2) / (1 + n1 @ n2) * d)
    return out


# ------------------------------------------------------------------ solids
def quad(P, mat, f, s0, s1, z0, z1, n=0.0):
    P.face(mat, [f.at(s0, n, z0), f.at(s1, n, z0), f.at(s1, n, z1), f.at(s0, n, z1)])


SIDES = {"s0": (0, 1, 3, 2), "s1": (4, 5, 7, 6), "n0": (0, 1, 5, 4), "n1": (2, 3, 7, 6), "z0": (0, 2, 6, 4), "z1": (1, 3, 7, 5)}


def box(P, mat, f, s0, s1, n0, n1, z0, z1, skip=()):
    P.convex(mat, [f.at(s, n, z) for s in (s0, s1) for n in (n0, n1) for z in (z0, z1)], [q for k, q in SIDES.items() if k not in skip])


def extrude(P, mat, f, s0, s1, profile, skip=()):
    """Convex profile [(n, z), ...] drawn along the wall from s0 to s1. skip: indices of profile edges without a face."""
    k = len(profile); pts = [f.at(s, n, z) for s in (s0, s1) for n, z in profile]
    P.convex(mat, pts, [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k) if i not in skip])


def prism(P, mat, poly, z0, z1, top=True, bottom=True, sides=True):
    poly = [tuple(map(float, p)) for p in poly]
    for tri in tessellate_polygon([[Vector((*p, 0)) for p in poly]]) if top or bottom else ():
        a, b, c = (np.array(poly[i]) for i in tri)
        if (b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0] < 0:
            b, c = c, b
        if top:
            P.face(mat, [(*a, z1), (*b, z1), (*c, z1)])
        if bottom:
            P.face(mat, [(*a, z0), (*c, z0), (*b, z0)])
    if sides:
        for f in ring(poly):
            quad(P, mat, f, 0, f.L, z0, z1)


def curb(P, mat, outer, inner, z0, z1, bottom=False):
    """Closed ring between two polygons with the same number of corners: parapets, copings, slab edges."""
    k = len(outer)
    for i in range(k):
        a, b, c, d = outer[i], outer[(i + 1) % k], inner[(i + 1) % k], inner[i]
        P.face(mat, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]); P.face(mat, [(*c, z0), (*d, z0), (*d, z1), (*c, z1)])
        P.face(mat, [(*a, z1), (*b, z1), (*c, z1), (*d, z1)])
        if bottom:
            P.face(mat, [(*d, z0), (*c, z0), (*b, z0), (*a, z0)])


def tube(P, mat, path, r, n=8, caps=True):
    """Round bar, pipe or cable along points. Neighbouring rings share vertices, so the shading is smooth."""
    path = [np.array(p, float) for p in path]; base = len(P.v); ref = None
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]; d /= np.linalg.norm(d)
        if ref is None:
            ref = np.cross(d, [0, 0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0, 0])
        u = ref - d * (ref @ d); u /= np.linalg.norm(u); ref = u; w = np.cross(d, u)
        P.v += [tuple(p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * r) for k in range(n)]
    for i in range(len(path) - 1):
        for k in range(n):
            a, b = base + i * n + k, base + i * n + (k + 1) % n; P.f.append((a, b, b + n, a + n)); P.m.append(mat); P.smooth.append(True)
    if caps:
        P.face(mat, [P.v[base + k] for k in range(n)][::-1]); P.face(mat, [P.v[base + (len(path) - 1) * n + k] for k in range(n)])


def lathe(P, mat, x, y, prof, n=24):
    """Turned body around a vertical axis. prof: [(radius, z), ...] from the bottom up; sharp steps repeat a point."""
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if (r0, z0) == (r1, z1):
            continue
        base = len(P.v); P.v += [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z) for r, z in ((r0, z0), (r1, z1)) for k in range(n)]
        for k in range(n):
            j = (k + 1) % n; q = (base + k, base + j, base + n + j, base + n + k)
            P.f.append(q); P.m.append(mat); P.smooth.append(True)


# ------------------------------------------------------------------ walls and openings
def wall(P, f, bands, openings=(), inset=0.0, s0=0.0, s1=None, reveal=None):
    """One wall skin. bands: [(z0, z1, material)] from the bottom up. The reveals take the material of the band around the middle of the
    opening, or `reveal`. The bottom of an opening is left to its sill, see fit_opening."""
    s1 = f.L if s1 is None else s1
    for z0, z1, m in bands:
        ss = sorted({s0, s1, *(v for o in openings for v in (o["s0"], o["s1"]) if s0 < v < s1)})
        zs = sorted({z0, z1, *(v for o in openings for v in (o["z0"], o["z1"]) if z0 < v < z1)})
        for a, b in zip(ss, ss[1:]):
            for c, d in zip(zs, zs[1:]):
                x, y = (a + b) / 2, (c + d) / 2
                if not any(o["s0"] < x < o["s1"] and o["z0"] < y < o["z1"] for o in openings):
                    quad(P, m, f, a, b, c, d, -inset)
    for o in openings:
        a, b, c, d = o["s0"], o["s1"], o["z0"], o["z1"]; F, B = -inset, -inset - REVEAL
        m = reveal or next((m for z0, z1, m in bands if z0 <= (c + d) / 2 < z1), bands[0][2])
        P.face(m, [f.at(a, B, c), f.at(a, F, c), f.at(a, F, d), f.at(a, B, d)][::-1])      # left jamb looks along +s
        P.face(m, [f.at(b, B, c), f.at(b, F, c), f.at(b, F, d), f.at(b, B, d)])            # right jamb looks along -s
        P.face(m, [f.at(a, B, d), f.at(b, B, d), f.at(b, F, d), f.at(a, F, d)])      # head looks down


def _bars(P, mat, f, a, b, c, d, n0, r=0.008):
    """Welded window grille: square bars in front of three flat rails."""
    n = max(4, round((b - a) / 0.115))
    for z in (c + 0.06, (c + d) / 2, d - 0.06):
        box(P, mat, f, a - 0.03, b + 0.03, n0 - 0.006, n0 + 0.010, z - 0.011, z + 0.011, skip=("n0",))
    for i in range(n + 1):
        x = a + (b - a) * i / n; box(P, mat, f, x - r, x + r, n0 + 0.006, n0 + 0.006 + 2 * r, c - 0.02, d + 0.02)


def _shutter(P, mat, f, x0, x1, c, d, n0):
    """One louvred leaf folded back on the wall: frame, back board and sloping slats."""
    e = 0.045; t = n0 + 0.026
    box(P, mat, f, x0, x0 + e, n0, t, c, d); box(P, mat, f, x1 - e, x1, n0, t, c, d)
    box(P, mat, f, x0 + e, x1 - e, n0, t - 0.001, c, c + e); box(P, mat, f, x0 + e, x1 - e, n0, t - 0.001, d - e, d)
    box(P, mat, f, x0 + e, x1 - e, n0, n0 + 0.006, c + e, d - e)
    k = int((d - c - 2 * e) / 0.052); h = (d - c - 2 * e) / k
    for i in range(k):
        z = c + e + i * h; extrude(P, mat, f, x0 + e, x1 - e, [(n0 + 0.006, z + 0.004), (n0 + 0.022, z + 0.004), (n0 + 0.022, z + 0.012), (n0 + 0.006, z + h - 0.006)], skip=(3,))


def fit_opening(P, f, o, inset=0.0, lintel=False):
    """Everything in and around one opening. Keys of o: kind win|door, s0 s1 z0 z1, frame, and optional leaf, grille, shutters, surround, awning."""
    a, b, c, d = o["s0"], o["s1"], o["z0"], o["z1"]; F, B = -inset, -inset - REVEAL; fr = o["frame"]; e = 0.045
    door = o["kind"] == "door"
    if o.get("surround"):                                    # painted band around the hole, butted pieces
        w, m = 0.09, o["surround"]; low = c if door else c - w
        for x0, x1 in ((a - w, a), (b, b + w)):
            box(P, m, f, x0, x1, F, F + 0.012, low, d, skip=("n0",))
        box(P, m, f, a - w, b + w, F, F + 0.012, d, d + w, skip=("n0",))
    if lintel:
        box(P, "Concrete", f, a - 0.15, b + 0.15, F + 0.0006, F + 0.018, d, d + 0.12, skip=("n0",))
    t = 0.05 if not door else 0.07; z1 = d
    for x0, x1 in ((a, a + e), (b - e, b)):
        box(P, fr, f, x0, x1, B, B + t, c, z1, skip=("n0",))
    box(P, fr, f, a + e, b - e, B, B + t, z1 - e, z1, skip=("n0",))
    if not door:
        box(P, fr, f, a + e, b - e, B, B + t, c, c + e, skip=("n0",)); m = (a + b) / 2
        if b - a > 0.7 or o.get("mullion"):
            box(P, fr, f, m - 0.025, m + 0.025, B, B + t - 0.006, c + e, z1 - e, skip=("n0",))
        quad(P, "Glass", f, a, b, c, d, B + 0.02)
        extrude(P, "Concrete_Sill", f, a - 0.06, b + 0.06, [(B, c - 0.05), (F + 0.045, c - 0.05), (F + 0.05, c - 0.045), (F + 0.05, c - 0.014), (F + 0.042, c - 0.006), (B, c)], skip=(5,))
        if o.get("shutters"):
            n0 = F + (0.016 if o.get("surround") else 0.004); w = o.get("shutter_width", (b - a) / 2)
            _shutter(P, o["shutters"], f, a - w, a - 0.004, c, d, n0); _shutter(P, o["shutters"], f, b + 0.004, b + w, c, d, n0)
        if o.get("grille"):
            _bars(P, "Grille", f, a, b, c, d, F + 0.006)
        return
    low = o.get("sill_drop", 0.30)                              # how far the block under a door reaches down
    m = o["leaf"]; g = B + 0.03                                 # g: front of the leaf
    quad(P, m, f, a, b, c, d, g)
    if "Wood" in m:                                              # planks with open joints and two cross boards
        n = 6; w = (b - a - 2 * e) / n
        for i in range(n):
            x = a + e + w * i; extrude_s(P, m, f, c + 0.01, d - e, [(x + 0.004, g), (x + 0.008, g + 0.012), (x + w - 0.008, g + 0.012), (x + w - 0.004, g)])
        for z in (c + 0.25, c + 1.45):
            box(P, m, f, a + e + 0.01, b - e - 0.01, g + 0.010, g + 0.030, z, z + 0.12)
        hz = g + 0.012
    else:                                                        # sheet metal: pressed fields, barred light above
        for z0, z1 in ((c + 0.12, c + 0.95), (c + 1.05, c + 1.35)):
            x0, x1 = a + 0.12, b - 0.12
            frame_pts = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; inner = [(x0 + 0.03, z0 + 0.03), (x1 - 0.03, z0 + 0.03), (x1 - 0.03, z1 - 0.03), (x0 + 0.03, z1 - 0.03)]
            for i in range(4):
                p, q, r, s = frame_pts[i], frame_pts[(i + 1) % 4], inner[(i + 1) % 4], inner[i]
                P.face(m, [f.at(p[0], g + 0.001, p[1]), f.at(q[0], g + 0.001, q[1]), f.at(r[0], g + 0.014, r[1]), f.at(s[0], g + 0.014, s[1])])
            quad(P, m, f, x0 + 0.03, x1 - 0.03, z0 + 0.03, z1 - 0.03, g + 0.014)
        z0, z1 = c + 1.45, d - 0.14; quad(P, "Glass", f, a + 0.14, b - 0.14, z0, z1, g + 0.004)
        for q in ((a + 0.12, a + 0.14, z0 - 0.02, z1 + 0.02), (b - 0.14, b - 0.12, z0 - 0.02, z1 + 0.02), (a + 0.14, b - 0.14, z0 - 0.02, z0), (a + 0.14, b - 0.14, z1, z1 + 0.02)):
            box(P, m, f, q[0], q[1], g, g + 0.016, q[2], q[3], skip=("n0",))
        for i in range(1, 5):
            x = a + 0.14 + (b - a - 0.28) * i / 5; box(P, m, f, x - 0.008, x + 0.008, g + 0.004, g + 0.020, z0, z1, skip=("n0", "z0", "z1"))
        hz = g
    box(P, "Frame_Alu", f, b - 0.105, b - 0.075, hz, hz + 0.008, c + 0.92, c + 1.08, skip=("n0",))                       # handle plate and lever
    box(P, "Frame_Alu", f, b - 0.19, b - 0.082, hz + 0.030, hz + 0.044, c + 0.99, c + 1.012); box(P, "Frame_Alu", f, b - 0.098, b - 0.082, hz + 0.008, hz + 0.030, c + 0.99, c + 1.012, skip=("n0", "n1"))
    extrude(P, "Concrete_Sill", f, a - 0.04, b + 0.04, [(B, c - low), (F + 0.10, c - low), (F + 0.10, c - 0.012), (F + 0.088, c + 0.001), (B, c + 0.005)], skip=(4,))
    if o.get("awning"):
        awning(P, f, a - 0.3, b + 0.3, d + 0.28, F)


def extrude_s(P, mat, f, z0, z1, prof):
    """Upright strip with an open back: profile [(s, n), ...] drawn from z0 to z1."""
    k = len(prof); pts = [f.at(s, n, z) for z in (z0, z1) for s, n in prof]
    for i in range(k - 1):
        P.face(mat, [pts[i], pts[i + 1], pts[i + 1 + k], pts[i + k]])
    P.face(mat, pts[:k][::-1]); P.face(mat, pts[k:])


def raised(o, fix):
    """The same door with the heights of the correction file (A-SCENE1-LANE-05). Opening, leaf, frame, sill, surround and awning all follow z0 and z1. fix: one entry of `doors` in lane_fix.json, or None."""
    if fix is None or o["kind"] != "door":
        return o
    q = dict(o, z0=fix["z0"], z1=fix["z1"])
    if max(abs(q[k] - o[k] - fix["raise_m"]) for k in ("z0", "z1")) > 1e-6:
        raise ValueError(f"door {o['z0']}-{o['z1']} raised by {fix['raise_m']} m is not {fix['z0']}-{fix['z1']}")
    return q


# ------------------------------------------------------------------ sheet, water, wires
WAVE, AMP = 0.076, 0.010


def awning(P, f, s0, s1, z, back, out=0.75, rise=0.16):
    """Corrugated sheet on two flat arms, sloping away from the wall; z is the height of its front edge."""
    k = round((s1 - s0) / WAVE) * 4; S = [(s0 + (s1 - s0) * i / k, AMP * math.cos(i * math.pi / 2)) for i in range(k + 1)]
    for (x0, w0), (x1, w1) in zip(S, S[1:]):
        t = [f.at(x0, back, z + rise + w0), f.at(x0, out, z + w0), f.at(x1, out, z + w1), f.at(x1, back, z + rise + w1)]; dn = np.array([0, 0, 0.004])
        P.face("Corrugated", t); P.face("Corrugated", [p - dn for p in t][::-1]); P.face("Corrugated", [t[1], t[1] - dn, t[2] - dn, t[2]])
    for i, s in ((0, -1), (-1, 1)):
        x, w = S[i]; t = [f.at(x, back, z + rise + w), f.at(x, out, z + w)]; q = [t[0], t[0] - [0, 0, 0.004], t[1] - [0, 0, 0.004], t[1]]; P.face("Corrugated", q if s < 0 else q[::-1])
    for x in (s0 + 0.06, s1 - 0.09):
        P.convex("Metal_Dark", [f.at(s, n, h) for s in (x, x + 0.03) for n, h in ((back, z - 0.05), (0.70, z - 0.05), (0.70, z - 0.02), (back, z - 0.02))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)])


def sheet_height(H, y):
    return H + AMP * math.cos(2 * math.pi * y / WAVE)


def sheet_roof(P, poly, H):
    """Corrugated sheet over a convex polygon; the waves run along x, H(x, y) is the height without them."""
    poly = [np.array(p, float) for p in poly]; lo, hi = min(p[1] for p in poly), max(p[1] for p in poly); q = WAVE / 4
    ys = sorted({lo, hi, *(p[1] for p in poly), *(i * q for i in range(math.ceil(lo / q), int(hi / q) + 1))}); ys = [y for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 1e-6]

    def span(y):
        xs = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(poly, poly[1:] + poly[:1]) if a[1] != b[1] and min(a[1], b[1]) - 1e-9 <= y <= max(a[1], b[1]) + 1e-9]
        return min(xs), max(xs)
    R = [(y, *span(y)) for y in ys]; z = lambda x, y: sheet_height(H(x, y), y); dn = np.array([0, 0, 0.005])
    for (y0, a0, b0), (y1, a1, b1) in zip(R, R[1:]):
        t = [np.array(p) for p in ((a0, y0, z(a0, y0)), (b0, y0, z(b0, y0)), (b1, y1, z(b1, y1)), (a1, y1, z(a1, y1)))]
        t = [p for i, p in enumerate(t) if np.linalg.norm(p - t[i - 1]) > 1e-7]
        if len(t) < 3:
            continue
        P.face("Corrugated", t); P.face("Corrugated", [p - dn for p in t][::-1])
        for p, q in ((np.array((b0, y0, z(b0, y0))), np.array((b1, y1, z(b1, y1)))), (np.array((a1, y1, z(a1, y1))), np.array((a0, y0, z(a0, y0))))):      # both side edges
            P.face("Corrugated", [p, p - dn, q - dn, q])
    for (y, a, b), up in ((R[0], False), (R[-1], True)):          # edge of the sheet where the polygon ends in a straight side
        if b - a > 1e-3:
            t = [np.array((a, y, z(a, y))), np.array((b, y, z(b, y)))]; e = [t[0], t[0] - dn, t[1] - dn, t[1]]; P.face("Corrugated", e if not up else e[::-1])


def gable(P, mat, f, z0, H, drop=0.0045):
    """Wall strip from z0 up to the underside of the waves of sheet_roof, so that no light shows between wall and sheet."""
    k = max(1, math.ceil(abs(f.a[1]) * f.L / (WAVE / 4)) if abs(f.a[1]) > 1e-6 else 1); pts = [f.at(f.L * i / k, 0, 0) for i in range(k + 1)]
    top = [sheet_height(H(p[0], p[1]), p[1]) - drop for p in pts]
    for i in range(k):
        a, b = pts[i], pts[i + 1]; P.face(mat, [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], top[i + 1]), (a[0], a[1], top[i])])


def tank(P, x, y, z):
    f = Frame((x - 0.6, y - 0.6), (x + 0.6, y - 0.6)); box(P, "Concrete", f, 0, 1.2, -1.2, 0, z, z + 0.35, skip=("z0",)); b = z + 0.35
    lathe(P, "Tank_Blue", x, y, [(0.46, b), (0.485, b + 0.25), (0.50, b + 0.27), (0.50, b + 0.30), (0.49, b + 0.32), (0.525, b + 0.58), (0.54, b + 0.60), (0.54, b + 0.63), (0.53, b + 0.65), (0.56, b + 0.85)])
    lathe(P, "Tank_Blue", x, y, [(0.55, b + 0.835), (0.60, b + 0.835), (0.60, b + 0.835), (0.60, b + 0.875), (0.60, b + 0.875), (0.32, b + 0.965), (0.14, b + 0.98), (0.14, b + 0.98), (0.14, b + 1.0), (0.14, b + 1.0), (0.001, b + 1.0)])


def column_stub(P, x, y, z, h=0.7):
    """Column left open for the next floor: a stump and four bars."""
    f = Frame((x - 0.1, y - 0.1), (x + 0.1, y - 0.1)); box(P, "Concrete", f, 0, 0.2, -0.2, 0, z, z + 0.3, skip=("z0",))
    for i in (-0.06, 0.06):
        for j in (-0.06, 0.06):
            tube(P, "Rebar", [(x + i, y + j, z + 0.29), (x + i, y + j, z + 0.5), (x + i * 1.25, y + j * 1.1, z + h + 0.05 * (i > 0))], 0.007, 5)


def cable(P, p, q, sag=0.35, r=0.009, mat="Cable", n=22):
    p, q = np.array(p, float), np.array(q, float)
    tube(P, mat, [p + (q - p) * i / n - np.array([0, 0, 4 * sag * (i / n) * (1 - i / n)]) for i in range(n + 1)], r, 5)


def meter(P, f, s, z, top):
    """Electricity meter box with its pipe up the wall."""
    box(P, "Meter", f, s, s + 0.34, 0, 0.115, z, z + 0.46, skip=("n0",)); box(P, "Meter", f, s + 0.012, s + 0.328, 0.115, 0.121, z + 0.012, z + 0.448, skip=("n0",))
    box(P, "Glass", f, s + 0.06, s + 0.20, 0.121, 0.125, z + 0.24, z + 0.36, skip=("n0",))
    tube(P, "PVC", [f.at(s + 0.17, 0.022, z + 0.455), f.at(s + 0.17, 0.022, top)], 0.020, 8, caps=False)


def pipe(P, f, s, z0, z1):
    tube(P, "PVC", [f.at(s + 0.04, 0.05, z0), f.at(s + 0.04, 0.05, z1)], 0.040, 10)
    z = z0 + 0.6
    while z < z1:
        box(P, "Metal_Dark", f, s - 0.02, s + 0.10, 0, 0.098, z, z + 0.03, skip=("n0",)); z += 1.5


def washing_line(P, p, q, z, seed=0, hem=False):
    """Line between two posts with cloths that hang in soft folds. hem: the 4 mm between front and back of a cloth are closed all round."""
    cable(P, (*p, z), (*q, z), 0.06, 0.004); f = Frame(p, q); C = ["Cloth_White", "Cloth_Red", "Cloth_Blue", "Cloth_Yellow", "Cloth_White", "Cloth_Blue"]; s, k = 0.25, seed
    while s < f.L - 0.5:
        w = (0.42, 0.55, 0.36)[k % 3]; h = (0.55, 0.75, 0.40, 0.65)[k % 4]; m = 8; top = z - 0.04 - 0.24 * (s / f.L) * (1 - s / f.L)
        N = [0.022 * math.sin(i * 1.9 + k) for i in range(m + 1)]
        for i in range(m):
            for side in (1, -1):
                t = [f.at(s + w * (i + u) / m, N[i + u] * (0.25 if v else 1) + 0.002 * side, top - (0 if v else h)) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
                P.face(C[k % 6], t if side > 0 else t[::-1], True)
        if hem:
            at = lambda i, v, d: f.at(s + w * i / m, N[i] * (0.25 if v else 1) + 0.002 * d, top - (0 if v else h))
            for i in range(m):
                P.face(C[k % 6], [at(i, 0, -1), at(i + 1, 0, -1), at(i + 1, 0, 1), at(i, 0, 1)]); P.face(C[k % 6], [at(i, 1, 1), at(i + 1, 1, 1), at(i + 1, 1, -1), at(i, 1, -1)])
            P.face(C[k % 6], [at(0, 0, -1), at(0, 0, 1), at(0, 1, 1), at(0, 1, -1)]); P.face(C[k % 6], [at(m, 0, 1), at(m, 0, -1), at(m, 1, -1), at(m, 1, 1)])
        s += w + 0.1; k += 1
