"""A-SCENE1-LANE-05: the two gates of the narrow lane of Scene 1: the neighbour's wooden yard gate (S1_Closure_i) and the iron passage gate (S1_GateLeaf, key G).

    blender -b --factory-startup --python-exit-code 1 --python src/build_scene1_gates_r1.py [-- --blend OUT.blend --assets OUT_DIR]

Reads    verification/A-SCENE1-LANE-05/data/lane_fix.json and T_WoodWeathered_BaseColor.png (never changed here)
Writes   blend/active/favela_scene1_gates_r1.blend + .report.json, the FBX + JSON pair in Models/Scene1GatesR1, T_S1_Gates_Base.jpg and T_S1_Gates_Normal.png in Textures/Scene1
Frame    Blender metres, +X east, +Y north and uphill, +Z up. Unity position = (-X, Z, -Y). All objects stand in place with their origin in the origin of the world; the leaf is shut.
Objects  S1_YardGate: does not open. S1_PassageGate_Frame: posts, head beam and stops, stand still. S1_PassageGate_Leaf: turns around the vertical line through hinge_axis_xy (in the JSON); hang it under the Hinge of the scene.
         No colliders: the boxes of the mockup keep theirs.
Sizes and colours come from verification/A-SCENE1-ROUTES-01/scripts/look_lane_fix/ (the approved drawing). Different from it: hinges on the side of S1_E2 and the bolt on the side of S1_C4, no part touches or overlaps another in one plane,
         and every face has its own place on one shared map, painted in space, so that no rust spot repeats. Deterministic: every random number has a seed.
"""
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from favela_res import polyhouse as H  # noqa: E402
from favela_res import worn_lane as W  # noqa: E402
from favela_res import zfix  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return Path(ARGS[ARGS.index(name) + 1]) if name in ARGS else default


BLEND = arg("--blend", ROOT / "blend/active/favela_scene1_gates_r1.blend")
ASSETS = arg("--assets", ROOT / "unity/FavelaURPTest/Assets/Favela")
FBX = ASSETS / "Models/Scene1GatesR1/favela_scene1_gates_r1.fbx"
TEX = ASSETS / "Textures/Scene1"
WOOD = ROOT / "unity/FavelaURPTest/Assets/Favela/Textures/T_WoodWeathered_BaseColor.png"
FIX = json.loads((ROOT / "verification/A-SCENE1-LANE-05/data/lane_fix.json").read_text(encoding="utf-8"))
YARD, IRON = FIX["yard_gate"], FIX["passage_gate"]
OPEN_DEG = 62.0                                                  # how far key G opens the leaf; the limit is measured by check_gates.py
MAP = 2048                                                       # pixels a side of the shared map
TINT = np.array((1.14, 1.26, 1.30), "f4")                        # the scene light is darker and warmer than the light of the drawing
smooth, line = W.smooth, W.line


# ================================================================================================ faces with a place on the map
class Sheet:
    """Collects ruled strips: a line of points, drawn along an axis. Every strip becomes one rectangle of the map: u metres along the line, v metres along the axis."""

    def __init__(self):
        self.charts = []                                          # dict(line, at, axis, w, h, look, seed)

    def chart(self, pts, axis, h, look, seed=0, **more):
        pts = np.array(pts, float); at = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); self.charts.append(dict(line=pts, at=at, axis=np.array(axis, float), w=float(at[-1]), h=float(h), look=look, seed=seed, **more)); return len(self.charts) - 1

    def pack(self):
        """Largest scale at which all rectangles fit, long sides upright. Free rectangles, best short side first, as in worn_lane.StairMap."""
        order = sorted(range(len(self.charts)), key=lambda k: (-max(self.charts[k]["w"], self.charts[k]["h"]), k)); PAD = 6

        def fit(px):                                              # px: metres of a pixel
            free, at = [(0, 0, MAP, MAP)], {}
            for k in order:
                c = self.charts[k]; w, h = int(math.ceil(c["w"] / px)) + PAD, int(math.ceil(c["h"] / px)) + PAD; best = min(((min(X - a, Y - b), max(X - a, Y - b), y, x, t, a, b) for x, y, X, Y in free for t, a, b in ((0, w, h), (1, h, w)) if a <= X and b <= Y), default=None)
                if best is None:
                    return None
                _, _, y, x, t, a, b = best; at[k] = (x, y, t); out = []
                for X, Y, A, B in free:
                    if x >= X + A or x + a <= X or y >= Y + B or y + b <= Y:
                        out.append((X, Y, A, B)); continue
                    out += [r for r in ((X, Y, x - X, B), (x + a, Y, X + A - x - a, B), (X, Y, A, y - Y), (X, y + b, A, Y + B - y - b)) if r[2] > PAD and r[3] > PAD]
                out = sorted(set(out)); free = [r for i, r in enumerate(out) if not any(q != r and q[0] <= r[0] and q[1] <= r[1] and q[0] + q[2] >= r[0] + r[2] and q[1] + q[3] >= r[1] + r[3] for q in out)]
            return at
        px = math.sqrt(sum((c["w"]) * (c["h"]) for c in self.charts)) / MAP
        while (at := fit(px)) is None:
            px *= 1.02
        self.px, self.half = px, PAD / 2
        for k, c in enumerate(self.charts):
            c["x"], c["y"], c["turned"] = at[k]

    def uv(self, k, u, v):
        c = self.charts[k]; a, b = u / self.px + self.half, v / self.px + self.half; a, b = (c["h"] / self.px + self.half - v / self.px, a) if c["turned"] else (a, b); return (c["x"] + a) / MAP, (c["y"] + b) / MAP


class Gate:
    """One object: faces, and for every corner its chart and place in metres."""

    def __init__(self, name, sheet):
        self.P, self.s, self.at = H.Part(name), sheet, []

    def face(self, mat, pts, uv, round_=False):
        self.P.face(mat, pts, round_); self.at += uv

    def strip(self, mat, pts, axis, h, look, seed=0, round_=False, closed=False, back=False, ends=None, **more):
        """Ruled strip. Looks to the right of the line when the axis points up (line x axis). ends: height at every point, where the top is not level. back: the other side as well, thin sheet."""
        pts = [np.array(p, float) for p in pts]; pts = pts + pts[:1] if closed else pts; k = self.s.chart(pts, axis, h, look, seed, **more); at = self.s.charts[k]["at"]; ax = np.array(axis, float); top = [h] * len(pts) if ends is None else list(ends) + ([ends[0]] if closed else [])
        for i in range(len(pts) - 1):
            q = [pts[i], pts[i + 1], pts[i + 1] + ax * top[i + 1], pts[i] + ax * top[i]]; self.face(mat, q, [(k, at[i], 0), (k, at[i + 1], 0), (k, at[i + 1], top[i + 1]), (k, at[i], top[i])], round_)
        return k

    def cap(self, mat, pts, look, seed=0):
        """Flat polygon, seen from the side where its points run counter-clockwise."""
        q = np.array(pts, float); n = sum((np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1)), np.zeros(3)); n /= np.linalg.norm(n); a = q[1] - q[0]; a /= np.linalg.norm(a); b = np.cross(n, a); U = np.stack([(q - q[0]) @ a, (q - q[0]) @ b], 1); lo, hi = U.min(0), U.max(0)
        k = self.s.chart([q[0] + a * lo[0] + b * lo[1], q[0] + a * hi[0] + b * lo[1]], b, hi[1] - lo[1], look, seed); self.face(mat, q, [(k, u - lo[0], v - lo[1]) for u, v in U.tolist()])

    @staticmethod
    def outward(P, axis, e=None):
        """The outline P of a bar, turned so that its sides look outwards: counter-clockwise seen against the axis, also in a mirrored frame. e: values that belong to the points."""
        e = [0] * len(P) if e is None else e; n = sum((np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)), np.zeros(3)); return (P, e) if n @ np.array(axis, float) > 0 else (P[::-1], e[::-1])

    def bar(self, mat, f, s0, s1, n0, n1, z0, z1, look, seed=0, chamfer=0.0, ends=("top", "bottom"), tops=None):
        """Upright box in the frame f with bevelled long edges. tops: height of the four corners s0n1, s0n0, s1n0, s1n1 above z0 (only without bevels)."""
        c = chamfer; R = [(s0 + c, n1), (s0, n1 - c), (s0, n0 + c), (s0 + c, n0), (s1 - c, n0), (s1, n0 + c), (s1, n1 - c), (s1 - c, n1)] if c else [(s0, n1), (s0, n0), (s1, n0), (s1, n1)]; P = [f.at(s, n, z0) for s, n in R]; h = z1 - z0; e = [h] * len(R) if tops is None else list(tops); P, e = self.outward(P, (0, 0, 1), e)
        self.strip(mat, P, (0, 0, 1), max(e), look, seed, closed=True, ends=e)
        if "top" in ends:
            self.cap(mat, [p + np.array([0, 0, q]) for p, q in zip(P, e)], look, seed)
        if "bottom" in ends:
            self.cap(mat, P[::-1], look, seed)

    def beam(self, mat, f, s0, s1, n0, n1, z0, z1, look, seed=0, chamfer=0.0, ends=True):
        """The same lying along s."""
        c = chamfer; R = [(n1, z0 + c), (n1, z1 - c), (n1 - c, z1), (n0 + c, z1), (n0, z1 - c), (n0, z0 + c), (n0 + c, z0), (n1 - c, z0)] if c else [(n1, z0), (n1, z1), (n0, z1), (n0, z0)]; P = self.outward([f.at(s0, n, z) for n, z in R], f.a)[0]; self.strip(mat, P, f.a, s1 - s0, look, seed, closed=True)
        if ends:
            self.cap(mat, [p + f.a * (s1 - s0) for p in P], look, seed); self.cap(mat, P[::-1], look, seed)

    def rod(self, mat, p, q, r, look, seed=0, n=8, caps=True):
        p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; u = np.cross(d, [0, 0, 1.0] if abs(d[2]) < .9 else [1.0, 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); R = [p + (u * math.cos(k * 2 * math.pi / n) + w * math.sin(k * 2 * math.pi / n)) * r for k in range(n)]; self.strip(mat, R, d, L, look, seed, round_=True, closed=True)
        if caps:
            self.cap(mat, [a + d * L for a in R], look, seed); self.cap(mat, R[::-1], look, seed)

    def swatch(self, look, seed, size=.14):
        """A small patch of plain metal on the map for parts of a few millimetres."""
        k = self.s.chart([(seed * 1.7, 0, 0), (seed * 1.7 + size, 0, 0)], (0, 0, 1), size, look, seed); return k, size

    def small(self, mat, pts, sw, r, round_=False):
        """A face of a very small part; it takes a random piece of a swatch."""
        k, size = sw; q = np.array(pts, float); a = q[1] - q[0]; a /= np.linalg.norm(a); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n); b = np.cross(n, a); U = np.stack([(q - q[0]) @ a, (q - q[0]) @ b], 1); U -= U.min(0); U += r.random(2) * np.maximum(size - U.max(0), 0); self.face(mat, q, [(k, *u) for u in U.tolist()], round_)

    def nail(self, mat, c, n, r, h, sw, rnd, sides=6):
        """Flat cone: head of a nail or rivet. Its foot sits 1 mm deep in the wood."""
        c, n = np.array(c, float), np.array(n, float); u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u); o = rnd.random() * 6.28; ring = [c + (u * math.cos(o + k * 2 * math.pi / sides) + w * math.sin(o + k * 2 * math.pi / sides)) * r - n * .001 for k in range(sides)]; top = c + n * h
        for i in range(sides):
            a, b = ring[i], ring[(i + 1) % sides]; t = [a, b, top] if np.cross(b - a, top - a) @ n > 0 else [b, a, top]; self.small(mat, t, sw, rnd, True)

    def link(self, mat, c, along, wide, sw, rnd, L=.036, B=.0105, r=.0032):
        """One link of a chain: an oval of round wire around c in the plane of along and wide."""
        along, wide = along / np.linalg.norm(along), wide - along * (wide @ along) / (along @ along); wide /= np.linalg.norm(wide); n = np.cross(along, wide); m, k = 10, 4; rings = []
        for i in range(m):
            t = i / m * 2 * math.pi; d = wide * math.cos(t) + along * math.sin(t); p = c + wide * (B * math.cos(t)) + along * (B * math.sin(t) + (L / 2 - B) * np.sign(round(math.sin(t), 6))); rings.append([p + (d * math.cos(j * 2 * math.pi / k + .785) + n * math.sin(j * 2 * math.pi / k + .785)) * r for j in range(k)])
        for i in range(m):
            for j in range(k):
                a, b, e, g = rings[i][j], rings[i][(j + 1) % k], rings[(i + 1) % m][(j + 1) % k], rings[(i + 1) % m][j]; mid = (a + b + e + g) / 4; t = i / m * 2 * math.pi + math.pi / m; o = c + wide * (B * math.cos(t)) + along * (B * math.sin(t) + (L / 2 - B) * np.sign(math.sin(t))); q = [a, b, e, g]; self.small(mat, q if np.cross(b - a, g - a) @ (mid - o) > 0 else q[::-1], sw, rnd, True)

    def build(self, coll, mats):
        ob = self.P.build(coll, mats, [self.s.uv(*q) for q in self.at]); ob.data.set_sharp_from_angle(angle=math.radians(40)); return ob


# ================================================================================================ the yard gate
def yard_gate(sheet):
    """Boards of different age, one sheet nailed over the rotten foot, two strap hinges, chain and lock. s runs from S1_E1 (left, seen from the lane) to the annexe of S5B_C02, n points to the lane."""
    G = Gate("S1_YardGate", sheet); c = np.array(YARD["corners_xy"], float); f = H.Frame((c[2] + c[3]) / 2, (c[0] + c[1]) / 2); L = f.L; r = np.random.default_rng(5); nails = G.swatch("nail", 3); iron = G.swatch("steel", 4); brass = G.swatch("brass", 5, .10)
    G.strip("Gate_Wood", [f.at(.03, -.0565, 3.9), f.at(L - .03, -.0565, 3.9)], (0, 0, 1), 1.98, "dark", 1); G.strip("Gate_Wood", [f.at(L - .03, -.0570, 3.9), f.at(.03, -.0570, 3.9)], (0, 0, 1), 1.98, "dark", 2)      # boards behind the gaps: black in the shade
    G.bar("Gate_Wood", f, -.034, .072, -.0595, .021, 3.86, 6.22, "post", 11, .006, tops=None); G.bar("Gate_Wood", f, L - .076, L + .016, -.0590, .021, 3.86, 6.165, "post", 12, .006)
    for k, z in enumerate((4.52, 5.22, 5.80)):                   # rails at the back
        G.beam("Gate_Wood", f, .074, L - .078, -.052, -.0265, z, z + .072, "rail", 20 + k, ends=False)
    s, i, low, high = .080, 0, *YARD["board_top_z"]
    a0, a1 = YARD["board_width_m"]
    while s < L - .105:
        w = min(float(r.uniform(a0, a1)), L - .083 - s); w = L - .083 - s if L - .083 - s - w < .055 else w; z1 = float(r.uniform(low, high)); z0 = 4.115 + float(r.uniform(-.01, .035)); n = float(r.uniform(-.0045, .0035)); slope = float(r.uniform(-.014, .014)); h = z1 - z0; e = [h - slope, h - slope, h + slope, h + slope]
        G.bar("Gate_Wood", f, s, s + w, n - .021, n, z0, z1, "plank", 30 + i, tops=e)
        for z in (4.556, 5.256, 5.836):
            for q in ((.28, .72) if w > .11 else (.5,)):
                G.nail("Gate_Steel", f.at(s + w * q + float(r.uniform(-.008, .008)), n, z + float(r.uniform(-.012, .012))), f.n, .0050, .0018, nails, r)
        s += w + float(r.uniform(.005, .013)); i += 1
    # the corrugated sheet: 8.4 waves, lower edge rusted away, one upper corner bent forward
    w = YARD["sheet"]["width_m"]; z0, z1 = YARD["sheet"]["z"]; s0 = .300; m = 85; S = np.linspace(s0, s0 + w, m); wave = lambda s: .0195 + .0085 * np.sin((s - s0) / .075 * 2 * math.pi); rows = 9; V = np.linspace(0, 1, rows); zt = z1 - .032 + .05 * (S - s0); zb = z0 + .010 + .012 * W.lines(S, 1601, 9) - .055 * smooth(.80, .86, S)[()] * 0; zb = zb + .050 * np.clip(1 - np.abs(S - .845) / .055, 0, 1) ** .6 + .030 * np.clip(1 - np.abs(S - .43) / .035, 0, 1) ** .7
    bend = lambda s, v: .016 * smooth(.86, 1.0, v) * smooth(s0 + .13, s0 + .02, s); g = lambda i, j, d: f.at(S[i], float(wave(S[i]) + bend(S[i], V[j]) + d), float(zb[i] + (zt[i] - zb[i]) * V[j])); k = sheet.chart([g(i, 0, 0) for i in range(m)], (0, 0, 1), z1 - z0 + .04, "sheet", 50); at = sheet.charts[k]["at"]; top = z0 - .02; sheet.charts[k]["line"][:, 2] = top
    at = np.concatenate([[0], np.cumsum(np.hypot(np.diff(S), np.diff(wave(S))))]); sheet.charts[k].update(at=at, w=float(at[-1]), h=z1 + .03 - top)
    for i in range(m - 1):
        for j in range(rows - 1):
            for d, turn in ((0, False), (-.0013, True)):
                p = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; p = p[::-1] if turn else p; q = [g(a, b, d) for a, b in p]; G.face("Gate_Sheet", q, [(k, at[a], v[2] - top) for (a, b), v in zip(p, q)], True)
        for j in (0, rows - 1):                                   # the cut edges
            q = [g(i, j, -.0013), g(i + 1, j, -.0013), g(i + 1, j, 0), g(i, j, 0)]; q = q if j == 0 else q[::-1]; G.small("Gate_Rust", q, nails, r)
    for i in (0, m - 1):
        for j in range(rows - 1):
            q = [g(i, j, -.0013), g(i, j, 0), g(i, j + 1, 0), g(i, j + 1, -.0013)]; G.small("Gate_Rust", q if i == 0 else q[::-1], nails, r)
    for q, z in ((.337, 4.845), (.637, 4.880), (.937 - .038, 4.888), (.337, 4.400), (.900, 4.470), (.637, 4.210)):      # roofing nails with washers, on the crests
        q = s0 + .01875 + round((q - s0 - .01875) / .075) * .075; G.nail("Gate_Steel", f.at(q, .0280 + float(bend(q, .92 if z > 4.8 else .3)), z), f.n, .0115, .0045, nails, r, 8)
    for k, (z, end) in enumerate(((4.752, .292), (5.622, .365))):      # strap hinges on the post towards S1_E1
        G.beam("Gate_Rust", f, .086, end, .0060, .0108, z, z + .038, "strap", 60 + k, .0012); G.bar("Gate_Rust", f, .012, .064, .0216, .0258, z - .030, z + .068, "strap", 63 + k, .0012); G.rod("Gate_Rust", f.at(.0765, .0195, z - .024), f.at(.0765, .0195, z + .062), .0098, "strap", 66 + k)
        for s in (.024, .052):
            for d in (-.018, .056):
                G.nail("Gate_Steel", f.at(s, .0258, z + d), f.n, .0052, .0022, nails, r)
        for s in np.linspace(.125, end - .022, 3):
            G.nail("Gate_Steel", f.at(s, .0108, z + .019), f.n, .0055, .0024, nails, r)
    # chain around the last board and the post, and the padlock in its lowest link
    cs, zc, up = L - .125, YARD["chain_z"], np.array([0, 0, 1.0]); n = 17
    for j in range(n):
        a = j / n * 2 * math.pi; at = lambda a: f.at(cs + .080 * math.cos(a), .0375 + .0060 * math.sin(2 * a), zc + .047 * math.sin(a) - .020 * abs(math.cos(a))); t = at(a + .02) - at(a - .02); t /= np.linalg.norm(t); side = f.n if j % 2 else np.cross(t, f.n); G.link("Gate_Steel", at(a), t, side * 1.0 + (0.35 if j % 2 else -.35) * np.cross(t, side), iron, r)
    z = zc - .150; body = [(s, q) for s, q in ((-.0265, -.0095), (.0265, -.0095), (.0265, .0095), (-.0265, .0095))]; b0 = [f.at(cs + s, .0385 - q, z) for s, q in body]
    for i in range(4):
        a, b = b0[i], b0[(i + 1) % 4]; q = [a, b, b + up * .058, a + up * .058]; G.small("Gate_Brass", q if np.cross(b - a, up) @ ((a + b) / 2 - f.at(cs, .0385, z)) > 0 else q[::-1], brass, r)
    for q, w in ((b0, -1), ([p + up * .058 for p in b0], 1)):
        G.small("Gate_Brass", q if np.cross(q[1] - q[0], q[2] - q[0])[2] * w > 0 else q[::-1], brass, r)
    P = [f.at(cs - .0165, .0385, z + .050)] + [f.at(cs + .0165 * math.cos(a), .0385, z + .078 + .0165 * math.sin(a)) for a in np.linspace(math.pi, 0, 7)] + [f.at(cs + .0165, .0385, z + .050)]; ref = f.n
    for a, b in zip(P, P[1:]):
        d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, ref); R = [[p + (u * math.cos(k * 1.0472) + ref * math.sin(k * 1.0472)) * .0043 for k in range(6)] for p in (a, b)]
        for k in range(6):
            q = [R[0][k], R[0][(k + 1) % 6], R[1][(k + 1) % 6], R[1][k]]; m_ = sum(q) / 4 - (a + b) / 2; G.small("Gate_Steel", q if np.cross(q[1] - q[0], q[3] - q[0]) @ m_ > 0 else q[::-1], iron, r, True)
    return G


# ================================================================================================ the passage gate
AXIS = np.array((17.00491, 36.11451))                            # the Hinge of the scene, closure d of the mockup


def iron_gate(sheet):
    """s runs from the hinge on S1_E2 to S1_C4, n points south-west, the way the leaf opens."""
    c = np.array(IRON["corners_xy"], float); far = (c[2] + c[3]) / 2; f = H.Frame(AXIS, far); L = f.L; F, G = Gate("S1_PassageGate_Frame", sheet), Gate("S1_PassageGate_Leaf", sheet); r = np.random.default_rng(6); b, t = IRON["leaf_z"]; w = IRON["post_width_m"]; h0, h1 = IRON["head_beam_z"]; riv = F.swatch("steel", 8); l0, l1 = .100, L - .085
    # what stands still. On the brick side the wall steps back 2.4 cm above the cement foot: the post reaches into the foot and closes that gap
    F.bar("Gate_Rust", f, -.018, w, -.030, .030, 2.58, h0, "rust", 100, .003, ends=()); F.bar("Gate_Rust", f, L - w, L, -.030, .030, 2.58, h0, "rust", 101, .003, ends=()); F.beam("Gate_Rust", f, -.0185, L + .0005, -.0305, .0305, h0, h1, "rust", 102, .003)
    F.bar("Gate_Rust", f, w - .004, .1130, -.0250, -.0205, b + .004, h0 + .004, "rust", 103, ends=("bottom",)); F.bar("Gate_Rust", f, L - .1130, L - w + .004, -.0250, -.0205, b + .004, h0 + .004, "rust", 104, ends=("bottom",)); F.beam("Gate_Rust", f, .1135, L - .1135, -.0250, -.0205, t - .020, h0 + .004, "rust", 105, ends=False)      # flat iron stops on the uphill side: they cover the slits
    hinges = (3.15, 4.05, 4.72)
    for k, z in enumerate(hinges):
        for d in (-.060, .036):                                   # fixed knuckles above and below
            F.rod("Gate_Rust", f.at(.0885, 0, z + d), f.at(.0885, 0, z + d + .024), .0092, "rust", 110 + k); F.beam("Gate_Rust", f, w - .003, .0830, -.0040, .0040, z + d + .003, z + d + .021, "rust", 113 + k, ends=False)
    z = IRON["bolt_z"]
    for d in (1, -1):                                             # the eye for the bolt on the post
        n0, n1 = sorted((d * .0303, d * .0345)); F.beam("Gate_Rust", f, L - .058, L - .010, n0, n1, z - .030, z + .030, "strap", 118 + d, .001)
        for q in (-.021, .021):
            F.nail("Gate_Steel", f.at(L - .034, d * .0345, z + q), f.n * d, .0050, .0022, riv, r)
    # the leaf: frame, ribbed sheet, hinges, bolt and handle on both faces
    e, q = .045, .0025
    for k, (a, c_) in enumerate(((l0, l0 + e), (l1 - e, l1))):
        G.bar("Gate_Paint", f, a, c_, -.0150, .0150, b, t, "blue", 120 + k, q)
    for k, (z0, z1, n) in enumerate(((t - e, t - .001, .0145), (b + .001, b + e, .0145), (3.780, 3.825, .0135))):
        G.beam("Gate_Paint", f, l0 + e - .001, l1 - e + .001, -n, n, z0, z1, "blue", 123 + k, q, ends=False)
    m = 9; x0, x1 = l0 + e - .002, l1 - e + .002; prof = [(x0, .0040)]
    for i in range(1, m):                                         # pressed folds, 8 mm proud
        x = l0 + e + (l1 - l0 - 2 * e) * i / m; prof += [(x - .017, .0040), (x - .008, .0115), (x + .008, .0115), (x + .017, .0040)]
    prof.append((x1, .0040))
    for d in (1, -1):
        for k, (z0, z1) in enumerate(((b + e - .003, 3.782), (3.823, t - e + .003))):
            P = [f.at(s, n * d, z0) for s, n in prof]; G.strip("Gate_Paint", P[::-1] if d < 0 else P, (0, 0, 1), z1 - z0, "blue", 130 + k + (d < 0) * 2, patch=(L - .78, L - .36, b + .05, 3.30, f) if d < 0 else (L - 1.02, L - .62, b + .05, 3.22, f))
    for k, z in enumerate(hinges):
        G.rod("Gate_Rust", f.at(.0885, 0, z - .034), f.at(.0885, 0, z + .034), .0092, "rust", 140 + k); G.beam("Gate_Rust", f, .0940, l0 + .003, -.0040, .0040, z - .030, z + .030, "rust", 143 + k, ends=False)
        G.beam("Gate_Rust", f, l0 + .016, l0 + .041, -.0185, -.0154, z - .035, z + .035, "strap", 146 + k, .001) if z > 3.8 else None
    z = IRON["bolt_z"]
    for d in (1, -1):
        lo = lambda a, c_: sorted((a * d, c_ * d)); end = l1 - .004 if d > 0 else l1 - .034; u = 150 + (d < 0) * 10
        G.beam("Gate_Rust", f, l1 - .300, l1 - .056, *lo(.0119, .0160), z - .045, z + .045, "strap", u, .001)
        G.rod("Gate_Steel", f.at(l1 - .330, d * .0300, z), f.at(end, d * .0300, z), .0078, "steel", u + 1); G.rod("Gate_Steel", f.at(l1 - .200, d * .0300, z), f.at(l1 - .200, d * .0740, z), .0062, "steel", u + 2)
        for k, x in enumerate((l1 - .270, l1 - .110)):            # guides over the bolt: two cheeks and a bridge
            for v in (-.0185, .0105):
                G.beam("Gate_Rust", f, x - .011, x + .011, *lo(.0155, .0405), z + v, z + v + .008, "strap", u + 3 + k)
            G.beam("Gate_Rust", f, x - .0112, x + .0112, *lo(.0385, .0425), z - .0190, z + .0190, "strap", u + 5 + k)
        s = l1 - .130; ha, hb = IRON["handle_z"]
        for k, v in enumerate((ha, hb)):
            G.rod("Gate_Steel", f.at(s, d * .0030, v), f.at(s, d * .0640, v), .0075, "steel", u + 7 + k, caps=False)
        G.rod("Gate_Steel", f.at(s, d * .0640, ha - .012), f.at(s, d * .0640, hb + .012), .0085, "steel", u + 9)
    return F, G, f


# ================================================================================================ paint
def fb(X, cell, o, rough, seed, stretch=(1, 1, 1)):
    """Several sizes of noise in space; mean 0, deviation about 1."""
    Y = X * np.array(stretch, "f4"); s = v = 0
    for k in range(o):
        s = s + rough ** k * W.perlin(Y, cell / 2 ** k, seed * 31 + k); v += rough ** (2 * k)
    return s / (.262 * math.sqrt(v))


def wood_image():
    im = bpy.data.images.load(str(WOOD)); im.colorspace_settings.name = "Non-Color"; w, h = im.size; a = np.empty(w * h * im.channels, "f4"); im.pixels.foreach_get(a); a = a.reshape(h, w, im.channels)[..., :3]; bpy.data.images.remove(im); return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).astype("f4")


c3 = lambda *a: np.array(a, "f4")
mix = lambda a, b, m: a * (1 - m[:, None]) + b * m[:, None]


def rust(X, seed):
    a = fb(X, .042, 6, .7, seed); return mix(np.broadcast_to(c3(.085, .028, .012), X.shape), c3(.25, .095, .035), smooth(-1.4, 1.4, a)), a


def paint_chart(c, X, u, v, WOODS):
    """Colour (linear, without the tint of the light) and relief in metres for the points X of one strip; u along its line, v along its axis."""
    look, seed = c["look"], c["seed"]; r = np.random.default_rng(9000 + seed); z = X[:, 2]; n = len(X); O = X + (r.uniform(-9, 9, 3)).astype("f4"); grain = fb(X, .0022, 2, .7, 71)
    if look == "dark":
        return np.broadcast_to(c3(.012, .010, .009), X.shape) * (1 + .15 * grain[:, None]), 0 * z
    if look in ("plank", "post", "rail"):
        up = 1 if look != "rail" else 0; run, side = (z, u) if up else (v, u); w = WOODS; o = r.random(2); px = w[((run / .95 + o[0]) * w.shape[0]).astype(int) % w.shape[0], ((side / .95 + o[1]) * w.shape[1]).astype(int) % w.shape[1]] if up else w[((v / .95 + o[0]) * w.shape[0]).astype(int) % w.shape[0], ((u / .95 + o[1]) * w.shape[1]).astype(int) % w.shape[1]]
        tone = np.array(((.98, .88, .76), (.72, .62, .52), (.60, .55, .50), (.84, .72, .56), (.90, .86, .82))[seed % 5 if look == "plank" else 0 if look == "post" else 2], "f4") * r.uniform(.92, 1.10); c0 = px * tone; st = (1, 1, .045) if up else (.045, .045, 1); g = fb(O, .038, 7, .72, 200 + seed, st); fine = fb(O, .009, 4, .75, 230 + seed, st)
        c0 = mix(c0, c3(.075, .055, .042), smooth(-1.0, 2.0, g) * .65); c0 = c0 * (1 + .10 * fine[:, None]); c0 = mix(c0, c3(.30, .285, .265), smooth(0, 2.4, fb(O, .25, 5, .6, 260 + seed, (1, 1, .2))) * .42); split = smooth(1.75, 2.05, g + .25 * fine); h = -.0011 * smooth(-.5, 2, g) - .0005 * fine - .0022 * split; c0 = mix(c0, c3(.020, .015, .012), split * .85)
        old = {31: .30, 35: -.45}.get(seed) if look == "plank" else None
        if old is not None:                                       # pale turquoise paint that has held on
            p = fb(O, .17, 6, .66, 300 + seed, (1, 1, .24)) - .28 * smooth(0, 1.5, g) + old * -1 * .6; m = smooth(-.05, .06, p); chip = np.exp(-((p - .02) / .10) ** 2); c0 = mix(c0, c3(.20, .31, .30) * (1 + .10 * fb(O, .06, 4, .6, 320 + seed))[:, None] * (1 - .22 * smooth(.6, 1.6, g))[:, None], m); h = h * (1 - .6 * m) + .0006 * m; c0 = c0 * (1 - .25 * chip * (1 - m))[:, None]
        else:
            m = 0 * z
        rot = smooth(4.62, 4.10, z + .05 * fb(O, .12, 4, .6, 340 + seed)); c0 = mix(c0, c3(.050, .042, .030), rot * .72 * (1 - .4 * m)); c0 = c0 * (1 - .35 * smooth(6.02, 6.16, z) * (look == "plank"))[:, None]; return c0, h - .0008 * rot * np.abs(fine)
    if look in ("rust", "strap"):
        a, q = rust(O, 401); d = smooth(.35, 1.0, fb(O, .11, 6, .7, 402)); c0 = mix(a, c3(.055, .050, .050), .75 * d); c0 = mix(c0, c3(.30, .125, .050), .45 * smooth(1.0, 1.7, fb(O, .06, 5, .7, 403))); return c0 * (1 + .10 * grain[:, None]), .00035 * q + .00012 * grain
    if look == "nail":
        a, q = rust(O, 411); return a * .8, .0001 * q
    if look in ("steel", "brass"):
        b = c3(.33, .32, .30) if look == "steel" else c3(.42, .31, .12); q = fb(O, .017, 5, .6, 421 + seed); return mix(np.broadcast_to(b, X.shape), c3(.13, .07, .04) if look == "steel" else c3(.16, .10, .035), smooth(-.4, 1.1, q)) * (1 + .08 * grain[:, None]), .00010 * q
    if look == "sheet":
        t = smooth(-1.2, 1.6, fb(O, .33, 5, .6, 431)); c0 = mix(np.broadcast_to(c3(.300, .300, .290), X.shape), c3(.42, .42, .40), t) * (1 + .05 * fb(O, .012, 3, .7, 432))[:, None]; a, q = rust(O, 433); run = fb(X, .125, 6, .7, 434, (1, 1, .05)); foot = smooth(4.62, 4.16, z); spots = fb(X, .15, 9, .72, 435)
        c0 = mix(c0, c3(.17, .08, .045), smooth(.6, 2.1, run + .5 * foot) * .55); edge = spots + 1.85 * foot + .5 * smooth(4.86, 4.96, z) - 1.32; m = smooth(-.03, .10, edge); halo = smooth(-.50, .0, edge) * (1 - m); c0 = mix(c0, c3(.26, .155, .095), halo * .55); return mix(c0, a, m), -.0004 * m + .0004 * m * q
    if look == "blue":
        base = c3(.170, .260, .318); c0 = np.broadcast_to(base, X.shape); pale = lambda c: c * 1.45 + .03
        primer = np.zeros(n, "f4")
        if c.get("patch"):                                        # a repair of red-brown primer over the rusted foot, painted with a wide brush
            s0, s1, z0, z1, f = c["patch"]; s = (X - f.p.astype("f4")) @ f.a.astype("f4"); wob = .010 * W.lines(z, 511, 9); wob2 = .008 * W.lines(s, 512, 11); primer = (smooth(s0 - .004, s0 + .004, s + wob) * smooth(s1 + .004, s1 - .004, s + wob) * smooth(z0 - .004, z0 + .004, z + wob2) * smooth(z1 + .004, z1 - .004, z + wob2)).astype("f4")
            c0 = mix(c0, c3(.300, .150, .105), primer)
        c0 = mix(c0, pale(c0), smooth(-1.1, 1.7, fb(X, .62, 6, .6, 501))); brush = fb(X, .20, 6, .66, 502, (1, 1, .06)); c0 = mix(c0, c0 * .45, smooth(.3, 2.8, brush) * .55); a, q = rust(O * 0 + X, 503)
        foot = smooth(3.36, 2.88, z); run = smooth(1.0, 2.0, fb(X, .11, 7, .7, 504, (1, 1, .05))) * smooth(4.9, 2.9, z) * .75; c0 = mix(c0, c3(.200, .085, .040), run * .8); p = fb(X, .143, 9, .71, 505) + 1.55 * foot - 1.68 - .45 * primer; m = smooth(-.02, .09, p); halo = smooth(-.38, .0, p) * (1 - m); c0 = mix(c0, c3(.235, .130, .080), halo * .5); c0 = mix(c0, a, m); c0 = c0 * (1 + .035 * grain)[:, None]; dirt = smooth(3.02, 2.87, z) * .45; c0 = mix(c0, c3(.080, .060, .045), dirt * (1 - m)); return c0, -.00045 * m + .0005 * m * q + .00008 * brush * (1 - m)
    raise ValueError(look)


def paint(sheet):
    """Fills the map, every strip a little beyond its border, so that nothing bleeds in from a neighbour."""
    WOODS = wood_image(); rgb = np.full((MAP, MAP, 3), .05, "f4"); H_ = np.zeros((MAP, MAP), "f4"); nm = np.zeros((MAP, MAP, 3), "f4"); nm[..., 2] = 1; px = sheet.px

    def one(c):
        w, h = int(math.ceil(c["w"] / px)) + 6, int(math.ceil(c["h"] / px)) + 6; i, j = np.meshgrid(np.arange(-2, 2 * w + 2), np.arange(-2, 2 * h + 2)); u, v = ((i + .5) * .5 - 3).ravel() * px, ((j + .5) * .5 - 3).ravel() * px      # four samples a pixel: soft edges of paint and rust
        half = lambda A: (A[::2, ::2] + A[1::2, ::2] + A[::2, 1::2] + A[1::2, 1::2]) / 4; uu = np.clip(u, 0, c["w"]); L = np.stack([np.interp(uu, c["at"], c["line"][:, k]) for k in range(3)], 1); X = (L + v[:, None] * c["axis"]).astype("f4"); col, rel = paint_chart(c, X, u.astype("f4"), v.astype("f4"), WOODS)
        C, R = half(col.reshape(2 * h + 4, 2 * w + 4, 3)), half(np.asarray(rel, "f4").reshape(2 * h + 4, 2 * w + 4))
        if c["turned"]:                                           # a quarter turn, as in uv()
            C, R = C[::-1].transpose(1, 0, 2), R[::-1].T
        gy, gx = np.gradient(R, px); N = np.stack([-gx, -gy, np.ones_like(R)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); return c["x"], c["y"], C[1:-1, 1:-1], N[1:-1, 1:-1]
    with ThreadPoolExecutor(8) as ex:
        for x, y, C, N in ex.map(one, sheet.charts):
            a, b = C.shape[:2]; a, b = min(a, MAP - y), min(b, MAP - x); rgb[y:y + a, x:x + b] = C[:a, :b]; nm[y:y + a, x:x + b] = N[:a, :b]
    c = rgb * TINT; c = c / (1 + (c / .80) ** 5) ** .2; q = np.clip(np.round((nm * .5 + .5) * 255 / 4) * 4, 0, 252).astype("u1"); q[..., 2] = 252
    W.jpg(TEX / "T_S1_Gates_Base.jpg", W.u8(W.srgb(c)), 93); W.png(TEX / "T_S1_Gates_Normal.png", q)


# ================================================================================================ file
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; coll = bpy.data.collections.new("SCENE1_GATES_R1"); sc.collection.children.link(coll); sheet = Sheet(); yard = yard_gate(sheet); fr, leaf, f = iron_gate(sheet); sheet.pack(); mats = {}
    for n, c in (("Gate_Wood", (.12, .08, .05)), ("Gate_Paint", (.17, .27, .30)), ("Gate_Rust", (.17, .06, .025)), ("Gate_Sheet", (.35, .35, .34)), ("Gate_Steel", (.25, .23, .2)), ("Gate_Brass", (.42, .31, .12))):
        m = mats[n] = bpy.data.materials.new("S1_" + n); m.diffuse_color = (*c, 1)
    obs = [g.build(coll, mats) for g in (yard, fr, leaf)]; paint(sheet); objects = []; tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    for o in obs:
        o["role"] = "visual"; bad = o.data.validate(); v = np.array([v.co for v in o.data.vertices]); objects.append(dict(name=o.name, role="visual", triangles=tri(o), materials=[m.name for m in o.data.materials], bbox_min=v.min(0).round(4).tolist(), bbox_max=v.max(0).round(4).tolist(), repaired=bool(bad)))
    pairs = zfix.same_facing_pairs(obs); n = {o["name"]: o["triangles"] for o in objects}
    report = dict(task="A-SCENE1-LANE-05", frame=FIX["frame"], hinge_axis_xy=AXIS.tolist(), leaf_direction_xy=[round(float(v), 6) for v in f.a[:2]], leaf_length_m=round(f.L, 4), open_angle_deg=OPEN_DEG, map_pixels=MAP, metres_per_pixel=round(sheet.px, 6), charts=len(sheet.charts), objects=objects, triangles=dict(n, both_gates=sum(n.values())), coplanar_pairs=[[*a, *b, round(v, 7)] for (a, b), v in sorted(pairs.items())], textures={p.name: p.stat().st_size for p in sorted(TEX.glob("T_S1_Gates_*.*g"))})
    BLEND.parent.mkdir(parents=True, exist_ok=True); FBX.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str(FBX), use_selection=False, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0, axis_forward="-Z", axis_up="Y", use_space_transform=True, bake_space_transform=True, mesh_smooth_type="FACE", use_mesh_modifiers=True, use_custom_props=False, colors_type="LINEAR", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    FBX.with_suffix(".json").write_text(json.dumps({k: report[k] for k in ("task", "frame", "hinge_axis_xy", "leaf_direction_xy", "leaf_length_m", "open_angle_deg", "objects", "triangles")}, indent=1) + "\n", encoding="utf-8", newline="\n")
    BLEND.with_suffix(".report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n"); bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
    print("GATES", json.dumps(report["triangles"]), "charts", len(sheet.charts), "mm per pixel", round(sheet.px * 1000, 2), "pairs", len(pairs), "textures", report["textures"])
    for q in report["coplanar_pairs"][:25]:
        a, b = bpy.data.objects[q[0]].data, bpy.data.objects[q[2]].data; print("PAIR", q, a.materials[a.polygons[q[1]].material_index].name, [round(c, 3) for c in a.polygons[q[1]].center], b.materials[b.polygons[q[3]].material_index].name, [round(c, 3) for c in b.polygons[q[3]].center])


main()
