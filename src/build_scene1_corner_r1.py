"""A-SCENE1-CORNER-01: the first textured corner of Scene 1. Four new houses, the slanted house S5B_C02 with its moved door, and the worn lane.

    blender -b --factory-startup --python-exit-code 1 --python src/build_scene1_corner_r1.py [-- --blend OUT.blend --assets OUT_DIR]

Reads    verification/A-SCENE1-CORNER-01/data/corner_layout.json, c02_door_materials.obj, old_ground.npz (heights of the old ground, taken by
         extract_ground.py) and verification/A-SCENE1-MOCKUP-09/data/mockup_layout.json, c02_door.obj (stair, filler piece)
Writes   blend/active/favela_scene1_corner_r1.blend + .report.json, the FBX + JSON pair in Models/Scene1CornerR1 and the PNG maps in Textures/Scene1
Frame    Blender metres, +X east, +Y north and uphill, +Z up. Unity position = (-X, Z, -Y).
Objects  S1_<house>_Structure/_Walls/_Openings/_Roof/_Details, S5B_C02_* and S1_Joint_E3_C02, S1_Lane, S1_Lane_Stair, S1_Lane_Weeds, S1_Wires, and
         S1_Lane_Walk: the smooth walking surface, collider only
The look follows look_corner.py and look_corner_road.py in verification/A-SCENE1-ROUTES-01/scripts. Deterministic: every random number has a seed.
"""
import json
import math
import struct
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from favela_res import polyhouse as H  # noqa: E402
from favela_res import zfix  # noqa: E402

DATA = ROOT / "verification/A-SCENE1-CORNER-01/data"
MOCKUP = ROOT / "verification/A-SCENE1-MOCKUP-09/data"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return Path(ARGS[ARGS.index(name) + 1]) if name in ARGS else default


BLEND = arg("--blend", ROOT / "blend/active/favela_scene1_corner_r1.blend")
ASSETS = arg("--assets", ROOT / "unity/FavelaURPTest/Assets/Favela")
FBX = ASSETS / "Models/Scene1CornerR1/favela_scene1_corner_r1.fbx"
TEX = ASSETS / "Textures/Scene1"
LAYOUT = json.loads((DATA / "corner_layout.json").read_text(encoding="utf-8"))
MOCK = json.loads((MOCKUP / "mockup_layout.json").read_text(encoding="utf-8"))
HOUSES = {h["id"]: h for h in LAYOUT["houses"]}
GROUND = np.load(DATA / "old_ground.npz")
X0, Y0, X1, Y1 = LAYOUT["lane"]["rect_xy"]


# ================================================================================================ houses
def corner_posts(P, poly, z0, z1, w=0.2, skip=()):
    """Concrete columns in the corners of a polygon, flush with both walls."""
    n = len(poly); V = [np.array(p, float) for p in poly]
    for i in range(n):
        if i in skip:
            continue
        a, b, c = V[i - 1], V[i], V[(i + 1) % n]; u, v = (a - b) / np.linalg.norm(a - b) * w, (c - b) / np.linalg.norm(c - b) * w
        H.prism(P, "Concrete", [b, b + v, b + u + v, b + u], z0, z1, top=False, bottom=False)


def skins(hid, W, O, lintels=False, skip=()):
    """All wall skins of one house from the data file, with everything in their openings."""
    n = 0
    for k, w in enumerate(HOUSES[hid]["walls"]):
        f = H.Frame(w["wall_from"], w["wall_to"]); s0, s1 = w["s_range"]; full = abs(s1 - s0 - f.L) < 0.002
        s0, s1 = (0.0, f.L) if full else (s0, min(s1, f.L)); ops = w["openings"]; n += len(ops)
        if k in skip:
            assert not ops; continue
        if full and hid == "S1_E2":                              # the brick ends behind the corner columns; corner 4 has none
            s0, s1 = 0.0 if k == 4 else 0.1, f.L if k == 3 else f.L - 0.1
        H.wall(W, f, [(b["z0"], b["z1"], b["look"]) for b in w["bands"]], ops, w["inset_m"], s0, s1, "Concrete_Sill" if lintels else None)
        for o in ops:
            H.fit_opening(O, f, o, w["inset_m"], lintels)
    return n


def parts(hid):
    return [H.Part(f"{hid}_{s}") for s in ("Structure", "Walls", "Openings", "Roof", "Details")]


def house_e3():
    """The oldest house: faded turquoise on both floors, white surrounds, maroon door."""
    S, W, O, R, D = out = parts("S1_E3"); P = HOUSES["S1_E3"]["polygon_xy"]; r = H.ring(P); skins("S1_E3", W, O)
    H.prism(S, "Concrete", H.offset(P, .03), 7.75, 7.90); H.prism(R, "Concrete", H.offset(P, .06), 10.55, 10.703)
    H.curb(R, "PlasterOld_Turq", H.offset(P, 0), H.offset(P, -.12), 10.70, 11.45); H.curb(R, "Concrete_Sill", H.offset(P, .03), H.offset(P, -.15), 11.45, 11.50, True)
    H.meter(D, r[1], 1.85, 5.95, 7.75); H.pipe(D, r[1], 6.5, 5.1, 10.55); H.tank(D, 6.6, 41.2, 10.70)
    for x, y in ((7.2, 40.0), (8.9, 43.6)):
        H.lathe(D, "Metal_Dark", x, y, [(.025, 10.70), (.025, 12.45), (.025, 12.45), (.001, 12.45)], 8)
    H.washing_line(D, (7.2, 40.0), (8.9, 43.6), 12.4, 1)
    return out


def house_c3():
    """Small old house, off-white with a blue foot; the later upper room is bare render and hangs over the lane."""
    S, W, O, R, D = out = parts("S1_C3"); P = HOUSES["S1_C3"]["polygon_xy"]; r = H.ring(P); skins("S1_C3", W, O); zf = 7.4
    Q = [(11.2, 38.6), (11.75, 38.6), (11.75, 40.8), (11.2, 40.8)]
    H.prism(S, "Concrete", H.offset(P, .02), zf, zf + .18); H.prism(S, "Concrete", [(11.17, 38.57), (11.69, 38.57), (11.69, 40.83), (11.17, 40.83)], zf - .004, zf + .176)
    H.prism(R, "Concrete", H.offset(P, .05), 10.45, 10.60); H.prism(R, "Concrete", [(11.15, 38.55), (11.66, 38.55), (11.66, 40.85), (11.15, 40.85)], 10.453, 10.585)
    for y in (38.75, 40.45):                                    # haunched brackets under the room
        f = H.Frame((11.7, y), (11.7, y - .16)); f.n = np.array([-1.0, 0, 0]); f.a = np.array([0, 1.0, 0])
        H.extrude(S, "Concrete", f, 0, .16, [(0, zf - .22), (.18, zf - .22), (.45, zf - .10), (.45, zf - .004), (0, zf - .004)], skip=(3, 4))
    for x, y in ((11.9, 38.3), (15.4, 38.3), (11.9, 41.4), (15.4, 41.4)):
        H.column_stub(R, x, y, 10.60)
    H.meter(D, r[3], 2.55, 5.7, 7.40); H.tank(D, 14.3, 40.2, 10.60)
    return out


def house_e2():
    """The newest house: raw brick in a concrete frame, still waiting for its next floor."""
    S, W, O, R, D = out = parts("S1_E2"); h = HOUSES["S1_E2"]; P = h["polygon_xy"]; r = H.ring(P); skins("S1_E2", W, O, True)
    corner_posts(S, P, .2, 9.05, skip=(4,))                      # corner 4 lies inside S1_C3
    H.prism(S, "Concrete", H.offset(P, .005), 6.10, 6.35); H.prism(R, "Concrete", H.offset(P, .005), 8.83, 9.06); H.curb(R, "Concrete", H.offset(P, .005), H.offset(P, -.16), 9.06, 9.10)
    foot = {6: (4.95, 3.2), 5: (5.05, 4.95), 0: (3.2, 3.9), 1: (3.9, 3.9), 2: (3.9, 3.9)}      # cement coat, climbing with the stair
    rnd = np.random.default_rng(14); bump = rnd.normal(0, 1, 400)
    for i, (g0, g1) in foot.items():
        f = r[i]; ops = h["walls"][i]["openings"]; doors = [o for o in ops if o["kind"] == "door"]; wins = [o for o in ops if o["kind"] != "door" and o["z0"] < 6]
        cuts = sorted({0.0, f.L, *(k * .11 for k in range(1, int(f.L / .11))), *(o[s] for o in doors for s in ("s0", "s1"))}); cuts = [c for j, c in enumerate(cuts) if j == 0 or c - cuts[j - 1] > .004]

        def top(s):
            k = s / .33; j = int(k); t = k - j; t = t * t * (3 - 2 * t); w = bump[(j + 37 * i) % 400] * (1 - t) + bump[(j + 1 + 37 * i) % 400] * t
            z = g0 + (g1 - g0) * s / f.L + .055 * w * min(1, s / .3, (f.L - s) / .3) + .014 * bump[(int(s / .11 + .5) + 91 * i) % 400] * (0 if s in (0.0, f.L) else 1)
            for o in wins:
                if o["s0"] - .08 < s < o["s1"] + .08:
                    z = min(z, o["z0"] - .07)
            return z
        for a, b in zip(cuts, cuts[1:]):
            if any(o["s0"] - .001 < (a + b) / 2 < o["s1"] + .001 for o in doors):
                continue
            za, zb = top(a), top(b); e = .004; miter = lambda g: e * math.tan(math.acos(np.clip(f.a @ g.a, -1, 1)) / 2) * np.sign(np.cross(g.a, f.a)[2] if g is r[i - 1] else np.cross(f.a, g.a)[2])
            a, b = a - miter(r[i - 1]) if a == 0 else a, b + miter(r[(i + 1) % len(r)]) if b == f.L else b                    # proud of columns and brick, its top edge runs out on the brick
            S.face("Render_Splash", [f.at(a, e, .2), f.at(b, e, .2), f.at(b, e, zb), f.at(a, e, za)])
            S.face("Render_Splash", [f.at(a, e, za), f.at(b, e, zb), f.at(b, -.021, zb + .018), f.at(a, -.021, za + .018)])
    for x, y in ((15.6, 34.65), (18.6, 38.65), (18.7, 41.4), (13.15, 37.9), (13.6, 36.85), (15.8, 41.4)):
        H.column_stub(D, x, y, 9.06, .75)
    for a, b, z in ((.35, 1.90, 9.67), (1.90, 2.20, 9.48), (2.20, 2.50, 9.29)):      # parapet begun and left
        H.box(R, "Brick", r[6], a, b, -.145, -.005, 9.10, z, skip=("z0",))
    return out


def house_e1():
    """Low sage house at the foot of the stair with a sloping sheet roof."""
    S, W, O, R, D = out = parts("S1_E1"); P = HOUSES["S1_E1"]["polygon_xy"]; r = H.ring(P); skins("S1_E1", W, O); t = 8.35
    H.prism(S, "Concrete", H.offset(P, .03), 5.70, 5.85); height = lambda x, y: t + .03 + .07 * (x - 9.3)
    H.sheet_roof(R, H.offset(P, .28), height)
    for f in r:
        H.gable(W, "PlasterInc_Sage", f, t, height)
    H.pipe(D, r[2], .12, 3.0, 8.30)
    return out


def wires():
    P = H.Part("S1_Wires")
    for p, q, s in (((9.25, 41.2, 7.72), (11.18, 40.6, 7.75), .12), ((9.25, 41.2, 7.8), (8.43, 37.14, 8.05), .2), ((9.25, 45.4, 7.9), (9.25, 41.25, 7.85), .12), ((11.2, 38.7, 8.0), (12.0, 33.85, 6.2), .45),
                    ((11.2, 38.7, 8.08), (8.43, 37.14, 8.12), .2), ((11.75, 41.4, 8.3), (9.25, 45.4, 8.0), .25), ((13.35, 36.8, 8.7), (12.05, 33.8, 8.0), .3)):
        H.cable(P, p, q, s)
    return P


def read_obj(path):
    V, G, g, m = [], {}, None, None
    for line in open(path, encoding="utf-8"):
        a = line.split()
        if not a or a[0] == "#":
            continue
        if a[0] == "v":
            V.append([float(x) for x in a[1:4]])
        elif a[0] == "g":
            g = a[1]; G.setdefault(g, [])
        elif a[0] == "usemtl":
            m = a[1]
        elif a[0] == "f":
            G[g].append((m, [int(x) - 1 for x in a[1:4]]))
    return V, G


def slanted_house():
    """S5B_C02 with the approved door move, triangle for triangle from the file, plus the filler that closes the slit beside S1_E3."""
    out = []
    for path, only in ((DATA / "c02_door_materials.obj", None), (MOCKUP / "c02_door.obj", "S1_Joint_E3_C02")):
        V, G = read_obj(path)
        for g, tris in G.items():
            if only and g != only:
                continue
            P = H.Part(g)
            for m, t in tris:
                P.face("Render_Grey" if only else "C02_" + m, [V[i] for i in t])
            out.append(P)
    return out


# ================================================================================================ lane: painted relief, colour and wetness on a 5 mm grid
PX = 0.005
NX, NY = int(round((X1 - X0) / PX)), int(round((Y1 - Y0) / PX))
# outlines of everything that stands on the lane: the new houses and the feet of the existing ones
FEET = [HOUSES["S1_E3"]["polygon_xy"], HOUSES["S1_C3"]["polygon_xy"], HOUSES["S1_E2"]["polygon_xy"], HOUSES["S1_E1"]["polygon_xy"],
        [(8.5, 37.1), (2.9, 40.7), (0, 36), (5.7, 32.6)], [(6.4, 33.6), (9.3, 33.4), (9.3, 36.0), (8.2, 36.6)], [(11.55, 41.6), (16.2, 41.6), (16.2, 47.7), (11.55, 47.3)]]
_st = next(s for s in MOCK["stairs"] if s["id"] == "S1_STAIR_2")
FOOT, TOP = np.array(_st["start"], float), np.array(_st["end"], float)            # stair: foot and head of the plan line
RISERS, HALF = _st["risers"], .95; RUN = float(np.linalg.norm((TOP - FOOT)[:2])); DIR = (TOP - FOOT)[:2] / RUN; RISE = (TOP[2] - FOOT[2]) / RISERS; TREAD = RUN / (RISERS - 1)
SIDE = np.array([DIR[1], -DIR[0]])                                                # to the right when climbing
RISER_AT = (11.95, 38.35)                                                         # riser strips are painted where S1_C3 stands, so stair and lane share one map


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


def edge_distance(x, y, P):
    """Distance to the outline of P, negative inside."""
    d = np.full(x.shape, 1e9)
    for a, b in zip(np.array(P, float), np.roll(np.array(P, float), -1, 0)):
        e = b - a; t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1]))
    return np.where(inside(x, y, P), -d, d)


def on_stair(x, y):
    """t: metres from the foot along the stair, p: metres from its middle line."""
    return (x - FOOT[0]) * DIR[0] + (y - FOOT[1]) * DIR[1], (x - FOOT[0]) * SIDE[0] + (y - FOOT[1]) * SIDE[1]


CUTS = [(35.6, .52, .5, .0), (37.75, .45, .8, .010), (40.3, .54, .4, -.008), (43.1, .44, .9, .012), (45.6, .51, .5, -.006)]                       # pours: y, tone, warmth, level
PATCHES = ((11.05, 39.0, .62, .50, .4, .62, .2, 1), (9.75, 37.2, .60, .34, -.5, .38, .6, 2), (10.05, 41.6, .50, 1.0, .12, .60, .4, 3), (11.0, 43.9, .34, .62, -.2, .37, .5, 4), (9.9, 45.2, .5, .42, .3, .61, .3, 5), (12.0, 36.9, .5, .30, .9, .40, .4, 6))
BROKEN = ((9.75, 39.7, .42, .75, .1, 1), (11.3, 40.9, .26, .62, -.1, 2), (10.6, 42.75, .60, .34, .3, 3), (11.15, 37.3, .55, .26, .6, 4), (10.3, 46.7, .7, .40, .2, 6), (9.3, 36.5, .5, .36, .2, 7))
CRACKS = (([(11.35, 36.6), (10.75, 38.0), (10.55, 39.7), (10.75, 41.4)], .0048, 1), ([(10.55, 39.7), (9.9, 40.3), (9.3, 40.5)], .0045, 2), ([(10.45, 43.3), (10.2, 44.6), (10.4, 45.6)], .006, 3), ([(10.75, 38.0), (11.7, 38.0)], .004, 4))
PUDDLES = ((10.25, 38.5, .62, .30, .25, 1), (10.75, 41.15, .30, .80, .1, 2), (10.15, 43.5, .40, .55, .2, 3), (9.95, 46.2, .5, .4, .1, 4))
TINT = (1.30, 1.52, 1.56)                                                           # the scene light is darker and warmer than the drawing's light
OUTSIDE = 0.0887                                                                    # linear value of the flat grey ground around the corner


def blob(x, y, cx, cy, rx, ry, an, ir, seed):
    c, s = math.cos(an), math.sin(an); u, v = ((x - cx) * c + (y - cy) * s) / rx, (-(x - cx) * s + (y - cy) * c) / ry
    return 1 - (np.abs(u) ** 2.6 + np.abs(v) ** 2.6) ** (1 / 2.6) + (fbm(x, y, .45, seed, 5) - .5) * ir


def crack(gx, gy, P, w, seed):
    r = np.random.default_rng(seed); P = np.array(P, float)
    for amp in (.13, .07, .035, .016, .008):
        M = (P[1:] + P[:-1]) / 2 + r.normal(0, amp, (len(P) - 1, 2)) * .62; Q = np.empty((len(P) * 2 - 1, 2)); Q[::2] = P; Q[1::2] = M; P = Q
    out = np.zeros(gx.shape, "f4")
    for a, b in zip(P, P[1:]):
        i0, i1 = (int(np.clip((f(a[0], b[0]) + d - X0) / PX, 0, NX)) for f, d in ((min, -.06), (max, .06))); j0, j1 = (int(np.clip((f(a[1], b[1]) + d - Y0) / PX, 0, NY)) for f, d in ((min, -.06), (max, .06)))
        if i1 <= i0 or j1 <= j0:
            continue
        sx, sy = gx[j0:j1, i0:i1] - a[0], gy[j0:j1, i0:i1] - a[1]; d = b - a; t = np.clip((sx * d[0] + sy * d[1]) / max(d @ d, 1e-9), 0, 1); dist = np.hypot(sx - t * d[0], sy - t * d[1])
        ww = w * (.45 + 1.1 * r.random()); out[j0:j1, i0:i1] = np.maximum(out[j0:j1, i0:i1], 1 - smooth(ww * .5, ww, dist))
    return out


def paint():
    """Colour (linear), smoothness and relief (metres) of the lane. Same recipe and seeds as look_corner_road.py; the stair and the fade to the grey ground are new."""
    gx, gy = np.meshgrid(X0 + (np.arange(NX) + .5) * PX, Y0 + (np.arange(NY) + .5) * PX); gx, gy = gx.astype("f4"), gy.astype("f4"); f3 = lambda *a: np.array(a, "f4")
    pool = ThreadPoolExecutor(8); F = lambda *a: pool.submit(fbm, gx, gy, *a); N = lambda *a: pool.submit(noise, gx, gy, *a)
    job = {k: F(*v) for k, v in dict(w1=(.9, 11), w2=(.9, 21), wf=(.09, 31, 3), lev=(.8, 41, 3), wall=(.30, 171, 5), tr=(.8, 191, 3), da=(.3, 201, 4), mo=(.4, 231, 5), mz=(1.3, 241, 3), di=(.35, 251, 5), c1=(.55, 261, 6), c3=(.07, 272, 3), sp=(.28, 281, 4), st1=(.9, 301, 5), st2=(.16, 311, 4), st3=(.45, 321, 4), fade=(.5, 331, 4)).items()}
    job |= {k: N(*v) for k, v in dict(s1=(.013, 81), s2=(.021, 82), s3=(.05, 83), n11=(.011, 271), f1=(.010, 291), f2=(.026, 292)).items()}
    wm = np.zeros(gx.shape, bool)
    for P in FEET:
        wm |= inside(gx, gy, P)
    wm = wm.astype("f4"); near = np.where(wm > 0, 1, np.clip(np.maximum(blur(blur(wm, 14), 14) * 2, blur(blur(wm, 60), 60) * 1.9), 0, 1)); J = {k: v.result() for k, v in job.items()}
    w1, w2, wf = J["w1"] - .5, J["w2"] - .5, J["wf"] - .5
    # poured in pieces over the years: every piece has its own tone and level
    tone = np.full(gx.shape, .50, "f4"); warm = np.zeros(gx.shape, "f4"); h = (J["lev"] - .5) * .045; edge = np.zeros(gx.shape, "f4"); q = gy + w1 * .95 + wf * .10 + (gx - 10.4) * .22
    for y0, t, wa, lv in CUTS:
        m = smooth(-.006, .006, q - y0); tone = tone * (1 - m) + t * m; warm = warm * (1 - m) + wa * m; h = h + lv * m; edge = np.maximum(edge, np.exp(-((q - y0) / .022) ** 2) * smooth(.45, .65, fbm(gx, gy, .30, int(y0 * 10), 2)) * .7)
    # repairs: newer cement put on top, trowelled by hand
    for cx, cy, rx, ry, an, t, wa, k in PATCHES:
        b = blob(gx, gy, cx, cy, rx, ry, an, .75, 50 + 7 * k); m = smooth(-.01, .07, b); tone = tone * (1 - m) + (t + (noise(gx, gy, .3, 60 + k) - .5) * .10) * m; warm = warm * (1 - m) + wa * m; h = h + m * .012 + m * (noise(gx, gy, .12, 70 + k) - .5) * .006
        edge *= 1 - m * .8; edge = np.maximum(edge, np.exp(-((b + .02) / .022) ** 2) * .55 * smooth(.42, .66, fbm(gx, gy, .22, 90 + k, 3)))
    # broken places: the top coat is gone, stones and earth show
    stone = J["s1"] * .5 + J["s2"] * .35 + J["s3"] * .15; brk = np.zeros(gx.shape, "f4")
    for cx, cy, rx, ry, an, k in BROKEN:
        brk = np.maximum(brk, smooth(-.04, .22, blob(gx, gy, cx, cy, rx, ry, an, 1.9, 150 + 9 * k)))
    brk = np.maximum(brk, smooth(.50, .78, near * .62 + (J["wall"] - .5) * 1.5) * .85); h = h - brk * .022 + brk * smooth(.4, .7, stone) * .009
    cr = np.maximum.reduce([crack(gx, gy, *c) for c in CRACKS]) * (1 - brk * .8); h = h - cr * .007
    # water: a washing-water trail that runs down the lane and stands in the low places
    path = 10.45 + .42 * np.sin((gy - 36) * .85) + w2 * .9; trail = np.exp(-((gx - path) / .27) ** 2) * smooth(.32, .52, J["tr"] + .06); damp = smooth(.35, .75, trail + (J["da"] - .5) * .5); pud = np.zeros(gx.shape, "f4")
    for cx, cy, rx, ry, an, k in PUDDLES:
        b = blob(gx, gy, cx, cy, rx, ry, an, 1.25, 210 + 11 * k); pud = np.maximum(pud, smooth(-.02, .16, b)); damp = np.maximum(damp, smooth(-.42, .0, b + wf * .35))
    h = h * (1 - pud * .97) - pud * .004
    moss = smooth(.45, .75, near * .75 + (J["mo"] - .5) * .9) * smooth(.4, .62, J["mz"]); dirt = smooth(.18, .85, near * .95 + (J["di"] - .5) * 1.3)
    mix = lambda a, b, m: a * (1 - m[..., None]) + b * m[..., None]
    col = (tone * (.55 + .80 * J["c1"]) * (.80 + .34 * J["n11"]) * (.84 + .30 * J["c3"]))[..., None] * mix(f3(.62, .575, .505), f3(.63, .53, .42), warm); col *= (1 - .45 * smooth(.70, .74, J["sp"]))[..., None]
    sc = smooth(.40, .66, stone); col = mix(col, mix(f3(.115, .092, .070), f3(.245, .215, .178), sc), brk); col = mix(col, f3(.125, .095, .068), .82 * dirt); col = mix(col, f3(.085, .10, .04), .55 * moss)
    col *= (1 - .55 * edge)[..., None]; col = mix(col, f3(.035, .028, .022), cr); col *= (1 - .45 * damp)[..., None]; col *= (1 - .45 * pud)[..., None]; gloss = np.clip(.08 + .42 * damp, 0, 1) * (1 - pud) + .965 * pud
    # stair: treads in place, risers as strips under S1_C3; darker, dirt in the inner corners, worn edges, a few cement repairs
    t, p = on_stair(gx, gy); treads = (t > -.02) & (t < RUN + .02) & (np.abs(p) < HALF + .02); u, v = gx - RISER_AT[0], gy - RISER_AT[1]; strips = (u > -.05) & (u < 2 * HALF + .05) & (v > -.05) & (v < RISERS * .25)
    if treads.any():
        k = np.where(treads, np.mod(t, TREAD) / TREAD, 0); back = smooth(.55, 1.0, k); nose = 1 - smooth(.0, .10, k); vz = np.clip(np.mod(v, .25) / RISE, 0, 1); low = 1 - smooth(0, .45, vz); lip = smooth(.86, 1.0, vz)
        occ = np.where(strips, low * .75, back * .70); worn = np.where(strips, lip, nose)
        c = (.55 + .8 * J["c1"] * .6 + .2 * J["c3"])[..., None] * f3(.235, .205, .165); c = mix(c, f3(.30, .28, .245), smooth(.54, .57, J["st1"]) * .55); c = mix(c, f3(.085, .068, .050), np.clip(occ * (.55 + .9 * J["st3"]), 0, 1))
        c = mix(c, f3(.075, .062, .050), smooth(.58, .72, J["st2"]) * .40); c = mix(c, f3(.33, .30, .255), worn * smooth(.38, .62, J["st3"]) * .55); c *= (.82 + .36 * J["n11"])[..., None]
        st = (treads | strips); col = np.where(st[..., None], c, col); gloss = np.where(st, .09, gloss); h = np.where(st, (J["st2"] - .5) * .004, h); cr = np.where(st, 0, cr); pud = np.where(st, 0, pud)
    # border: the last part before the open edges runs out into the flat grey ground
    db = np.minimum.reduce([gx - X0, X1 - gx, gy - Y0, Y1 - gy]); k = smooth(.04, .75, db + (J["fade"] - .5) * .7 * smooth(0, .3, db)); col = mix(np.full(col.shape, OUTSIDE, "f4"), col * f3(*TINT), k); gloss = .05 * (1 - k) + gloss * k
    fine = h + ((J["f1"] - .5) * .0030 + (J["f2"] - .5) * .0045) * (1 - pud) * k; hidden = wm.astype(bool) & ~strips
    for P in FEET:                                              # nothing to see deep under the houses: flat values keep the files small
        hidden &= ~(inside(gx, gy, P) & (edge_distance(gx, gy, P) > -.12))
    return dict(col=col, gloss=gloss, h=h, fine=fine, pud=pud, hidden=hidden, k=k)


# ------------------------------------------------------------------ PNG, written here so that two runs give the same bytes
def png(path, a):
    a = a[::-1]; dep = 16 if a.dtype == np.uint16 else 8; ch = 1 if a.ndim == 2 else a.shape[2]; rows = (a.astype(">u2") if dep == 16 else a).reshape(len(a), -1).view("u1").reshape(len(a), -1).astype("i2"); b = ch * dep // 8
    L = np.pad(rows, ((0, 0), (b, 0)))[:, :-b]; U = np.pad(rows, ((1, 0), (0, 0)))[:-1]; C = np.pad(U, ((0, 0), (b, 0)))[:, :-b]; e = L + U - C; pa, pb, pc = abs(e - L), abs(e - U), abs(e - C)
    pae = np.where((pa <= pb) & (pa <= pc), L, np.where(pb <= pc, U, C)); cand = np.stack([rows, rows - L, rows - U, rows - (L + U) // 2, rows - pae]) % 256
    best = np.minimum(cand, 256 - cand).sum(2).argmin(0); body = cand[best, np.arange(len(rows))].astype("u1"); raw = np.concatenate([best[:, None].astype("u1"), body], 1).tobytes()
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", a.shape[1], a.shape[0], dep, {1: 0, 3: 2, 4: 6}[ch], 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def srgb(v):
    v = np.clip(v, 0, 1); return np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055)


def u8(v):
    return np.clip(np.round(v * 255), 0, 255).astype("u1")


def normal_map(h, px, strength=1.0):
    gy, gx = np.gradient(h, px); n = np.stack([-gx * strength, -gy * strength, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)


def lane_maps(M):
    hid = M["hidden"]; rgb = u8(srgb(M["col"])); rgb[hid] = 90; a = u8(M["gloss"]); a[hid] = 20
    fine = M["fine"] - blur(blur(M["h"], 8), 8)                   # the slow part of the relief is in the mesh
    n = normal_map(fine, PX, .9); n[hid] = (0, 0, 1); n = u8(n * .5 + .5) // 2 * 2; n[..., 2] = 254                    # even steps: a fifth smaller, not visible; blue is rebuilt by the shader
    d = u8(1 - np.clip(M["pud"] * 1.15, 0, 1)); d[hid] = 255
    png(TEX / "T_S1_Lane_BaseSmooth.png", np.dstack([rgb, a])); png(TEX / "T_S1_Lane_Normal.png", n)
    m = d[::4, ::4]; png(TEX / "T_S1_Lane_DetailMask.png", np.dstack([m * 0 + 255] * 3 + [m]))


def tiling_detail(size=1024, metres=1.2):
    """Neutral concrete grain for all lanes: average exactly half grey, seamless, no marks that the eye could find again."""
    r = np.random.default_rng(77); f = np.fft.rfft2(r.normal(0, 1, (size, size))); fx, fy = np.fft.rfftfreq(size) * size / metres, np.fft.fftfreq(size) * size / metres; k = np.hypot(fx[None], fy[:, None]); k[0, 0] = 1
    band = lambda lo, hi: np.fft.irfft2(f * np.exp(-(k / hi) ** 2) * (1 - np.exp(-(k / lo) ** 2)) / k ** .55, (size, size)); unit = lambda v: (v - v.mean()) / v.std()
    g = unit(band(6, 60)) * .6 + unit(band(40, 260)) * .8; pores = np.clip(unit(band(30, 90)) - 2.1, 0, 1); g = unit(g) * .046 - pores * .16; g -= g.mean()
    png(TEX / "T_S1_ConcreteDetail_Grain.png", u8(np.clip(.5 + g, 0, 1)) // 2 * 2); h = unit(band(20, 220)) * .00035 - pores * .0012; n = u8(normal_map(np.pad(h, 1, mode="wrap"), metres / size)[1:-1, 1:-1] * .5 + .5) // 4 * 4; n[..., 2] = 252; png(TEX / "T_S1_ConcreteDetail_Normal.png", n)


def sheet_rust(size=512, metres=2.4):
    """Seamless zinc sheet with rust, for the roofs whose waves are modelled."""
    r = np.random.default_rng(91); f = np.fft.rfft2(r.normal(0, 1, (size, size))); fx, fy = np.fft.rfftfreq(size) * size / metres, np.fft.fftfreq(size) * size / metres; k = np.hypot(fx[None], fy[:, None]); k[0, 0] = 1
    unit = lambda p, q: (lambda v: (v - v.mean()) / v.std())(np.fft.irfft2(f * np.exp(1j * q) * np.exp(-(k / 90) ** 2) / k ** p, (size, size)))
    big, fine = unit(1.9, 0), unit(.7, 1.3); m = smooth(1.15, 1.5, big + fine * .28)[..., None]; halo = smooth(.5, 1.4, big + fine * .2)[..., None]
    zinc = np.array([.40, .40, .385]) * (1 + .07 * fine[..., None] + .06 * big[..., None]); zinc = zinc * (1 - .30 * halo) + np.array([.25, .17, .11]) * .30 * halo; c = zinc * (1 - m) + np.array([.24, .095, .042]) * (1 + .14 * fine[..., None]) * m
    png(TEX / "T_S1_SheetRust_BaseSmooth.png", np.dstack([u8(srgb(c)), u8(.42 * (1 - m[..., 0]) + .10)]))


def damp_map(V):
    """Ground height around the corner for the rising damp: highest visible ground within reach of a wall, 16 bit. V(x, y) gives the new lane height or nan."""
    x0, y0, s = GROUND["wide_origin"]; g = GROUND["wide"].astype("f8"); ny, nx = g.shape; x, y = np.meshgrid(x0 + np.arange(nx) * s, y0 + np.arange(ny) * s); lane = V(x, y); g = np.where(np.isnan(lane), g, lane); hidden = np.zeros(g.shape, bool)
    for P in FEET:
        hidden |= edge_distance(x, y, P) < -.02
    g[hidden] = np.nan
    for _ in range(6):                                            # carry the ground outside a wall half a metre into the house
        n = np.stack([np.roll(np.roll(g, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1)]); w = ~np.isnan(n); m = np.where(w, n, 0).sum(0) / np.maximum(w.sum(0), 1); g = np.where(np.isnan(g) & (w.sum(0) > 0), m, g)
    g = np.where(np.isnan(g), np.nanmin(g), g); lo, hi = float(np.floor(g.min() * 10) / 10), float(np.ceil(g.max() * 10) / 10)
    a = np.round((g - lo) / (hi - lo) * 65535).astype("u2")[::-1, ::-1]                                            # Unity x = -x, z = -y
    png(TEX / "T_S1_GroundHeightMap.png", a); return dict(min_x=-(x0 + (nx - .5) * s), min_z=-(y0 + (ny - .5) * s), size_x=nx * s, size_z=ny * s, min_y=lo, max_y=hi)


# ================================================================================================ lane: meshes
def bilinear(A, x, y, x0, y0, s):
    u, v = np.clip((x - x0) / s, 0, A.shape[1] - 1.001), np.clip((y - y0) / s, 0, A.shape[0] - 1.001); i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j
    return (A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b


def ramp(t):
    return FOOT[2] + (TOP[2] - FOOT[2]) * np.clip(t / RUN, 0, 1) - .015


CHEEK = 2.05                                                       # the ramps reach into the walls on both sides


def zones(x, y):
    """Which part of the ground a point belongs to: stair footprint, landing slab, ramps beside the stair."""
    t, p = on_stair(x, y); q = np.abs(p); return t, p, (t > 0) & (t < RUN) & (q < HALF), (t >= RUN) & (t < RUN + .48) & (q < 1.15), (t > -.10) & (t < RUN + .02) & (q < CHEEK)


def lane_height(M):
    """Visible height of the lane at any point: old ground plus the painted relief, the ramps, and the ground kept under stair and landing."""
    R = blur(M["h"], 4)

    def z(x, y, relief=True):
        x, y = np.asarray(x, float), np.asarray(y, float); t, p, st, land, on = zones(x, y); g = bilinear(GROUND["lane"].astype("f8"), x, y, X0, Y0, float(GROUND["lane_origin"][2]))
        db = np.minimum.reduce([x - X0, X1 - x, y - Y0, Y1 - y]); q = np.abs(p); r = np.where(on, 0, bilinear(R.astype("f8"), x, y, X0 + PX / 2, Y0 + PX / 2, PX)) * smooth(0, .3, db)
        away = np.maximum.reduce([-.10 - t, t - RUN - .02, q - CHEEK, np.zeros_like(t)]); land_d = np.maximum(np.maximum(RUN - t, t - RUN - .48), q - 1.15); r = r * smooth(0, .35, np.minimum(away, np.maximum(land_d, 0)))
        near_land = smooth(.45, .0, land_d) * (t > RUN - .02); g = g * (1 - near_land) + (TOP[2] + .001) * near_land       # the old ground dipped under the landing slab
        b = (1 - smooth(0, .45, away)) * smooth(0, .6, db); g = g * (1 - b) + ramp(t) * b                                  # the ramps run out into the old ground, no step
        return g + (r if relief else 0)
    return z


def cells(step, depth, old=0.0):
    """Grid over the lane without the squares that lie deeper than `depth` inside a house."""
    nx, ny = int(round((X1 - X0) / step)), int(round((Y1 - Y0) / step)); xs, ys = np.linspace(X0, X1, nx + 1), np.linspace(Y0, Y1, ny + 1); x, y = np.meshgrid(xs, ys); d = np.full(x.shape, 1e9)
    for i, P in enumerate(FEET):                                  # old: extra depth under the existing houses, whose feet have niches
        d = np.minimum(d, edge_distance(x, y, P) + (old if i > 3 else 0))
    c = np.maximum.reduce([d[:-1, :-1], d[1:, :-1], d[:-1, 1:], d[1:, 1:]]); return x, y, c > -depth


def grid_part(name, mat, x, y, z, keep):
    """Triangles of a height grid, every square split along its flatter diagonal, smooth normals. Only used vertices."""
    ny, nx = x.shape; idx = -np.ones(x.shape, int); use = np.zeros(x.shape, bool)
    for a in (0, 1):
        for b in (0, 1):
            use[a:ny - 1 + a, b:nx - 1 + b] |= keep
    idx[use] = np.arange(use.sum()); P = H.Part(name); P.v = [tuple(v) for v in np.stack([x[use], y[use], z[use]], 1).tolist()]
    for j, i in zip(*np.where(keep)):
        a, b, c, d = idx[j, i], idx[j, i + 1], idx[j + 1, i + 1], idx[j + 1, i]
        P.f += [(a, b, c), (a, c, d)] if abs(z[j, i] - z[j + 1, i + 1]) <= abs(z[j, i + 1] - z[j + 1, i]) else [(a, b, d), (b, c, d)]
    P.f = [tuple(int(i) for i in f) for f in P.f]; P.m = [mat] * len(P.f); P.smooth = [True] * len(P.f); return P


def skirt(P, mat):
    """Tucks the outer border of a ground mesh a little under the old ground, so that no crack of light shows along the cut."""
    v = P.v; edge = lambda a, b: next((d for d, (k, c) in (((-1, 0), (0, X0)), ((1, 0), (0, X1)), ((0, -1), (1, Y0)), ((0, 1), (1, Y1))) if abs(v[a][k] - c) < 1e-6 and abs(v[b][k] - c) < 1e-6), None)
    for f in list(P.f):
        for a, b in zip(f, f[1:] + f[:1]):
            d = edge(a, b)
            if d:
                o = lambda i: (v[i][0] + d[0] * .06, v[i][1] + d[1] * .06, v[i][2] - .03); P.face(mat, [v[b], v[a], o(a), o(b)], True)


def uv_xy(P):
    v = np.array(P.v)[[i for f in P.f for i in f]]; return np.stack([(v[:, 0] - X0) / (X1 - X0), (v[:, 1] - Y0) / (Y1 - Y0)], 1)


def merge(P, Q):
    k = len(P.v); P.v += Q.v; P.f += [tuple(i + k for i in f) for f in Q.f]; P.m += Q.m; P.smooth += Q.smooth


def lane_visible(Z, step=.06):
    x, y, keep = cells(step, .10, .35); t, p, st, land, on = zones(x, y); c = lambda a: a[:-1, :-1] & a[1:, :-1] & a[:-1, 1:] & a[1:, 1:]
    in_stair = (t > .10) & (t < RUN - .05) & (np.abs(p) < CHEEK - .05); keep &= ~c(in_stair)                          # stair and ramps have their own mesh
    slab = (t > RUN - .10) & (t < RUN + .44) & (np.abs(p) < 1.11); z = Z(x, y); z = np.where(on, z - .012, z); z = np.where(slab, TOP[2] - .05, z); z = np.where((t > .03) & (t < RUN) & (np.abs(p) < HALF + .01), FOOT[2] - .05 + (TOP[2] - FOOT[2]) * np.clip(t / RUN, 0, 1) - .22, z)
    P = grid_part("S1_Lane", "Lane", x, y, z, keep)
    # ramps on both sides of the steps, laid along the stair
    for s in (-1, 1):
        T = np.linspace(-.10, RUN + .08, 46); far = np.minimum(CHEEK, np.maximum(HALF, np.where(s < 0, (FOOT[1] - Y0 + DIR[1] * T) / SIDE[1], (X1 - FOOT[0] - DIR[0] * T) / SIDE[0]))); q0 = HALF - .05; tt = np.tile(T, (12, 1)); qq = q0 + (far - q0) * np.linspace(0, 1, 12)[:, None]; xx, yy = (FOOT[k] + DIR[k] * tt + SIDE[k] * qq * s for k in (0, 1)); zz = Z(xx, yy, False) + .008 * (fbm(xx, yy, .55, 401, 3) - .5) * smooth(0, .2, tt + .1) * smooth(0, .3, RUN - tt) - .02 * smooth(RUN + .01, RUN + .08, tt)
        d = np.minimum.reduce([edge_distance(xx, yy, F) for F in FEET]); k = np.maximum.reduce([d[:-1, :-1], d[1:, :-1], d[:-1, 1:], d[1:, 1:]]) > -.10
        if s > 0:                                                # rows run so that the faces look up on both sides
            merge(P, grid_part("c", "Lane", xx[::-1], yy[::-1], zz[::-1], k[::-1]))
        else:
            merge(P, grid_part("c", "Lane", xx, yy, zz, k))
        for i in range(len(T) - 1):                              # inner edge of the ramp, seen above the upper steps
            a, b = (np.array((xx[0, j], yy[0, j], zz[0, j])) for j in (i, i + 1)); dn = np.array((SIDE[0] * s * .02, SIDE[1] * s * .02, -.25)); q = [a, b, b + dn, a + dn]
            if np.cross(q[1] - q[0], q[2] - q[0])[:2] @ SIDE * s > 0:
                q = q[::-1]
            P.face("Lane", q)
    v = np.array(P.v); v[:, 0] = np.clip(v[:, 0], X0, X1); v[:, 1] = np.clip(v[:, 1], Y0, Y1); P.v = [tuple(q) for q in v.tolist()]; skirt(P, "Lane"); return P


def lane_walk(Z, lane):
    """Walking surface: the visible height, smoothed over 0.4 m, without the patches and cracks a child would stumble over. Under the stair it stays below the steps."""
    s = .05; nx, ny = int(round((X1 - X0) / s)), int(round((Y1 - Y0) / s)); fx, fy = np.meshgrid(np.linspace(X0, X1, nx + 1), np.linspace(Y0, Y1, ny + 1)); t, p, st, land, on = zones(fx, fy); z = Z(fx, fy); w = (~st).astype("f8")
    for P in FEET:
        w[edge_distance(fx, fy, P) < -.02] = 0
    k = np.ones(9); k[0] = k[-1] = .5; k /= k.sum()                # 0.4 m window

    def conv(a):
        for ax in (0, 1):
            a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 4, mode="edge"), k, "valid"), ax, a)
        return a
    n = conv(w); sm = np.where(n > .02, conv(z * w) / np.maximum(n, 1e-9), z); db = np.minimum.reduce([fx - X0, X1 - fx, fy - Y0, Y1 - fy]); e = smooth(0, .4, db); sm = z * (1 - e) + sm * e
    sm = np.where(on & (t > .15) & (t < RUN - .15), z, sm); sm = np.where((t > .06) & (t < RUN + .02) & (np.abs(p) < HALF - .06), ramp(t) - .20, sm); sm = np.where((t > RUN + .06) & (t < RUN + .42) & (np.abs(p) < 1.09), TOP[2] - .03, sm)
    free = (np.abs(p) > HALF - .06) | (t < 0) | (t > RUN); T = BVHTree.FromPolygons(lane.v, lane.f)
    seen = np.array([(lambda h: h.z if h else math.nan)(T.ray_cast(Vector((min(max(a, X0 + 1e-4), X1 - 1e-4), min(max(b, Y0 + 1e-4), Y1 - 1e-4), 20)), Vector((0, 0, -1)))[0]) for a, b in zip(fx.ravel(), fy.ravel())]).reshape(fx.shape); z = np.where(np.isnan(seen), z, seen); free &= (np.abs(p) > 1.15) | (t < RUN + .06) | (t > RUN + .48); sm = np.where(free, np.clip(sm, z - .010, z + .010), sm)      # never far from what is seen
    x, y, keep = cells(s, .30); P = grid_part("S1_Lane_Walk", "Collider", x, y, sm, keep); skirt(P, "Collider"); return P, (fx, fy, sm)


def stair_surface():
    """The steps of S1_STAIR_2 as one painted skin: treads take the lane map from above, risers and cheeks their strips. Returns the part and its map coordinates."""
    P, uv = H.Part("S1_Lane_Stair"), []; at = lambda t, p, z: (FOOT[0] + DIR[0] * t + SIDE[0] * p, FOOT[1] + DIR[1] * t + SIDE[1] * p, z); U = lambda x, y: ((x - X0) / (X1 - X0), (y - Y0) / (Y1 - Y0))

    def put(pts, q):                                             # turns every face outward: up, down the stair, or away from its middle
        a = np.array(pts); n = np.cross(a[1] - a[0], a[2] - a[0]); n /= np.linalg.norm(n); m = a.mean(0); side = float((m[:2] - FOOT[:2]) @ SIDE); out = n[2] if abs(n[2]) > .3 else -float(n[:2] @ DIR) if abs(n[:2] @ DIR) > .5 else float(n[:2] @ SIDE) * side
        if out < 0:
            pts, q = pts[::-1], q[::-1]
        P.face("Lane", pts); uv.extend(U(*c) for c in q)
    for i in range(RISERS):
        z0, z1 = FOOT[2] + RISE * i, FOOT[2] + RISE * (i + 1); t = TREAD * i; w = HALF; u0, v0 = RISER_AT[0], RISER_AT[1] + .25 * i; last = i == RISERS - 1; top = TOP[2] + .004 if last else z1; lo = z0 - (.10 if i == 0 else 0); h = top - lo; b = .010
        # riser up to a small worn edge; seen when climbing, so it looks back down the stair
        put([at(t, w, lo), at(t, -w, lo), at(t, -w, top - b), at(t, w, top - b)], [(u0 + 2 * w, v0), (u0, v0), (u0, v0 + h - b), (u0 + 2 * w, v0 + h - b)])
        put([at(t, w, top - b), at(t, -w, top - b), at(t + b, -w, top), at(t + b, w, top)], [(u0 + 2 * w, v0 + h - b), (u0, v0 + h - b), (u0, v0 + h), (u0 + 2 * w, v0 + h)])
        t1 = t + (TREAD if not last else .48); W = w if not last else 1.15; q = [at(t + b, W, top), at(t + b, -W, top), at(t1, -W, top), at(t1, W, top)]; put(q, [c[:2] for c in q])
        for s in (-1, 1):                                        # ends of the step above the ramp
            c = [at(t, s * W, top - .42), at(t1, s * W, top - .42), at(t1, s * W, top), at(t + b, s * W, top), at(t, s * W, top - b)]; m = [(u0 + .1 + (a - t), v0 + max(0, z - top + .18)) for a, z in ((t, top - .42), (t1, top - .42), (t1, top), (t + b, top), (t, top - b))]
            put(c if s > 0 else c[::-1], m if s > 0 else m[::-1])
        if last:                                                 # the wider landing also shows its front on both sides
            for s in (-1, 1):
                a, bb = s * w, s * W; c = [at(t, a, top - .3), at(t, bb, top - .3), at(t, bb, top - b), at(t, a, top - b)]; g = [at(t, a, top - b), at(t, bb, top - b), at(t + b, bb, top), at(t + b, a, top)]
                for r in (c, g):
                    r = r if s < 0 else r[::-1]; put(r, [(q[0], q[1]) for q in r])
    return P, uv


WEEDS = [(9.23, y) for y in (39.35, 40.9, 41.2, 43.4, 43.55, 45.6)] + [(11.66, y) for y in (38.5, 40.7, 41.1, 41.35)] + [(x, 39.17) for x in (8.3, 8.9)] + [(12.0, 38.06), (12.75, 37.9), (13.0, 37.3), (11.75, 34.15), (9.95, 34.35), (10.7, 34.55), (8.2, 37.45)]


def weeds(Z):
    P = H.Part("S1_Lane_Weeds"); r = np.random.default_rng(5)
    for x, y in WEEDS:
        for _ in range(r.integers(9, 18)):
            bx, by = x + r.normal(0, .035), y + r.normal(0, .045); an = r.random() * 6.28; h = r.uniform(.035, .13); le = h * r.uniform(.2, .7); p = np.array([bx, by, float(Z(bx, by)) - .01]); w = np.array([-math.sin(an), math.cos(an), 0]) * .004
            mid = p + [math.cos(an) * le * .4, math.sin(an) * le * .4, h * .65]; tip = p + [math.cos(an) * le, math.sin(an) * le, h]; P.face("Weed", [p - w, p + w, mid + w, mid - w], True); P.face("Weed", [mid - w, mid + w, tip], True)
    return P


# ================================================================================================ file
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; coll = bpy.data.collections.new("SCENE1_CORNER_R1"); sc.collection.children.link(coll)
    M = paint(); Z = lane_height(M); built = [p for f in (house_e3, house_c3, house_e2, house_e1) for p in f()] + slanted_house() + [wires()]
    lane = lane_visible(Z); walk, (wx, wy, wz) = lane_walk(Z, lane); st, st_uv = stair_surface(); grass = weeds(Z); ground = damp_map(lambda x, y: np.where((x > X0) & (x < X1) & (y > Y0) & (y < Y1), Z(x, y, False), np.nan))
    with ThreadPoolExecutor(3) as ex:
        for j in [ex.submit(lane_maps, M), ex.submit(tiling_detail), ex.submit(sheet_rust)]:
            j.result()
    names = sorted({m for p in built + [lane, walk, st, grass] for m in p.m}); mats = {}
    for n in names:                                               # flat preview colours; the real materials are made in Unity
        m = mats[n] = bpy.data.materials.new("S1_" + n); c = LAYOUT["looks_linear_rgb"].get(n.removeprefix("C02_")) or {"Brick": (.32, .12, .07), "Lane": (.2, .19, .17), "Weed": (.12, .19, .05), "PlasterOld_Ochre": (.74, .55, .28), "Plinth": (.12, .11, .1), "Door_Metal_Blue": (.13, .25, .42)}.get(n.removeprefix("C02_"), (.3, .29, .27)); m.diffuse_color = (*c, 1)
    obs = [p.build(coll, mats) for p in built if p.f] + [lane.build(coll, mats, uv_xy(lane)), st.build(coll, mats, st_uv), grass.build(coll, mats), walk.build(coll, mats, uv_xy(walk))]
    objects = []; tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    for o in obs:
        role = "collider" if o.name == "S1_Lane_Walk" else "visual"; o["role"] = role; o.data.validate(); v = np.array([v.co for v in o.data.vertices])
        objects.append(dict(name=o.name, role=role, triangles=tri(o), materials=[m.name for m in o.data.materials], bbox_min=v.min(0).round(4).tolist(), bbox_max=v.max(0).round(4).tolist()))
    fresh = [o for o in obs if not o.name.startswith(("S5", "S1_Lane", "S1_Joint"))]; pairs = zfix.same_facing_pairs(fresh)
    n = {k: sum(o["triangles"] for o in objects if o["name"].startswith(k)) for k in ("S1_E1", "S1_E2", "S1_E3", "S1_C3", "S5", "S1_Lane")}
    report = dict(task="A-SCENE1-CORNER-01", frame=LAYOUT["frame"], ground_height_map=ground, lane_uv_rect=[X0, Y0, X1, Y1], objects=objects, triangles=dict(n, four_houses=sum(n[k] for k in ("S1_E1", "S1_E2", "S1_E3", "S1_C3")), visible_lane=sum(o["triangles"] for o in objects if o["name"].startswith("S1_Lane") and o["role"] == "visual")),
                  coplanar_pairs_in_new_houses=[[*a, *b, round(v, 6)] for (a, b), v in sorted(pairs.items())], textures={p.name: p.stat().st_size for p in sorted(TEX.glob("*.png"))})
    BLEND.parent.mkdir(parents=True, exist_ok=True); FBX.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str(FBX), use_selection=False, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0, axis_forward="-Z", axis_up="Y", use_space_transform=True, bake_space_transform=True, mesh_smooth_type="FACE", use_mesh_modifiers=True, use_custom_props=False, add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    FBX.with_suffix(".json").write_text(json.dumps({k: report[k] for k in ("task", "frame", "ground_height_map", "lane_uv_rect", "objects", "triangles")}, indent=1) + "\n", encoding="utf-8", newline="\n")
    BLEND.with_suffix(".report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n"); bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
    print("CORNER", json.dumps(report["triangles"]), "pairs", len(pairs), "png MB %.2f" % (sum(report["textures"].values()) / 1e6)); print("TEX", report["textures"])
    for q in report["coplanar_pairs_in_new_houses"][:25]:
        a, b = bpy.data.objects[q[0]].data, bpy.data.objects[q[2]].data; print("PAIR", q, a.materials[a.polygons[q[1]].material_index].name, [round(c, 2) for c in a.polygons[q[1]].center], b.materials[b.polygons[q[3]].material_index].name, [round(c, 2) for c in b.polygons[q[3]].center])


main()
