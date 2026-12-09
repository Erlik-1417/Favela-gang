"""Annexes (puxadinhos), wedge lean-tos, masonry infills, boundary walls and small roof extras for attached clusters.

favela_res 1.1 (A-CL08-PILOT-01B). New module; nothing in the frozen V2 path imports it.
All builders work in WORLD metres: each returns (comps, frame) where comps = {Structure, Walls, Openings, Roof, Details} MBs
in a local frame (origin, theta) and frame = dict(origin=(x, y, z), theta=deg) for the object placement, so the exporter
keeps a sensible pivot. Geometry follows the kit conventions (residential_kit_v1): closed boxes / prisms, 0.15 m walls,
real openings, corrugated sheet on light roofs. Faces against a host wall touch it back to back (never same-facing).
"""
import math

from .core import K, MB, OPEN, COMP  # noqa: F401
from .parts import comps, laundry  # noqa: F401

T = 0.15


# ------------------------------------------------------------------------------------------------ 2D helpers
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def mul(a, s): return (a[0] * s, a[1] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def cross(a, b): return a[0] * b[1] - a[1] * b[0]
def norm(a):
    d = math.hypot(*a)
    return (a[0] / d, a[1] / d)


def project(p, a, b):
    """Closest point to p on segment a-b."""
    ab = sub(b, a)
    t = max(0.0, min(1.0, dot(sub(p, a), ab) / dot(ab, ab)))
    return add(a, mul(ab, t))


class Frame:
    """Local frame: origin o (world xy), x axis along `ux`, y = x rotated +90 deg; z relative to z0 (world)."""
    def __init__(self, o, ux, z0):
        self.o, self.ux, self.z0 = o, norm(ux), z0
        self.uy = (-self.ux[1], self.ux[0])
        self.theta = math.degrees(math.atan2(self.ux[1], self.ux[0]))

    def loc(self, p):
        d = sub(p, self.o)
        return (dot(d, self.ux), dot(d, self.uy))

    def world(self, lx, ly):
        return (self.o[0] + self.ux[0] * lx + self.uy[0] * ly, self.o[1] + self.ux[1] * lx + self.uy[1] * ly)

    def place(self):
        return dict(origin=(self.o[0], self.o[1], self.z0), theta=self.theta)


def prism(mb, poly, z0, z1, mat):
    """Closed prism of a simple (possibly concave) polygon given in local xy, ccw or cw."""
    n = len(poly)
    a = sum(cross(poly[i - 1], poly[i]) for i in range(n))
    pts = poly if a > 0 else poly[::-1]
    verts = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    mb.poly(verts, faces, mat)


def ground_min_max(gz, poly_world, step=0.2):
    xs, ys = [p[0] for p in poly_world], [p[1] for p in poly_world]
    pts = list(poly_world)
    x = min(xs)
    while x <= max(xs):
        y = min(ys)
        while y <= max(ys):
            if _pip((x, y), poly_world):
                pts.append((x, y))
            y += step
        x += step
    g = [gz(*p) for p in pts]
    return min(g), max(g)


def _pip(p, poly):
    inside, n = False, len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            inside = not inside
    return inside


def sheet_roof(R, x0, x1, y0, y1, z_hi, z_lo, ribs=True):
    """Corrugated sheet falling from y0 (z_hi) to y1 (z_lo): plate 0.03 + ribs every 0.15 m."""
    k = (z_hi - z_lo) / (y1 - y0)
    zr = lambda y: z_hi - (y - y0) * k  # noqa: E731
    R.slope(x0, x1, y0, zr(y0), y1, zr(y1), 0.03, "Corrugated")
    if ribs:
        x = x0
        while x < x1 - 0.04:
            R.slope(x, x + 0.05, y0, zr(y0) + 0.025, y1, zr(y1) + 0.025, 0.03, "Corrugated")
            x += 0.15


# ------------------------------------------------------------------------------------------------ 1. rectangular annex
def build_annex(spec, gz):
    """1-storey puxadinho on a rectangular R2 annex polygon attached to a host wall.

    spec: id, poly (4 world points, rectangle), host_edge (index i: edge poly[i] -> poly[i+1] lies on the host wall),
          floor_z (world finished floor), wall_mat, style, ops {back/left/right: [(u, key)]}, h_low (2.25), h_high (2.55),
          roof "sheet" | "slab", drain (optional dict(side="back", width=0.45)).
    Local frame: origin = poly[host_edge], x along the host wall, y away from the host (front = host side, no wall)."""
    p = [tuple(v) for v in spec["poly"]]
    i = spec["host_edge"]
    a, b = p[i], p[(i + 1) % 4]
    L = math.dist(a, b)
    far = p[(i + 2) % 4]
    fr = Frame(a, sub(b, a), spec["floor_z"])
    if fr.loc(far)[1] < 0:                          # y must point away from the host: flip the edge
        a, b = b, a
        fr = Frame(a, sub(b, a), spec["floor_z"])
    Dp = max(fr.loc(q)[1] for q in p)
    c = comps()
    S, Wm, O, R, Dt = (c[k] for k in COMP)
    g0, g1 = ground_min_max(gz, p)
    zb = g0 - spec["floor_z"] - 0.25
    S.box(-0.02, 0.0, zb, L + 0.02, Dp + 0.02, 0.0, "Plinth")
    hl, hh = spec.get("h_low", 2.25), spec.get("h_high", 2.55)
    mats = dict(front=spec["wall_mat"], back=spec["wall_mat"], left=spec["wall_mat"], right=spec["wall_mat"])
    rec = K.storey_walls(Wm, O, 0.0, 0.0, L, Dp, 0.0, hl, mats, spec.get("ops", {}), 0.0, spec.get("style", {}),
                         sides=("back", "left", "right"))
    if spec.get("roof", "sheet") == "sheet":
        for xa, xb in ((0.0, T), (L - T, L)):      # gable fills on the side walls up to the host
            Wm.prism_x(xa, xb, [(0.0, hl), (0.0, hh), (Dp - T, hl + (hh - hl) * T / Dp), (Dp - T, hl)], spec["wall_mat"])
        zg = lambda y: hh - (hh - hl) * y / Dp  # noqa: E731  gable / wall top line
        sheet_roof(R, -0.10, L + 0.10, 0.03, Dp + 0.25, zg(0.03) + 0.05, zg(Dp + 0.25) + 0.05)
        for yy in (0.6, Dp * 0.5, Dp - 0.6):        # timber purlins under the sheet, between the gables
            R.box(T, yy, zg(yy + 0.08) - 0.10, L - T, yy + 0.08, zg(yy + 0.08) + 0.015, "Wood")
    else:
        S.box(-0.02, 0.0, hl, L + 0.02, Dp + 0.02, hl + 0.15, "Concrete")
    dr = spec.get("drain")
    if dr:                                          # concrete channel + upstand along the uphill wall
        w = dr.get("width", 0.45)
        x = -0.10
        while x < L + 0.10 - 1e-6:
            x2 = min(L + 0.10, x + 1.1)
            pts = [fr.world(xx, yy) for xx in (x, x2) for yy in (Dp + 0.03, Dp + 0.03 + w)]
            gl = max(gz(*q) for q in pts) - spec["floor_z"]
            S.box(x, Dp + 0.03, gl - 0.30, x2, Dp + 0.03 + w, gl - 0.12, "Concrete")          # channel bed
            S.box(x, Dp + 0.03 + w, gl - 0.30, x2, Dp + 0.13 + w, gl + 0.15, "Concrete")      # upstand
            x = x2
    return c, fr.place(), dict(length=L, depth=Dp, ground=(round(g0, 3), round(g1, 3)), openings=rec)


# ------------------------------------------------------------------------------------------------ 2. wedge lean-to
def build_lean_to(spec, gz):
    """1-storey service room closing a wedge between two host walls; flat laje that carries a tank tower.

    spec: poly (world, ccw or cw; edge 0 = new front wall along the wedge mouth, its ends sink ~0.10 m into the hosts, see end_ext),
          floor_z, wall_mat, ops_front [(u, key)], style, h (clear), tower dict(xy=(world), height=<m above slab top>)."""
    p = [tuple(v) for v in spec["poly"]]
    a, b = p[0], p[1]
    inner = [q for q in p[2:]]
    fr = Frame(a, sub(b, a), spec["floor_z"])
    if sum(fr.loc(q)[1] for q in inner) < 0:
        fr = Frame(b, sub(a, b), spec["floor_z"])
        a, b = b, a
    loc = [fr.loc(q) for q in p]
    L = math.dist(a, b)
    c = comps()
    S, Wm, O, R, Dt = (c[k] for k in COMP)
    g0, g1 = ground_min_max(gz, p)
    zb = g0 - spec["floor_z"] - 0.27
    h = spec.get("h", 2.50)
    prism(S, loc, zb, 0.0, "Plinth")
    mats = dict(front=spec["wall_mat"], back=spec["wall_mat"], left=spec["wall_mat"], right=spec["wall_mat"])
    # front wall ends sink into the host walls: per end the extension (closest to 0.10 m) that keeps both end corners 0.045-0.14 m
    # behind the host face (inside a plain 0.15 m wall and inside a frame_floor infill set 0.03 m back; never into the closed interior)
    ctr = (sum(q[0] for q in loc) / len(loc), sum(q[1] for q in loc) / len(loc))
    host_other = {p[0]: p[3], p[1]: p[2]}

    def end_ext(end_w, u_end, sgn):
        e0, e1 = fr.loc(end_w), fr.loc(host_other[end_w])
        dv = norm(sub(e1, e0))
        nr = (-dv[1], dv[0])
        if dot(sub(ctr, e0), nr) > 0:
            nr = (-nr[0], -nr[1])
        best = None
        for k in range(61):
            e = 0.005 * k
            ds = [dot(sub((u_end + sgn * e, y), e0), nr) for y in (0.0, K.WALL_T)]
            if all(0.045 <= d <= 0.14 for d in ds) and (best is None or abs(e - 0.10) < abs(best - 0.10)):
                best = e
        assert best is not None, ("lean-to front wall cannot end inside the host wall", end_w)
        return best
    ea, eb = end_ext(a, 0.0, -1), end_ext(b, L, +1)
    ops = {"front": [(u + ea, k) for u, k in spec.get("ops_front", [])]}
    rec = K.storey_walls(Wm, O, -ea, 0.0, L + eb, 1.0, 0.0, h, mats, ops, 0.0, spec.get("style", {}), sides=("front",))
    prism(S, loc, h, h + 0.15, "Concrete")         # laje
    K.parapet(R, 0.0, 0.0, L, 0.6, h + 0.15, 0.35, dict(front="Brick", back="Brick", left="Brick", right="Brick"),
              sides=("front",), cap="Concrete_Sill")
    tw = spec.get("tower")
    if tw:
        x, y = fr.loc(tw["xy"])
        z0, ht = h + 0.15, h + 0.15 + tw["height"]
        for dx in (-0.45, 0.40):
            for dy in (-0.45, 0.40):
                Dt.box(x + dx, y + dy, z0, x + dx + 0.06, y + dy + 0.06, ht, "Metal_Dark")
        for zz in (z0 + 1.2, z0 + 2.4):
            if zz < ht - 0.3:
                Dt.box(x - 0.45, y - 0.45, zz, x + 0.46, y + 0.46, zz + 0.04, "Metal_Dark")
        Dt.box(x - 0.6, y - 0.6, ht - 0.06, x + 0.6, y + 0.6, ht, "Metal_Dark")
        K.tank(Dt, x, y, ht - 0.15, r=0.55)
    return c, fr.place(), dict(length=L, ground=(round(g0, 3), round(g1, 3)), openings=rec, wall_ext=(round(ea, 3), round(eb, 3)))


# ------------------------------------------------------------------------------------------------ 3. masonry infill
def build_infill(spec, gz):
    """Solid masonry block closing an unusable sliver between buildings (no openings). spec: poly (world), top_z (world)."""
    p = [tuple(v) for v in spec["poly"]]
    cx, cy = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
    g0, g1 = ground_min_max(gz, p, step=0.1)
    fr = Frame((cx, cy), (1.0, 0.0), g0 - 0.28)
    c = comps()
    prism(c["Walls"], [fr.loc(q) for q in p], 0.0, spec["top_z"] - fr.z0, "Brick")
    return c, fr.place(), dict(ground=(round(g0, 3), round(g1, 3)), top_z=spec["top_z"])


# ------------------------------------------------------------------------------------------------ 4. boundary wall + gate
def build_boundary_wall(spec, gz):
    """Low masonry wall from a to b (thickness on the left of a->b) with a steel gate; stepped with the ground in ~1 m panels.
    spec: a, b (world), height (above local ground), gate dict(u, w), mat."""
    a, b = tuple(spec["a"]), tuple(spec["b"])
    L = math.dist(a, b)
    z0 = min(gz(*a), gz(*b))
    fr = Frame(a, sub(b, a), z0)
    c = comps()
    S, Wm, O, R, Dt = (c[k] for k in COMP)
    h = spec.get("height", 1.20)
    gu, gw = spec["gate"]["u"], spec["gate"]["w"]
    spans = [(0.0, gu - 0.10), (gu + gw + 0.10, L)]
    for s0, s1 in spans:
        if s1 - s0 < 0.02:                         # (A-STAGEA-B1-01) narrow gap gate: no masonry sliver beside a post
            continue
        n = max(1, int(round((s1 - s0) / 1.0)))
        for k in range(n):
            x0, x1 = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n
            gl = max(gz(*fr.world(x0, 0.07)), gz(*fr.world(x1, 0.07))) - z0
            Wm.box(x0, 0.0, gl - 0.35, x1, T, gl + h, spec.get("mat", "Brick"))
    for x in (gu - 0.10, gu + gw):                 # gate posts
        gl = gz(*fr.world(x + 0.05, 0.07)) - z0
        S.box(x, -0.01, gl - 0.35, x + 0.10, T + 0.01, gl + h + 0.20, "Concrete")
    gl = max(gz(*fr.world(gu, 0.07)), gz(*fr.world(gu + gw, 0.07))) - z0
    Dt.box(gu + 0.02, 0.05, gl + 0.04, gu + gw - 0.02, 0.10, gl + 0.08, "Metal_Dark")            # leaf frame (bottom)
    Dt.box(gu + 0.02, 0.05, gl + h - 0.04, gu + gw - 0.02, 0.10, gl + h, "Metal_Dark")          # leaf frame (top)
    x = gu + 0.06
    while x < gu + gw - 0.06:
        Dt.box(x, 0.065, gl + 0.08, x + 0.02, 0.085, gl + h - 0.04, "Grille")
        x += 0.11
    return c, fr.place(), dict(length=L, gate=spec["gate"])


# ------------------------------------------------------------------------------------------------ 5. unit extras
def starter_columns(c, pts, z, h=0.35, bars=0.6):
    """Waiting columns (pilares de espera) with starter bars on a roof, in the unit's local frame."""
    for x, y in pts:
        c["Structure"].box(x - 0.1, y - 0.1, z, x + 0.1, y + 0.1, z + h, "Concrete")
        K.rebar(c["Details"], x, y, z + h, bars)
