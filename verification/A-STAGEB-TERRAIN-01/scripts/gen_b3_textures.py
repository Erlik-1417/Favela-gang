"""A-STAGEB-TERRAIN-01: deterministic procedural textures for Stage B3 (numpy only; run with Blender 5.3's bundled python).

  T_B3_GrassGround_BaseColor.png   512^2 RGB, tileable  - short humid Rio hillside grass / moss over soil (splat B layer)
  T_B3_Leaf_Banana.png             256 x 1024 RGBA      - one banana leaf blade: u across (0..1, midrib at 0.5), v base (0) -> tip (1);
                                                           alpha = wind tears along the lateral veins + ragged dry tip (alpha-clipped)
  T_B3_Foliage_Atlas.png           1024^2 RGBA, 4 cells - (0,0) samambaia fern frond, (1,0) broadleaf shrub cluster,
                                                           (0,1) bougainvillea leaves + bracts, (1,1) mangueira leaf cluster
Palette: muted Rio greens (never neon), measured against the Stage B1 ACES grade: base greens ~#4d6136 .. #7a8a4a, dry tips #a08d5a,
bougainvillea bracts muted magenta / coral #b4507a / #c0606a.

    "<blender>/5.3/python/bin/python.exe" gen_b3_textures.py --out <Assets/Favela/Textures/StageB3> --report <json>
"""
import argparse, hashlib, json, math, struct, zlib
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--report", required=True)
a = ap.parse_args()
OUT = Path(a.out)
OUT.mkdir(parents=True, exist_ok=True)
SEED = 20261213


def write_png(path, arr):
    arr = np.ascontiguousarray(arr)
    h, w, c = arr.shape
    raw = b"".join(b"\x00" + arr[r].tobytes() for r in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    Path(path).write_bytes(data)


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def tile_noise(n, period, seed):
    """tileable value noise on an n x n grid with `period` cells per side."""
    r = np.random.default_rng(seed).random((period, period))
    x = np.arange(n) * period / n
    i0 = np.floor(x).astype(int)
    f = x - i0
    f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % period
    A = r[i0][:, i0] * (1 - f)[None, :] + r[i0][:, i1] * f[None, :]
    B = r[i1][:, i0] * (1 - f)[None, :] + r[i1][:, i1] * f[None, :]
    return A * (1 - f)[:, None] + B * f[:, None]


def tile_fbm(n, base, seed, octs=5):
    s, amp, tot = 0.0, 0.5, 0.0
    for o in range(octs):
        s = s + amp * tile_noise(n, base * 2 ** o, seed + o * 31)
        tot += amp
        amp *= 0.5
    return s / tot


rep = {"files": {}}

# ------------------------------------------------------------------------------------------------ grass ground (tileable)
N = 512
rng = np.random.default_rng(SEED)
g_lo, g_mid, g_hi, dry, soil = hexc("#3f5030"), hexc("#5b6c3c"), hexc("#7b8a4c"), hexc("#9a8a5c"), hexc("#6e5740")
m = tile_fbm(N, 4, SEED)
fine = tile_fbm(N, 32, SEED + 7, 3)
col = g_lo[None, None] * (1 - m[..., None]) + g_hi[None, None] * m[..., None]
col = col * (0.80 + 0.40 * fine[..., None])
# blade strokes: short vertical-ish streaks (tileable by wrapping)
img = col.copy()
for k in range(9000):
    x, y = rng.integers(0, N, 2)
    L_ = rng.integers(3, 9)
    ang = rng.normal(0, 0.5)
    c = g_hi * rng.uniform(0.9, 1.25) if rng.random() < 0.6 else g_lo * rng.uniform(0.7, 0.95)
    if rng.random() < 0.08:
        c = dry * rng.uniform(0.9, 1.1)
    for t in range(L_):
        xx, yy = int(x + t * math.sin(ang)) % N, int(y + t * math.cos(ang)) % N
        img[yy, xx] = img[yy, xx] * 0.35 + c * 0.65
# soil peeks
peek = tile_fbm(N, 8, SEED + 99, 4)
pk = np.clip((peek - 0.66) * 5, 0, 1)[..., None]
img = img * (1 - pk) + soil[None, None] * (0.8 + 0.3 * fine[..., None]) * pk
write_png(OUT / "T_B3_GrassGround_BaseColor.png", np.round(np.clip(img, 0, 1) * 255).astype(np.uint8))

# ------------------------------------------------------------------------------------------------ banana leaf (256 x 1024)
Wd, Hd = 256, 1024
u = (np.arange(Wd) + 0.5) / Wd
v = (np.arange(Hd) + 0.5) / Hd
U, V = np.meshgrid(u, v)                     # [row=v, col=u]
side = np.abs(U - 0.5) * 2                   # 0 midrib .. 1 edge
# blade outline: wide elliptical leaf, slightly narrower base, blunt tip
half = np.clip(np.sin(np.clip(V, 0, 1) * math.pi) ** 0.55 * (0.92 + 0.08 * V), 0, 1)
inside = side < half
leaf_dark, leaf_mid, leaf_lite, rib, edge_dry = hexc("#435a2e"), hexc("#5f7a3a"), hexc("#7e9550"), hexc("#a9b27a"), hexc("#9c8650")
t = np.clip(side / np.maximum(half, 1e-3), 0, 1)
col = leaf_mid[None, None] * (1 - t[..., None] * 0.35) + leaf_dark[None, None] * (t[..., None] * 0.35)
col = col * (0.88 + 0.24 * V[..., None])                                  # lighter toward the tip
# lateral veins: parallel lines slanting from the midrib outward/upward
vein_phase = (V * 140 - side * 18)
veins = (np.abs(np.sin(vein_phase * math.pi)) ** 18)
col = col * (1 - 0.10 * veins[..., None]) + leaf_lite[None, None] * 0.10 * veins[..., None]
midrib = np.exp(-((U - 0.5) / 0.018) ** 2)
col = col * (1 - midrib[..., None] * 0.75) + rib[None, None] * midrib[..., None] * 0.75
# dry, yellowed edges and tip (old leaves in Rio are always tattered and sun-burnt at the margin)
rngb = np.random.default_rng(SEED + 3)
nb = np.interp(V[:, 0], np.linspace(0, 1, 40), rngb.random(40))[:, None]
dry_w = np.clip((t - (0.80 - 0.15 * nb)) * 6, 0, 1) + np.clip((V - 0.90) * 9, 0, 1)
col = col * (1 - dry_w[..., None] * 0.7) + edge_dry[None, None] * dry_w[..., None] * 0.7
# tears: cuts along the lateral vein direction from the edge toward the midrib (classic split banana leaf)
alpha = inside.astype(np.float64)
ntear = 26
for k in range(ntear):
    v0 = rngb.uniform(0.12, 0.95)
    sd = 1 if k % 2 == 0 else -1
    depth = rngb.uniform(0.35, 0.92)
    width = rngb.uniform(0.0025, 0.006)
    # tear line: v = v0 + (side_edge - side) * slant, on one half
    on_side = (np.sign(U - 0.5) == sd)
    line_v = v0 + (1 - side) * 0.0 + side * 0.11
    dist = np.abs(V - line_v)
    cut = on_side & (side > (1 - depth) * half) & (dist < width * (0.5 + side))
    alpha[cut] = 0
tip = (V > 0.955) & inside
alpha[tip] = (rngb.random((tip.sum(),)) > 0.45).astype(float)
alpha[midrib > 0.5] = np.where(inside[midrib > 0.5], 1.0, 0.0)          # the midrib never tears
rgba = np.dstack([np.clip(col, 0, 1), alpha])
write_png(OUT / "T_B3_Leaf_Banana.png", np.round(rgba[::-1] * 255).astype(np.uint8))   # row 0 = tip (v = 1)

# ------------------------------------------------------------------------------------------------ foliage atlas (1024^2, 4 cells of 512)
C = 512
atlas = np.zeros((2 * C, 2 * C, 4))


def leaf_shape(X, Y, cx, cy, ang, L_, Wl, pointed=1.0):
    """ellipse-ish leaf; returns (mask, t_along, side)."""
    ca, sa = math.cos(ang), math.sin(ang)
    lx = (X - cx) * ca + (Y - cy) * sa
    ly = -(X - cx) * sa + (Y - cy) * ca
    tl = lx / L_
    prof = np.clip(np.sin(np.clip(tl, 0, 1) * math.pi), 0, 1) ** pointed * Wl
    m_ = (tl >= 0) & (tl <= 1) & (np.abs(ly) < prof)
    return m_, tl, np.abs(ly) / np.maximum(prof, 1e-4)


def cell(ix, iy, img):
    # atlas cell (ix, iy) in UV space: u in [ix/2, ix/2+0.5], v in [iy/2, ...]; PNG rows are flipped at the end
    atlas[iy * C:(iy + 1) * C, ix * C:(ix + 1) * C] = img


cc = (np.arange(C) + 0.5) / C
X, Y = np.meshgrid(cc, cc)                  # [row=y(v), col=x(u)] in 0..1

# (0,0) samambaia fern frond: rachis along v from 0.04 to 0.97, pinnae alternating, tapering toward the tip
r0 = np.random.default_rng(SEED + 11)
img = np.zeros((C, C, 4))
fern_a, fern_b = hexc("#4b6532"), hexc("#6f8a44")
rach = (np.abs(X - 0.5) < 0.008 + 0.006 * (1 - Y)) & (Y > 0.03) & (Y < 0.97)
img[rach] = np.r_[hexc("#5d6b3a"), 1]
for k in range(30):
    y0 = 0.06 + k * 0.03
    span = 0.46 * (1 - (y0 - 0.06) / 0.95) ** 0.8 + 0.04
    for sd in (-1, 1):
        ang = math.radians(90 - 28) if sd > 0 else math.radians(90 + 28)
        mm, tl, sdd = leaf_shape(X, Y, 0.5, y0 + 0.004 * sd, (0 if sd > 0 else math.pi) + sd * math.radians(28), span, 0.016 + 0.008 * (1 - y0), 0.7)
        # lobed pinna edge
        lobes = 0.75 + 0.25 * np.abs(np.sin(tl * 26))
        mm &= sdd < lobes
        c = fern_a * (1 - tl[..., None]) + fern_b * tl[..., None]
        c = c * r0.uniform(0.92, 1.08)
        img[mm, :3] = c[mm]
        img[mm, 3] = 1
cell(0, 0, img)

# (1,0) broadleaf shrub cluster: 9 overlapping elliptic leaves radiating from the bottom centre
img = np.zeros((C, C, 4))
r1 = np.random.default_rng(SEED + 12)
sh_a, sh_b, sh_rib = hexc("#41592f"), hexc("#6b8445"), hexc("#8b9a62")
order = sorted(range(9), key=lambda k: r1.random())
for k in order:
    ang = math.radians(25 + k * 16 + r1.normal(0, 5))
    L_ = r1.uniform(0.48, 0.62)
    mm, tl, sdd = leaf_shape(X, Y, 0.5 + r1.normal(0, 0.02), 0.06, ang, L_, 0.11, 0.85)
    shade = r1.uniform(0.85, 1.1)
    c = (sh_a * (1 - tl[..., None]) + sh_b * tl[..., None]) * shade
    c = c * (1 - 0.18 * sdd[..., None])
    rb = sdd < 0.06
    c[rb] = sh_rib * shade
    img[mm, :3] = c[mm]
    img[mm, 3] = 1
cell(1, 0, img)

# (0,1) bougainvillea: small leaves + clusters of papery bracts (muted magenta / coral) along a few twigs
img = np.zeros((C, C, 4))
r2 = np.random.default_rng(SEED + 13)
bl_a, bl_b = hexc("#3f5a2f"), hexc("#5d773d")
br_a, br_b, br_c = hexc("#a8436f"), hexc("#bf5b80"), hexc("#c66a66")
for k in range(70):
    cx, cy = r2.uniform(0.08, 0.92), r2.uniform(0.08, 0.92)
    mm, tl, sdd = leaf_shape(X, Y, cx, cy, r2.uniform(0, 6.28), r2.uniform(0.07, 0.11), 0.035, 0.9)
    c = (bl_a * (1 - tl[..., None]) + bl_b * tl[..., None]) * r2.uniform(0.85, 1.1)
    img[mm, :3] = c[mm]
    img[mm, 3] = 1
for k in range(46):
    cx, cy = r2.uniform(0.1, 0.9), r2.uniform(0.1, 0.9)
    base = [br_a, br_b, br_c][r2.integers(0, 3)] * r2.uniform(0.88, 1.08)
    for b_ in range(3):
        ang = r2.uniform(0, 6.28)
        mm, tl, sdd = leaf_shape(X, Y, cx, cy, ang, r2.uniform(0.045, 0.065), 0.03, 0.6)
        c = base[None, None] * (0.82 + 0.3 * tl[..., None]) * (1 - 0.12 * sdd[..., None])
        img[mm, :3] = c[mm]
        img[mm, 3] = 1
cell(0, 1, img)

# (1,1) mangueira leaf cluster: long lanceolate dark glossy leaves in rosettes
img = np.zeros((C, C, 4))
r3 = np.random.default_rng(SEED + 14)
mg_a, mg_b, mg_rib, mg_new = hexc("#33482a"), hexc("#55703a"), hexc("#7a8a58"), hexc("#7d7a40")
for k in range(34):
    cx, cy = r3.uniform(0.15, 0.85), r3.uniform(0.15, 0.85)
    ang = r3.uniform(0, 6.28)
    L_ = r3.uniform(0.22, 0.32)
    mm, tl, sdd = leaf_shape(X, Y, cx, cy, ang, L_, 0.045, 1.15)
    shade = r3.uniform(0.8, 1.12)
    c = (mg_a * (1 - tl[..., None]) + mg_b * tl[..., None]) * shade
    if r3.random() < 0.08:
        c = mg_new[None, None] * np.ones_like(c) * shade   # a few young bronze leaves
    c[sdd < 0.07] = mg_rib * shade
    img[mm, :3] = c[mm]
    img[mm, 3] = 1
cell(1, 1, img)

# bleed colour into transparent texels (avoids dark fringes in mips / alpha clip edges)
for _ in range(6):
    m_ = atlas[..., 3] > 0
    acc = np.zeros(atlas.shape[:2] + (3,))
    cnt = np.zeros(atlas.shape[:2])
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        acc += np.roll(np.roll(atlas[..., :3] * m_[..., None], dy, 0), dx, 1)
        cnt += np.roll(np.roll(m_.astype(float), dy, 0), dx, 1)
    fill = (~m_) & (cnt > 0) & (atlas[..., :3].sum(-1) == 0)
    atlas[fill, :3] = acc[fill] / cnt[fill][:, None]
write_png(OUT / "T_B3_Foliage_Atlas.png", np.round(np.clip(atlas[::-1], 0, 1) * 255).astype(np.uint8))

for f in sorted(OUT.glob("T_B3_*.png")):
    if f.name == "T_B3_TerrainSplatMap.png":
        continue
    rep["files"][f.name] = {"bytes": f.stat().st_size, "md5": hashlib.md5(f.read_bytes()).hexdigest()}
Path(a.report).write_text(json.dumps(rep, indent=1))
print("TEX", json.dumps(rep))
