"""A-STAGEB-TERRAIN-01: deterministic 1024 x 1024 analytical road / paving / grass / edge-wear splat map for TERRAIN_District_Zones.

Source of truth: the CONTINUOUS Stage A v3 street field (neighborhood_layout_v3 street polylines + half widths, evaluated with the
exact formula of favela_res.street_surface.StreetField / material_at_v2, never the 0.15 m grid) plus the PLAZA polygon. The layout
module is loaded through _safe_layout (pickle cache redirected to a temp copy; src/_layout_v3.pkl MD5 asserted before and after).

Channels (8-bit, linear, texel = 60 m / 1024 = 5.86 cm, Blender plan x 0..60 east, y 0..60 north; PNG row 0 = north edge):
  R  road     signed-distance code of the Rua Principal carriageway: 0.5 - d / W  (d < 0 inside; 0.5 = asphalt edge)
  G  paved    signed-distance code of every paved surface (sidewalk, path / alley, largo, road): 0.5 - d / W
  B  grass    tropical grass / mossy ground-cover weight on bare non-walkable soil (0 on paving, under buildings, at doors and stairs)
  A  wear     curb / gutter and concrete-to-soil dust and moisture darkening (0..1)
Because R and G are distance codes (W = 1.0 m span, 3.9 mm per 8-bit step), bilinear filtering reconstructs the boundary as a smooth
sub-texel curve: no stair-steps at any zoom. The shader thresholds at 0.5 and adds world-space noise to the paved edge only.

    "<blender>/5.3/python/bin/python.exe" gen_splat.py --probe <probe_r7_terrain.npz> --probe-json <json> --out <png> --report <json> [--preview <png>]
"""
import argparse, hashlib, json, math, struct, sys, zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402

L = SL.install(REPO)
from favela_res import street_surface as SS  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--probe", required=True)
ap.add_argument("--probe-json", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--report", required=True)
ap.add_argument("--preview", default=None)
a = ap.parse_args()

RES = 1024
SIZE = 60.0
TX = SIZE / RES
W = 1.0                       # distance-code span (m): code = 0.5 - d / W, clamped to [0, 1]
ROAD = SS.ROAD_SIDEWALK       # -0.55 m: road / sidewalk line of the primary road (kind 1)
SEED = 20261213
rep = {"task": "A-STAGEB-TERRAIN-01", "resolution": RES, "texel_m": TX, "distance_code_span_m": W, "road_sidewalk_line_m": ROAD,
       "layout_pkl_md5_before": hashlib.md5((REPO / "src" / "_layout_v3.pkl").read_bytes()).hexdigest()}

# --------------------------------------------------------------------------------------- exact continuous fields (vectorised)
field = SS.StreetField()


def fields(X, Y):
    """s1 = min signed distance to kind-1 streets, so = to all other streets (same formula as StreetField / field_split)."""
    s1 = np.full(X.shape, 99.0)
    so = np.full(X.shape, 99.0)
    for ax, ay, bx, by, h, kd, si, x0, x1, y0, y1 in field.segs:
        m = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
        if not m.any():
            continue
        px, py = X[m], Y[m]
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        t = np.zeros_like(px) if l2 == 0 else np.clip(((px - ax) * dx + (py - ay) * dy) / l2, 0.0, 1.0)
        d = np.hypot(px - (ax + t * dx), py - (ay + t * dy)) - h
        tgt = s1 if kd == 1 else so
        sub = tgt[m]
        np.minimum(sub, d, out=sub)
        tgt[m] = sub
    return s1, so


def poly_sd(X, Y, poly):
    """signed distance to a polygon (negative inside), exact."""
    d = np.full(X.shape, 1e9)
    inside = np.zeros(X.shape, dtype=bool)
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        t = np.clip(((X - x1) * dx + (Y - y1) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.minimum(d, np.hypot(X - (x1 + t * dx), Y - (y1 + t * dy)))
        cond = ((y1 > Y) != (y2 > Y)) & (X < x1 + (Y - y1) * (x2 - x1) / (y2 - y1 + 1e-12))
        inside ^= cond
    return np.where(inside, -d, d)


def classify(s1, so, pl):
    """material_at_v2 categories as ints: 0 dirt, 1 sidewalk, 2 road, 3 path, 4 largo."""
    c = np.zeros(s1.shape, dtype=np.int8)
    v = np.minimum(s1, so)
    street = v < 0
    prim = s1 < so
    c[street & prim & (s1 >= ROAD)] = 1
    c[street & prim & (s1 < ROAD)] = 2
    c[street & ~prim] = 3
    c[pl < 0] = 4      # PLAZA first in material_at_v2 (polygon test; its bbox prefilter is implied)
    return c


ii = (np.arange(RES) + 0.5) * TX
X, Y = np.meshgrid(ii, ii, indexing="ij")          # [i, j] = (x, y)
s1, so, = fields(X, Y)
pl = poly_sd(X, Y, L.PLAZA)

# exactness spot check against the reference python implementation (material_at_v2 + StreetField)
rng = np.random.default_rng(SEED)
pts = rng.uniform(0, SIZE, size=(3000, 2))
s1p, sop = fields(pts[:, 0], pts[:, 1])
plp = poly_sd(pts[:, 0], pts[:, 1], L.PLAZA)
names = ["BO_Ground_dirt", "BO_Lane_sidewalk", "BO_Lane_road", "BO_Lane_path", "BO_Lane_largo"]
cls = classify(s1p, sop, plp)
ref_bad, ferr = 0, 0.0
for k, (x, y) in enumerate(pts):
    if SS.material_at_v2(field, x, y) != names[cls[k]]:
        ref_bad += 1
    b1, bo = SS.field_split(field, x, y)
    ferr = max(ferr, abs(min(b1, 99.0) - s1p[k]) if b1 < 98 else 0.0, abs(min(bo, 99.0) - sop[k]) if bo < 98 else 0.0)
rep["exactness_vs_material_at_v2"] = {"points": len(pts), "category_mismatches": ref_bad, "max_field_abs_err_m": ferr}

# --------------------------------------------------------------------------------------- distance codes
d_paved = np.minimum(np.minimum(s1, so), pl)                       # paved: any street or the largo
d_road = np.maximum.reduce([s1 - ROAD, s1 - so, -pl])              # road: s1 < -0.55 AND primary nearest AND not largo
R = np.clip(0.5 - d_road / W, 0, 1)
G = np.clip(0.5 - d_paved / W, 0, 1)

# --------------------------------------------------------------------------------------- probe rasters (0.10 m, 601 x 601)
P = np.load(a.probe)
hg, ha, top = P["h_ground"], P["h_all"], P["top_id"]
pj = json.loads(Path(a.probe_json).read_text())


def sample(r, X, Y, step=0.10, fill=0.0):
    """bilinear lookup of a [x, y] raster (step 0.10 m, origin 0)."""
    r = np.nan_to_num(r.astype(np.float64), nan=fill)
    n = r.shape[0]
    u, v = np.clip(X / step, 0, n - 1.0001), np.clip(Y / step, 0, n - 1.0001)
    i0, j0 = u.astype(int), v.astype(int)
    fu, fv = u - i0, v - j0
    return (r[i0, j0] * (1 - fu) * (1 - fv) + r[i0 + 1, j0] * fu * (1 - fv) + r[i0, j0 + 1] * (1 - fu) * fv + r[i0 + 1, j0 + 1] * fu * fv)


def dilate(mask, rad_px):
    out = mask.copy()
    r = int(math.ceil(rad_px))
    for di in range(-r, r + 1):
        for dj in range(-r, r + 1):
            if di * di + dj * dj <= rad_px * rad_px:
                out |= np.roll(np.roll(mask, di, 0), dj, 1)
    return out


def blur(a_, rad):
    k = np.exp(-0.5 * (np.arange(-3 * rad, 3 * rad + 1) / rad) ** 2)
    k /= k.sum()
    out = a_.copy()
    for ax in (0, 1):
        pad = np.pad(out, [(len(k) // 2, len(k) // 2) if q == ax else (0, 0) for q in (0, 1)], mode="edge")
        out = sum(k[t] * np.take(pad, np.arange(t, t + out.shape[ax]), axis=ax) for t in range(len(k)))
    return out


cover = (np.nan_to_num(ha - hg, nan=0.0) > 0.30)                   # something (building, roof, stair, wall, prop) above the ground
cover_hi = sample(cover.astype(np.float32), X, Y) > 0.5
cover_hi = dilate(cover_hi, 0.30 / TX)                               # keep a bare soil strip at wall bases
stairs_hi = dilate(sample((top == 2).astype(np.float32), X, Y) > 0.5, 0.45 / TX)
hgs = sample(hg, X, Y, fill=float(np.nanmean(hg)))
gy, gx = np.gradient(hgs, TX)
slope = np.hypot(gx, gy)

# doors / entrances: probe door clusters whose bottom is near the local ground + layout door access points + Mercadinho opening & stair
door_pts = []
for d in pj["doors"]:
    gz = float(sample(hg, np.array([d["x"]]), np.array([d["y"]]))[0])
    if d["zmin"] - gz < 1.6:
        door_pts.append((d["x"], d["y"]))
for k, e in L.EXISTING.items():
    if e.get("door_access"):
        door_pts.append(e["door_access"])
mk = L.MARKET
door_pts += [((mk["opening_x"][0] + mk["opening_x"][1]) / 2, mk["rect"][1]), L.MARKET_STAIR["start"], L.MARKET_STAIR["end"]]
doors_hi = np.zeros_like(cover_hi)
for x, y in door_pts:
    doors_hi |= np.hypot(X - x, Y - y) < 1.25
rep["door_points_masked"] = len(door_pts)


# deterministic value-noise fbm (grid hash), for organic grass patches and wear breakup
def vnoise(Xs, Ys, seed):
    xi, yi = np.floor(Xs).astype(np.int64), np.floor(Ys).astype(np.int64)
    fx, fy = Xs - xi, Ys - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def h(ix, iy):
        n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
    return (h(xi, yi) * (1 - fx) * (1 - fy) + h(xi + 1, yi) * fx * (1 - fy) + h(xi, yi + 1) * (1 - fx) * fy + h(xi + 1, yi + 1) * fx * fy)


def fbm(Xs, Ys, seed, oct_=4):
    s, amp, tot = 0.0, 0.5, 0.0
    for o in range(oct_):
        s = s + amp * vnoise(Xs * (2 ** o), Ys * (2 ** o), seed + 17 * o)
        tot += amp
        amp *= 0.5
    return s / tot


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


patch = fbm(X / 4.5, Y / 4.5, SEED)                                   # ~4.5 m features
fine = fbm(X / 0.9, Y / 0.9, SEED + 101)                              # ~0.9 m clumps
off_paving = sstep(0.20, 0.85, d_paved)                               # never on paving; feathered 0.2 - 0.85 m beyond its edge
slope_t = sstep(0.18, 0.75, slope)                                    # steep soil reads greener (non-walkable embankments)
grass = off_paving * (~cover_hi) * (~doors_hi) * (~stairs_hi)
grass = grass * np.clip(0.20 + 0.85 * sstep(0.38, 0.66, patch) + 0.45 * slope_t + 0.25 * (fine - 0.5), 0, 1)
keep = (~cover_hi) & (~doors_hi) & (~stairs_hi) & (d_paved > 0.12)
grass = np.clip(blur(grass, 1.5), 0, 1) * keep                       # soften, then hard zero on paving / cover / doors / stairs
B = grass

# --------------------------------------------------------------------------------------- edge wear
brk = 0.55 + 0.45 * fbm(X / 1.3, Y / 1.3, SEED + 202)
gutter = np.exp(-(((d_road + 0.16) / 0.13) ** 2)) * (d_road < 0.05)            # inside the asphalt along the curb line
shoulder = np.exp(-(((d_paved - 0.10) / 0.22) ** 2)) * (d_paved > -0.12)       # concrete-to-soil dust / moisture band
A = np.clip(np.maximum(0.85 * gutter, 0.75 * shoulder) * brk, 0, 1)

# --------------------------------------------------------------------------------------- agreement with the R7 per-face material IDs
fr = P["face_raster"]                       # [i, j] 0.15 m cells, R7 slot index (-1 = steep / none)
slots = [str(s) for s in P["slots"]]
c15 = (np.arange(400) + 0.5) * 0.15
X15, Y15 = np.meshgrid(c15, c15, indexing="ij")
a1, ao = fields(X15, Y15)
ap_ = poly_sd(X15, Y15, L.PLAZA)
ana = classify(a1, ao, ap_)
face_cls = np.full(fr.shape, -1, dtype=np.int8)
for k, nm in enumerate(names):
    if nm in slots:
        face_cls[fr == slots.index(nm)] = k
valid = face_cls >= 0
mis = valid & (face_cls != ana)
dp15 = np.minimum(np.minimum(a1, ao), ap_)
dr15 = np.maximum.reduce([a1 - ROAD, a1 - ao, -ap_])
bd = np.minimum(np.abs(dp15), np.abs(dr15))
rep["r7_face_id_agreement"] = {"cells": int(valid.sum()), "mismatched": int(mis.sum()), "mismatch_pct": round(100.0 * mis.sum() / valid.sum(), 3),
                               "mismatch_max_dist_to_analytic_boundary_m": round(float(bd[mis].max()) if mis.any() else 0.0, 3),
                               "mismatch_p99_dist_m": round(float(np.percentile(bd[mis], 99)) if mis.any() else 0.0, 3),
                               "note": "R7 assigns per-face IDs from the field at the 0.15 m face centre; mismatches must sit on the analytic boundary band"}
# texel-level stair-step metric: the analytic boundary decoded from the distance code vs the exact field at 4 random sub-texel points
q = rng.uniform(0, SIZE, size=(20000, 2))
qs1, qso = fields(q[:, 0], q[:, 1])
qpl = poly_sd(q[:, 0], q[:, 1], L.PLAZA)
qd = np.minimum(np.minimum(qs1, qso), qpl)
Gq8 = np.round(G * 255).astype(np.float64) / 255.0


def bil(img, x, y):
    u, v = np.clip(x / TX - 0.5, 0, RES - 1.0001), np.clip(y / TX - 0.5, 0, RES - 1.0001)
    i0, j0 = u.astype(int), v.astype(int)
    fu, fv = u - i0, v - j0
    return img[i0, j0] * (1 - fu) * (1 - fv) + img[i0 + 1, j0] * fu * (1 - fv) + img[i0, j0 + 1] * (1 - fu) * fv + img[i0 + 1, j0 + 1] * fu * fv


near = np.abs(qd) < 0.4
dec = (0.5 - bil(Gq8, q[:, 0], q[:, 1])) * W
rep["paved_edge_reconstruction"] = {"samples_within_0.4m_of_edge": int(near.sum()), "decoded_vs_exact_distance_mean_abs_mm": round(float(np.abs(dec - qd)[near].mean() * 1000), 2),
                                    "p99_mm": round(float(np.percentile(np.abs(dec - qd)[near], 99) * 1000), 2),
                                    "classification_flips_pct": round(100.0 * float(((dec < 0) != (qd < 0))[near].mean()), 3)}

# --------------------------------------------------------------------------------------- write PNG (RGBA8, row 0 = north edge = max y)
img = np.stack([R, G, B, A], axis=-1)                 # [i(x), j(y), c]
img8 = np.round(np.clip(img, 0, 1) * 255).astype(np.uint8)
rows = np.transpose(img8, (1, 0, 2))[::-1]            # [row(y desc), col(x), c]


def write_png(path, arr):
    h, w, c = arr.shape
    raw = b"".join(b"\x00" + arr[r].tobytes() for r in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    ct = {3: 2, 4: 6}[c]
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    Path(path).write_bytes(data)


Path(a.out).parent.mkdir(parents=True, exist_ok=True)
write_png(a.out, rows)
rep["output"] = {"path": str(Path(a.out).relative_to(REPO)).replace("\\", "/"), "bytes": Path(a.out).stat().st_size,
                 "md5": hashlib.md5(Path(a.out).read_bytes()).hexdigest()}
cov = {"road_texels_pct": 100 * float((R > 0.5).mean()), "paved_texels_pct": 100 * float((G > 0.5).mean()),
       "grass_mean_on_soil": float(B[G <= 0.5].mean()), "grass_gt_0p5_pct_of_soil": 100 * float((B[G <= 0.5] > 0.5).mean()),
       "grass_on_paving_max": float(B[G > 0.5].max()), "grass_under_cover_max": float(B[cover_hi].max()), "grass_at_doors_max": float(B[doors_hi].max()),
       "grass_on_stairs_max": float(B[stairs_hi].max()), "wear_mean": float(A.mean())}
rep["coverage"] = {k: round(v, 4) for k, v in cov.items()}
if a.preview:
    pv = np.zeros(rows.shape[:2] + (3,), dtype=np.float64)
    r_, g_, b_, a_ = [rows[..., k] / 255.0 for k in range(4)]
    paved = sstep(0.48, 0.52, g_)
    road = sstep(0.48, 0.52, r_)
    soil = np.array([0.52, 0.40, 0.29]); grassc = np.array([0.36, 0.45, 0.24]); conc = np.array([0.75, 0.73, 0.68]); asph = np.array([0.25, 0.25, 0.26])
    base = soil * (1 - b_[..., None]) + grassc * b_[..., None]
    base = base * (1 - paved[..., None]) + conc * paved[..., None]
    base = base * (1 - road[..., None]) + asph * road[..., None]
    base *= (1 - 0.35 * a_[..., None])
    write_png(a.preview, np.round(np.clip(base, 0, 1) * 255).astype(np.uint8))
SL.check(REPO)
rep["layout_pkl_md5_after"] = hashlib.md5((REPO / "src" / "_layout_v3.pkl").read_bytes()).hexdigest()
rep["passed"] = bool(ref_bad == 0 and ferr < 1e-9 and rep["layout_pkl_md5_after"] == SL.PKL_MD5 and cov["grass_on_paving_max"] == 0 and cov["grass_under_cover_max"] < 0.02
                     and cov["grass_at_doors_max"] < 0.02 and cov["grass_on_stairs_max"] < 0.02 and rep["paved_edge_reconstruction"]["classification_flips_pct"] < 0.5)
Path(a.report).write_text(json.dumps(rep, indent=1))
print("SPLAT", json.dumps({k: rep[k] for k in ("exactness_vs_material_at_v2", "r7_face_id_agreement", "paved_edge_reconstruction", "coverage", "passed")}))
