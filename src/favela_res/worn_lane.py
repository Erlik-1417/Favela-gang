"""Worn, patched concrete lanes, cracked plaster (A-SCENE1-LANE-01) and worn stairs from wall to wall (A-SCENE1-LANE-02) for Scene 1.

The method is the one of the approved test corner (src/build_scene1_corner_r1.py), with the places of pours, repairs, broken spots and cracks as data:

    F = Field(x0, y0, x1, y1)                       # 5 mm grid in world metres
    M = paint(F, recipe)                            # colour (linear), smoothness and relief (metres), without the fade at open borders
    Z = height(F, M["h"], ground, origin, step, fade)      # visible ground height at any point
    P = grid_part(name, mat, x, y, z, keep)         # mesh of a height grid

All noise is taken at world coordinates with fixed seeds, so two lanes that paint the same recipe at the same place get the same picture: that is how
two neighbouring maps meet without a joint. The second half draws the thin cracks in walls that use FavelaTriplanarLitBroken.shader; it repeats the
noise of that shader and only reads its two shared textures. Frame: Blender metres, +X east, +Y north, +Z up. Deterministic.
"""
import math
import struct
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from mathutils import Vector

from . import polyhouse as H

PX = 0.005
TINT = (1.30, 1.52, 1.56)             # the scene light is darker and warmer than the light of the drawings
OUTSIDE = 0.0887                      # linear value of the flat grey ground around the finished lanes


# ================================================================================================ noise and distances
def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def noise(x, y, cell, seed):
    G = np.random.default_rng(seed).random((256, 256)).astype("f4"); u, v = x / cell + 100, y / cell + 100
    i, j = np.floor(u).astype("i4"), np.floor(v).astype("i4"); a, b = (u - i).astype("f4"), (v - j).astype("f4"); a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); i %= 255; j %= 255
    return (G[j, i] * (1 - a) + G[j, i + 1] * a) * (1 - b) + (G[j + 1, i] * (1 - a) + G[j + 1, i + 1] * a) * b


def fbm(x, y, cell, seed, o=4):
    s = t = 0.0
    for k in range(o):
        s = s + noise(x, y, cell / 2 ** k, seed + k) * .55 ** k; t += .55 ** k
    return s / t


def inside(x, y, P):
    m = np.zeros(x.shape, bool); P = np.array(P, float)
    for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)):
        if ay != by:
            m ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
    return m


def blur(m, r):
    for ax in (0, 1):
        c = np.cumsum(np.pad(m, [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)], mode="edge"), axis=ax, dtype="f8"); n = m.shape[ax]
        m = ((np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, np.arange(n), ax)) / (2 * r + 1)).astype("f4")
    return m


def segment_distance(x, y, a, b):
    ex, ey = b[0] - a[0], b[1] - a[1]; t = np.clip(((x - a[0]) * ex + (y - a[1]) * ey) / (ex * ex + ey * ey), 0, 1); return np.hypot(x - a[0] - t * ex, y - a[1] - t * ey)


def edge_distance(x, y, P):
    """Distance to the outline of P, negative inside."""
    d = np.minimum.reduce([segment_distance(x, y, a, b) for a, b in zip(P, list(P[1:]) + list(P[:1]))]); return np.where(inside(x, y, P), -d, d)


def bilinear(A, x, y, x0, y0, s):
    u, v = np.clip((x - x0) / s, 0, A.shape[1] - 1.001), np.clip((y - y0) / s, 0, A.shape[0] - 1.001); i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j
    return (A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b


# ================================================================================================ paint
class Field:
    """Pixel grid over a rectangle. Row 0 lies in the south, column 0 in the west."""

    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1; self.nx, self.ny = int(round((x1 - x0) / PX)), int(round((y1 - y0) / PX))
        x, y = np.meshgrid(x0 + (np.arange(self.nx) + .5) * PX, y0 + (np.arange(self.ny) + .5) * PX); self.x, self.y = x.astype("f4"), y.astype("f4")

    def cut(self, x0, y0, x1, y1):
        i = lambda v, o: int(round((v - o) / PX)); return np.s_[i(y0, self.y0):i(y1, self.y0), i(x0, self.x0):i(x1, self.x0)]


def blob(x, y, cx, cy, rx, ry, an, ir, seed):
    c, s = math.cos(an), math.sin(an); u, v = ((x - cx) * c + (y - cy) * s) / rx, (-(x - cx) * s + (y - cy) * c) / ry
    return 1 - (np.abs(u) ** 2.6 + np.abs(v) ** 2.6) ** (1 / 2.6) + (fbm(x, y, .45, seed, 5) - .5) * ir


def crack(F, P, w, seed):
    """One wandering crack through the points P, w metres wide, running out to a hair at both ends."""
    r = np.random.default_rng(seed); P = np.array(P, float); out = np.zeros(F.x.shape, "f4")
    for amp in (.13, .07, .035, .016, .008):
        M = (P[1:] + P[:-1]) / 2 + r.normal(0, amp, (len(P) - 1, 2)) * .62; Q = np.empty((len(P) * 2 - 1, 2)); Q[::2] = P; Q[1::2] = M; P = Q
    n = len(P) - 1
    for i, (a, b) in enumerate(zip(P, P[1:])):
        ww = w * (.45 + 1.1 * r.random()) * min(1, .12 + 5 * i / n, .12 + 5 * (n - 1 - i) / n)
        i0, i1 = (int(np.clip((f(a[0], b[0]) + d - F.x0) / PX, 0, F.nx)) for f, d in ((min, -.06), (max, .06))); j0, j1 = (int(np.clip((f(a[1], b[1]) + d - F.y0) / PX, 0, F.ny)) for f, d in ((min, -.06), (max, .06)))
        if i1 > i0 and j1 > j0:
            # a line thinner than a pixel is drawn as wide as a pixel and paler, otherwise it would break into dots
            wide = max(ww, PX * .9); c = np.s_[j0:j1, i0:i1]; out[c] = np.maximum(out[c], (1 - smooth(wide * .5, wide, segment_distance(F.x[c], F.y[c], a, b))) * min(1, ww / wide))
    return out


def paint(F, R):
    """R: walls (outlines that stand on the lane), pours, patches, broken, cracks (see lane_low_layout.json), slope_x of the pours, trail (x, swing) of the washing water and trail_end (from, to y) where it dries up."""
    gx, gy = F.x, F.y; f3 = lambda *a: np.array(a, "f4"); pool = ThreadPoolExecutor(8); f = lambda *a: pool.submit(fbm, gx, gy, *a); n1 = lambda *a: pool.submit(noise, gx, gy, *a)
    job = {k: f(*v) for k, v in dict(w1=(.9, 11), w2=(.9, 21), wf=(.09, 31, 3), lev=(.8, 41, 3), wall=(.30, 171, 5), tr=(.8, 191, 3), da=(.3, 201, 4), mo=(.4, 231, 5), mz=(1.3, 241, 3), di=(.35, 251, 5), c1=(.55, 261, 6), c3=(.07, 272, 3), sp=(.28, 281, 4)).items()}
    job |= {k: n1(*v) for k, v in dict(s1=(.013, 81), s2=(.021, 82), s3=(.05, 83), n11=(.011, 271), f1=(.010, 291), f2=(.026, 292)).items()}
    wm = np.zeros(gx.shape, bool)
    for P in R["walls"]:
        wm |= inside(gx, gy, P)
    wm = wm.astype("f4"); near = np.where(wm > 0, 1, np.clip(np.maximum(blur(blur(wm, 14), 14) * 2, blur(blur(wm, 60), 60) * 1.9), 0, 1)); J = {k: v.result() for k, v in job.items()}
    w1, w2, wf = J["w1"] - .5, J["w2"] - .5, J["wf"] - .5
    # poured in pieces over the years: every piece has its own tone and level
    tone = np.full(gx.shape, .50, "f4"); warm = np.zeros(gx.shape, "f4"); h = (J["lev"] - .5) * .045; edge = np.zeros(gx.shape, "f4"); q = gy + w1 * .95 + wf * .10 + (gx - R["slope_x"]) * .22
    for y0, t, wa, lv in R["pours"]:
        m = smooth(-.006, .006, q - y0); tone = tone * (1 - m) + t * m; warm = warm * (1 - m) + wa * m; h = h + lv * m; edge = np.maximum(edge, np.exp(-((q - y0) / .022) ** 2) * smooth(.45, .65, fbm(gx, gy, .30, int(y0 * 10), 2)) * .7)
    # repairs: newer cement put on top, trowelled by hand
    for cx, cy, rx, ry, an, t, wa, k in R["patches"]:
        b = blob(gx, gy, cx, cy, rx, ry, an, .75, 50 + 7 * k); m = smooth(-.01, .07, b); tone = tone * (1 - m) + (t + (noise(gx, gy, .3, 60 + k) - .5) * .10) * m; warm = warm * (1 - m) + wa * m; h = h + m * .012 + m * (noise(gx, gy, .12, 70 + k) - .5) * .006
        edge *= 1 - m * .8; edge = np.maximum(edge, np.exp(-((b + .02) / .022) ** 2) * .55 * smooth(.42, .66, fbm(gx, gy, .22, 90 + k, 3)))
    # broken places: the top coat is gone, stones and earth show
    stone = J["s1"] * .5 + J["s2"] * .35 + J["s3"] * .15; brk = np.zeros(gx.shape, "f4")
    for cx, cy, rx, ry, an, k in R["broken"]:
        brk = np.maximum(brk, smooth(-.04, .22, blob(gx, gy, cx, cy, rx, ry, an, 1.9, 150 + 9 * k)))
    brk = np.maximum(brk, smooth(.50, .78, near * .62 + (J["wall"] - .5) * 1.5) * .85); h = h - brk * .022 + brk * smooth(.4, .7, stone) * .009
    cr = np.maximum.reduce([crack(F, *c) for c in R["cracks"]]) * (1 - brk * .8); h = h - cr * .007
    # matte dark stains, left by washing water that runs down the lane
    path = R["trail"][0] + R["trail"][1] * np.sin((gy - 36) * .85) + w2 * .9; trail = np.exp(-((gx - path) / .27) ** 2) * smooth(.32, .52, J["tr"] + .06) * (1 - smooth(*R["trail_end"], gy)); damp = smooth(.35, .75, trail + (J["da"] - .5) * .5)
    moss = smooth(.45, .75, near * .75 + (J["mo"] - .5) * .9) * smooth(.4, .62, J["mz"]); dirt = smooth(.18, .85, near * .95 + (J["di"] - .5) * 1.3)
    mix = lambda a, b, m: a * (1 - m[..., None]) + b * m[..., None]
    col = (tone * (.55 + .80 * J["c1"]) * (.80 + .34 * J["n11"]) * (.84 + .30 * J["c3"]))[..., None] * mix(f3(.62, .575, .505), f3(.63, .53, .42), warm); col *= (1 - .45 * smooth(.70, .74, J["sp"]))[..., None]
    sc = smooth(.40, .66, stone); col = mix(col, mix(f3(.115, .092, .070), f3(.245, .215, .178), sc), brk); col = mix(col, f3(.125, .095, .068), .82 * dirt); col = mix(col, f3(.085, .10, .04), .55 * moss)
    col *= (1 - .55 * edge)[..., None]; col = mix(col, f3(.035, .028, .022), cr); col *= (1 - .45 * damp)[..., None]; pool.shutdown()
    return dict(col=col, gloss=np.clip(.08 + .42 * damp, 0, 1), h=h, grain=(J["f1"] - .5) * .0030 + (J["f2"] - .5) * .0045, walls=wm > 0)


def fade_out(F, M, distance):
    """The last part before an open edge runs out into the flat grey ground. distance: metres to the open edges for every pixel. Puts in the tint of the scene light, too."""
    k = smooth(.04, .75, distance + (fbm(F.x, F.y, .5, 331, 4) - .5) * .7 * smooth(0, .3, distance)); M["col"] = np.full(M["col"].shape, OUTSIDE, "f4") * (1 - k[..., None]) + M["col"] * np.array(TINT, "f4") * k[..., None]; M["gloss"] = .05 * (1 - k) + M["gloss"] * k; M["fine"] = M["h"] + M["grain"] * k


# ------------------------------------------------------------------ PNG, written here so that two runs give the same bytes
def png(path, a):
    a = a[::-1]; dep = 16 if a.dtype == np.uint16 else 8; ch = 1 if a.ndim == 2 else a.shape[2]; b = ch * dep // 8; out = []; prev = None
    for k in range(0, len(a), 512):                               # in slices, so that a long map needs little memory
        q = a[k:k + 512]; rows = (q.astype(">u2") if dep == 16 else q).reshape(len(q), -1).view("u1").reshape(len(q), -1).astype("i2"); up = np.zeros((1, rows.shape[1]), "i2") if prev is None else prev; prev = rows[-1:]
        L = np.pad(rows, ((0, 0), (b, 0)))[:, :-b]; U = np.concatenate([up, rows[:-1]]); C = np.pad(U, ((0, 0), (b, 0)))[:, :-b]; e = L + U - C; pa, pb, pc = abs(e - L), abs(e - U), abs(e - C)
        cand = np.stack([rows, rows - L, rows - U, rows - (L + U) // 2, rows - np.where((pa <= pb) & (pa <= pc), L, np.where(pb <= pc, U, C))]) % 256; best = np.minimum(cand, 256 - cand).sum(2).argmin(0); out.append(np.concatenate([best[:, None].astype("u1"), cand[best, np.arange(len(rows))].astype("u1")], 1))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", a.shape[1], a.shape[0], dep, {1: 0, 3: 2, 4: 6}[ch], 0, 0, 0)) + chunk(b"IDAT", zlib.compress(np.concatenate(out).tobytes(), 9)) + chunk(b"IEND", b""))


def srgb(v):
    v = np.clip(v, 0, 1); return np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055)


def u8(v):
    return np.clip(np.round(v * 255), 0, 255).astype("u1")


def write_maps(M, hidden, colour, normal):
    """Colour + smoothness and normals. hidden: pixels nobody can see get flat values, which keeps the files small."""
    rgb = u8(srgb(M["col"])); rgb[hidden] = 90; a = u8(M["gloss"]); a[hidden] = 20; h = M["fine"] - blur(blur(M["h"], 8), 8)                 # the slow part of the relief is in the mesh
    gy, gx = np.gradient(h, PX); n = np.stack([-gx * .9, -gy * .9, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); n[hidden] = (0, 0, 1); n = u8(n * .5 + .5) // 2 * 2; n[..., 2] = 254      # even steps: a fifth smaller, not visible; the shader rebuilds blue
    with ThreadPoolExecutor(2) as ex:
        for j in [ex.submit(png, colour, np.dstack([rgb, a])), ex.submit(png, normal, n)]:
            j.result()


def damp_map(path, g, origin, s, walls, V):
    """Ground height for the rising damp in walls: highest visible ground within reach of a wall, 16 bit. V(x, y) gives the new lane height or nan. Returns the numbers the material needs."""
    x0, y0 = origin; ny, nx = g.shape; x, y = np.meshgrid(x0 + np.arange(nx) * s, y0 + np.arange(ny) * s); lane = V(x, y); g = np.where(np.isnan(lane), g, lane); hid = np.zeros(g.shape, bool)
    for P in walls:
        hid |= edge_distance(x, y, P) < -.02
    g[hid] = np.nan
    for _ in range(6):                                            # carry the ground outside a wall half a metre into the house
        n = np.stack([np.roll(np.roll(g, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1)]); w = ~np.isnan(n); m = np.where(w, n, 0).sum(0) / np.maximum(w.sum(0), 1); g = np.where(np.isnan(g) & (w.sum(0) > 0), m, g)
    g = np.where(np.isnan(g), np.nanmin(g), g); lo, hi = float(np.floor(g.min() * 10) / 10), float(np.ceil(g.max() * 10) / 10)
    png(path, np.round((g - lo) / (hi - lo) * 65535).astype("u2")[::-1, ::-1])                                      # Unity x = -x, z = -y
    return dict(min_x=-(x0 + (nx - .5) * s), min_z=-(y0 + (ny - .5) * s), size_x=nx * s, size_z=ny * s, min_y=lo, max_y=hi)


# ================================================================================================ ground meshes
def height(F, h, ground, origin, step, weight):
    """Visible height at any point: old ground plus the slow part of the painted relief. weight(x, y): 0 where the relief must not show."""
    R = blur(h, 4).astype("f8"); g = ground.astype("f8")

    def z(x, y, relief=True):
        x, y = np.asarray(x, float), np.asarray(y, float); v = bilinear(g, x, y, *origin, step); return v + bilinear(R, x, y, F.x0 + PX / 2, F.y0 + PX / 2, PX) * weight(x, y) if relief else v
    return z


def grid_part(name, mat, x, y, z, keep):
    """Triangles of a height grid, every square split along its flatter diagonal, smooth normals. Only used vertices."""
    ny, nx = x.shape; idx = -np.ones(x.shape, int); use = np.zeros(x.shape, bool)
    for a in (0, 1):
        for b in (0, 1):
            use[a:ny - 1 + a, b:nx - 1 + b] |= keep
    idx[use] = np.arange(use.sum()); P = H.Part(name); P.v = [tuple(v) for v in np.stack([x[use], y[use], z[use]], 1).tolist()]
    for j, i in zip(*np.where(keep)):
        a, b, c, d = (int(q) for q in (idx[j, i], idx[j, i + 1], idx[j + 1, i + 1], idx[j + 1, i])); P.f += [(a, b, c), (a, c, d)] if abs(z[j, i] - z[j + 1, i + 1]) <= abs(z[j, i + 1] - z[j + 1, i]) else [(a, b, d), (b, c, d)]
    P.m = [mat] * len(P.f); P.smooth = [True] * len(P.f); return P


def cells(xs, ys, walls, depth):
    """Grid lines -> points, and the squares that do not lie deeper than depth (one value per outline) inside a house."""
    x, y = np.meshgrid(xs, ys); d = np.minimum.reduce([edge_distance(x, y, P) + e for P, e in zip(walls, depth)]); return x, y, np.maximum.reduce([d[:-1, :-1], d[1:, :-1], d[:-1, 1:], d[1:, 1:]]) > 0


def skirt(P, mat, sides):
    """Tucks open borders a little under the old ground, so that no light shows along the cut. sides: (axis, value, outward sign)."""
    v = P.v
    for f in list(P.f):
        for a, b in zip(f, f[1:] + f[:1]):
            for k, c, s in sides:
                if abs(v[a][k] - c) < 1e-6 and abs(v[b][k] - c) < 1e-6:
                    o = lambda i: (v[i][0] + (s * .06 if k == 0 else 0), v[i][1] + (s * .06 if k == 1 else 0), v[i][2] - .03); P.face(mat, [v[b], v[a], o(a), o(b)], True)


def smooth_walk(z, free, border, s=.05):
    """Walking heights on a 5 cm grid: smoothed over 0.4 m without the values under houses; near a border as visible."""
    k = np.ones(9); k[0] = k[-1] = .5; k /= k.sum()

    def conv(a):
        for ax in (0, 1):
            a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 4, mode="edge"), k, "valid"), ax, a)
        return a
    n = conv(free.astype("f8")); sm = np.where(n > .02, conv(z * free) / np.maximum(n, 1e-9), z); e = smooth(0, .4, border); return z * (1 - e) + sm * e


def set_normals(ob, at):
    """Fixes the normals of single points. at(x, y, z) gives a normal or None. Returns how many points were set."""
    me = ob.data; new = {v.index: n for v in me.vertices if (n := at(*v.co)) is not None}; me.normals_split_custom_set([new.get(l.vertex_index) or tuple(c.vector) for l, c in zip(me.loops, me.corner_normals)]); return len(new)


def slope_normal(Z, x, y, d=.03):
    n = np.array([float(Z(x - d, y) - Z(x + d, y)), float(Z(x, y - d) - Z(x, y + d)), 2 * d]); return tuple(n / np.linalg.norm(n))


def weeds(name, Z, spots, seed=5):
    P = H.Part(name); r = np.random.default_rng(seed)
    for x, y in spots:
        for _ in range(r.integers(9, 18)):
            bx, by = x + r.normal(0, .035), y + r.normal(0, .045); an = r.random() * 6.28; h = r.uniform(.035, .13); le = h * r.uniform(.2, .7); p = np.array([bx, by, float(Z(bx, by)) - .01]); w = np.array([-math.sin(an), math.cos(an), 0]) * .004
            mid = p + [math.cos(an) * le * .4, math.sin(an) * le * .4, h * .65]; tip = p + [math.cos(an) * le, math.sin(an) * le, h]; P.face("Weed", [p - w, p + w, mid + w, mid - w], True); P.face("Weed", [mid - w, mid + w, tip], True)
    return P


# ================================================================================================ cracks in plaster
# The same noise as FavelaTriplanarLitBroken.shader, so that a crack starts exactly where the shader breaks the plaster off. Arguments in Unity metres.
def hash13(x, y, z):
    x, y, z = (np.mod(np.asarray(q, "f8") * .1031, 1) for q in (x, y, z)); d = x * (z + 31.32) + y * (y + 31.32) + z * (x + 31.32); return np.mod((x + d + y + d) * (z + d), 1)


def value3(x, y, z):
    x, y, z = np.broadcast_arrays(*(np.asarray(q, "f8") for q in (x, y, z))); i, j, k = np.floor(x), np.floor(y), np.floor(z); f = [q * q * (3 - 2 * q) for q in (x - i, y - j, z - k)]
    return sum(hash13(i + a, j + b, k + c) * (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2]) for a in (0, 1) for b in (0, 1) for c in (0, 1))


def fbm3(x, y, z):
    return sum(w * value3(x * s + o, y * s + o, z * s + o) for w, s, o in ((.5, 1, 0), (.25, 2.03, 5.1), (.125, 4.01, 11.7), (.0625, 8.07, 23.3))) / .9375


def peel_field(x, y, z, s):
    a, b, c = x * s, y * s, z * s; w = [(value3(a * .5 + o, b * .5 + o, c * .5 + o) - .5) * 1.2 for o in (40.2, 71.9, 13.4)]
    return fbm3(a + w[0], b + w[1], c + w[2]) + (value3(x * .07 + 91.7, y * .07 + 91.7, z * .07 + 91.7) - .5) * .18


BREAK_M, BREAK_G, BREAK_CELLS = 5.76, .36, 512                        # metres per period of the fine noise (outline, grain), cells per side of the chip texture; _BreakMaps in the materials
CHIPS = ((.045, (0, 0)), (.016, (211, 97)))                          # chip grids: cell size, place in the texture
CRACK_AREA, STRIP = 2.2, .012                                        # one crack for so many square metres of wall; width of a strip, the line in it is 1 to 3 mm


class Wall:
    """Plaster wall in the coordinates of the shader: u along the wall, z up. peel: scale, threshold, threshold in the colour band, top of the band. maps: T_S1_BreakNoise and T_S1_BreakCells as arrays, row 0 at the bottom."""

    def __init__(self, f, peel, maps):
        self.f = f; self.s, self.th, self.td, self.band = peel; self.noise, self.cells = maps; self.u0 = -f.p[0] * f.n[1] + f.p[1] * f.n[0]; self.du = -f.a[0] * f.n[1] + f.a[1] * f.n[0]

    def field(self, s, z):
        return peel_field(-(self.f.p[0] + self.f.a[0] * s), z, -(self.f.p[1] + self.f.a[1] * s), self.s)

    def cut(self, z):
        return self.th + (self.td - self.th) * np.clip((self.band + .02 - z) / .22, 0, 1)

    @staticmethod
    def read(T, u, v):
        n = len(T); x, y = np.asarray(u) * n - .5, np.asarray(v) * n - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = x - i, y - j; q = lambda a, b: T[b % n, a % n] / 255
        return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - g) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * g - .5

    def gone(self, s, z):
        """Positive where the shader shows no paint. s, z: arrays of points."""
        u = self.u0 + self.du * s; v = np.stack([u, z], 1); c = []; near = np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]); fine = lambda s, z: self.field(s, z) + self.read(self.noise, (self.u0 + self.du * s) / BREAK_M, z / BREAK_M) * .035 * self.s / 1.23
        for size, shift in CHIPS:
            i = np.floor(v / size).astype(int)[:, None] + near; q = i + self.cells[(i[..., 1] + shift[1]) % BREAK_CELLS, (i[..., 0] + shift[0]) % BREAK_CELLS, :2] / 255; e = q - (v / size)[:, None]; q = q[np.arange(len(v)), np.hypot(e[..., 0], e[..., 1]).argmin(1)] * size; c.append(fine((q[:, 0] - self.u0) / self.du, q[:, 1]))
        return .45 * c[0] + .30 * c[1] + .25 * fine(s, z) + self.read(self.cells[..., 2], u / BREAK_G, z / BREAK_G) * .012 - self.cut(z) + .010 * self.s / 1.23


def wall_cracks(P, uv, W, lo, hi, tree, mats, seed):
    """Thin wandering cracks that start at a broken edge of wall W between the heights lo and hi: strips 4 mm in front of the wall. Only where plaster is really seen: a ray from the front must hit it.
    tree, mats: all surfaces with the material name of every face. Returns (made, wanted)."""
    f = W.f; rnd = np.random.default_rng(seed); want = max(1, int(f.L * (hi - lo) / CRACK_AREA)); s, z = np.meshgrid(np.arange(.03, f.L - .03, .02), np.arange(lo, hi, .02)); a = W.field(s, z); gz, gs = np.gradient(a); jj, ii = np.where(np.abs(a - W.cut(z) + .012 * W.s / 1.23) < .006); starts, taken = [], np.full((1, 2), 99.0)

    def seen(q, whole=True):                                       # the middle and all four sides of the strip
        if whole:
            return all(seen(q + np.array(o) * STRIP / 2, False) for o in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        h = tree.ray_cast(Vector(f.at(q[0], .30, q[1])), Vector(-f.n), .6); return h[0] is not None and any(k in mats[h[2]] for k in ("Plaster", "Dado")) and abs(h[3] - .30) < .02
    for apart in (.45, .25, .12):
        for c in rnd.permutation(len(jj)):
            if len(starts) == want:
                break
            j, i = jj[c], ii[c]; q = np.array([s[j, i], z[j, i]])
            if any(np.hypot(*(q - o)) < apart for o in starts):
                continue
            an = math.atan2(-gz[j, i], -gs[j, i]) + rnd.normal(0, .5); tr = an; pts = [q - .02 * k * np.array([math.cos(an), math.sin(an)]) for k in range(5, 0, -1)] + [q]
            for _ in range(int(rnd.uniform(.20, .60) / .02) + 3):
                tr += rnd.normal(0, .2) + (an - tr) * .12; e = tr + rnd.normal(0, .42); pts.append(pts[-1] + .02 * np.array([math.cos(e), math.sin(e)]))
            pts = np.array(pts); g = W.gone(pts[:, 0], pts[:, 1]) >= 0; b = next((n for n in range(len(pts) - 11) if g[n] and not g[n + 1:n + 4].any()), None)      # last point inside the patch
            if b is None:
                continue
            end = next((n for n in range(b + 1, len(pts)) if g[n] or not (.02 < pts[n][0] < f.L - .02) or not (lo < pts[n][1] < hi) or (n > b + 3 and np.hypot(*(pts[b:n - 3] - pts[n]).T).min() < 2 * STRIP) or np.hypot(*(taken - pts[n]).T).min() < 2.5 * STRIP or not seen(pts[n])), len(pts))
            if end - b < 11 or not seen(pts[b]) or np.hypot(*(taken - pts[b]).T).min() < 2.5 * STRIP:                     # shorter than 0.2 m, or on another crack
                continue
            starts.append(q); pts = pts[b:end]; taken = np.concatenate([taken, pts]); d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; side = np.stack([-d[:, 1], d[:, 0]], 1) * STRIP / 2; col, flip = rnd.integers(4), rnd.integers(2); n = len(pts) - 1
            h = tree.ray_cast(Vector(f.at(pts[0][0], .30, pts[0][1])), Vector(-f.n), .6)[3]; at = lambda q: f.at(q[0], .304 - h, q[1])
            for m in range(n):
                P.face("Crack", [at(pts[m] - side[m]), at(pts[m + 1] - side[m + 1]), at(pts[m + 1] + side[m + 1]), at(pts[m] + side[m])], True); l, r = (col + (1 - flip)) / 4, (col + flip) / 4; uv += [(l, m / n), (l, (m + 1) / n), (r, (m + 1) / n), (r, m / n)]
    return len(starts), want


# ================================================================================================ steps
class Steps:
    """Straight stair: foot and head of its middle line, half its width, and a wider landing slab behind the last step."""

    def __init__(self, foot, top, risers, half=.95, landing=(1.15, .48)):
        self.foot, self.top = np.array(foot, float), np.array(top, float); d = (self.top - self.foot)[:2]; self.run = float(np.linalg.norm(d)); self.dir = d / self.run; self.side = np.array([self.dir[1], -self.dir[0]])      # side: to the right when climbing
        self.risers, self.half, self.landing = risers, half, landing; self.rise = (self.top[2] - self.foot[2]) / risers; self.tread = self.run / (risers - 1)

    def local(self, x, y):
        """t: metres from the foot along the stair, p: metres from its middle line."""
        return (x - self.foot[0]) * self.dir[0] + (y - self.foot[1]) * self.dir[1], (x - self.foot[0]) * self.side[0] + (y - self.foot[1]) * self.side[1]


# ================================================================================================ worn stairs from wall to wall (A-SCENE1-LANE-02)
# Two meshes for each stair: what is seen (worn edges, broken places, cracks, crumbs, moss as vertex colours over the shared concrete images) and what is walked on (straight steps, no renderer).
# t: metres from the first riser up the stair, p: metres across it. The places and sizes of the broken places come from lane_stairs.json.
STAIR_TILE = .70                     # metres per repeat of the concrete image on the steps; the broken places use .55
STAIR_TINT = (1.36, 1.50, 1.42)      # TINT, a little warmer: the treads look up into the blue sky
COLOUR = .5                           # vertex colour 1 = this linear value; the materials carry the inverse, so dark tones keep enough of the 8 bits
TREAD_ROWS = (.20, .46, .74, .94, 1.08)      # rows of points inside the worn edge, in parts of its depth


def line(x, seed, f=1.0):
    """Smooth noise along a line, about -1 to 1."""
    r = np.random.default_rng(seed).uniform(-1, 1, 4096); x = np.asarray(x, "f8") * f + 777.3; i = np.floor(x).astype(int); u = x - i; u = u * u * (3 - 2 * u); return r[i % 4096] * (1 - u) + r[(i + 1) % 4096] * u


def lines(x, seed, f):
    return line(x, seed, f) * .55 + line(x, seed + 1, f * 2.3) * .3 + line(x, seed + 2, f * 5.1) * .15


class WornStair:
    """noses: t of every riser. end: t where the landing ends. lo, hi: functions t -> p of the two sides; where a wall stands there they reach a little into it.
    free: open sides as (-1 or 1, t from, t to, bottom height). broken: {step: [(p, half width, depth, height)]}. cracks: {step: [(p, slant)]}. grass: (-1 or 1, t from, t to) along walls."""

    def __init__(s, name, at, noses, end, z0, rise, lo, hi, free, broken, cracks, grass, seed, wear=(.5, .22), lo_walk=None, kinks=()):
        s.name, s.at, s.noses, s.end, s.z0, s.rise, s.lo, s.hi, s.free, s.broken, s.cracks, s.grass, s.seed, s.wear = name, at, list(noses), end, z0, rise, lo, hi, free, broken, cracks, grass, seed, wear; s.n = len(s.noses); s.lo_walk, s.kinks = lo_walk or lo, kinks; o, a, b = (np.array([float(c) for c in at(*q)]) for q in ((0, 0), (1, 0), (0, 1))); s.hand = np.sign((a - o)[0] * (b - o)[1] - (a - o)[1] * (b - o)[0]); s.up = np.append(a - o, 0.0); s.across = np.append(b - o, 0.0)

    @classmethod
    def of(cls, data, name, at, local, lo, hi, free, cracks, grass, seed, **more):
        """From one entry of lane_stairs.json. local: (x, y) -> (t, p)."""
        noses = [float(local(*q["front_edge_xy"][0])[0]) for q in data["steps"]]; broken = {}
        for b in data["broken_places"]:
            broken.setdefault(b["step"] - 1, []).append((float(local(*b["centre_xy"])[1]), b["half_width_m"], b["depth_m"], b["height_m"]))
        return cls(name, at, noses, float(local(*data["landing_far_edge_xy"][0])[0]), data["foot_ground_z"], (data["steps"][-1]["top_z"] - data["foot_ground_z"]) / data["risers"], lo, hi, free, broken, cracks, grass, seed, **more)

    def top(s, i):
        return s.z0 + s.rise * (i + 1)

    # ------------------------------------------------------------------ the shape
    def edge(s, i, p):
        """Worn edge of step i at p: depth and height of what is missing, how much of it is a broken place (0 to 1), and how far the ragged back line of the break leaves the smooth depth."""
        a, b = float(s.lo(s.noses[i])), float(s.hi(s.noses[i])); mid = np.exp(-(((p - a) / (b - a) - s.wear[0]) / s.wear[1]) ** 2); k = s.seed + 31 * i
        D = .008 + .014 * mid + .014 * np.abs(lines(p, k + 1, 6)); H = .005 + .006 * mid + .007 * np.abs(lines(p, k + 4, 7)); C, J = np.zeros(p.shape), np.zeros(p.shape)
        for j, (c, w, d, h) in enumerate(s.broken.get(i, ())):
            q = np.abs((p - c) / w + .20 * lines(p, k + 11 * j + 60, 9)); e = 1 - smooth(.76, 1.0, q); r = 1 + .22 * line(p, k + 11 * j + 64, 8); C1 = 1 - smooth(.80, 1.0, q); J = np.where(C1 > C, d * e * (.03 * line(p, k + 11 * j + 67, 45) + .11 * line(p, k + 11 * j + 68, 17)), J); D, H, C = np.maximum(D, d * e * r), np.maximum(H, h * e * np.clip(r, .8, 1.1)), np.maximum(C, C1)
        return D, np.minimum(H, s.rise - .020), C, J

    def columns(s, i):
        """Places across the step: 2 cm apart in broken places, 6 cm elsewhere, and five lines close together at every crack."""
        a, b = float(s.lo(s.noses[i])), float(s.hi(s.noses[i])); q = np.arange(a, b, .002); gap = np.full(q.shape, .062)
        for c, w, d, h in s.broken.get(i, ()):
            gap = np.minimum(gap, .021 + .041 * smooth(1.0, 1.35, np.abs(q - c) / w))
        n = np.concatenate([[0], np.cumsum(.002 / gap)]); k = int(np.ceil(n[-1])); p = np.interp(np.linspace(0, n[-1], k + 1), n, np.append(q, b)); p[0], p[-1] = a, b
        for c, _ in s.cracks.get(i, ()):
            p = np.concatenate([p[np.abs(p - c) > .026], c + np.array([-.022, -.008, 0, .008, .022])])
        return np.sort(p)

    def surface(s, i, P0):
        """Rows of points of step i for the columns P0: t, p, z and what the colours need, each as rows x columns."""
        k = s.seed + 31 * i; t0, last = s.noses[i], i == s.n - 1; base, top = s.z0 + s.rise * i, s.top(i); D, H, C, J = s.edge(i, P0); nose = lambda j, p: s.noses[j] + .0050 * lines(p, s.seed + 31 * j + 7, 1.7) + .0024 * line(p, s.seed + 31 * j + 9, 14)
        n0 = nose(i, P0); n1 = np.full(P0.shape, s.end) if last else nose(i + 1, P0); under = 0 if last else .014; D = np.minimum(D, (n1 - n0) * .66); T, Z, kind, arc = [], [], [], []; a, b = float(s.lo(t0)), float(s.hi(t0)); mid = np.exp(-(((P0 - a) / (b - a) - s.wear[0]) / s.wear[1]) ** 2); tilt = np.random.default_rng(k).uniform(-.0015, .0015) * ((P0 - a) / (b - a) * 2 - 1)
        flat = lambda t: top + tilt + .0030 - .0095 * mid * (1 - .55 * np.clip((t - n0) / (n1 - n0), 0, 1)) + .0024 * (noise(P0 * 1.0, np.broadcast_to(t, P0.shape) * 1.0, .09, k + 12) - .5)
        edge_z = flat(n0) - H; free = np.minimum(P0 - a, b - P0); inner = smooth(0, .05, free)      # both ends keep the straight line of the riser
        for q in ((-.12 if i == 0 else -.012), .16, .55, 1.0):
            z = np.full(P0.shape, base + q) if q < 0 else base + (edge_z - base) * q; T.append(n0 + inner * (.0030 * lines(P0 + q * 5, k + 14, 6) * (q > 0) + .010 * C * (q > .5) * line(P0 + q, k + 17, 21))); Z.append(z); kind.append(0)
        rows = [D * f + J * f ** 3 for f in TREAD_ROWS]; e = rows[-1]      # only the back line is ragged: a ragged surface would show straight grooves
        rest = n1 + under - n0 - e; back = .050; rows += [e + (rest - back) * f for f in ((.5, 1.0) if not last else (.25, .5, .75, 1.0))] + [n1 - n0 - .012, n1 + under - n0]
        for j, dt in enumerate(rows):
            t = n0 + dt; f = max(0, 1 - TREAD_ROWS[j]) if j < len(TREAD_ROWS) else 0.0; z = flat(t); rough = (noise(P0 + .3 * t, t - .2 * P0, .055, k + 19) - .5) * .022 + (noise(P0, t, .028, k + 20) - .5) * .018 + (noise(P0, t, .015, k + 21) - .5) * .012; drop = np.where(C > .02, f ** .45 * C + f ** 2 * (1 - C), f ** 2)
            z = z - H * drop + rough * C * smooth(0, .20, np.float64(f)); z = np.where(C > .02, np.maximum(z, base + .008), z)
            if not last and j >= len(rows) - 2:                      # dirt gathered in the corner
                z = np.minimum(z + .0055 * np.maximum(0, .4 + lines(P0, k + 25, 3)), top + .0095)
            T.append(t); Z.append(z); kind.append(1 if j < len(TREAD_ROWS) else 2)
        T, Z = np.array(T), np.array(Z); PP = np.broadcast_to(P0, T.shape).copy(); dark = np.zeros(T.shape)
        for j, (c, slant) in enumerate(s.cracks.get(i, ())):                                # a crack wanders over the whole step and down its riser; one side has sunk a little
            way = slant * (T - T[0]) + .040 * lines(T * 1.0 + j, k + 27, 9) * smooth(0, .06, T - T[0]) + .010 * line(Z, k + 28, 30); far = np.abs(P0 - c); PP += way * np.clip(1 - far / .22, 0, 1) * inner; on = np.clip(1 - far / .0095, 0, 1); Z -= .015 * on * (np.arange(len(T)) > 0)[:, None]; dark = np.maximum(dark, on)
            Z -= .0045 * smooth(0, .001, P0 - c) * np.exp(-np.maximum(P0 - c, 0) / .30) * (np.arange(len(T)) > 2)[:, None]
        PP[:, 0] = s.lo(T[:, 0]); PP[:, -1] = s.hi(T[:, -1]); wide = PP[:, -1] - b; PP += (wide[:, None] > .002) * wide[:, None] * np.clip((P0 - (b - .7)) / .7, 0, 1) * (P0 < b)
        push = PP[:, 0] - a; PP += (push[:, None] > .002) * push[:, None] * np.clip(((a + .7) - P0) / .7, 0, 1) * (P0 > a)      # past a corner the end moves in: its neighbours move along, or the surface would fold over
        step = np.sqrt(np.diff(T, axis=0) ** 2 + np.diff(Z, axis=0) ** 2); A = np.concatenate([np.zeros((1, len(P0))), np.cumsum(step, 0)]); row = np.arange(len(T)); chip = np.broadcast_to(C, T.shape) * ((row >= 3) & (row < 3 + len(TREAD_ROWS)))[:, None]      # from the nose to the last row inside the break
        return dict(T=T, P=PP, Z=Z, A=A, kind=np.array(kind), C=np.broadcast_to(C, T.shape), chip=chip, dark=dark, n1=np.broadcast_to(n1, T.shape), base=base, top=top, H=H, i=i)

    # ------------------------------------------------------------------ the colours
    def colour(s, G):
        """Linear colour of old concrete: dark, mottled, dirt and moss where step and riser meet and along the walls, worn pale edges, fresh stony breaks."""
        T, P, Z = G["T"], G["P"], G["Z"]; x, y = P, T * 1.0 + .7 * Z; k = s.seed; F = lambda c, q, o=4: fbm(x, y, c, k + q, o); mix = lambda a, b, m: a * (1 - m[..., None]) + np.array(b) * m[..., None]; row = np.arange(len(T))[:, None]; riser = G["kind"][:, None] == 0
        low = np.where(riser, np.exp(-np.maximum(Z - G["base"], 0) / .050), np.where(G["i"] < s.n - 1, np.exp(-np.maximum(G["n1"] - T, 0) / .060), 0)); side = np.zeros(T.shape)
        for g, a, b in s.grass:
            w = s.lo(T) if g < 0 else s.hi(T); side = np.maximum(side, np.exp(-np.abs(P - w) / .10) * (T > a - .02) * (T < b + .02))
        big, mid, fine = F(.60, 261, 5), F(.16, 311), F(.05, 272, 2); c = (.52 + .55 * big + .35 * (fine - .5))[..., None] * np.array((.258, .234, .198)); c = mix(c, (.31, .292, .258), smooth(.53, .60, F(.42, 301)) * .50 * ~riser); c = mix(c, (.082, .070, .054), smooth(.52, .68, mid) * .50)
        c = c * np.where(riser[..., None], (.62, .58, .53), 1.0); edge = np.where(row == 3, 1.0, np.where(row == 4, .7, 0)) * (1 - G["C"]); c = mix(c, (.335, .310, .265), edge * smooth(.36, .62, F(.30, 321)) * .60)
        dirt = np.clip(np.maximum(low, side * .9) * (.45 + 1.0 * F(.30, 331)), 0, 1); c = mix(c, (.066, .053, .038), dirt * .88); wet = smooth(.42, .60, F(.75, 341)); moss = np.clip(np.maximum(low * np.where(riser, 1.15, .8), side * .75) * 1.25 * wet * (.55 + .9 * F(.07, 351, 3)), 0, 1); green = mix(np.broadcast_to(np.array((.046, .064, .018)), c.shape), (.098, .118, .036), smooth(.40, .62, F(.06, 361, 2))); c = c * (1 - moss[..., None] * .85) + green * moss[..., None] * .85
        stone = smooth(.38, .64, F(.045, 371, 2)); rough = mix(np.broadcast_to(np.array((.122, .096, .068)), c.shape), (.238, .196, .142), stone); rough = mix(rough, (.066, .056, .042), smooth(.50, .66, F(.20, 381)) * .55); rim = np.where(row == 3 + len(TREAD_ROWS) - 1, .55, 1.0); c = c * (1 - G["chip"][..., None] * .92) + rough * (G["chip"] * rim)[..., None] * .92 + (c * .35) * (G["chip"] * (1 - rim))[..., None] * .92
        return mix(c, (.020, .016, .012), G["dark"] * .92) * np.array(STAIR_TINT)

    # ------------------------------------------------------------------ meshes
    def visible(s):
        """Returns the part, its map coordinates and its colours, both one entry per corner of every face."""
        P, uv, col = H.Part(s.name), [], []; rnd = np.random.default_rng(s.seed + 900); s.log = []; plain, mossy = np.array((.105, .092, .072)) * TINT, np.array((.058, .056, .030)) * TINT

        def grid(G, C, shift):
            T, Q, Z, A = G["T"], G["P"], G["Z"], G["A"]; X = np.stack([*s.at(T, Q), Z], -1); k = len(P.v); ny, nx = T.shape; P.v += [tuple(v) for v in X.reshape(-1, 3).tolist()]; U = np.stack([Q, A], -1)
            for j in range(ny - 1):
                for i in range(nx - 1):
                    a, b, c, d = (j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i); q = [(a, b, c), (a, c, d)] if np.sum((X[a] - X[c]) ** 2) <= np.sum((X[b] - X[d]) ** 2) else [(a, b, d), (b, c, d)]; rough = G["chip"][j:j + 2, i:i + 2].mean() > .55; size = .55 if rough else STAIR_TILE
                    for t in q:
                        t = t if s.hand < 0 else t[::-1]; n = np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]])
                        if n @ n < 1e-14:
                            continue
                        P.f.append(tuple(k + r * nx + e for r, e in t)); P.m.append("StairBroken" if rough else "Stair"); P.smooth.append(True)
                        for e in t:
                            uv.append((U[e] / size + shift).tolist()); col.append(C[e].tolist())

        def flat(pts, want, C=plain):
            """A clean plain face that looks towards want."""
            q = np.array(pts, float); n = np.cross(q[1] - q[0], q[2] - q[0]); q = q if n @ np.array(want, float) > 0 else q[::-1]; w = np.array(want, float); a = np.array([-w[1], w[0], 0]) / max(np.hypot(w[0], w[1]), 1e-9) if abs(w[2]) < .5 else np.array([1.0, 0, 0]); b = np.array([0, 0, 1.0]) if abs(w[2]) < .5 else np.array([0, 1.0, 0]); P.face("Stair", q.tolist(), True); uv.extend([[float(e @ a) / STAIR_TILE, float(e @ b) / STAIR_TILE] for e in q]); col.extend([list(C)] * len(q))
        for i in range(s.n):
            G = s.surface(i, s.columns(i)); grid(G, s.colour(G), rnd.random(2))
            for side, a, b, bottom in s.free:                    # open ends: down from the worn profile, straight below
                e = 0 if side < 0 else -1; T, Q, Z = (G[n][3:, e] for n in "TPZ"); lo, hi = max(a, T[0]), min(b, s.end if i == s.n - 1 else float(G["n1"][0, e]))
                if hi - lo < .004:
                    continue
                tt = np.array([lo, *[t for t in T if lo + .002 < t < hi - .002], hi]); zz = np.interp(tt, T, Z); qq = np.interp(tt, T, Q)
                for m in range(len(tt) - 1):
                    top = [(*s.at(tt[n], qq[n]), zz[n]) for n in (m, m + 1)]; h = min(.15, (min(zz[m], zz[m + 1]) - bottom) * .6); half = [(*q[:2], q[2] - h) for q in top]; low = [(*q[:2], bottom) for q in top]; flat([top[0], half[0], half[1], top[1]], s.across * side); flat([half[0], low[0], low[1], half[1]], s.across * side, mossy)
        for a, b in zip(range(G["T"].shape[1] - 1), range(1, G["T"].shape[1])):                # front of the landing where it ends in the open
            q = [(*s.at(G["T"][-1, c], G["P"][-1, c]), G["Z"][-1, c]) for c in (a, b)]; flat([q[0], (*q[0][:2], q[0][2] - .10), (*q[1][:2], q[1][2] - .10), q[1]], s.up)
        s.extra(G, grid, flat, rnd); s.crumbs(P, uv, col); return P, uv, col

    def extra(s, landing, grid, flat, rnd):
        """Hook for pieces outside the strips of the steps."""

    def piece(s, T, Q, Z):
        """A plain piece of old concrete in the form that colour() and grid() want."""
        T, Q, Z = np.broadcast_arrays(T, Q, Z); z = np.zeros(T.shape); return dict(T=T, P=Q.copy(), Z=Z.copy(), A=np.cumsum(np.concatenate([z[:1], np.diff(T, axis=0)]), 0), kind=np.full(len(T), 2), C=z, chip=z, dark=z, n1=T[-1:] + 0 * T, base=float(Z.min()), top=float(Z.max()), i=s.n)

    def crumbs(s, P, uv, col):
        """Small pieces of concrete below the broken places, at most 1.5 cm high."""
        r = np.random.default_rng(s.seed + 700); n = 0
        for i, L in sorted(s.broken.items()):
            for c, w, d, h in L:
                for _ in range(int(2 + w * 24)):
                    t = s.noses[i] - abs(r.normal(.025, .045)) - .008; a, b = float(s.lo(t)) + .05, float(s.hi(t)) - .05; p = min(max(c + r.normal(0, w * .8), a), b); size = r.uniform(.0045, .0120) * (1.15 if r.random() < .15 else 1); base = s.z0 + s.rise * i - (.004 if i else 0); o = np.array([*s.at(t, p), base + size * .30]); v = r.normal(0, 1, (4, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v = o + v * size * (1, 1, .75); m = v.mean(0); tone = np.array((.17, .152, .125)) * r.uniform(.55, 1.35) * TINT
                    if abs(np.linalg.det(v[1:] - v[0])) < size ** 3 * .25:
                        continue
                    n += 1
                    for f in ((0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)):
                        q = [v[k] for k in f]; q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ (q[0] - m) > 0 else q[::-1]; P.face("StairBroken", q); uv.extend([(e[0] / .55, e[1] / .55 + e[2]) for e in q]); col.extend([tone.tolist()] * 3)
        s.log.append(("crumbs", n))

    def tufts(s):
        """Grass along the walls, thickest in the corners of the steps, a little where a riser meets the tread."""
        P = H.Part(s.name + "_Grass"); r = np.random.default_rng(s.seed + 500)

        def tuft(t, p, z, n, h):
            o = np.array([*s.at(t, p), z])
            for _ in range(n):
                a = r.uniform(0, 6.283); d = np.array([math.cos(a), math.sin(a), 0]); q = o + d * r.uniform(0, .040); L = h * r.uniform(.45, 1.2); w = np.array([-d[1], d[0], 0]) * r.uniform(.0028, .0060); m = q + d * L * .25 + [0, 0, L * .65]; e = q + d * L * .7 + [0, 0, L * .8]; P.face("Weed", [q - w, q + w, m + w * .8, m - w * .8], True); P.face("Weed", [m - w * .8, m + w * .8, e], True)
        for i in range(s.n):
            t0, t1 = s.noses[i], s.end if i == s.n - 1 else s.noses[i + 1]
            for side, a, b in s.grass:
                for _ in range(4):
                    t = t0 + (t1 - t0) * r.uniform(.30, .97); o = r.uniform(.045, .13); keep = r.random() < .66; n, h = int(r.integers(9, 20)), r.uniform(.07, .22)
                    if keep and a + .03 < t < b - .03:
                        tuft(t, (float(s.lo(t)) if side < 0 else float(s.hi(t))) - side * (o + .02), s.top(i) - .006, n, h)
            if i < s.n - 1 and r.random() < .75:
                tuft(t1 - .015, r.uniform(float(s.lo(t1)) + .3, float(s.hi(t1)) - .3), s.top(i) - .004, 7, r.uniform(.04, .09))
        return P

    def walk(s):
        """The straight, undamaged steps: risers, treads and open ends. Only for the collider."""
        P = H.Part(s.name + "_Walk"); at = lambda t, p, z: (*s.at(t, float(p)), z); e = 1e-6

        def put(pts, want):
            q = np.array(pts, float); P.face("Collider", (q if np.cross(q[1] - q[0], q[2] - q[0]) @ np.array(want, float) > 0 else q[::-1]).tolist())
        for i in range(s.n):
            t0, t1 = s.noses[i], s.end if i == s.n - 1 else s.noses[i + 1]; z, low = s.top(i), s.top(i) - s.rise - (.12 if i == 0 else 0); tt = [t0, *sorted(t for t in s.kinks if t0 + .001 < t < t1 - .001), t1]; a, b = s.lo_walk(t0 + e), s.hi(t0 + e); put([at(t0, a, low), at(t0, b, low), at(t0, b, z), at(t0, a, z)], -s.up)
            for a, b in zip(tt, tt[1:]):
                put([at(a, s.lo_walk(a + e), z), at(a, s.hi(a + e), z), at(b, s.hi(b - e), z), at(b, s.lo_walk(b - e), z)], (0, 0, 1))
                for side, f0, f1, bottom in s.free:
                    if a > f0 - .012 and b < f1 + .002:
                        w = s.lo_walk if side < 0 else s.hi; put([at(a, w(a + e), z), at(a, w(a + e), bottom), at(b, w(b - e), bottom), at(b, w(b - e), z)], s.across * side)
        a, b = s.lo_walk(s.end - e), s.hi(s.end - e); put([at(s.end, a, z), at(s.end, b, z), at(s.end, b, z - .10), at(s.end, a, z - .10)], s.up); s.extra_walk(put); return P

    def extra_walk(s, put):
        """Hook, as extra()."""


class FirstStair(WornStair):
    """S1_STAIR_1: t = x - 19.15, p = y. Its own pieces: the corner of step 4 behind the wall of S1_A1, the curb under the old ground of the upper street (y = 15.65), the strip into the barred passage, and the run-out over the paving at x = 22.0."""
    X, WALL, CORNER, SOUTH, NORTH = 19.15, 16.4, 20.2, 15.65, 19.0

    @classmethod
    def make(cls, data, edges):
        X = cls.X; step5 = 1.279; inside = .03; s = cls.of(data, "S1_Stair1", lambda t, p: (X + t, p + 0 * t), lambda x, y: (x - X, y), lambda t: np.where(np.asarray(t) < step5 - .02, cls.WALL - inside, cls.SOUTH), lambda t: cls.NORTH + inside + 0 * np.asarray(t), [(-1, step5, 2.85, 1.70)], {1: [(17.42, .10)], 3: [(17.05, -.12)], 5: [(17.75, .15)]}, [(-1, 0, 1.05), (1, 0, 2.05)], 47,
                                                               lo_walk=lambda t: np.where(np.asarray(t) < cls.CORNER - X, cls.WALL - inside, cls.SOUTH), kinks=(cls.CORNER - X,)); s.edges = edges; return s

    def south(s):
        """Points of the old ground along y = 15.65."""
        q = s.edges["south"]; return list(zip(q["x"], q["z"]))

    def run_out(s, z0):
        """Rows x columns over the paving: from the end of the landing (heights z0 at the places y) down to 3 mm above the old ground."""
        e = s.edges; y = np.array([17.45, 17.55, 17.65, 17.75, 17.9, 18.1, 18.4, 18.7, 18.95, 19.10]); u = np.array([0, .25, .5, .75, 1.0])[:, None]; g = np.interp(y, e["east"]["y"], e["east"]["z"]) * (1 - u) + np.interp(y, e["east_end"]["y"], e["east_end"]["z"]) * u; return s.end + .36 * u, y, g + .003 + (z0(y) - g[0] - .003) * (1 - u)

    def extra(s, landing, grid, flat, rnd):
        X = s.X; z = s.top(3); t = np.linspace(s.CORNER - .03 - X, s.noses[4] + .014, 7)[:, None]; p = np.linspace(s.SOUTH, s.WALL + .012, 14)[None]; G = s.piece(t, p, z - .0035 + .004 * (noise(p + 0 * t, t + 0 * p, .09, 5) - .5)); G.update(i=3, n1=G["T"] * 0 + s.noses[4], base=z); grid(G, s.colour(G), rnd.random(2))
        for (a, za), (b, zb) in zip(s.south(), s.south()[1:]):
            y = s.SOUTH + .0095; flat([(a, y, za), (b, y, zb), (b, y, zb - .22), (a, y, za - .22)], (0, 1, 0))
        q = np.linspace(s.CORNER + .001 - X, s.end, 6)[:, None]; p = np.array([[s.NORTH + .012, 19.06, 19.10]]); G = s.piece(q, p, s.top(6) - .0025); grid(G, s.colour(G), rnd.random(2))
        for a, b in zip(q[:-1, 0], q[1:, 0]):
            flat([(X + a, 19.10, s.top(6) - .0025), (X + b, 19.10, s.top(6) - .0025), (X + b, 19.10, s.top(6) - .15), (X + a, 19.10, s.top(6) - .15)], (0, 1, 0))
        t, p, z = s.run_out(lambda y: np.interp(y, landing["P"][-1], landing["Z"][-1])); G = s.piece(t, p[None], z); grid(G, s.colour(G), rnd.random(2))
        for e, want in ((0, (0, -1, 0)), (-1, (0, 1, 0))):
            for m in range(len(t) - 1):
                q = [(X + t[n, 0], p[e], z[n, e]) for n in (m, m + 1)]; flat([q[0], (*q[0][:2], q[0][2] - .04), (*q[1][:2], q[1][2] - .04), q[1]], want)
        for m in range(len(p) - 1):
            q = [(X + t[-1, 0], p[n], z[-1, n]) for n in (m, m + 1)]; flat([q[0], (*q[0][:2], q[0][2] - .02), (*q[1][:2], q[1][2] - .02), q[1]], (1, 0, 0))

    def extra_walk(s, put):
        X = s.X; top = s.top(6)
        for (a, za), (b, zb) in zip(s.south()[::3], s.south()[3::3]):
            y = s.SOUTH + .0095; put([(a, y, za), (b, y, zb), (b, y, zb - .22), (a, y, za - .22)], (0, 1, 0))
        put([(s.CORNER + 1.0, 19.0, top), (X + s.end, 19.0, top), (X + s.end, 19.10, top), (s.CORNER + 1.0, 19.10, top)], (0, 0, 1)); t, p, z = s.run_out(lambda y: top + 0 * y)
        for a in range(len(t) - 1):
            for b in range(len(p) - 1):
                q = [(X + t[i, 0], p[j], z[i, j]) for i, j in ((a, b), (a, b + 1), (a + 1, b + 1), (a + 1, b))]; put(q[:3], (0, 0, 1)); put([q[0], q[2], q[3]], (0, 0, 1))

    def footprint(s):
        """Convex pieces that the old and new ground lose, 1 cm inside the open edges."""
        a = .010; r = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; return [r(s.X + a, s.WALL - .10, s.CORNER + .03, 19.10), r(s.CORNER - .02, s.SOUTH + a, 22.0 - a, 19.10)]


class SecondStair(WornStair):
    """S1_STAIR_2 between S1_E1 (left when climbing) and S1_E2. The sides follow the walls; steps 1 and 2, 10 and 11 stand free past the corners of S1_E1, step 1 also past the corner of S1_E2."""

    @classmethod
    def make(cls, data, frame, e1, e2):
        """frame: Steps with the middle line of the plan. e1, e2: polygons of the two houses."""
        loc = lambda q: tuple(float(c) for c in frame.local(*q)); (a, pa), (b, pb), (c, pc), (d, pd), (e, pe) = loc(e1[2]), loc(e1[3]), loc(e2[0]), loc(e2[6]), loc(e2[5]); inside = .03; left = float(frame.local(*data["steps"][0]["front_edge_xy"][0])[1]); right = float(frame.local(*data["steps"][0]["front_edge_xy"][1])[1])

        def lo(t):
            t = np.asarray(t, float); return np.where(t < a, left, np.where(t > b, pb, pa + (pb - pa) * (t - a) / (b - a) - inside * smooth(a, a + .03, t) * (1 - smooth(b - .010, b, t))))

        def hi(t):
            t = np.asarray(t, float); return np.where(t < c, right, np.where(t < d, pc + (pd - pc) * (t - c) / (d - c), pd + (pe - pd) * (t - d) / (e - d)) + inside * smooth(c, c + .03, t))
        s = cls.of(data, "S1_Stair2", lambda t, p: tuple(frame.foot[k] + frame.dir[k] * t + frame.side[k] * p for k in (0, 1)), lambda x, y: frame.local(x, y), lo, hi, [(-1, -.02, a, 2.10), (1, -.02, c, 2.20), (-1, b, 4.24, 3.90)], {0: [(-.42, .16)], 2: [(.55, -.10)], 5: [(-1.05, .14)], 8: [(.62, .10)]}, [(-1, a + .05, b), (1, c + .02, d)], 11, kinks=(a, a + .03, c, c + .03, b - .010, b, d)); s.corners = (a, b, c, d, lambda t: pd + (pe - pd) * (t - d) / (e - d)); return s

    def footprint(s):
        a, b, c, d, wall = s.corners; i = .006; L, R = float(s.lo(0)), float(s.hi(0)); end = s.end - i; q = [[(i, L + i), (i, R - i), (a + .02, R - i), (a + .02, L + i)], [(a, -1.95), (a, R + .03), (b - .02, R + .03), (b - .02, -1.95)], [(b - .04, float(s.lo(b + .1)) + i), (b - .04, R + .03), (end, R + .03), (end, float(s.lo(b + .1)) + i)], [(d, R), (d, R + .04), (end, wall(end) + .04), (end, R)]]
        out = []
        for g in q:
            g = [tuple(float(v) for v in s.at(*p)) for p in g]; area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(g, g[1:] + g[:1])); out.append(g if area > 0 else g[::-1])
        return out


def cut_part(P, polygons):
    """Cuts convex polygons (counter-clockwise, seen from above) out of a ground mesh: faces outside stay as they are, the others lose what lies inside."""
    v = np.array(P.v)[:, :2]; new = {}; F, M, S = [], [], []
    polygons = [np.array(q, float) for q in polygons]

    def point(p):
        k = tuple(round(c, 6) for c in p)
        if k not in new:
            new[k] = len(P.v); P.v.append(tuple(p))
        return new[k]
    for f, m, s in zip(P.f, P.m, P.smooth):
        parts = [[(i, np.array(P.v[i])) for i in f]]; touched = False
        for Q in polygons:
            lo, hi = Q.min(0), Q.max(0); out = []
            for g in parts:
                xy = np.array([q[1][:2] for q in g])
                if (xy.max(0) <= lo).any() or (xy.min(0) >= hi).any():
                    out.append(g); continue
                rest, pieces = g, []
                for a, b in zip(Q, np.roll(Q, -1, 0)):
                    n = np.array([b[1] - a[1], a[0] - b[0]]) / math.dist(a, b); d = [float((q[1][:2] - a) @ n) for q in rest]; o, inn = [], []      # d > 0: outside this edge
                    for k in range(len(rest)):
                        q, r, dq, dr = rest[k], rest[(k + 1) % len(rest)], d[k], d[(k + 1) % len(rest)]
                        if dq >= -1e-9:
                            o.append(q)
                        if dq <= 1e-9:
                            inn.append(q)
                        if (dq > 1e-9 and dr < -1e-9) or (dq < -1e-9 and dr > 1e-9):
                            x = (None, q[1] + (r[1] - q[1]) * dq / (dq - dr)); o.append(x); inn.append(x)
                    area = lambda g: 0 if len(g) < 3 else abs(sum((g[k][1][0] - g[0][1][0]) * (g[k + 1][1][1] - g[0][1][1]) - (g[k][1][1] - g[0][1][1]) * (g[k + 1][1][0] - g[0][1][0]) for k in range(1, len(g) - 1))) / 2
                    if area(o) > 1e-9:
                        pieces.append(o)
                    rest = inn
                    if area(rest) < 1e-9:
                        rest = None; break
                if rest is None:                                     # nothing of this face lies inside
                    out.append(g)
                else:
                    touched = True; out += pieces
            parts = out
        if not touched:
            F.append(f); M.append(m); S.append(s); continue
        for g in parts:
            ids = [i if i is not None else point(p) for i, p in g]; ids = [i for k, i in enumerate(ids) if i != ids[k - 1]]
            for k in range(1, len(ids) - 1):
                t = (ids[0], ids[k], ids[k + 1])
                if len(set(t)) == 3 and np.linalg.norm(np.cross(np.subtract(P.v[t[1]], P.v[t[0]]), np.subtract(P.v[t[2]], P.v[t[0]]))) > 1e-10:
                    F.append(t); M.append(m); S.append(s)
    use = sorted({i for f in F for i in f}); at = {i: k for k, i in enumerate(use)}; P.v = [P.v[i] for i in use]; P.f = [tuple(at[i] for i in f) for f in F]; P.m, P.smooth = M, S; return P


def build_painted(P, coll, mats, uv, col):
    """Builds the part with its colours; edges sharper than 26 degrees stay hard."""
    ob = P.build(coll, mats, uv); me = ob.data; a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); c = np.ones((len(col), 4), "f4"); c[:, :3] = np.clip(np.array(col) / COLOUR, 0, 1); a.data.foreach_set("color", c.ravel()); me.set_sharp_from_angle(angle=math.radians(26)); return ob


# ================================================================================================ the joint between the test corner (north) and the lower lane (south)
class LowerLane:
    """Everything both generators must know so that the two grounds meet without a joint: the recipe of the lower lane, its height, and the shared edges y = 32.4 and x = 15.6."""

    def __init__(self, layout, corner_layout, mockup, ground, stairs, edges):
        L = layout["lane"]; self.rect = L["rect_xy"]; self.south, self.east = L["without_rect_xy"][1], L["without_rect_xy"][2]; q = L["paint"]; c = {h["id"]: h["polygon_xy"] for h in corner_layout["houses"]}; self.ground = ground
        self.new = [h["polygon_xy"] for h in layout["houses"]]; self.old = [[(w["lane_wall_x"], w["y"][0]), (21.2, w["y"][0]), (21.2, w["y"][1]), (w["lane_wall_x"], w["y"][1])] for w in layout["existing_houses"]]; self.walls = self.new + self.old + [c["S1_E1"], c["S1_E2"]]
        self.recipe = dict(walls=self.walls, pours=q["pours_y_tone_warm_level"], patches=q["patches_x_y_rx_ry_angle_tone_warm_seed"], broken=q["broken_x_y_rx_ry_angle_seed"], cracks=q["cracks_points_width_seed"], slope_x=15.5, trail=(15.6, .38), trail_end=(31.7, 32.3))
        s = {s["id"]: s for s in mockup["stairs"]}; self.up = Steps(s["S1_STAIR_2"]["start"], s["S1_STAIR_2"]["end"], s["S1_STAIR_2"]["risers"]); t = s["S1_STAIR_1"]; self.first = Steps(t["end"], t["start"], t["risers"])
        d = {q["id"]: q for q in stairs["stairs"]}; self.stair1, self.stair2 = FirstStair.make(d["S1_STAIR_1"], edges), SecondStair.make(d["S1_STAIR_2"], self.up, c["S1_E1"], c["S1_E2"]); self.foot = d["S1_STAIR_2"]["steps"][0]["front_edge_xy"]; self.head = [self.stair2.at(self.stair2.end, float(f(self.stair2.end))) for f in (self.stair2.lo, self.stair2.hi)]
        b = self.stair2.corners[1]; self.beside = [tuple(float(c) for c in self.stair2.at(t, float(self.stair2.lo(b + .1)) - .02)) for t in (b, self.stair2.noses[10])]
        self.shared = [((12.9, self.south), (self.east, self.south)), ((self.east, self.south), (self.east, 34.4))]

    def joint(self, x, y):
        """Metres to the shared edges."""
        return np.minimum(*(segment_distance(x, y, a, b) for a, b in self.shared))

    def open_edge(self, x, y):
        """Metres to the edges where the lane still meets the grey ground; behind gate d it may run out faster."""
        return np.minimum(y - self.rect[1], (self.rect[3] - y) * 2.5)      # in the east it ends at the first stair, not in the open

    DOOR = ((12.84, 31.08), (12.985, 31.87))                      # sill of S1_E1, 2.40

    def meet_stairs(self, x, y, z):
        """Ground height z changed so that it meets both stairs: 1.35 at the first riser, 2.50 at the first riser of the second stair but low at the door of S1_E1, lower than the free end of its tenth step, and flush with its landing. Nothing changes 0.6 m away from them."""
        near = lambda q, r: 1 - smooth(.03, r, segment_distance(x, y, *q)); z = z + (1.35 - z) * near(((FirstStair.X, 16.4), (FirstStair.X, 19.0)), .58); z = z + (2.50 - z) * near(self.foot, .58) * smooth(.10, .46, segment_distance(x, y, *self.DOOR)); low = 1 - smooth(.10, .42, segment_distance(x, y, *self.beside)); z = z + (np.minimum(z, self.stair2.top(9) - .035) - z) * low; return z + (self.stair2.top(10) - .003 - z) * near(self.head, .55) * (1 - low)

    def calm(self, x, y):
        """0 on the ramps and the landing of the second stair, where the ground has no relief, 1 from 0.35 m on."""
        S = self.up; t, p = S.local(x, y); q = np.abs(p); away = np.maximum.reduce([-.10 - t, t - S.run - .02, q - 2.05, np.zeros_like(t)]); land = np.maximum(np.maximum(S.run - t, t - S.run - .48), q - 1.15); return smooth(0, .35, np.minimum(away, np.maximum(land, 0)))

    def height(self, F, h):
        z = height(F, h, self.ground["lane"], self.ground["lane_origin"][:2], float(self.ground["lane_origin"][2]), lambda x, y: self.calm(x, y) * smooth(0, .3, np.minimum(self.open_edge(x, y), self.rect[2] - x))); return lambda x, y, relief=True: self.meet_stairs(np.asarray(x, float), np.asarray(y, float), z(x, y, relief))

    def fitted(self, Z, tree, reach=.4):
        """Z corrected near the shared edges so that it meets the finished surface of the corner (tree) exactly; the correction runs out over reach metres."""
        at = lambda x, y: tree.ray_cast(Vector((x, y, 20)), Vector((0, 0, -1)))[0]; xs, ys = np.arange(13.0, self.east - .001, .0025), np.arange(self.south + .001, 34.4, .0025); a, b = ([(lambda h: h.z - float(Z(x, y)) if h else 0.0)(at(x, y)) for x, y in q] for q in (((x, self.south + 2e-5) for x in xs), ((self.east - 2e-5, y) for y in ys)))

        def z(x, y, relief=True):
            x, y = np.asarray(x, float), np.asarray(y, float); south = np.interp(x, xs, a, right=0) * (1 - smooth(0, reach, self.south - y)) * (x <= self.east + 1e-9) * (y <= self.south + 1e-9); return Z(x, y, relief) + south + np.interp(y, ys, b, left=0, right=0) * (1 - smooth(0, reach, x - self.east)) * (x >= self.east - 1e-9) * (y > self.south)
        return z

    def joint_normal(self, Z):
        """For set_normals: the common normal of both grounds on the shared edges."""
        def at(x, y, z):
            on = abs(y - self.south) < 1e-5 and 12.9 < x < self.east + 1e-5 or abs(x - self.east) < 1e-5 and self.south - 1e-5 < y < 34.4; return slope_normal(Z, x, y) if on and abs(z - float(Z(x, y))) < .006 else None
        return at
