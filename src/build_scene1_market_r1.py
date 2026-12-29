"""A-SCENE1-LOT-01: the market of Scene 1, S1_mkt. Shell with one open and one closed shutter, shop window, painted letters, goods, fruit stand, gas cage, drink crates, the empty room for the turned copies of the approved interior, and simple colliders.

    blender -b --factory-startup --python-exit-code 1 --python src/build_scene1_market_r1.py [-- --blend OUT.blend --assets OUT_DIR]

Reads    verification/A-SCENE1-LOT-01/data/lot_layout.json, T_S1_BreakNoise.png and T_S1_BreakCells.png
Writes   blend/active/favela_scene1_market_r1.blend + .report.json, the FBX + JSON pair in Models/Scene1MarketR1, T_S1_Market_Paint.png (letters and blue line) and T_S1_Market_Goods.png (labels and fruit) in Textures/Scene1
Frame    Blender metres, +X east, +Y north, +Z up. Unity position = (-X, Z, -Y).
All product names are plain Portuguese words, no brand. The letters are drawn in favela_res/sign_letters.py. Deterministic: every random number has a seed.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from favela_res import polyhouse as H  # noqa: E402
from favela_res import scene1_parts as S1  # noqa: E402
from favela_res import sign_letters as L  # noqa: E402
from favela_res import worn_lane as W  # noqa: E402
from favela_res import zfix  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
arg = lambda name, default: Path(ARGS[ARGS.index(name) + 1]) if name in ARGS else default
BLEND = arg("--blend", ROOT / "blend/active/favela_scene1_market_r1.blend"); ASSETS = arg("--assets", ROOT / "unity/FavelaURPTest/Assets/Favela")
FBX = ASSETS / "Models/Scene1MarketR1/favela_scene1_market_r1.fbx"; TEX = ASSETS / "Textures/Scene1"; BREAK = ROOT / "unity/FavelaURPTest/Assets/Favela/Textures/Scene1"
LAYOUT = json.loads((ROOT / "verification/A-SCENE1-LOT-01/data/lot_layout.json").read_text(encoding="utf-8")); MK = LAYOUT["market"]; HOUSE = next(h for h in LAYOUT["houses"] if h["id"] == "S1_mkt"); INK = LAYOUT["letter_colours_linear_rgb"]
PEEL = {"PlasterOld_LotCream": (1.26, .685, .705, 4.12), "Dado_LotRed": (1.26, .685, .705, 4.12)}      # scale, threshold, threshold in the red foot, top of the foot
P4 = [tuple(p) for p in HOUSE["polygon_xy"]]; S_, E_, N_, W_ = H.ring(P4); X0, Y0, X1, Y1 = MK["room_inner_xy"]; FLOOR, CEIL = MK["floor_z"], MK["ceiling_z"]
OPEN, SHUT, WIN = (.75, 3.75, 3.22, 5.62), (5.15, 7.75, 3.22, 5.62), (5.14, 7.24, 4.06, 5.44); LAMP = (26.0, 33.95, 5.78); FOOT = .004


def skin(P, bands, f, holes=()):
    """Wall faces around holes, without reveals."""
    for z0, z1, m in bands:
        ss = sorted({0, f.L, *(v for h in holes for v in h[:2])}); zs = sorted({z0, z1, *(v for h in holes for v in h[2:] if z0 < v < z1)})
        for a, b in zip(ss, ss[1:]):
            for c, d in zip(zs, zs[1:]):
                if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes): H.quad(P, m, f, a, b, c, d)


def reveal(P, f, h, deep):
    a, b, c, d = h; q = lambda *p: P.face("Concrete", [f.at(*v) for v in p]); q((a, 0, c), (a, -deep, c), (a, -deep, d), (a, 0, d)); q((b, -deep, c), (b, 0, c), (b, 0, d), (b, -deep, d)); q((a, 0, d), (a, -deep, d), (b, -deep, d), (b, 0, d))


def shell():
    A, R, I = H.Part("S1_mkt_Walls"), H.Part("S1_mkt_Roof"), H.Part("S1_mkt_Room"); bands = [(.2, 4.12, "Dado_LotRed"), (4.12, 6.72, "PlasterOld_LotCream")]
    for f, holes in ((S_, ()), (E_, (WIN,)), (N_, (OPEN, SHUT)), (W_, ())): skin(A, bands, f, holes)
    H.prism(R, "Concrete", H.offset(P4, .054), 6.72, 6.9); [H.column_stub(R, x, y, 6.9) for x, y in ((30.55, 29.5), (30.55, 36.6), (26, 36.6), (21.5, 36.6), (30.55, 33))]; H.tank(R, 23.6, 31.2, 6.9)
    S1.pole(R, 27.5, 30.4, 6.9, 9.0, .02); [H.tube(R, "Metal_Dark", [(27.5 - w, 30.4, z), (27.5 + w, 30.4, z)], .009, 6) for z, w in ((8.6, .5), (8.74, .33), (8.87, .4))]
    e, n = H.Frame((X1, Y1), (X1, Y0)), H.Frame((X0, Y1), (X1, Y1)); room = [(FLOOR, CEIL, "Wall_Shop")]; skin(I, room, e, [(Y1 - 29.16 - WIN[1], Y1 - 29.16 - WIN[0], WIN[2], WIN[3])]); skin(I, room, n, [(30.85 - h[1] - X0, 30.85 - h[0] - X0, FLOOR, h[3]) for h in (OPEN, SHUT)]); skin(I, room, H.Frame((X1, Y0), (X0, Y0))); skin(I, room, H.Frame((X0, Y0), (X0, Y1)))
    I.face("Wall_Shop", [(X0, Y0, CEIL), (X0, Y1, CEIL), (X1, Y1, CEIL), (X1, Y0, CEIL)]); I.face("Floor_Shop", [(X0, Y0, FLOOR), (X1, Y0, FLOOR), (X1, Y1, FLOOR), (X0, Y1, FLOOR)]); reveal(I, E_, WIN, .21); [reveal(I, N_, (*h[:2], FLOOR, h[3]), .20) for h in (OPEN, SHUT)]
    for h in (OPEN, SHUT): H.extrude(I, "Concrete_Sill", N_, h[0] - .012, h[1] + .012, [(-.20, 3.05), (.085, 3.05), (.085, 3.226), (.066, 3.242), (-.150, 3.243), (-.20, FLOOR - .002)], skip=(0, 5))      # worn threshold
    c = [(X0 + .0, Y0, FLOOR)]; [H.box(I, "Wood", f, a, b, 0, .014, FLOOR, FLOOR + .07, skip=("n0", "z0")) for f, a, b in ((H.Frame((X1, Y0), (X0, Y0)), 0, X1 - X0), (H.Frame((X0, Y0), (X0, Y1)), .014, Y1 - Y0))]      # skirting board
    return A, R, I


def window():
    P = H.Part("S1_mkt_Window"); a, b, c, d = WIN; m = "Frame_White"; bar = lambda *q, **k: H.box(P, m, E_, *q, **k)
    bar(a, b, -.10, -.04, c, c + .05, skip=("s0", "s1", "z0")); bar(a, b, -.10, -.04, d - .05, d, skip=("s0", "s1", "z1"))
    for s in (a, a + .68, a + 1.37, b - .05): bar(s, s + .05, -.099, -.041, c + .05, d - .05, skip=("z0", "z1"))
    for s, t in ((a + .05, a + .68), (a + .73, a + 1.37), (a + 1.42, b - .05)): H.quad(P, "Shop_Glass", E_, s, t, c + .05, d - .05, -.07)
    H.extrude(P, "Concrete_Sill", E_, a - .08, b + .08, [(0, c - .07), (.066, c - .07), (.07, c - .064), (.07, c - .012), (.062, c - .002), (0, c)], skip=(5,)); H.box(P, "Concrete_Sill", E_, a, b, -.21, 0, c - .07, c, skip=("n0", "n1", "s0", "s1", "z0"))
    H.extrude(P, "Shutter_Box", E_, a - .06, b + .06, [(0, d + .02), (.188, d + .02), (.20, d + .032), (.20, d + .25), (.18, d + .27), (0, d + .27)], skip=(5,)); H.box(P, "Metal_Dark", E_, a - .02, b + .02, .06, .09, d + .008, d + .0205, skip=("z1",))
    for z, s0 in ((c + .02, 5.76), (c + .62, a + .02)):                 # two boards for the goods; the lower one ends at the counter
        H.box(P, "Wood", E_, s0, b - .02, -.46, -.15, z - .025, z); [H.box(P, "Metal_Dark", E_, s, s + .025, -.44, -.21, z - .055, z - .0255, skip=("z1",)) for s in (s0 + .12, b - .2)]
    return P


def shutters():
    P, Q = H.Part("S1_mkt_Shutters"), H.Part("S1_mkt_ShutterBox")      # the boxes hang outside, where the lamp of the shop may not shine
    for (a, b, c, d), is_open in ((OPEN, True), (SHUT, False)):
        H.extrude(Q, "Shutter_Box", N_, a - .05, b + .05, [(0, 5.62), (.226, 5.62), (.24, 5.634), (.24, 5.88), (.22, 5.90), (0, 5.90)], skip=(5,)); [H.box(P, "Metal_Dark", N_, s, s + .05, -.085, -.015, FLOOR, 5.62, skip=("z0", "z1")) for s in (a, b - .05)]
        z0 = 5.43 if is_open else 3.275; k = int(math.ceil((5.63 - z0) / .085)); s0, s1 = a + .05, b - .05; H.box(P, "Metal_Dark", N_, s0, s1, -.068, -.024, z0 - .03 if is_open else FLOOR + .001, z0, skip=("s0", "s1")); prof = [(-.060, 0), (-.0465, .006), (-.0435, .020), (-.0435, .052), (-.0465, .066), (-.060, .076), (-.062, .080)]; pts = [(n, z0 + i * .085 + z) for i in range(k) for n, z in prof]
        for n_, flip in ((0.0, False), (-.0035, True)):               # both sides of the curtain
            base = len(P.v); P.v += [tuple(N_.at(s, n + n_, z)) for n, z in pts for s in (s0, s1)]
            for i in range(len(pts) - 1):
                q = (base + 2 * i, base + 2 * i + 1, base + 2 * i + 3, base + 2 * i + 2); P.f.append(q[::-1] if flip else q); P.m.append("Shutter_LotRed"); P.smooth.append(True)
    s = (SHUT[0] + SHUT[1]) / 2; H.box(P, "Metal_Dark", N_, s - .10, s + .10, -.024, -.012, 3.229, 3.268); H.tube(P, "Metal_Dark", [N_.at(s - .045, -.012, 3.25), N_.at(s - .045, .012, 3.262), N_.at(s + .045, .012, 3.262), N_.at(s + .045, -.012, 3.25)], .006, 6); return [P, Q]


# ================================================================================================ letters
def paint_map():
    """All painted letters and the blue line in one RGBA picture. Returns the part with the quads, their texture corners and the list of the texts."""
    px = .0028; maps = S1.break_maps(BREAK); P, uv, rows, y = H.Part("S1_mkt_Paint"), [], [], 0; A = np.zeros((1240, 2048, 4), "u1"); info = []
    texts = LAYOUT["letters"]; on = lambda k: [t for t in texts if t["on"].startswith(k)]; fields = [(E_, [on("S1_mkt east")[0]], "wide", .060, 5.62, .10), (N_, [on("S1_mkt north")[0]], "wide", .060, 4.50, .10), (E_, on("S1_mkt east")[1:], "tall", .14, 3.0, .08), (N_, on("wooden") + on("the same"), "tall", .15, .0, .0)]; at = [(0, 0), (0, 300), (0, 520), (1090, 520)]
    A[..., :3] = W.u8(W.srgb(np.array(INK["blue"], "f4") * (.86, 1.0, 1.12)))

    def put(f, s0, s1, z0, z1, where, make, n):
        nx, ny = int(round((s1 - s0) / px)), int(round((z1 - z0) / px)); u, z = np.meshgrid(s0 + (np.arange(nx) + .5) * px, z0 + (np.arange(ny) + .5) * px); X, Y = where; A[Y:Y + ny, X:X + nx] = make(u, z); q = [(s0, z0), (s0 + nx * px, z0), (s0 + nx * px, z0 + ny * px), (s0, z0 + ny * px)]; P.face("Market_Paint", [f.at(s, n, h) for s, h in q]); uv.extend([(X / A.shape[1], Y / A.shape[0]), ((X + nx) / A.shape[1], Y / A.shape[0]), ((X + nx) / A.shape[1], (Y + ny) / A.shape[0]), (X / A.shape[1], (Y + ny) / A.shape[0])]); assert X + nx <= A.shape[1] and Y + ny <= A.shape[0]
    for i, ((f, T, style, gap, _, pad), where) in enumerate(zip(fields, at)):
        lines = []
        for j, t in enumerate(T):
            cap = t["cap_height_m"]; letters, w = L.line(t["text"], style, cap, gap, 110 + 7 * i + j); fit = dict([("MERCADINHO", (5.62 - .75) if f is E_ else (4.80 - .8))]).get(t["text"]); k = 1 if not fit else fit / w; lines.append((t, letters, k)); info.append(dict(text=t["text"], wall="east" if f is E_ else "north", s0=t["s"], s1=round(t["s"] + w * k, 3), z0=t["z"], cap=cap, accents=[a for _, a, *_ in letters if a]))
        board = i == 3; s0, s1 = min(t["s"] for t in T) - .06, max(q["s1"] for q in info[-len(T):]) + .06; z0, z1 = min(t["z"] for t in T) - .07, max(t["z"] + t["cap_height_m"] * 1.36 for t in T)

        def make(u, z, lines=lines, i=i, f=f, board=board):
            ink = dict(blue=np.zeros(u.shape, "f4"), red=np.zeros(u.shape, "f4"))
            for j, (t, letters, k) in enumerate(lines):
                cap = t["cap_height_m"]; one = lambda du, dz: L.paint((u - t["s"] - du) / k, z - t["z"] - dz, letters, style, cap, 130 + 11 * i + j, px * 1.2)
                if t["shadow"]: ink[t["shadow"]] = np.maximum(ink[t["shadow"]], one(.07 * cap, -.07 * cap))
                ink[t["colour"]] = np.maximum(ink[t["colour"]], one(0, 0))
            ok = np.ones(u.shape, bool) if board else L.sound(f, PEEL["PlasterOld_LotCream"], maps, u, z, np.maximum(ink["blue"], ink["red"]) > 0); return L.brush(ink, INK, u, z, 150 + 20 * i, ok, .10 if board else .22)
        put(f, s0, s1, z0, z1, where, make, .0275 if board else FOOT)
    def stripe(f):
        def make(u, z):
            wave = lambda k: .0035 * (W.noise(u, z * 0 + k, .4, 171) - .5) * 2 + .0015 * (W.noise(u, z * 0 + k, .05, 172) - .5) * 2; ink = dict(blue=np.clip((.030 - np.abs(z - 4.15 - wave(1)) + wave(5)) / px + .5, 0, 1).astype("f4")); return L.brush(ink, INK, u, z, 173, L.sound(f, PEEL["PlasterOld_LotCream"], maps, u, z, ink["blue"] > 0) & ((f is not E_) | (u < WIN[0] - .002) | (u > WIN[1] + .002)), .25)
        return make
    q = lambda f, s0, s1, X, Y: put(f, s0, s1, 4.150 - 15 * px, 4.150 + 15 * px, (X, Y), stripe(f), FOOT); half = 1386 * px; q(E_, 0, half, 0, 1000); q(E_, half, 7.76, 0, 1040); q(N_, 0, .75, 1400, 1000); q(N_, 3.75, 5.15, 1400, 1040); q(N_, 7.75, 9.70, 0, 1080); W.png(TEX / "T_S1_Market_Paint.png", A); return P, uv, info


def board():
    P = H.Part("S1_mkt_Board"); bar = lambda m, *q, **k: H.box(P, m, N_, *q, **k); bar("White_Trim", 3.995, 4.925, .004, .024, 4.595, 5.165, skip=("n0", "s0", "s1", "z0", "z1")); [bar("Wood", *q, skip=("n0",)) for q in ((3.97, 4.0, 0, .034, 4.57, 5.19), (4.92, 4.95, 0, .034, 4.57, 5.19), (4.0, 4.92, 0, .032, 4.57, 4.60), (4.0, 4.92, 0, .032, 5.16, 5.19))]; return P


# ================================================================================================ goods
CELL = {}; ATLAS = 2048; Q = 512


class Loft:
    """Goods built from rings. Every ring: closed line of (across, deep), height, place in the picture. The front of a product is at a quarter of the way round."""

    def __init__(self, name):
        self.P, self.uv = H.Part(name), []

    def body(self, cell, rings, place, cap=True, smooth=True):
        """rings: [(points (n, 2), z, v)]; place: function (across, deep, z) -> world point."""
        P = self.P; cx, cy = CELL[cell]; T = lambda u, v: ((cx + 3 + u * (Q - 6)) / ATLAS, (cy + 3 + v * (Q - 6)) / ATLAS); n = len(rings[0][0]); base = len(P.v)
        for pts, z, v in rings: P.v += [tuple(place(a, b, z)) for a, b in pts]
        d = np.linalg.norm(np.roll(rings[len(rings) // 2][0], -1, 0) - rings[len(rings) // 2][0], axis=1); t = np.concatenate([[0], np.cumsum(d)]) / d.sum()
        for j in range(len(rings) - 1):
            for i in range(n):
                k = (i + 1) % n; q = (base + j * n + i, base + j * n + k, base + (j + 1) * n + k, base + (j + 1) * n + i); P.f.append(q); P.m.append("Market_Goods"); P.smooth.append(smooth); v0, v1 = rings[j][2], rings[j + 1][2]; self.uv += [T(t[i], v0), T(t[i + 1], v0), T(t[i + 1], v1), T(t[i], v1)]
        if cap:
            pts, z, v = rings[-1]; mid = pts.mean(0); m = len(P.v); P.v.append(tuple(place(*mid, z)))
            for i in range(n): k = (i + 1) % n; P.f.append((base + (len(rings) - 1) * n + i, base + (len(rings) - 1) * n + k, m)); P.m.append("Market_Goods"); P.smooth.append(False); self.uv += [T(t[i], .97), T(t[i + 1], .97), T((t[i] + t[i + 1]) / 2, .99)]


def corner_box(a, b, r):
    """Rounded rectangle, counter-clockwise from above, starting on the left side at the middle; the front is -deep."""
    out = []
    for cx, cy, w in ((-a, -b, 180), (a, -b, 270), (a, b, 0), (-a, b, 90)):
        x, y = cx - math.copysign(r, cx), cy - math.copysign(r, cy); arc = [(x + r * math.cos(math.radians(w + q)), y + r * math.sin(math.radians(w + q))) for q in (0, 45, 90)]; e = min(1.6 * r, .3 * min(a, b)); u0, u1 = np.array(arc[0]), np.array(arc[2]); t0, t1 = np.array([math.cos(math.radians(w - 90)), math.sin(math.radians(w - 90))]), np.array([math.cos(math.radians(w + 180)), math.sin(math.radians(w + 180))]); out += [tuple(u0 + t0 * -e * -1 if False else u0 - np.array([math.cos(math.radians(w + 90)), math.sin(math.radians(w + 90))]) * e), *arc, tuple(u1 + np.array([math.cos(math.radians(w + 180)), math.sin(math.radians(w + 180))]) * e)]
    return np.array(out)


def rounded(a, b, k, n=20):
    q = math.pi + np.arange(n) / n * 2 * math.pi; c, s = np.cos(q), np.sin(q); return np.stack([a * np.sign(c) * np.abs(c) ** (2 / k), b * np.sign(s) * np.abs(s) ** (2 / k)], 1)


def goods_place(f, s, n, z, turn, face=1):
    """face 1: the front looks out of the wall, -1: into the room."""
    c, si = math.cos(turn), math.sin(turn); return lambda a, b, h: f.at(s + (a * c - b * si) * face, n - (a * si + b * c) * face, z + h)


def carton(G, cell, size, place):
    w, d, h = size; r = .0035; a, b = w / 2, d / 2; box = lambda q: corner_box(a - q, b - q, r); G.body(cell, [(box(r * .7), 0, .02), (box(0), r, .03), (box(0), r * 3, .05), (box(0), h - r * 3, .92), (box(0), h - r, .935), (box(r * .7), h, .95)], place)


def bag(G, cell, size, place, seed):
    """Filled bag with a pressed seam at the top."""
    w, d, h = size; a, b = w / 2, d / 2; rows = [(0, .80, .72, 3.2), (.05, .95, .95, 3.0), (.20, 1, 1.05, 2.8), (.42, 1, 1.02, 2.7), (.62, .99, .86, 2.6), (.76, .98, .58, 2.6), (.86, 1.0, .24, 3.0), (.89, 1.02, .05, 4), (1.0, 1.03, .045, 4)]; out = []
    for t, x, y, k in rows:
        p = rounded(a * x, b * y, k); q = p + .030 * w * np.stack([W.noise(p[:, 1] * 3 + seed, p[:, 0] * 2 + t * h * 3, .05, 181 + e) - .5 for e in (0, 1)], 1) * (1 if t < .87 else .25); out.append((q, t * h + .006 * math.sin(seed * 5) * (t > .85), .02 + .95 * t))
    G.body(cell, out, place, cap=False); p, z, _ = out[-1]; G.body(cell, [(p, z, .97), (p * .999, z + .0004, .98)], place)


def tin(G, cell, size, place):
    d, _, h = size; r = d / 2; c = lambda q: rounded(r * q, r * q, 2, 18); G.body(cell, [(c(.95), 0, .01), (c(1), .002, .012), (c(1), .005, .02), (c(.975), .007, .03), (c(.975), h - .007, .92), (c(1), h - .005, .93), (c(1), h - .001, .94), (c(.93), h, .95), (c(.92), h - .005, .955)], place)


def bottle(G, cell, size, place):
    d, _, h = size; r = d / 2; c = lambda q: rounded(r * q, r * q, 2, 16); G.body(cell, [(c(.86), 0, .01), (c(1), .008, .03), (c(1), h * .12, .12), (c(.985), h * .14, .14), (c(.985), h * .56, .56), (c(1), h * .58, .58), (c(1), h * .66, .66), (c(.86), h * .75, .74), (c(.52), h * .83, .81), (c(.36), h * .87, .86), (c(.36), h * .905, .895), (c(.44), h * .91, .90), (c(.44), h * .985, .94), (c(.36), h, .95)], place)


KIND = dict(arroz=(bag, (.135, .075, .215)), feijao=(bag, (.130, .072, .205)), cafe=(bag, (.092, .060, .185)), acucar=(bag, (.115, .070, .180)), farinha=(bag, (.120, .066, .200)), sal=(bag, (.100, .055, .170)), massa=(carton, (.115, .045, .205)), leite=(carton, (.072, .072, .215)), cha=(carton, (.125, .066, .082)), milho=(tin, (.074, 0, .108)), tomate=(tin, (.074, 0, .108)), sardinha=(tin, (.100, 0, .040)), oleo=(bottle, (.078, 0, .275)), suco=(bottle, (.082, 0, .255)))


def goods_map():
    """Labels: every product has two equal halves of 256 x 512 pixels, front and back. Drawn in the size of the thing. Last cells: fruit, plain metal."""
    A = np.zeros((ATLAS, ATLAS, 4), "f4"); c3 = lambda *a: np.array(a, "f4"); mix = lambda a, c, m: a * (1 - m[..., None]) + c * m[..., None]; clip = lambda q: np.clip(q, 0, 1).astype("f4"); red, blue, white, yel, green, brown, orange, dark = c3(.50, .045, .035), c3(.045, .13, .38), c3(.72, .69, .61), c3(.70, .46, .055), c3(.075, .24, .075), c3(.13, .060, .032), c3(.68, .22, .03), c3(.03, .03, .035)
    look = dict(arroz=("ARROZ", white, red, white, blue), feijao=("FEIJÃO", brown, yel, brown, red), cafe=("CAFÉ", red, brown, white, yel), acucar=("AÇÚCAR", blue, white, blue, white), farinha=("FARINHA", yel, brown, white, orange), sal=("SAL", white, blue, white, blue), massa=("MASSA", blue, yel, blue, yel), leite=("LEITE", white, blue, white, green), cha=("CHÁ", green, yel, green, yel), milho=("MILHO", yel, green, yel, green), tomate=("TOMATE", red, white, red, green), sardinha=("SARDINHA", orange, blue, white, blue), oleo=("ÓLEO", c3(.62, .38, .04), red, white, yel), suco=("SUCO", orange, white, green, orange))
    for i, (k, (word, ground, field, letter, second)) in enumerate(look.items()):
        X, Y = (i % 4) * Q, (i // 4) * Q; CELL[k] = (X, Y); make, (w, d, h) = KIND[k]; d = d or w; around = math.pi * w if make in (tin, bottle) else 2 * (w + d) * .96; hw = around / 2; nx, ny = Q // 2, Q; u, z = np.meshgrid((np.arange(nx) + .5) / nx * hw - hw / 2, (np.arange(ny) + .5) / ny * h); soft = .0011; n = W.noise; t = z / h; width = min(w * (.62 if make in (tin, bottle) else .80), hw * .8); cap = min(h * (.20 if h > .06 else .30), .05); letters, lw = L.line(word, "tall", cap, .17, 190 + i); cap2 = cap * min(1, width / lw); letters, lw = L.line(word, "tall", cap2, .17, 190 + i); mid = dict(oleo=.36, suco=.36, massa=.66, leite=.62).get(k, .50) * h; img = np.ones((ny, nx, 3), "f4") * ground; smooth = np.full((ny, nx), .42, "f4")
        inside = lambda q: clip(q / soft + .5)
        if make is bag: img = mix(img, second, inside(np.abs(t - .5) * h - .30 * h)); img = mix(img, field, inside(1 - 0 * u) * inside(.052 * h / .2 * 1.55 - np.abs(z - mid)) if k != "acucar" else inside(.030 - np.abs(z - mid)) * inside(.43 * w - np.abs(u)))
        elif k == "massa": img = mix(img, field, inside(.045 - np.abs(z - mid))); win = np.maximum(np.abs(u) - .030, np.abs(z - .052) - .030); img = mix(img, c3(.62, .43, .13) * (.6 + .5 * (np.sin(u * 900) > 0))[..., None], inside(-win))
        elif k == "leite": img = mix(img, field, inside(.030 - z + .010 * np.sin(u * 90))); img = mix(img, field, inside(.036 - np.abs(z - mid))); img = mix(img, second, inside(z - .195))
        elif make is bottle:
            lab = inside(.205 * h - np.abs(t * h - .35 * h)); img = mix(img, ground * 1.0, 1 - lab); img = mix(img, field if k == "oleo" else white, lab); img = mix(img, second if k == "oleo" else green, lab * inside(np.abs(z - .35 * h) - .165 * h)); img = mix(img, red if k == "oleo" else green, inside(z - .898 * h)); smooth = np.where(lab > .5, .35, .72).astype("f4")
        else: img = mix(img, field, inside(.036 * min(h, .11) / .11 * 1.05 - np.abs(z - mid))); img = mix(img, second, inside(np.abs(z - h / 2) - .42 * h))
        if k == "arroz": letter = white
        ink = L.paint(u + lw / 2, z - mid + cap2 / 2, letters, "tall", cap2, 210 + i, soft); img = mix(img, letter if k not in ("farinha", "sal", "suco") else dict(farinha=white, sal=white, suco=c3(.05, .16, .05))[k], ink)
        if k in ("feijao", "milho", "tomate", "cafe"): e = np.random.default_rng(40 + i); g = np.min([np.hypot((u - a) * math.cos(q) + (z - .19 * h - b) * math.sin(q), 1.5 * ((z - .19 * h - b) * math.cos(q) - (u - a) * math.sin(q))) for a, b, q in ((a, (.017 * (1 - (a / .030) ** 2)) * f_, q) for a, f_, q in zip(e.uniform(-.026, .026, 26), e.random(26), e.uniform(0, 3.1, 26)))], 0) - (.0042 if k != "tomate" else .0072); img = mix(img, dict(feijao=c3(.30, .10, .05), milho=c3(.80, .62, .08), tomate=c3(.70, .10, .04), cafe=yel)[k], inside(-g))
        img = img * (.88 + .20 * W.fbm(u, z, .05, 230 + i, 4))[..., None]; img = mix(img, c3(.35, .30, .23), .20 * W.smooth(.5, .8, W.fbm(u, z, .08, 250 + i, 5))); crease = np.abs(W.fbm(u * 1.0, z * .6, .03, 270 + i, 4) - .5); img = img * (1 - (.22 if make is bag else .05) * (1 - W.smooth(0, .03, crease)))[..., None]
        if make is tin: img = mix(img, c3(.46, .46, .45), np.maximum(W.smooth(.955, .965, t), W.smooth(.045, .035, t)).astype("f4")); img = mix(img, c3(.46, .46, .45), (t > .925).astype("f4"))
        img = img * (1 - .10 * W.smooth(.35, .5, np.abs(u) / hw))[..., None]; A[Y:Y + Q, X:X + nx] = A[Y:Y + Q, X + nx:X + Q] = np.dstack([img, smooth])
    for i, k in enumerate(("orange", "tomato", "banana", "plain")):
        X, Y = 1024 + (i % 2) * Q, 1536 if i < 2 else 1536; X, Y = (1024 + i * 256, 1536); v, u = np.meshgrid((np.arange(Q) + .5) / Q, (np.arange(256) + .5) / 256, indexing="ij"); n = lambda c, s, o=4: W.fbm(np.cos(u * 2 * math.pi) * .16 + 1, v * .5 + np.sin(u * 2 * math.pi) * .16, c, 290 + 10 * i + s, o); pole = v
        if k == "orange": img = c3(.66, .23, .020) * (.86 + .28 * n(.12, 1))[..., None]; img = mix(img, c3(.60, .36, .05), .45 * W.smooth(.55, .75, n(.16, 2))); img = img * (1 - .20 * W.smooth(.55, .75, W.noise(u * 2.2, v * 1.6, .016, 295)))[..., None]; img = mix(img, c3(.10, .13, .03), W.smooth(.955, .975, pole)); smooth = .46
        elif k == "tomato": img = c3(.52, .040, .018) * (.84 + .3 * n(.14, 1))[..., None]; img = mix(img, c3(.58, .19, .03), .55 * W.smooth(.72, .97, pole + .3 * (n(.1, 2) - .5))); smooth = .62
        elif k == "banana": img = c3(.66, .43, .035) * (.86 + .26 * n(.10, 1))[..., None]; img = mix(img, c3(.33, .36, .05), .55 * np.maximum(W.smooth(.84, .97, v), W.smooth(.12, .02, v))); img = mix(img, c3(.11, .060, .025), .85 * W.smooth(.69, .74, n(.028, 3, 3))); img = mix(img, c3(.07, .045, .02), np.maximum(W.smooth(.975, .985, v), W.smooth(.03, .02, v))); smooth = .36
        else: img = np.ones((Q, 256, 3), "f4") * c3(.09, .17, .045) * (.7 + .6 * n(.05, 1))[..., None]; smooth = .3
        CELL[k] = (X, Y); A[Y:Y + Q, X:X + 256] = np.dstack([img.astype("f4"), np.full((Q, 256), smooth, "f4")])
    W.png(TEX / "T_S1_Market_Goods.png", np.dstack([W.u8(W.srgb(np.clip(A[..., :3] * c3(.96, 1.02, 1.08), 0, 1))), W.u8(A[..., 3])]))


def window_goods():
    """Rows of the same product, as a small shop puts them: up to three in front, some standing a little off, a gap here and there."""
    G = Loft("S1_mkt_WindowGoods"); r = np.random.default_rng(12); rows = {4.08: (5.80, ["massa", "cha", "arroz", "acucar", "milho", "farinha", "sardinha"]), 4.68: (5.20, ["leite", "tomate", "cafe", "oleo", "feijao", "suco", "massa", "sal", "arroz", "milho"])}; count = {}
    for z, (s, names) in rows.items():
        for k in names:
            make, (w, d, h) = KIND[k]; d = d or w; n = int(r.integers(2, 4)) if w < .11 else int(r.integers(1, 3))
            if k == "sardinha": n = 2
            for j in range(n):
                if s + w > WIN[1] - .035: break
                for m in range(2 if (w < .095 or k == "massa") and r.random() < .75 else 1):
                    turn = float(r.normal(0, .07)); place = goods_place(E_, s + w / 2, -.158 - d * .55 - .02 - float(r.uniform(0, .018)) - m * (d + .014), z + .0006, turn); size = KIND[k][1]
                    if make is bag: make(G, k, size, place, float(r.integers(1, 999)) * .1)
                    else: make(G, k, size, place)
                    count[k] = count.get(k, 0) + 1
                    if k == "sardinha": [make(G, k, size, goods_place(E_, s + w / 2 + float(r.normal(0, .004)), -.158 - d * .55 - .02, z + .0006 + e * .0405, float(r.normal(0, .2)))) for e in (1, 2, 3)]; count[k] += 3
                s += w + float(r.uniform(.006, .016))
            s += float(r.uniform(.015, .055))
    return G, count


def ball_mesh(G, cell, at, r, turn, squash=1.0, dimple=0.0, n1=14, n2=9, seed=0):
    P = G.P; cx, cy = CELL[cell]; T = lambda u, v: ((cx + 2 + u * 252) / ATLAS, (cy + 2 + v * 508) / ATLAS); base = len(P.v)
    for j in range(n2 + 1):
        b = math.pi * j / n2
        for i in range(n1): a = 2 * math.pi * i / n1; q = np.array([math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), -math.cos(b) * squash]) * r * (1 + .035 * math.sin(3 * a + seed) * math.sin(b)); q[2] -= dimple * r * max(0, (j - n2 + 2.2) / 2.2) ** 2; P.v.append(tuple(np.array(at) + turn @ q))
    for j in range(n2):
        for i in range(n1):
            k = (i + 1) % n1; q = [(j, i), (j, k), (j + 1, k), (j + 1, i)]; t = [(i / n1, j / n2), ((i + 1) / n1, j / n2), ((i + 1) / n1, (j + 1) / n2), (i / n1, (j + 1) / n2)]; keep = [0, 1, 2, 3] if 0 < j < n2 - 1 else [0, 2, 3] if j == 0 else [0, 1, 2]; P.f.append(tuple(base + q[e][0] * n1 + q[e][1] for e in keep)); P.m.append("Market_Goods"); P.smooth.append(True); G.uv += [T(*t[e]) for e in keep]


def tilted(r, most):
    a, t = r.random() * 2 * math.pi, r.random() * most; k = np.array([math.cos(a), math.sin(a), 0]); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); s = r.random() * 6.28; Z = np.array([[math.cos(s), -math.sin(s), 0], [math.sin(s), math.cos(s), 0], [0, 0, 1]]); return (np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K) @ Z


def heap(r, s0, s1, n0, n1, z0, rad, count):
    """Balls dropped one after the other: each rolls to the lowest of many places."""
    out = np.zeros((0, 3))
    for _ in range(count):
        c = np.stack([r.uniform(s0 + rad, s1 - rad, 260), r.uniform(n0 + rad, n1 - rad, 260)], 1); z = np.full(260, z0 + rad)
        if len(out): d2 = (c[:, None, 0] - out[None, :, 0]) ** 2 + (c[:, None, 1] - out[None, :, 1]) ** 2; z = np.maximum(z, np.where(d2 < (1.95 * rad) ** 2, out[None, :, 2] + np.sqrt(np.maximum((1.95 * rad) ** 2 - d2, 0)), -9).max(1))
        k = int((z + .012 * r.random(260) + .05 * np.abs(c[:, 0] - (s0 + s1) / 2)).argmin()); out = np.vstack([out, [*c[k], z[k]]])
    return out


def bananas(G, at, turn, r, n=5):
    """One hand of bananas lying on its tips: the crown at the back, the fingers side by side, arched, their ends on the crate."""
    P = G.P; cx, cy = CELL["banana"]; T = lambda u, v: ((cx + 2 + u * 252) / ATLAS, (cy + 2 + v * 508) / ATLAS); m, K, R = 7, 8, .100
    for i in range(n):
        off = i - (n - 1) / 2; fan = off * .085 + float(r.normal(0, .025)); le = 1.62 + float(r.normal(0, .08)); a0 = -.62 + float(r.normal(0, .05)); base = len(P.v); lift = float(r.normal(0, .003)) - .0015 * off * off; cf, sf = math.cos(fan), math.sin(fan)
        for j in range(K + 1):
            t = (0, .045, .15, .32, .5, .68, .84, .95, 1.0)[j]; a = a0 + le * t; c = np.array([R * (math.sin(a) - math.sin(a0)), 0, R * (math.cos(a) - math.cos(a0 + le)) + .017 + lift]); up = np.array([math.sin(a), 0, math.cos(a)]); rad = (.0055, .0065, .0125, .0170, .0180, .0172, .0135, .0065, .0045)[j]; side = off * (.012 + .0205 * min(1, t / .30))
            for k in range(m): q = 2 * math.pi * k / m; p = c + rad * (np.array([0, 1, 0]) * math.cos(q) + up * math.sin(q)) + np.array([0, side, 0]); p = np.array([p[0] * cf - p[1] * sf, p[0] * sf + p[1] * cf, p[2]]); P.v.append(tuple(np.array(at) + turn @ p))
        for j in range(K):
            for k in range(m): e = (k + 1) % m; P.f.append((base + j * m + k, base + j * m + e, base + (j + 1) * m + e, base + (j + 1) * m + k)); P.m.append("Market_Goods"); P.smooth.append(True); t0, t1 = j / K, (j + 1) / K; G.uv += [T(k / m, t0), T((k + 1) / m, t0), T((k + 1) / m, t1), T(k / m, t1)]
        for j, back in ((0, True), (K, False)): f = tuple(base + j * m + k for k in range(m)); P.f.append(f[::-1] if back else f); P.m.append("Market_Goods"); P.smooth.append(False); G.uv += [T(k / m, .99 if j else .01) for k in range(m)]


def stand():
    """Low wooden stand with three crates of fruit between the two shutters."""
    P, G = H.Part("S1_mkt_Stand"), Loft("S1_mkt_Fruit"); r = np.random.default_rng(21); b = lambda *q, **k: H.box(P, "Wood", N_, *q, **k); a0, a1 = MK["fruit_stand_s"]
    for s in (a0 + .02, a1 - .06): [b(s, s + .04, n, n + .04, 3.17, 3.518, skip=("z0", "z1")) for n in (.06, .44)]
    for n in (.068, .448): b(a0 + .06, a1 - .06, n, n + .022, 3.44, 3.517, skip=("s0", "s1"))
    for i in range(4): b(a0, a1, .035 + i * .119, .035 + i * .119 + .108, 3.518, 3.545 - .0015 * (i % 2))
    for i in range(3):
        s0, s1 = 3.985 + i * .335, 4.300 + i * .335; z = 3.546; [b(s0 + .013, s1 - .013, .066 + k * .140, .066 + k * .140 + .126, z, z + .008) for k in range(3)]
        for s, e in ((s0, s0 + .012), (s1 - .012, s1)): [b(s, e, .062, .486, c, d) for c, d in ((z + .006, z + .066), (z + .082, z + .148))]
        for c, d in ((z + .006, z + .066), (z + .082, z + .148)): b(s0 - .002, s1 + .002, .487, .499, c, d)
        for c, d in ((z + .006, z + .080), (z + .096, z + .170), (z + .186, z + .246)): b(s0 - .002, s1 + .002, .049, .061, c, d)
        for s in (s0 + .0125, s1 - .0335): b(s, s + .021, .0615, .083, z + .009, z + .240); b(s, s + .021, .465, .4865, z + .009, z + .143)
        base, box = z + .010, (s0 + .016, s1 - .016, .066, .482)
        if i == 0: [ball_mesh(G, "orange", N_.at(p[0], p[1], p[2]), .039 * (1 + float(r.normal(0, .03))), tilted(r, 2.4), .97, .06, seed=float(r.random() * 6)) for p in heap(r, *box, base, .039, 38)]
        elif i == 1:
            for p in heap(r, *box, base, .034, 48):
                R, t, o = .034 * (1 + float(r.normal(0, .05))), tilted(r, 1.1), np.array(N_.at(p[0], p[1], p[2])); ball_mesh(G, "tomato", o, R, t, .82, .20, seed=float(r.random() * 6)); cx, cy = CELL["plain"]
                for k in range(5): a = 2 * math.pi * k / 5 + r.random() * .4; d, e = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); q = [np.array([0, 0, .672 * R]), d * .24 * R - e * .11 * R + [0, 0, .765 * R], d * .62 * R + [0, 0, .610 * R], d * .24 * R + e * .11 * R + [0, 0, .765 * R]]; u = [((cx + 40 + 30 * x) / ATLAS, (cy + 40 + 60 * y) / ATLAS) for x, y in ((0, 0), (1, 1), (0, 3), (-1, 1))]; [(G.P.face("Market_Goods", [o + t @ q[i] for i in c], False), G.uv.extend(u[i] for i in c)) for c in ((0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0))]      # leaves have two sides
        else:
            for j, (s, n, h, an, k) in enumerate(((.075, .055, 0, 1.52, 4), (.205, .060, 0, 1.62, 4), (.080, .225, .004, 1.60, 4), (.210, .220, .002, 1.50, 4), (.135, .100, .040, 1.66, 5), (.150, .245, .044, 1.46, 5), (.125, .170, .078, 1.72, 4))): c, d = math.cos(an), math.sin(an); bananas(G, np.array(N_.at(s0 + s, n + .02, base + h + .004)), np.array([[c, -d, 0], [d, c, 0], [0, 0, 1]]), r, k)
    return P, G


def gas_cage():
    P = H.Part("S1_mkt_GasCage"); a, b = MK["gas_cage_s"]; f = E_; g = lambda m, *q, **k: H.box(P, m, f, *q, **k); H.extrude(P, "Concrete", f, a - .05, b + .05, [(0, 3.05), (.56, 3.05), (.56, 3.258), (.548, 3.27), (0, 3.27)], skip=(0, 4))
    for i in range(4):
        x, y, _ = f.at(a + .16 + i * .29, .29, 0); m = ("Gas_Blue", "Gas_Grey")[i % 2]; z = 3.27; H.lathe(P, m, x, y, [(.092, z + .001), (.098, z + .001), (.098, z + .030), (.108, z + .042), (.124, z + .062), (.130, z + .095), (.130, z + .20)], 24); H.lathe(P, m, x, y, [(.130, z + .20), (.1325, z + .203), (.1325, z + .213), (.130, z + .216), (.130, z + .34), (.123, z + .385), (.105, z + .425), (.075, z + .450), (.030, z + .462), (.030, z + .478), (.0, z + .478)], 24)
        for r0, r1 in ((.082, .0785),): H.lathe(P, m, x, y, [(r1, z + .436), (r0, z + .436)] if False else [(r0, z + .438), (r0, z + .558), (r0 - .001, z + .562), (r1, z + .558), (r1, z + .445)], 20)
        H.lathe(P, "Gate_Brass", x, y, [(.014, z + .478), (.014, z + .505), (.022, z + .507), (.022, z + .525), (.0, z + .525)], 10)
    bar = lambda s, n: H.tube(P, "Grille", [f.at(s, n, 3.271), f.at(s, n, 4.232)], .006, 6, caps=False)
    for s in np.linspace(a + .1, b - .1, 11): bar(float(s), .526)
    for s in (a, b): [bar(s, float(n)) for n in np.linspace(.12, .43, 4)]
    for z in (3.30, 3.74, 4.215):
        g("Metal_Dark", a + .0125, b - .0125, .512, .540, z, z + .026, skip=("s0", "s1")); [g("Metal_Dark", s - .012, s + .012, .0, .5135, z, z + .026, skip=("n0", "n1")) for s in (a, b)]
    for s in (a, b): g("Metal_Dark", s - .0135, s + .0135, .5135, .5405, 3.2705, 4.243, skip=("z0",))
    s = (a + b) / 2; [g("Metal_Dark", q - .012, q + .012, .511, .541, 3.2705, 4.243, skip=("z0",)) for q in (s - .0135, s + .0135)]; g("Gate_Brass", s - .022, s + .022, .543, .561, 3.70, 3.735); H.tube(P, "Gate_Steel", [f.at(s + .015 * math.cos(q), .552, 3.735 + .028 * math.sin(q)) for q in np.linspace(0, math.pi, 7)], .0035, 6); return P


def crates():
    """Returnable bottle crates in two stacks."""
    P = H.Part("S1_mkt_DrinkCrates"); w, dp, h = .40, .30, .268; r = np.random.default_rng(5)
    for s, n, l, m in ((1.85, .05, 0, "Crate_Red"), (1.86, .06, 1, "Crate_Red"), (1.83, .05, 2, "Crate_Yellow"), (2.32, .05, 0, "Crate_Yellow"), (2.33, .07, 1, "Crate_Red")):
        z = 3.215 + l * .272; b = lambda *q, **k: H.box(P, m, E_, *q, **k); t = .012
        for u in (s, s + w - .034): [b(u, u + .034, v, v + .034, z - .0012, z + h + .0012, skip=()) for v in (n, n + dp - .034)]
        for c, d in ((z, z + .075), (z + .110, z + .150), (z + .212, z + h)):
            for v in (n + .002, n + dp - .002 - t): b(s + .034, s + w - .034, v, v + t, c, d, skip=("s0", "s1"))
            for u in (s + .002, s + w - .002 - t): b(u, u + t, n + .034, n + dp - .034, c, d, skip=("n0", "n1"))
        b(s + .014, s + w - .014, n + .014, n + dp - .014, z + .006, z + .014); [b(u - .010, u + .010, v, v + .010, z + .075, z + .212, skip=("z0", "z1")) for u in (s + .145, s + .255) for v in (n + .003, n + dp - .013)]
        for i in range(4):
            for j in range(3):
                if r.random() < (.12 if l else 0): continue
                x, y, _ = E_.at(s + .070 + i * .087, n + .063 + j * .087, 0); c = z + .0145; H.lathe(P, "Glass_Brown", x, y, [(.030, c), (.031, c + .004), (.031, c + .135), (.024, c + .165), (.0135, c + .195), (.012, c + .232)], 10); H.lathe(P, "Gate_Steel" if (i + j) % 3 else "Gas_Blue", x, y, [(.0145, c + .230), (.0145, c + .238), (.012, c + .2405), (0, c + .2405)], 10)
    return P


def lamp():
    P = H.Part("S1_mkt_Lamp"); x, y, z = LAMP; H.tube(P, "Cable", [(x, y, CEIL), (x + .006, y, (CEIL + z) / 2), (x, y, z + .085)], .004, 6, caps=False); H.lathe(P, "Meter", x, y, [(0, CEIL - .020), (.040, CEIL - .020), (.046, CEIL - .012), (.046, CEIL - .001)], 14); H.lathe(P, "Rubber_Black", x, y, [(.0, z + .030), (.019, z + .030), (.021, z + .034), (.021, z + .078), (.010, z + .090), (0, z + .090)], 12); H.lathe(P, "Bulb", x, y, [(0, z - .062), (.016, z - .059), (.029, z - .046), (.034, z - .026), (.030, z - .002), (.018, z + .022), (.016, z + .0305)], 14); return P


# ================================================================================================ colliders
def colliders():
    """Simple boxes. Three parts, so that a check can tell what a ball hits: the building, the things in front of it, and what stands in the room."""
    A, F, I = H.Part("S1_mkt_Walls_Col"), H.Part("S1_mkt_Front_Col"), H.Part("S1_mkt_Room_Col"); c = lambda P, x0, y0, z0, x1, y1, z1: H.prism(P, "Collider", S1.rect(x0, y0, x1, y1), z0, z1); wall = lambda f, s0, s1, z0, z1, n0=-.2, n1=0, P=A: H.box(P, "Collider", f, s0, s1, n0, n1, z0, z1)
    wall(S_, 0, 9.7, .2, 6.9); wall(W_, .2, 7.56, .2, 6.9); wall(E_, .2, WIN[0], .2, 6.9, -.21); wall(E_, WIN[1], 7.76, .2, 6.9, -.21); wall(E_, WIN[0], WIN[1], .2, WIN[2], -.21, .07); wall(E_, WIN[0], WIN[1], WIN[3], 6.9, -.21); wall(E_, WIN[0], WIN[1], WIN[2], WIN[3], -.10, -.04)
    for a, b in ((.21, OPEN[0]), (OPEN[1], SHUT[0]), (SHUT[1], 9.5)): wall(N_, a, b, .2, 6.9)
    for a, b in (OPEN[:2], SHUT[:2]): wall(N_, a, b, 5.40 if a < 1 else 5.62, 6.9); wall(N_, a, b, 2.6, FLOOR, -.20, .025)
    wall(N_, SHUT[0], SHUT[1], FLOOR, 5.62, -.09, -.03); c(A, X0 - .05, Y0 - .20, .2, X1, Y0, 6.72); c(A, X0 - .05, Y0, 2.6, X1, Y1, FLOOR); c(A, X0 - .05, Y0, CEIL, X1, Y1, 6.9)      # back wall, floor, ceiling
    a, b = MK["gas_cage_s"]; wall(E_, a - .05, b + .05, 3.0, 3.27, 0, .56, F); wall(E_, a - .013, b + .013, 3.27, 4.243, 0, .541, F); wall(E_, 1.83, 2.26, 3.0, 4.03, .05, .36, F); wall(E_, 2.32, 2.73, 3.0, 3.86, .05, .37, F); wall(N_, 3.96, 5.0, 3.0, 3.88, .035, .50, F); wall(N_, 3.96, 5.0, 3.70, 3.90, .035, .40, F)      # crates and stand reach 7 to 11 cm over what is seen: lower ones let an adult ride up on the corner (step height + radius = 0.60 m)
    turn = lambda x0, y0, x1, y1: (70.4 - x1, 49.2 - y1, 70.4 - x0, 49.2 - y0)
    for k, (x0, y0, x1, y1), top in (("counter", (39.82, 14.33, 41.57, 16.37), 4.22), ("counter shelf", (39.82, 15.10, 40.12, 17.20), 5.23), ("east shelf", (48.30, 16.66, 48.66, 17.40), 5.03), ("cooler", (47.96, 14.40, 48.66, 16.58), 5.13), ("shelf A", (42.97, 14.10, 43.57, 16.10), 4.63), ("shelf B", (45.12, 14.10, 45.72, 16.10), 4.63)): a = turn(x0, y0, x1, y1); c(I, a[0], a[1], FLOOR, a[2], a[3], top)
    H.box(I, "Collider", E_, WIN[0], WIN[1], -.46, -.21, 4.05, 4.70); return A, F, I


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; coll = bpy.data.collections.new("SCENE1_MARKET_R1"); sc.collection.children.link(coll); TEX.mkdir(parents=True, exist_ok=True); goods_map()
    walls, roof, room = shell(); st, fruit = stand(); goods, count = window_goods(); parts = [walls, roof, room, window(), *shutters(), board(), st, gas_cage(), crates(), lamp()]; cols = colliders(); ink, ink_uv, texts = paint_map()
    v, f, m = [], [], []
    for q in parts + [ink]: k = len(v); v += q.v; f += [tuple(i + k for i in g) for g in q.f]; m += q.m
    tree = BVHTree.FromPolygons(v, f); C, cuv, made = H.Part("S1_mkt_Cracks"), [], {}; maps = S1.break_maps(BREAK)
    for i, (w, lo, hi) in enumerate(((E_, 3.4, 6.65), (N_, 3.4, 6.65))): made[("east", "north")[i]] = W.wall_cracks(C, cuv, W.Wall(w, PEEL["PlasterOld_LotCream"], maps), lo, hi, tree, m, 3100 + i, ("Plaster", "Dado"))
    looks = LAYOUT["looks_linear_rgb"]; mats = S1.preview(parts + [*cols, ink, goods.P, fruit.P, C], {k: v for k, v in looks.items() if v} | dict(Shop_Glass=(.6, .7, .7), Market_Goods=(.6, .4, .2), Market_Paint=(.4, .1, .1), Shutter_Box=(.42, .42, .4), Glass_Brown=(.12, .05, .02), Bulb=(1, .8, .5)))
    obs = S1.link_all(coll, parts + list(cols), mats) + [p.build(coll, mats, u) for p, u in ((ink, ink_uv), (goods.P, goods.uv), (fruit.P, fruit.uv), (C, cuv)) if p.f]; bpy.context.view_layer.update(); objects = S1.describe(obs)
    pairs = zfix.same_facing_pairs([o for o in obs if not o.name.endswith("_Col") and o.name not in ("S1_mkt_Fruit", "S1_mkt_WindowGoods", "S1_mkt_Cracks")]); tris = {o["name"]: o["triangles"] for o in objects if o["role"] == "visual"}
    report = dict(task="A-SCENE1-LOT-01", frame=LAYOUT["frame"], peel=[dict(look=k, scale=v[0], cut=v[1], below=v[2], band=v[3]) for k, v in PEEL.items()], lamp=list(LAMP), letters=texts, objects=objects, triangles=dict(sum=sum(tris.values()), **tris), goods=count, cracks_made_and_wanted=made, coplanar_pairs=[[*a, *b, round(v, 6)] for (a, b), v in sorted(pairs.items())], textures={p.name: p.stat().st_size for p in sorted(TEX.glob("T_S1_Market_*.png"))})
    S1.export(BLEND, FBX, report, ("task", "frame", "peel", "lamp", "letters", "objects", "triangles")); print("MARKET", json.dumps(report["triangles"]), "goods", count, "cracks", made, "pairs", len(report["coplanar_pairs"]), "textures", report["textures"])
    for t in texts: print("TEXT", json.dumps(t, ensure_ascii=True))
    for q in report["coplanar_pairs"][:40]: a, b = bpy.data.objects[q[0]].data, bpy.data.objects[q[2]].data; print("PAIR", q, a.materials[a.polygons[q[1]].material_index].name, [round(c, 2) for c in a.polygons[q[1]].center], b.materials[b.polygons[q[3]].material_index].name, [round(c, 2) for c in b.polygons[q[3]].center])


main()
