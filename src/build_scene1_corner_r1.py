"""A-SCENE1-CORNER-01 and -02: the first textured corner of Scene 1. Four new houses, the slanted house S5B_C02 with its moved door, and the worn lane.
The second task added the wedge of ground beside S5B_C02 (S1_Wedge, own map), the cracks in the plaster (S1_*_Cracks, thin strips).
The third task gave the shader two small shared textures for its broken edges (T_S1_BreakNoise, T_S1_BreakCells). The fourth task took the puddles out: the lane is dry, with matte dark stains.
A-SCENE1-LANE-01 let the ground run into the lower lane at y = 32.4 and x = 15.6 (both generators share favela_res/worn_lane.py), and let two cracks taper out that used to end under puddles.

    blender -b --factory-startup --python-exit-code 1 --python src/build_scene1_corner_r1.py [-- --blend OUT.blend --assets OUT_DIR]

Reads    verification/A-SCENE1-CORNER-01/data/corner_layout.json, c02_door_materials.obj, old_ground.npz (heights of the old ground, taken by
         extract_ground.py), verification/A-SCENE1-CORNER-02/data/old_ground_wedge.npz and verification/A-SCENE1-MOCKUP-09/data/mockup_layout.json, c02_door.obj (stair, filler piece)
Writes   blend/active/favela_scene1_corner_r1.blend + .report.json, the FBX + JSON pair in Models/Scene1CornerR1 and the PNG maps in Textures/Scene1
Frame    Blender metres, +X east, +Y north and uphill, +Z up. Unity position = (-X, Z, -Y).
Objects  S1_<house>_Structure/_Walls/_Openings/_Roof/_Details, S5B_C02_* and S1_Joint_E3_C02, S1_Lane, S1_Wedge, S1_Lane_Stair, S1_Lane_Weeds, S1_Wires,
         S1_<house>_Cracks, and S1_Lane_Walk: the smooth walking surface of lane and wedge, collider only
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
from favela_res import worn_lane as WL  # noqa: E402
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
WX0, WY0, WY1 = 5.2, 37.2, 39.3                                   # the wedge between S5B_C02 and S1_E3: x WX0 to X0, y WY0 to WY1
WEDGE = np.load(ROOT / "verification/A-SCENE1-CORNER-02/data/old_ground_wedge.npz")
PAD = 0.8                                                         # painted beyond the wedge, so that walls outside a map still darken its border
BX0 = WX0 - PAD
LOW = WL.LowerLane(json.loads((ROOT / "verification/A-SCENE1-LANE-01/data/lane_low_layout.json").read_text(encoding="utf-8")), LAYOUT, MOCK, np.load(ROOT / "verification/A-SCENE1-LANE-01/data/old_ground_low.npz"))      # the lane that goes on in the south and east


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


# ================================================================================================ lane: painted relief, colour and smoothness on a 5 mm grid
PX = 0.005
NX, NY = int(round((X1 - BX0) / PX)), int(round((Y1 - Y0) / PX))        # painted field, from BX0; the maps are cut out of it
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


def from_border(x, y):
    """Metres to the open edges of the lane. Beside the wedge the lane has no edge in the west: it goes on."""
    gap = smooth(36.6, 37.4, y) * (1 - smooth(39.3, 39.6, y)); return np.minimum.reduce([np.where(x < X0, 9.0, np.maximum(x - X0, 0) + 9.0 * gap), X1 - x, y - Y0, Y1 - y])


def fade_border(x, y):
    """from_border without the two edges where the lower lane goes on."""
    south, east = 9.0 * smooth(12.5, 12.9, x), 9.0 * (1 - smooth(34.4, 34.8, y)); gap = smooth(36.6, 37.4, y) * (1 - smooth(39.3, 39.6, y)); return np.minimum.reduce([np.where(x < X0, 9.0, np.maximum(x - X0, 0) + 9.0 * gap), X1 - x + east, y - Y0 + south, Y1 - y])


def on_stair(x, y):
    """t: metres from the foot along the stair, p: metres from its middle line."""
    return (x - FOOT[0]) * DIR[0] + (y - FOOT[1]) * DIR[1], (x - FOOT[0]) * SIDE[0] + (y - FOOT[1]) * SIDE[1]


CUTS = [(35.6, .52, .5, .0), (37.75, .45, .8, .010), (40.3, .54, .4, -.008), (43.1, .44, .9, .012), (45.6, .51, .5, -.006)]                       # pours: y, tone, warmth, level
PATCHES = ((11.05, 39.0, .62, .50, .4, .62, .2, 1), (9.75, 37.2, .60, .34, -.5, .38, .6, 2), (10.05, 41.6, .50, 1.0, .12, .60, .4, 3), (11.0, 43.9, .34, .62, -.2, .37, .5, 4), (9.9, 45.2, .5, .42, .3, .61, .3, 5), (12.0, 36.9, .5, .30, .9, .40, .4, 6))
BROKEN = ((9.75, 39.7, .42, .75, .1, 1), (11.3, 40.9, .26, .62, -.1, 2), (10.6, 42.75, .60, .34, .3, 3), (11.15, 37.3, .55, .26, .6, 4), (10.3, 46.7, .7, .40, .2, 6), (9.3, 36.5, .5, .36, .2, 7))
CRACKS = (([(11.35, 36.6), (10.75, 38.0), (10.55, 39.7), (10.75, 41.4)], .0048, 1, (10.75, 41.4)), ([(10.55, 39.7), (9.9, 40.3), (9.3, 40.5)], .0045, 2), ([(10.45, 43.3), (10.2, 44.6), (10.4, 45.6)], .006, 3, (10.45, 43.3)), ([(10.75, 38.0), (11.7, 38.0)], .004, 4))
TINT = (1.30, 1.52, 1.56)                                                           # the scene light is darker and warmer than the drawing's light
OUTSIDE = 0.0887                                                                    # linear value of the flat grey ground around the corner


def blob(x, y, cx, cy, rx, ry, an, ir, seed):
    c, s = math.cos(an), math.sin(an); u, v = ((x - cx) * c + (y - cy) * s) / rx, (-(x - cx) * s + (y - cy) * c) / ry
    return 1 - (np.abs(u) ** 2.6 + np.abs(v) ** 2.6) ** (1 / 2.6) + (fbm(x, y, .45, seed, 5) - .5) * ir


def crack(gx, gy, P, w, seed, thin=None):
    """thin: an end of the crack that tapers out over the last 0.4 m."""
    r = np.random.default_rng(seed); P = np.array(P, float)
    for amp in (.13, .07, .035, .016, .008):
        M = (P[1:] + P[:-1]) / 2 + r.normal(0, amp, (len(P) - 1, 2)) * .62; Q = np.empty((len(P) * 2 - 1, 2)); Q[::2] = P; Q[1::2] = M; P = Q
    out = np.zeros(gx.shape, "f4")
    for a, b in zip(P, P[1:]):
        i0, i1 = (int(np.clip((f(a[0], b[0]) + d - BX0) / PX, 0, NX)) for f, d in ((min, -.06), (max, .06))); j0, j1 = (int(np.clip((f(a[1], b[1]) + d - Y0) / PX, 0, NY)) for f, d in ((min, -.06), (max, .06)))
        if i1 <= i0 or j1 <= j0:
            continue
        sx, sy = gx[j0:j1, i0:i1] - a[0], gy[j0:j1, i0:i1] - a[1]; d = b - a; t = np.clip((sx * d[0] + sy * d[1]) / max(d @ d, 1e-9), 0, 1); dist = np.hypot(sx - t * d[0], sy - t * d[1])
        ww = w * (.45 + 1.1 * r.random()); ww = ww if thin is None else ww * (.12 + .88 * float(smooth(0, .4, math.dist((a + b) / 2, thin)))); wide = ww if thin is None or math.dist((a + b) / 2, thin) >= .4 else max(ww, PX * .9); out[j0:j1, i0:i1] = np.maximum(out[j0:j1, i0:i1], (1 - smooth(wide * .5, wide, dist)) * min(1, ww / wide))
    return out


def paint():
    """Colour (linear), smoothness and relief (metres) of the lane. Same recipe and seeds as look_corner_road.py; the stair and the fade to the grey ground are new."""
    gx, gy = np.meshgrid(BX0 + (np.arange(NX) + .5) * PX, Y0 + (np.arange(NY) + .5) * PX); gx, gy = gx.astype("f4"), gy.astype("f4"); f3 = lambda *a: np.array(a, "f4")
    pool = ThreadPoolExecutor(8); F = lambda *a: pool.submit(fbm, gx, gy, *a); N = lambda *a: pool.submit(noise, gx, gy, *a)
    job = {k: F(*v) for k, v in dict(w1=(.9, 11), w2=(.9, 21), wf=(.09, 31, 3), lev=(.8, 41, 3), wall=(.30, 171, 5), tr=(.8, 191, 3), da=(.3, 201, 4), mo=(.4, 231, 5), mz=(1.3, 241, 3), di=(.35, 251, 5), c1=(.55, 261, 6), c3=(.07, 272, 3), sp=(.28, 281, 4), st1=(.9, 301, 5), st2=(.16, 311, 4), st3=(.45, 321, 4), fade=(.5, 331, 4)).items()}
    job |= {k: N(*v) for k, v in dict(s1=(.013, 81), s2=(.021, 82), s3=(.05, 83), n11=(.011, 271), f1=(.010, 291), f2=(.026, 292)).items()}
    wm = np.zeros(gx.shape, bool)
    for P in FEET:
        wm |= inside(gx, gy, P)
    wm = wm.astype("f4"); near = np.where(wm > 0, 1, np.clip(np.maximum(blur(blur(wm, 14), 14) * 2, blur(blur(wm, 60), 60) * 1.9), 0, 1)); J = {k: v.result() for k, v in job.items()}
    quiet = 1 - smooth(7.0, 8.6, gx)                              # the wedge: walls on both sides, but old quiet concrete, not rubble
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
    brk = np.maximum(brk, smooth(.50, .78, near * (.62 - .30 * quiet) + (J["wall"] - .5) * 1.5) * .85); h = h - brk * .022 + brk * smooth(.4, .7, stone) * .009
    cr = np.maximum.reduce([crack(gx, gy, *c) for c in CRACKS]) * (1 - brk * .8); h = h - cr * .007
    # matte dark stains, left by washing water that runs down the lane
    path = 10.45 + .42 * np.sin((gy - 36) * .85) + w2 * .9; trail = np.exp(-((gx - path) / .27) ** 2) * smooth(.32, .52, J["tr"] + .06); damp = smooth(.35, .75, trail + (J["da"] - .5) * .5)
    moss = smooth(.45, .75, near * .75 + (J["mo"] - .5) * .9) * smooth(.4, .62, J["mz"]); dirt = smooth(.18, .85, near * (.95 - .45 * quiet) + (J["di"] - .5) * 1.3)
    mix = lambda a, b, m: a * (1 - m[..., None]) + b * m[..., None]
    col = (tone * (.55 + .80 * J["c1"]) * (.80 + .34 * J["n11"]) * (.84 + .30 * J["c3"]))[..., None] * mix(f3(.62, .575, .505), f3(.63, .53, .42), warm); col *= (1 - .45 * smooth(.70, .74, J["sp"]))[..., None]
    sc = smooth(.40, .66, stone); col = mix(col, mix(f3(.115, .092, .070), f3(.245, .215, .178), sc), brk); col = mix(col, f3(.125, .095, .068), .82 * dirt); col = mix(col, f3(.085, .10, .04), .55 * moss)
    col *= (1 - .55 * edge)[..., None]; col = mix(col, f3(.035, .028, .022), cr); col *= (1 - .45 * damp)[..., None]; gloss = np.clip(.08 + .42 * damp, 0, 1)
    # the last metre before the two shared edges turns into the recipe of the lower lane, which goes on behind them
    F2 = WL.Field(11.0, 31.6, 16.4, 36.4); low = WL.paint(F2, LOW.recipe); c = F2.cut(11.0, Y0, X1, 36.4); a = np.s_[:int(round((36.4 - Y0) / PX)), int(round((11.0 - BX0) / PX)):]; j = smooth(.10, 1.05, LOW.joint(gx[a], gy[a])).astype("f4")
    col[a] = mix(low["col"][c], col[a], j); gloss[a] = low["gloss"][c] * (1 - j) + gloss[a] * j; h[a] = low["h"][c] * (1 - j) + h[a] * j; low_height = LOW.height(F2, low["h"])
    # stair: treads in place, risers as strips under S1_C3; darker, dirt in the inner corners, worn edges, a few cement repairs
    t, p = on_stair(gx, gy); treads = (t > -.02) & (t < RUN + .02) & (np.abs(p) < HALF + .02); u, v = gx - RISER_AT[0], gy - RISER_AT[1]; strips = (u > -.05) & (u < 2 * HALF + .05) & (v > -.05) & (v < RISERS * .25)
    if treads.any():
        k = np.where(treads, np.mod(t, TREAD) / TREAD, 0); back = smooth(.55, 1.0, k); nose = 1 - smooth(.0, .10, k); vz = np.clip(np.mod(v, .25) / RISE, 0, 1); low = 1 - smooth(0, .45, vz); lip = smooth(.86, 1.0, vz)
        occ = np.where(strips, low * .75, back * .70); worn = np.where(strips, lip, nose)
        c = (.55 + .8 * J["c1"] * .6 + .2 * J["c3"])[..., None] * f3(.235, .205, .165); c = mix(c, f3(.30, .28, .245), smooth(.54, .57, J["st1"]) * .55); c = mix(c, f3(.085, .068, .050), np.clip(occ * (.55 + .9 * J["st3"]), 0, 1))
        c = mix(c, f3(.075, .062, .050), smooth(.58, .72, J["st2"]) * .40); c = mix(c, f3(.33, .30, .255), worn * smooth(.38, .62, J["st3"]) * .55); c *= (.82 + .36 * J["n11"])[..., None]
        st = (treads | strips); col = np.where(st[..., None], c, col); gloss = np.where(st, .09, gloss); h = np.where(st, (J["st2"] - .5) * .004, h)
    # border: the last part before the open edges runs out into the flat grey ground
    db = fade_border(gx, gy); k = smooth(.04, .75, db + (J["fade"] - .5) * .7 * smooth(0, .3, db)); col = mix(np.full(col.shape, OUTSIDE, "f4"), col * f3(*TINT), k); gloss = .05 * (1 - k) + gloss * k
    fine = h + ((J["f1"] - .5) * .0030 + (J["f2"] - .5) * .0045) * k; hidden = wm.astype(bool) & ~strips
    for P in FEET:                                              # nothing to see deep under the houses: flat values keep the files small
        hidden &= ~(inside(gx, gy, P) & (edge_distance(gx, gy, P) > -.12))
    return dict(col=col, gloss=gloss, h=h, fine=fine, hidden=hidden, k=k, low=low_height)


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
    """Colour + smoothness and normals, cut out of the painted field: two maps for the lane and two small ones for the wedge."""
    hid = M["hidden"]; rgb = u8(srgb(M["col"])); rgb[hid] = 90; a = u8(M["gloss"]); a[hid] = 20
    fine = M["fine"] - blur(blur(M["h"], 8), 8)                   # the slow part of the relief is in the mesh
    n = normal_map(fine, PX, .9); n[hid] = (0, 0, 1); n = u8(n * .5 + .5) // 2 * 2; n[..., 2] = 254                    # even steps: a fifth smaller, not visible; blue is rebuilt by the shader
    px = lambda v, o: int(round((v - o) / PX))
    for name, cut in (("Lane", np.s_[:, px(X0, BX0):]), ("Wedge", np.s_[px(WY0, Y0):px(WY1, Y0), px(WX0, BX0):px(X0, BX0)])):
        png(TEX / f"T_S1_{name}_BaseSmooth.png", np.dstack([rgb[cut], a[cut]])); png(TEX / f"T_S1_{name}_Normal.png", n[cut])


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
        x, y = np.asarray(x, float), np.asarray(y, float); t, p, st, land, on = zones(x, y); g = np.where((x > X0 + 1e-6) | (y < WY0 - .1) | (y > WY1 + .1), bilinear(GROUND["lane"].astype("f8"), x, y, X0, Y0, float(GROUND["lane_origin"][2])), bilinear(WEDGE["wedge"].astype("f8"), x, y, *(float(v) for v in WEDGE["origin"])))
        db = from_border(x, y); q = np.abs(p); r = np.where(on, 0, bilinear(R.astype("f8"), x, y, BX0 + PX / 2, Y0 + PX / 2, PX)) * smooth(0, .3, fade_border(x, y))
        away = np.maximum.reduce([-.10 - t, t - RUN - .02, q - CHEEK, np.zeros_like(t)]); land_d = np.maximum(np.maximum(RUN - t, t - RUN - .48), q - 1.15); r = r * smooth(0, .35, np.minimum(away, np.maximum(land_d, 0)))
        near_land = smooth(.45, .0, land_d) * (t > RUN - .02); g = g * (1 - near_land) + (TOP[2] + .001) * near_land       # the old ground dipped under the landing slab
        b = (1 - smooth(0, .45, away)) * smooth(0, .6, db); g = g * (1 - b) + ramp(t) * b                                  # the ramps run out into the old ground, no step
        return g + (r if relief else 0)
    return z


def cells(step, depth, old=0.0, rect=(X0, Y0, X1, Y1), nx=None):
    """Grid over the lane (or another rectangle) without the squares that lie deeper than `depth` inside a house."""
    x0, y0, x1, y1 = rect; nx, ny = nx or int(round((x1 - x0) / step)), int(round((y1 - y0) / step)); xs, ys = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1); x, y = np.meshgrid(xs, ys); d = np.full(x.shape, 1e9)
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


def skirt(P, mat, rect=(X0, Y0, X1, Y1), joined=()):
    """Tucks the outer border of a ground mesh a little under the old ground, so that no crack of light shows along the cut.
    joined: (x, y from, y to) where another new ground mesh goes on."""
    v = P.v; edge = lambda a, b: next((d for d, (k, c) in (((-1, 0), (0, rect[0])), ((1, 0), (0, rect[2])), ((0, -1), (1, rect[1])), ((0, 1), (1, rect[3]))) if abs(v[a][k] - c) < 1e-6 and abs(v[b][k] - c) < 1e-6), None)
    for f in list(P.f):
        for a, b in zip(f, f[1:] + f[:1]):
            d = edge(a, b)
            if d and not any(abs(v[a][0] - x) < 1e-6 and abs(v[b][0] - x) < 1e-6 and min(v[a][1], v[b][1]) > y0 - 1e-6 and max(v[a][1], v[b][1]) < y1 + 1e-6 for x, y0, y1 in joined):
                o = lambda i: (v[i][0] + d[0] * .06, v[i][1] + d[1] * .06, v[i][2] - .03); P.face(mat, [v[b], v[a], o(a), o(b)], True)


def uv_xy(P, rect=(X0, Y0, X1, Y1)):
    v = np.array(P.v)[[i for f in P.f for i in f]]; return np.stack([(v[:, 0] - rect[0]) / (rect[2] - rect[0]), (v[:, 1] - rect[1]) / (rect[3] - rect[1])], 1)


def merge(P, Q):
    k = len(P.v); P.v += Q.v; P.f += [tuple(i + k for i in f) for f in Q.f]; P.m += Q.m; P.smooth += Q.smooth


def lane_visible(Z, step=.06):
    x, y, keep = cells(step, .10, .35); t, p, st, land, on = zones(x, y); c = lambda a: a[:-1, :-1] & a[1:, :-1] & a[:-1, 1:] & a[1:, 1:]
    in_stair = (t > .10) & (t < RUN - .05) & (np.abs(p) < CHEEK - .05); keep &= ~c(in_stair)                          # stair and ramps have their own mesh
    slab = (t > RUN - .10) & (t < RUN + .44) & (np.abs(p) < 1.11); z = Z(x, y); z = np.where(on, z - .012, z); z = np.where(slab, TOP[2] - .05, z); z = np.where((t > .10) & (t < RUN) & (np.abs(p) < HALF - .09), FOOT[2] - .05 + (TOP[2] - FOOT[2]) * np.clip(t / RUN, 0, 1) - .22, z)
    P = grid_part("S1_Lane", "Lane", x, y, z, keep)
    # ramps on both sides of the steps, laid along the stair
    for s in (-1, 1):
        T = np.linspace(-.10, RUN + .08, 46); far = np.minimum(CHEEK, np.maximum(HALF, np.where(s < 0, (FOOT[1] - Y0 + DIR[1] * T) / SIDE[1], (X1 - FOOT[0] - DIR[0] * T) / SIDE[0]))); q0 = HALF - .05; tt = np.tile(T, (12, 1)); qq = q0 + (far - q0) * np.linspace(0, 1, 12)[:, None]; xx, yy = (FOOT[k] + DIR[k] * tt + SIDE[k] * qq * s for k in (0, 1)); xx, yy = np.clip(xx, X0, X1), np.clip(yy, Y0, Y1); zz = Z(xx, yy, False) + .008 * (fbm(xx, yy, .55, 401, 3) - .5) * smooth(0, .2, tt + .1) * smooth(0, .3, RUN - tt) * smooth(0, .3, from_border(xx, yy)) - .02 * smooth(RUN + .01, RUN + .08, tt)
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
    v = np.array(P.v); v[:, 0] = np.clip(v[:, 0], X0, X1); v[:, 1] = np.clip(v[:, 1], Y0, Y1); P.v = [tuple(q) for q in v.tolist()]; skirt(P, "Lane", joined=[(X0, WY0, WY1)]); return P


def wedge_visible(Z):
    """Ground between S5B_C02 and S1_E3, west of the lane. Its rows meet the rows of the lane at x = X0, so both share their border points."""
    rect = (WX0, WY0, X0, WY1); x, y, keep = cells(.06, .10, .35, rect, nx=28); P = grid_part("S1_Wedge", "Wedge", x, y, Z(x, y), keep); skirt(P, "Wedge", rect, [(X0, WY0, WY1)]); return P


def join_normals(a, b, given=lambda x, y, z: None):
    """The same normals on both sides of the border x = X0, so that the light shows no seam. given: other points of a with a given normal (the edges shared with the lower lane)."""
    key = lambda v: (round(v.co.y, 4), round(v.co.z, 4)); at = [{key(v): v.index for v in o.data.vertices if abs(v.co.x - X0) < 1e-5 and WY0 - 1e-4 < v.co.y < WY1 + 1e-4} for o in (a, b)]; both = sorted(set(at[0]) & set(at[1])); new = [{}, {}]
    for k in both:
        n = a.data.vertices[at[0][k]].normal + b.data.vertices[at[1][k]].normal; n.normalize(); new[0][at[0][k]] = new[1][at[1][k]] = tuple(n)
    low = {v.index: n for v in a.data.vertices if (n := given(*v.co)) is not None}; new[0] |= low; print("JOINT points", len(low))
    for o, m in zip((a, b), new):
        me = o.data; me.normals_split_custom_set([m.get(l.vertex_index) or tuple(c.vector) for l, c in zip(me.loops, me.corner_normals)])
    return len(both)


FOOT_PATCH = (13.0, 32.4, 13.5, 32.6)


def lane_walk(Z, lane, wedge):
    """Walking surface: the visible height, smoothed over 0.4 m, without the patches and cracks a child would stumble over. Under the stair it stays below the steps."""
    s = .05; nx, ny = int(round((X1 - WX0) / s)), int(round((Y1 - Y0) / s)); fx, fy = np.meshgrid(np.linspace(WX0, X1, nx + 1), np.linspace(Y0, Y1, ny + 1)); t, p, st, land, on = zones(fx, fy); z = Z(fx, fy); w = (~st).astype("f8")
    for P in FEET:
        w[edge_distance(fx, fy, P) < -.02] = 0
    k = np.ones(9); k[0] = k[-1] = .5; k /= k.sum()                # 0.4 m window

    def conv(a):
        for ax in (0, 1):
            a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 4, mode="edge"), k, "valid"), ax, a)
        return a
    n = conv(w); sm = np.where(n > .02, conv(z * w) / np.maximum(n, 1e-9), z); db = from_border(fx, fy); e = smooth(0, .4, db); sm = z * (1 - e) + sm * e
    sm = np.where(on & (t > .15) & (t < RUN - .15), z, sm); sm = np.where((t > .06) & (t < RUN + .02) & (np.abs(p) < HALF - .06), ramp(t) - .20, sm); sm = np.where((t > RUN + .06) & (t < RUN + .42) & (np.abs(p) < 1.09), TOP[2] - .03, sm)
    free = (np.abs(p) > HALF - .06) | (t < 0) | (t > RUN); m0 = len(lane.v); T = BVHTree.FromPolygons(lane.v + wedge.v, lane.f + [tuple(i + m0 for i in f) for f in wedge.f])
    seen = np.array([(lambda h: h.z if h else math.nan)(T.ray_cast(Vector((min(max(a, WX0 + 1e-4), X1 - 1e-4), min(max(b, Y0 + 1e-4), Y1 - 1e-4), 20)), Vector((0, 0, -1)))[0]) for a, b in zip(fx.ravel(), fy.ravel())]).reshape(fx.shape); z = np.where(np.isnan(seen), z, seen); free &= (np.abs(p) > 1.15) | (t < RUN + .06) | (t > RUN + .48); sm = np.where(free, np.clip(sm, z - .010, z + .010), sm)      # never far from what is seen
    rect = (WX0, Y0, X1, Y1); x, y, keep = cells(s, .30, rect=rect); cx, cy = (x[:-1, :-1] + x[1:, 1:]) / 2, (y[:-1, :-1] + y[1:, 1:]) / 2
    keep &= (cx > X0) | ((cy > WY0) & (cy < WY1)); a0, b0, a1, b1 = FOOT_PATCH; keep &= ~((cx > a0) & (cx < a1) & (cy > b0) & (cy < b1)); P = grid_part("S1_Lane_Walk", "Collider", x, y, sm, keep)
    # beside the stair foot the old ground rises steeply within a hand's width: there the walking surface follows the visible ground on a fine grid
    px, py = np.meshgrid(np.linspace(a0, a1, 41), np.linspace(b0, b1, 17)); base = bilinear(sm, px, py, WX0, Y0, s); hit = np.array([(lambda h: h.z if h else math.nan)(T.ray_cast(Vector((a, max(b, Y0 + 1e-4), 20)), Vector((0, 0, -1)))[0]) for a, b in zip(px.ravel(), py.ravel())]).reshape(px.shape)
    merge(P, grid_part("p", "Collider", px, py, np.where(np.isnan(hit), base, hit), np.ones((16, 40), bool))); skirt(P, "Collider", rect); skirt(P, "Collider", (X0, -1, 99, 99), [(X0, WY0, WY1)]); return P, (fx, fy, sm)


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


WEEDS += [(x, 39.17) for x in (7.62, 7.05, 6.90, 6.35)] + [(x, 40.70 + (2.9 - x) * 3.6 / 5.6 + .25) for x in (7.0, 6.45, 6.38)]      # the wedge, along both walls


def weeds(Z):
    P = H.Part("S1_Lane_Weeds"); r = np.random.default_rng(5)
    for x, y in WEEDS:
        for _ in range(r.integers(9, 18)):
            bx, by = x + r.normal(0, .035), y + r.normal(0, .045); an = r.random() * 6.28; h = r.uniform(.035, .13); le = h * r.uniform(.2, .7); p = np.array([bx, by, float(Z(bx, by)) - .01]); w = np.array([-math.sin(an), math.cos(an), 0]) * .004
            mid = p + [math.cos(an) * le * .4, math.sin(an) * le * .4, h * .65]; tip = p + [math.cos(an) * le, math.sin(an) * le, h]; P.face("Weed", [p - w, p + w, mid + w, mid - w], True); P.face("Weed", [mid - w, mid + w, tip], True)
    return P


# ================================================================================================ cracks in the plaster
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


# peel scale, threshold, threshold in the band, top of the band: the values of the materials in S1Corner.cs
PEEL = {"S1_E3": (1.23, .645, .72, 5.75), "S1_C3": (1.9, .63, .80, 5.62), "S1_E1": (1.94, .693, .693, -1000.0), "S5B_C02": (.8, .657, .657, -1000.0)}
C02_FRONT = [((8.5589, 37.1545), (2.98, 40.74)), ((5.74, 32.79), (8.5589, 37.1545))]                                                   # the two visible plaster walls of the slanted house
CRACK_AREA, STRIP = 2.2, .012                                       # one crack for so many square metres of wall; width of a strip, the line in it is 1 to 3 mm


class Wall:
    """Plaster wall in the coordinates of the shader: u along the wall, z up."""

    def __init__(self, f, peel):
        self.f = f; self.s, self.th, self.td, self.band = peel; self.u0 = -f.p[0] * f.n[1] + f.p[1] * f.n[0]; self.du = -f.a[0] * f.n[1] + f.a[1] * f.n[0]      # u = u0 + du * s, du = 1 or -1

    def field(self, s, z):
        x = self.f.p[0] + self.f.a[0] * s; y = self.f.p[1] + self.f.a[1] * s; return peel_field(-x, z, -y, self.s)

    def cut(self, z):
        return self.th + (self.td - self.th) * np.clip((self.band + .02 - z) / .22, 0, 1)

    def fine(self, s, z):
        u = self.u0 + self.du * s; return self.field(s, z) + (fbm3(u * 9, z * 9, 5.0) - .5) * .035 * self.s / 1.23

    def gone_now(self, s, z):
        """Positive where FavelaTriplanarLitBroken.shader shows no paint: chips and fine noise from the two small textures. s, z: arrays of points."""
        u = self.u0 + self.du * s; v = np.stack([u, z], 1); c = []; near = np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]); fine = lambda s, z: self.field(s, z) + break_noise((self.u0 + self.du * s) / BREAK_M, z / BREAK_M) * .035 * self.s / 1.23
        for size, _, shift in CHIPS:
            i = np.floor(v / size).astype(int)[:, None] + near; q = i + CELLS[(i[..., 1] + shift[1]) % BREAK_CELLS, (i[..., 0] + shift[0]) % BREAK_CELLS, :2] / 255; e = q - (v / size)[:, None]; q = q[np.arange(len(v)), np.hypot(e[..., 0], e[..., 1]).argmin(1)] * size; c.append(fine((q[:, 0] - self.u0) / self.du, q[:, 1]))
        return .45 * c[0] + .30 * c[1] + .25 * fine(s, z) + break_noise(u / BREAK_G, z / BREAK_G, CELLS[..., 2]) * .012 - self.cut(z) + .010 * self.s / 1.23

    def gone(self, s, z):
        """The outline of the second delivery, in which the cracks were laid out: positive where that shader showed no paint. s, z: arrays of points."""
        u = self.u0 + self.du * s; v = np.stack([u, z], 1); c = []; near = np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])
        for size, seed in ((.045, 1.0), (.016, 2.0)):
            i = np.floor(v / size)[:, None] + near; q = i + np.stack([hash13(i[..., 0], i[..., 1], seed), hash13(i[..., 1], seed + 4.7, i[..., 0])], -1); e = q - (v / size)[:, None]; q = q[np.arange(len(v)), np.hypot(e[..., 0], e[..., 1]).argmin(1)] * size; c.append(self.fine((q[:, 0] - self.u0) / self.du, q[:, 1]))
        return .45 * c[0] + .30 * c[1] + .25 * self.fine(s, z) + (fbm3(u * 40, z * 40, 9.0) - .5) * .012 - self.cut(z) + .010 * self.s / 1.23


BREAK_M, BREAK_G, BREAK_PX, BREAK_CELLS = 5.76, .36, 1536, 512         # metres per period of the fine noise (outline, grain), its pixels, cells per side of the chip texture; _BreakMaps in the materials
CHIPS = ((.045, 1.0, (0, 0)), (.016, 2.0, (211, 97)))                # chip grids: cell size, seed in the old formula, place in the texture
CRACK_WALLS = {"S1_E3": (4.2, 11.5), "S1_C3": (4.2, 7.5), "S1_E1": (2.4, 8.35), "S5B_C02": (4.94, 7.74)}                                  # heights with painted plaster


def plaster_walls(house):
    rings = [(k, f) for k, f in enumerate(H.ring(HOUSES[house]["polygon_xy"]))] if house in HOUSES else [(k, H.Frame(*w)) for k, w in enumerate(C02_FRONT)]
    return [(k, f) for k, f in rings if (house, k) not in (("S1_E3", 2), ("S1_E3", 3), ("S1_C3", 1), ("S1_C3", 2))]                       # the others stand against houses


def break_maps():
    """The two small tiling textures of the broken edges, shared by all plaster: fine noise (four octaves, as in fbm3) and one random point per cell of the chip grids (red, green) with the finest grain in blue.
    Where a broken edge of this corner lies, they hold the values of the old formula, so that the approved outlines stay; where two walls want the same texel, the more visible one gets it."""
    n = BREAK_PX; r = np.random.default_rng(4711)

    def tile(n, *octaves):
        out = np.zeros((n, n))
        for w, m, layer in octaves:
            g = r.random((2, m, m)); g = g[0] * (1 - layer) + g[1] * layer; t = (np.arange(n) + .5) / n * m; i = np.floor(t).astype(int); f = t - i; f = f * f * (3 - 2 * f); a, b = i % m, (i + 1) % m
            row = g[:, a] * (1 - f) + g[:, b] * f; out += w * (row[a] * (1 - f)[:, None] + row[b] * f[:, None])
        return out / .9375
    base = tile(n, (.5, 52, 0), (.25, 105, .065), (.125, 208, .93), (.0625, 418, .81)); cells = r.integers(0, 256, (BREAK_CELLS, BREAK_CELLS, 3), dtype="u1"); cells[..., 2] = u8(tile(BREAK_CELLS, (.5, 14, 0), (.25, 29, .3), (.125, 58, .85), (.0625, 116, .85)))
    jobs = [(h, f, (1 if h == "S1_E1" else 4)) for h in PEEL for _, f in plaster_walls(h)]

    def wall(job):
        house, f, rank = job; w = Wall(f, PEEL[house]); lo, hi = CRACK_WALLS[house]; q = .01; k = w.s / 1.23; s, z = np.meshgrid(np.arange(0, f.L + q, q), np.arange(lo, hi + q, q)); d = np.exp(-((w.field(s, z) - w.cut(z)) / (.022 * k)) ** 2) * rank
        px = BREAK_M / n; ua, ub = sorted((w.u0, w.u0 + w.du * f.L)); near = lambda u, v: d[np.clip(np.round((v - lo) / q).astype(int), 0, d.shape[0] - 1), np.clip(np.round((u - w.u0) / w.du / q).astype(int), 0, d.shape[1] - 1)]
        i, j = np.meshgrid(np.arange(int(ua / px) - 2, int(ub / px) + 2), np.arange(int(lo / px), int(hi / px) + 1)); g = near((i + .5) * px, (j + .5) * px); on = g > .05 * rank; i, j, g = i[on], j[on], g[on]
        fine = (j % n * n + i % n, g ** 3, fbm3((i + .5) * px * 9, (j + .5) * px * 9, 5.0)); points = []
        for size, seed, shift in CHIPS:
            i, j = np.meshgrid(np.arange(math.floor(ua / size) - 1, math.floor(ub / size) + 2), np.arange(math.floor(lo / size) - 1, math.floor(hi / size) + 2)); g = near((i + .5) * size, (j + .5) * size) * (3 if size > .03 else 1); on = g > .03 * rank; i, j, g = i[on], j[on], g[on]
            points.append(((j + shift[1]) % BREAK_CELLS * BREAK_CELLS + (i + shift[0]) % BREAK_CELLS, g, np.stack([hash13(i, j, seed), hash13(j, seed + 4.7, i)], 1)))
        return fine, points
    with ThreadPoolExecutor(6) as ex:
        found = list(ex.map(wall, jobs))
    num, den = np.zeros(n * n), np.zeros(n * n)
    for (k, g, v), _ in found:
        num += np.bincount(k, g * v, n * n); den += np.bincount(k, g, n * n)
    k, g, v = (np.concatenate([q[c] for _, p in found for q in p]) for c in range(3)); order = np.argsort(g, kind="stable"); cells.reshape(-1, 3)[k[order], :2] = u8(v[order])      # the last one written is the one nearest to an edge
    e = .02; return u8((num + e * base.ravel()) / (den + e)).reshape(n, n), cells


SHIFTS = np.array(sorted(((a * .01, b * .01) for a in range(-16, 17) for b in range(-16, 17) if a * a + b * b <= 256), key=lambda q: (round(q[0] ** 2 + q[1] ** 2, 6), q)))


NOISE, CELLS = break_maps()


def break_noise(u, v, T=NOISE):
    """What the shader reads from a smooth map at (u, v), minus 0.5."""
    n = len(T); x, y = np.asarray(u) * n - .5, np.asarray(v) * n - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = x - i, y - j; q = lambda a, b: T[b % n, a % n] / 255
    return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - g) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * g - .5


def crack_parts(built):
    """Thin wandering cracks that start at a broken edge: strips 4 mm in front of the wall with a small shared crack texture. Only where plaster is really seen: a ray from the front must hit it."""
    V, F, M = [], [], []
    for q in built:
        k = len(V); V += q.v; F += [tuple(i + k for i in f) for f in q.f]; M += q.m
    T = BVHTree.FromPolygons(V, F); out, count, moved = [], {}, {}
    for house, peel in PEEL.items():
        P, uv = H.Part(house + "_Cracks"), []
        for k, f in plaster_walls(house):
            w = Wall(f, peel); lo, hi = CRACK_WALLS[house]; S, Z = (q.ravel() for q in np.meshgrid(np.arange(0, f.L, .008), np.arange(lo, hi, .008))); on = np.abs(w.field(S, Z) - w.cut(Z)) < .08 * w.s / 1.23; a1, a2 = w.gone(S[on], Z[on]) > 0, w.gone_now(S[on], Z[on]) > 0; print(f"OUTLINE {house} wall {k}: fallen plaster {a1.sum() * 64e-6:.3f} m2 before, {a2.sum() * 64e-6:.3f} now, different {(a1 != a2).sum() * 64e-6:.3f} m2"); want = int(f.L * (hi - lo) / CRACK_AREA); rnd = np.random.default_rng(700 + 10 * len(count) + k)
            s, z = np.meshgrid(np.arange(.03, f.L - .03, .02), np.arange(lo, hi, .02)); a = w.field(s, z); gz, gs = np.gradient(a); jj, ii = np.where(np.abs(a - w.cut(z) + .012 * w.s / 1.23) < .006)

            def seen(q):
                h = T.ray_cast(Vector(f.at(q[0], .30, q[1])), Vector(-f.n), .6); return h[0] is not None and "Plaster" in M[h[2]] + ("Plaster" if M[h[2]].startswith("Dado") else "") and abs(h[3] - .30 + OFF.get(house, 0)) < .02
            starts, made = [], 0
            for apart in (.45, .25, .12):
                for c in rnd.permutation(len(jj)):
                    if made == want:
                        break
                    j, i = jj[c], ii[c]; q = np.array([s[j, i], z[j, i]])
                    if any(np.hypot(*(q - o)) < apart for o in starts):
                        continue
                    an = math.atan2(-gz[j, i], -gs[j, i]) + rnd.normal(0, .5); tr = an; pts = [q]
                    for _ in range(int(rnd.uniform(.20, .60) / .02) + 3):
                        tr += rnd.normal(0, .2) + (an - tr) * .12; e = tr + rnd.normal(0, .42); pts.append(pts[-1] + .02 * np.array([math.cos(e), math.sin(e)]))
                    pts = np.array(pts); free = w.gone(pts[:, 0], pts[:, 1]) < 0; b = next((n for n in range(min(8, len(pts))) if all(free[n:n + 3])), None)       # leave the patch
                    if b is None:
                        continue
                    head = max(b - 1, 0); back = pts[0] - .01 * np.arange(12, 0, -1)[:, None] * [math.cos(an), math.sin(an)]; full = np.concatenate([back, pts])      # the way back into the patch, for the new outline
                    pts = pts[max(b - 1, 0):]; free = free[max(b - 1, 0):]; end = next((n for n in range(1, len(pts)) if not free[n] or not (.02 < pts[n][0] < f.L - .02) or (n > 3 and np.hypot(*(pts[:n - 3] - pts[n]).T).min() < 2 * STRIP) or not seen(pts[n])), len(pts))
                    if end < 11 or not seen(pts[0]):                # shorter than 0.2 m
                        continue
                    pts = pts[:end]; starts.append(q); made += 1
                    # same crack, moved to the outline of the present shader: it starts at the last point inside the patch and ends where it did
                    full = full[:len(back) + head + end]; near = len(back) + head; n0 = len(pts)
                    best = (9, None)      # where the edge has moved, the crack goes to the nearest place that has one: least shift plus least way along the crack
                    for c, o in enumerate(SHIFTS):
                        far = np.hypot(*o)
                        if far >= best[0]:
                            break
                        if c % 50 == 0:
                            O = SHIFTS[c:c + 50, None] + full; G = w.gone_now(O[..., 0].ravel(), O[..., 1].ravel()).reshape(-1, len(full)) >= 0
                        g = G[c % 50]
                        for n in range(len(full) - 8):
                            way = far + np.hypot(*(full[n] - full[near]))
                            if way < best[0] and g[n] and not g[n + 1]:
                                stop = next((m for m in range(n + 1, len(full)) if g[m]), len(full)); new = full[n:stop] + o
                                if stop - n >= min(11, n0) and seen(new[0]) and seen(new[-1]) and .02 < new[:, 0].min() and new[:, 0].max() < f.L - .02:
                                    best = (way, new)
                    way = "no edge" if best[1] is None else "not moved" if best[0] == 0 else "moved up to 2 cm" if best[0] < .021 else "moved up to 5 cm" if best[0] < .051 else "moved farther"; moved[way] = moved.get(way, 0) + 1; pts = pts if best[1] is None else best[1]
                    d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; side = np.stack([-d[:, 1], d[:, 0]], 1) * STRIP / 2; col, flip = rnd.integers(4), rnd.integers(2); n = len(pts) - 1; h = T.ray_cast(Vector(f.at(pts[0][0], .30, pts[0][1])), Vector(-f.n), .6)[3]; at = lambda q: f.at(q[0], .304 - h, q[1])
                    for m in range(n):
                        P.face("Crack", [at(pts[m] - side[m]), at(pts[m + 1] - side[m + 1]), at(pts[m + 1] + side[m + 1]), at(pts[m] + side[m])], True)
                        l, g = (col + (1 - flip)) / 4, (col + flip) / 4; uv += [(l, m / n), (l, (m + 1) / n), (g, (m + 1) / n), (g, m / n)]
            count[f"{house} wall {k}"] = (made, want)
        out.append((P, uv))
    print("CRACKS", moved); return out, count


OFF = {"S5B_C02": 0.0}


def crack_strip():
    """Four crack lines side by side, 3 mm wide at the start (v = 0) and running out at the end; 12 mm by one crack each. Colour is multiplied with the wall, alpha is the line."""
    w, h = 64, 512; r = np.random.default_rng(55); a = []
    for _ in range(4):
        t = np.linspace(0, 1, h); walk = np.interp(t, np.linspace(0, 1, 40), r.normal(0, .32, 40)) + np.interp(t, np.linspace(0, 1, 150), r.normal(0, .16, 150)); half = (1.15 - .85 * t) * np.interp(t, np.linspace(0, 1, 60), r.uniform(.55, 1.25, 60)); x = (np.arange(w) + .5) / w * 12 - 6
        a.append((1 - smooth(half[:, None], half[:, None] + .8, np.abs(x[None] - walk[:, None]))) * smooth(1.0, .93, t)[:, None])
    a = np.concatenate(a, 1); png(TEX / "T_S1_CrackStrip.png", np.dstack([np.full(a.shape, 255, "u1")] * 3 + [u8(a * .9)]))


# ================================================================================================ file
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; coll = bpy.data.collections.new("SCENE1_CORNER_R1"); sc.collection.children.link(coll)
    built = [p for f in (house_e3, house_c3, house_e2, house_e1) for p in f()] + slanted_house() + [wires()]
    with ThreadPoolExecutor(2) as ex:
        a, b = ex.submit(paint), ex.submit(crack_parts, built); M = a.result(); cracks, crack_count = b.result()
    Z = lane_height(M)
    lane = lane_visible(Z); wedge = wedge_visible(Z); walk, (wx, wy, wz) = lane_walk(Z, lane, wedge); st, st_uv = stair_surface(); grass = weeds(Z); ground = damp_map(lambda x, y: np.where((x > X0) & (x < X1) & (y > Y0) & (y < Y1), Z(x, y, False), np.nan))
    with ThreadPoolExecutor(3) as ex:
        for j in [ex.submit(lane_maps, M), ex.submit(tiling_detail), ex.submit(sheet_rust), ex.submit(crack_strip), ex.submit(lambda: (png(TEX / "T_S1_BreakNoise.png", NOISE), png(TEX / "T_S1_BreakCells.png", CELLS)))]:
            j.result()
    names = sorted({m for p in built + [lane, wedge, walk, st, grass] + [c for c, _ in cracks] for m in p.m}); mats = {}
    for n in names:                                               # flat preview colours; the real materials are made in Unity
        m = mats[n] = bpy.data.materials.new("S1_" + n); c = LAYOUT["looks_linear_rgb"].get(n.removeprefix("C02_")) or {"Brick": (.32, .12, .07), "Lane": (.2, .19, .17), "Wedge": (.2, .19, .17), "Crack": (.05, .045, .04), "Weed": (.12, .19, .05), "PlasterOld_Ochre": (.74, .55, .28), "Plinth": (.12, .11, .1), "Door_Metal_Blue": (.13, .25, .42)}.get(n.removeprefix("C02_"), (.3, .29, .27)); m.diffuse_color = (*c, 1)
    obs = [p.build(coll, mats) for p in built if p.f] + [c.build(coll, mats, u) for c, u in cracks if c.f] + [lane.build(coll, mats, uv_xy(lane)), wedge.build(coll, mats, uv_xy(wedge, (WX0, WY0, X0, WY1))), st.build(coll, mats, st_uv), grass.build(coll, mats), walk.build(coll, mats, uv_xy(walk))]
    seam = join_normals(bpy.data.objects["S1_Lane"], bpy.data.objects["S1_Wedge"], LOW.joint_normal(M["low"])); objects = []; tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    for o in obs:
        role = "collider" if o.name == "S1_Lane_Walk" else "visual"; o["role"] = role; o.data.validate(); v = np.array([v.co for v in o.data.vertices])
        objects.append(dict(name=o.name, role=role, triangles=tri(o), materials=[m.name for m in o.data.materials], bbox_min=v.min(0).round(4).tolist(), bbox_max=v.max(0).round(4).tolist()))
    fresh = [o for o in obs if not o.name.startswith(("S5", "S1_Lane", "S1_Wedge", "S1_Joint"))]; pairs = zfix.same_facing_pairs(fresh)
    n = {k: sum(o["triangles"] for o in objects if o["name"].startswith(k) and not o["name"].endswith("_Cracks")) for k in ("S1_E1", "S1_E2", "S1_E3", "S1_C3", "S5", "S1_Lane", "S1_Wedge")}
    report = dict(task="A-SCENE1-CORNER-04", frame=LAYOUT["frame"], ground_height_map=ground, lane_uv_rect=[X0, Y0, X1, Y1], wedge_uv_rect=[WX0, WY0, X0, WY1], cracks_made_and_wanted=crack_count, seam_points=seam, objects=objects, triangles=dict(n, four_houses=sum(n[k] for k in ("S1_E1", "S1_E2", "S1_E3", "S1_C3")), visible_lane=sum(o["triangles"] for o in objects if o["name"].startswith(("S1_Lane", "S1_Wedge")) and o["role"] == "visual"), cracks=sum(o["triangles"] for o in objects if o["name"].endswith("_Cracks"))),
                  coplanar_pairs_in_new_houses=[[*a, *b, round(v, 6)] for (a, b), v in sorted(pairs.items())], textures={p.name: p.stat().st_size for p in sorted(TEX.glob("*.png"))})
    BLEND.parent.mkdir(parents=True, exist_ok=True); FBX.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str(FBX), use_selection=False, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0, axis_forward="-Z", axis_up="Y", use_space_transform=True, bake_space_transform=True, mesh_smooth_type="FACE", use_mesh_modifiers=True, use_custom_props=False, add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    FBX.with_suffix(".json").write_text(json.dumps({k: report[k] for k in ("task", "frame", "ground_height_map", "lane_uv_rect", "wedge_uv_rect", "objects", "triangles")}, indent=1) + "\n", encoding="utf-8", newline="\n")
    BLEND.with_suffix(".report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n"); bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
    print("CORNER", json.dumps(report["triangles"]), "cracks", crack_count, "seam", seam, "pairs", len(pairs), "png MB %.2f" % (sum(report["textures"].values()) / 1e6)); print("TEX", report["textures"])
    for q in report["coplanar_pairs_in_new_houses"][:25]:
        a, b = bpy.data.objects[q[0]].data, bpy.data.objects[q[2]].data; print("PAIR", q, a.materials[a.polygons[q[1]].material_index].name, [round(c, 2) for c in a.polygons[q[1]].center], b.materials[b.polygons[q[3]].material_index].name, [round(c, 2) for c in b.polygons[q[3]].center])


main()
