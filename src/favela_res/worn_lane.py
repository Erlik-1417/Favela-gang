"""Worn, patched concrete lanes and cracked plaster for Scene 1 (A-SCENE1-LANE-01).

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


def steps_paint(x, y, occ, worn):
    """Colour of old concrete steps: darker, dirt in the inner corners (occ), worn edges (worn), a few cement repairs. Same recipe as the second stair."""
    f3 = lambda *a: np.array(a, "f4"); mix = lambda a, b, m: a * (1 - m[..., None]) + b * m[..., None]; F = lambda *a: fbm(x, y, *a); st2, st3 = F(.16, 311, 4), F(.45, 321, 4)
    c = (.55 + .48 * F(.55, 261, 6) + .2 * F(.07, 272, 3))[..., None] * f3(.235, .205, .165); c = mix(c, f3(.30, .28, .245), smooth(.54, .57, F(.9, 301, 5)) * .55); c = mix(c, f3(.085, .068, .050), np.clip(occ * (.55 + .9 * st3), 0, 1))
    c = mix(c, f3(.075, .062, .050), smooth(.58, .72, st2) * .40); c = mix(c, f3(.33, .30, .255), worn * smooth(.38, .62, st3) * .55); return c * (.82 + .36 * noise(x, y, .011, 271))[..., None], (st2 - .5) * .004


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


def steps_skin(name, mat, S, last_z, floor_z, tread_at, riser_at, cheek_at, uv):
    """The steps as one painted skin over the old boxes. tread_at(t, p), riser_at(i, p, h), cheek_at(side, t, d) give the place in the map (metres) of a point on a tread, h above the foot of riser i, d below the top of a step side; uv(x, y) turns it into map coordinates."""
    P, out = H.Part(name), []; b = .010; at = lambda t, p, z: (*(S.foot[:2] + S.dir * t + S.side * p), z)

    def put(pts, q, want):
        a = np.array(pts); n = np.cross(a[1] - a[0], a[2] - a[0])
        if n @ np.array(want) < 0:
            pts, q = pts[::-1], q[::-1]
        P.face(mat, pts); out.extend(uv(*c) for c in q)
    for i in range(S.risers):
        last = i == S.risers - 1; t = S.tread * i; top = last_z if last else S.foot[2] + S.rise * (i + 1); lo = S.foot[2] + S.rise * i - (.10 if i == 0 else 0); h = top - lo; w = S.half; W = S.landing[0] if last else w; t1 = t + (S.landing[1] if last else S.tread); front = (*-S.dir, 0)
        put([at(t, w, lo), at(t, -w, lo), at(t, -w, top - b), at(t, w, top - b)], [riser_at(i, w, 0), riser_at(i, -w, 0), riser_at(i, -w, h - b), riser_at(i, w, h - b)], front)
        put([at(t, w, top - b), at(t, -w, top - b), at(t + b, -w, top), at(t + b, w, top)], [riser_at(i, w, h - b), riser_at(i, -w, h - b), riser_at(i, -w, h), riser_at(i, w, h)], (*-S.dir, 1))
        q = [(t + b, W), (t + b, -W), (t1, -W), (t1, W)]; put([at(*c, top) for c in q], [tread_at(*c) for c in q], (0, 0, 1))
        for s in (-1, 1):
            d = min(.9, top - floor_z); c = [(t, d), (t1, d), (t1, 0), (t + b, 0), (t, b)]; put([at(a, s * W, top - e) for a, e in c], [cheek_at(s, a, e) for a, e in c], (*(S.side * s), 0))
            if last:                                             # the wider landing also shows its front on both sides
                put([at(t, s * w, top - .3), at(t, s * W, top - .3), at(t, s * W, top - b), at(t, s * w, top - b)], [cheek_at(s, t + e, d) for e, d in ((0, .3), (W - w, .3), (W - w, b), (0, b))], front); put([at(t, s * w, top - b), at(t, s * W, top - b), at(t + b, s * W, top), at(t + b, s * w, top)], [cheek_at(s, t + e, d) for e, d in ((0, b), (W - w, b), (W - w, 0), (0, 0))], (*-S.dir, 1))
    return P, out


# ================================================================================================ the joint between the test corner (north) and the lower lane (south)
class LowerLane:
    """Everything both generators must know so that the two grounds meet without a joint: the recipe of the lower lane, its height, and the shared edges y = 32.4 and x = 15.6."""

    def __init__(self, layout, corner_layout, mockup, ground):
        L = layout["lane"]; self.rect = L["rect_xy"]; self.south, self.east = L["without_rect_xy"][1], L["without_rect_xy"][2]; q = L["paint"]; c = {h["id"]: h["polygon_xy"] for h in corner_layout["houses"]}; self.ground = ground
        self.new = [h["polygon_xy"] for h in layout["houses"]]; self.old = [[(w["lane_wall_x"], w["y"][0]), (21.2, w["y"][0]), (21.2, w["y"][1]), (w["lane_wall_x"], w["y"][1])] for w in layout["existing_houses"]]; self.walls = self.new + self.old + [c["S1_E1"], c["S1_E2"]]
        self.recipe = dict(walls=self.walls, pours=q["pours_y_tone_warm_level"], patches=q["patches_x_y_rx_ry_angle_tone_warm_seed"], broken=q["broken_x_y_rx_ry_angle_seed"], cracks=q["cracks_points_width_seed"], slope_x=15.5, trail=(15.6, .38), trail_end=(31.7, 32.3))
        s = {s["id"]: s for s in mockup["stairs"]}; self.up = Steps(s["S1_STAIR_2"]["start"], s["S1_STAIR_2"]["end"], s["S1_STAIR_2"]["risers"]); t = s["S1_STAIR_1"]; self.first = Steps(t["end"], t["start"], t["risers"])
        self.shared = [((12.9, self.south), (self.east, self.south)), ((self.east, self.south), (self.east, 34.4))]

    def joint(self, x, y):
        """Metres to the shared edges."""
        return np.minimum(*(segment_distance(x, y, a, b) for a, b in self.shared))

    def open_edge(self, x, y):
        """Metres to the edges where the lane still meets the grey ground; behind gate d it may run out faster."""
        return np.minimum.reduce([self.rect[2] - x, y - self.rect[1], (self.rect[3] - y) * 2.5])

    def calm(self, x, y):
        """0 on the ramps and the landing of the second stair, where the ground has no relief, 1 from 0.35 m on."""
        S = self.up; t, p = S.local(x, y); q = np.abs(p); away = np.maximum.reduce([-.10 - t, t - S.run - .02, q - 2.05, np.zeros_like(t)]); land = np.maximum(np.maximum(S.run - t, t - S.run - .48), q - 1.15); return smooth(0, .35, np.minimum(away, np.maximum(land, 0)))

    def height(self, F, h):
        return height(F, h, self.ground["lane"], self.ground["lane_origin"][:2], float(self.ground["lane_origin"][2]), lambda x, y: self.calm(x, y) * smooth(0, .3, self.open_edge(x, y)))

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
