"""A-SCENE1-LANE-04, corrected in A-SCENE1-LANE-05: the upper part of the narrow lane of Scene 1, from the test corner past the third stair to the market. Four new houses, cracks in the plaster of the old ones, the worn lane and the third stair.

    blender -b --factory-startup --python-exit-code 1 --python src/build_scene1_lane_up_r1.py [-- --blend OUT.blend --assets OUT_DIR]

Reads    verification/A-SCENE1-LANE-04/data/lane_up_layout.json, old_ground_up.npz, old_walls_up.npz (both from extract_ground.py), verification/A-SCENE1-CORNER-01/data/corner_layout.json,
         blend/active/favela_scene1_corner_r1.blend (run the corner generator first: the ground must meet its edge) and T_S1_BreakNoise.png, T_S1_BreakCells.png (made by the corner generator, never changed here)
Writes   blend/active/favela_scene1_lane_up_r1.blend + .report.json, the FBX + JSON pair in Models/Scene1LaneUpR1 and T_S1_LaneUp_*.png, T_S1_Stair3_* in Textures/Scene1
Frame    Blender metres, +X east, +Y north and uphill, +Z up. Unity position = (-X, Z, -Y).
Objects  S1_<house>_Structure/_Walls/_Openings/_Roof/_Details/_Cracks, <old house>_Cracks, S1_LaneUp (one mesh, five maps), S1_Stair3 and S1_Stair3_Grass, S1_LaneUp_Weeds, S1_LaneUp_Wires, S1_C2_Step, S5B_C03_Bricks,
         and, collider only, S1_LaneUp_Walk: the smooth walking surface, S1_Stair3_Walk: the straight steps, and S1_C2_Step_Walk: the plain block under the doorstep
Numbers for roofs, slabs, pipes and cables come from verification/A-SCENE1-ROUTES-01/scripts/look_lane_up/up_parts.py. Deterministic: every random number has a seed.
"""
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from favela_res import lot_ground  # noqa: E402
from favela_res import polyhouse as H  # noqa: E402
from favela_res import worn_lane as W  # noqa: E402
from favela_res import zfix  # noqa: E402

V = ROOT / "verification"
DATA = V / "A-SCENE1-LANE-04/data"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return Path(ARGS[ARGS.index(name) + 1]) if name in ARGS else default


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


BLEND = arg("--blend", ROOT / "blend/active/favela_scene1_lane_up_r1.blend")
ASSETS = arg("--assets", ROOT / "unity/FavelaURPTest/Assets/Favela")
FBX = ASSETS / "Models/Scene1LaneUpR1/favela_scene1_lane_up_r1.fbx"
TEX = ASSETS / "Textures/Scene1"
BREAK = ROOT / "unity/FavelaURPTest/Assets/Favela/Textures/Scene1"
LAYOUT = read(DATA / "lane_up_layout.json")
HOUSES = {h["id"]: h for h in LAYOUT["houses"]}
FIX = json.loads((ROOT / "verification/A-SCENE1-LANE-05/data/lane_fix.json").read_text(encoding="utf-8"))      # raised doors and the corrections of A-SCENE1-LANE-05
RAISE = [True]                                                    # off while the cracks are laid out, so that they stay where they are
door = lambda hid, o: H.raised(o, FIX["doors"].get(hid) if RAISE[0] else None)
GROUND = np.load(DATA / "old_ground_up.npz")
CORNER = read(V / "A-SCENE1-CORNER-01/data/corner_layout.json")
LANE = W.UpperLane(LAYOUT, CORNER, GROUND)
LANE.south_ground = np.load(V / "A-SCENE1-LANE-01/data/old_ground_low.npz")      # the strip between y = 36.6 and 36.9
LANE.lot = lot_ground                                             # A-SCENE1-LOT-01: the last metre in front of x = 31.4 goes over into the ground of the lot; nothing west of x = 30.2 changes
STAIR = LANE.stair
FOOTPRINT = STAIR.footprint()


# ================================================================================================ houses
def opening(o):
    """The short keys of the layout file -> the keys of polyhouse."""
    q = dict(kind=o.get("k", "win"), frame=o.get("fr", "Frame_Alu"), **{k: o[k] for k in ("s0", "s1", "z0", "z1")}); q |= {b: o[a] for a, b in (("m", "leaf"), ("gr", "grille"), ("sh", "shutters"), ("surr", "surround"), ("aw", "awning")) if a in o}; return q


def skins(hid, S, O):
    for w in HOUSES[hid]["walls"]:
        f = H.Frame(w["wall_from"], w["wall_to"]); s0, s1 = w["s_range"]; s1 = f.L if abs(s1 - f.L) < .002 else s1; ops = [door(hid, opening(o)) for o in w["openings"]]; H.wall(S, f, [(b["z0"], b["z1"], b["look"]) for b in w["bands"]], ops, w["inset_m"], s0, s1)
        for o in ops:
            H.fit_opening(O, f, o, w["inset_m"])


def parts(hid):
    return [H.Part(f"{hid}_{s}") for s in ("Structure", "Walls", "Openings", "Roof", "Details")]


def turned(P, build):
    """Lets build work with x and y exchanged, so that the waves of a sheet run down a roof that slopes along y."""
    Q = H.Part("turned"); build(Q); k = len(P.v); P.v += [(y, x, z) for x, y, z in Q.v]; P.f += [tuple(i + k for i in f[::-1]) for f in Q.f]; P.m += Q.m; P.smooth += Q.smooth


def swap(P):
    return [(y, x) for x, y in P][::-1]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def bracket(S, x, y, zf):
    """Haunched concrete bracket under a projecting room, as on S1_C3."""
    H.extrude(S, "Concrete", H.Frame((x, y), (x, y + .16)), 0, .16, [(0, zf - .20), (.18, zf - .20), (.45, zf - .09), (.45, zf - .004), (0, zf - .004)], skip=(3, 4))


def posts(S, poly, z0, z1, w=.2, skip=()):
    """Concrete columns in the corners of a polygon."""
    n = len(poly); C = [np.array(p, float) for p in poly]
    for i in range(n):
        if i not in skip:
            a, b, c = C[i - 1], C[i], C[(i + 1) % n]; u, v = (a - b) / np.linalg.norm(a - b) * w, (c - b) / np.linalg.norm(c - b) * w; H.prism(S, "Concrete", [b, b + v, b + u + v, b + u], z0, z1, top=False, bottom=False)


def washing_line(D, p, q, z, seed):
    """washing_line of polyhouse; both sides of a cloth split along the same diagonal, so that they never cross."""
    T = H.Part("line"); H.washing_line(T, p, q, z, seed, hem=True); front = False
    for f, m, s in zip(T.f, T.m, T.smooth):
        v = [T.v[i] for i in f]
        if not m.startswith("Cloth_"):
            D.face(m, v, s); continue
        if not s:                                                 # the closed edge of a cloth
            D.face(m, v, s); continue
        front = not front                                         # front and back come in turn, the back in reverse order
        for t in ((0, 1, 2), (0, 2, 3)) if front else ((0, 1, 3), (1, 2, 3)):
            D.face(m, [v[i] for i in t], s)


def underlay(Q, poly, height):
    """Closed board 7 cm under a sheet roof, inside the walls. Never seen: the thin sheet alone lets stripes of sun through in the shadow map."""
    t = [np.array((x, y, height(x, y) - .07)) for x, y in H.offset(poly, -.05)]; d = np.array([0, 0, .05]); Q.face("Concrete", t); Q.face("Concrete", [p - d for p in t][::-1])
    for p, q in zip(t, t[1:] + t[:1]):
        Q.face("Concrete", [p, p - d, q - d, q])


def shed_roof(R, Wa, P, sheet, look, height):
    """Sheet roof that slopes along y, with the wall strips up to its waves."""
    h = lambda y, x: height(y); turned(R, lambda Q: H.sheet_roof(Q, swap(sheet), h)); turned(R, lambda Q: underlay(Q, swap(P), h)); turned(Wa, lambda Q: [H.gable(Q, look, f, 7.9, h) for f in H.ring(swap(P))])


def house_c2():
    """One long block, two homes. West: old wall tiles, whitewash above. East: blue over an older pink coat, 0.10 m lower."""
    S, Wa, O, R, D = out = parts("S1_C2"); P = HOUSES["S1_C2"]["polygon_xy"]; r = H.ring(P); skins("S1_C2", Wa, O); X = lambda x: x - 8.6; lime = "PlasterOld_Lime"
    west, east = [(8.6, 48.4), (8.6, 50.4), (12.65, 50.4), (12.65, 55.4), (5.3, 55.4), (5.3, 51.4), (7.9, 48.4)], rect(12.65, 50.4, 16.2, 55.4)
    H.prism(S, "Concrete", H.offset(west, .03), 8.45, 8.62); H.prism(S, "Concrete", H.offset(east, .035), 8.35, 8.52); H.prism(R, "Concrete", H.offset(west, .06), 11.65, 11.80); H.prism(R, "Concrete", H.offset(east, .08), 11.40, 11.55)
    H.quad(Wa, lime, H.Frame((12.65, 50.4), (12.65, 55.4)), 0, 5.0, 11.5, 11.65)                                        # the step between the two roofs
    H.curb(R, lime, H.offset(west, 0), H.offset(west, -.12), 11.80, 12.40); H.curb(R, "Concrete_Sill", H.offset(west, .03), H.offset(west, -.14), 12.40, 12.45, True)
    H.box(D, "PVC", r[1], 4.01, 4.09, .01, .09, 5.7, 11.70)                                                              # square downpipe on the line between the homes
    for z in (6.4, 7.9, 9.4, 10.9):
        H.box(D, "Metal_Dark", r[1], 3.99, 4.11, 0, .10, z, z + .03, skip=("n0",))
    H.meter(D, r[1], X(10.72), 7.0, 8.45); H.meter(D, r[1], X(12.75), 6.75, 8.35); H.pipe(D, r[1], X(15.95), 5.6, 11.40); H.tank(D, 10.2, 52.6, 11.80); H.tank(D, 15.0, 53.6, 11.55); washing_line(D, (13.0, 51.0), (15.9, 51.0), 13.15, 3)
    for x in (13.0, 15.9):
        H.lathe(D, "Metal_Dark", x, 51.0, [(.025, 11.55), (.025, 13.20), (.025, 13.20), (.001, 13.20)], 8)
    for x, y in ((12.95, 50.65), (15.95, 50.65), (15.95, 55.1)):
        H.column_stub(R, x, y, 11.55)
    return out


def house_e4():
    """Low annexe beside the top of the stair: pink as high as an arm reaches, bare cement above."""
    S, Wa, O, R, D = out = parts("S1_E4"); P = HOUSES["S1_E4"]["polygon_xy"]; skins("S1_E4", Wa, O); shed_roof(R, Wa, P, rect(16.22, 42.42, 18.895, 48.08), "PlasterInc_RoseReach", lambda y: 8.02 + .09 * (47.9 - y)); H.pipe(D, H.ring(P)[2], 2.2, 5.4, 8.0); return out      # the sheet ends at the wall of S1_C1


def house_e5():
    """Narrow lean-to in front of the old brick house: bare cement render with turquoise surrounds."""
    S, Wa, O, R, D = out = parts("S1_E5"); P = HOUSES["S1_E5"]["polygon_xy"]; skins("S1_E5", Wa, O); shed_roof(R, Wa, P, rect(16.205, 50.7, 20.6, 52.5), "Render_Splash", lambda y: 7.98 + .14 * (y - 50.9)); H.meter(D, H.ring(P)[0], 1.95, 6.3, 7.95); return out


def house_c1():
    """Corner house of the lane and the market. Yellow to the ground; the later upper floor is still bare cement in a concrete frame and leans over the lane on brackets."""
    S, Wa, O, R, D = out = parts("S1_C1"); P = HOUSES["S1_C1"]["polygon_xy"]; r = H.ring(P); skins("S1_C1", Wa, O); Q = rect(22.65, 41.0, 23.2, 45.2); zf, t, top = 6.2, 9.15, 9.30
    H.prism(S, "Concrete", H.offset(P, .03), zf, zf + .17); H.prism(S, "Concrete", H.offset(Q, .03), zf - .004, zf + .165); H.prism(R, "Concrete", H.offset(P, .06), t, top); H.prism(R, "Concrete", H.offset(Q, .06), t + .002, top - .015)
    posts(S, H.offset(P, .006), zf + .168, t + .001); posts(S, H.offset(Q, .006), zf + .163, t + .003, skip=(0, 3)); H.box(S, "Concrete", H.ring(Q)[1], 2.55, 2.75, -.2, .006, zf + .163, t + .003, skip=("z0", "z1"))
    for y in (43.75, 45.0):
        bracket(S, 22.7, y - .08, zf)
    H.meter(D, r[3], .25, 4.95, 6.2); H.pipe(D, r[5], .12, 3.9, 9.15); H.pipe(D, r[1], .15, 3.2, 9.15); H.tank(D, 20.2, 41.2, top)
    for x, y in ((23.2, 39.5), (22.95, 41.3), (22.4, 45.7), (19.2, 39.5)):
        H.column_stub(R, x, y, top)
    height = lambda x, y: 11.55 - .10 * (x - 19.3); H.sheet_roof(R, rect(19.1, 43.0, 22.5, 46.2), height); washing_line(D, (19.4, 43.4), (22.2, 43.4), 11.0, 1)
    for x, y in rect(19.3, 43.2, 22.3, 46.0):
        z = height(x, y) - .01; H.lathe(D, "Metal_Dark", x, y, [(.03, top), (.03, z), (.03, z), (.001, z)], 8)
    return out


def wires():
    P = H.Part("S1_LaneUp_Wires")
    for p, q, s in (((10.95, 50.38, 8.35), (11.75, 47.72, 8.6), .14), ((12.6, 50.35, 8.3), (15.9, 47.52, 8.8), .25), ((16.1, 50.38, 8.6), (18.2, 47.92, 8.0), .18), ((20.3, 50.92, 7.9), (21.6, 47.05, 8.9), .25), ((22.75, 45.4, 8.9), (24.55, 49.05, 7.7), .3), ((23.22, 42.2, 9.0), (26.17, 42.2, 9.2), .12), ((23.38, 41.2, 8.9), (26.6, 41.2, 7.4), .15)):
        H.cable(P, p, q, s)
    return P


# ================================================================================================ doorstep and brick patches (A-SCENE1-LANE-05)
def doorstep():
    """One worn concrete block in front of the door of S1_C2: level, wider than the door, its foot in the ground, chipped along the edges. Under the sill of the door it dips 1 cm, so that the two tops never touch. Also its plain collider."""
    q = FIX["step_S1_C2"]; (x0, x1), y0, y1, zt, foot = q["x"], q["y_front"], 50.405, q["top_z"], 5.50; P = H.Part("S1_C2_Step"); n = W.noise; X, Y = np.linspace(x0, x1, 57), np.concatenate([np.linspace(y0, y0 + .06, 6), np.linspace(y0 + .08, y1, 12)]); x, y = np.meshgrid(X, Y)
    e = np.minimum(y - y0, np.minimum(x - x0, x1 - x)); soft = n(x, y, .14, 1501); chip = W.smooth(.60, .80, n(x, y, .085, 1502)) * W.smooth(.45, .62, n(x, y, .23, 1503)); wear = .008 * np.exp(-((x - 9.9) / .24) ** 2) * np.clip(1 - (y - y0) / .26, 0, 1)
    z = zt - (.007 + .010 * soft) * np.clip(1 - e / .022, 0, 1) ** 1.6 - .032 * chip * np.clip(1 - e / .045, 0, 1) ** 1.2 - wear + .0022 * (n(x, y, .06, 1504) - .5) - .0012 * n(x, y, .021, 1505); z = np.minimum(z, zt); z = np.where(y > 50.27, np.minimum(z, zt - .0115 * W.smooth(50.27, 50.292, y)), z)
    dx = .005 * (n(x, y, .11, 1506) - .5) * (e < .03); dy = (.009 * (n(x, y, .13, 1507) - .5) + .012 * chip) * (y < y0 + .03); T = np.stack([x + dx, y + dy, z], -1); ny, nx = x.shape
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, c, d = T[j, i], T[j, i + 1], T[j + 1, i + 1], T[j + 1, i]
            for t in ((a, b, c), (a, c, d)) if abs(a[2] - c[2]) <= abs(b[2] - d[2]) else ((a, b, d), (b, c, d)):
                P.face("Step", t, True)
    ring = [T[j, 0] for j in range(ny - 1, 0, -1)] + [T[0, i] for i in range(nx)] + [T[j, nx - 1] for j in range(1, ny)]; out = [(-1, 0)] * (ny - 1) + [(0, -1)] * nx + [(1, 0)] * (ny - 1); rows = []
    for k, h in enumerate((0, .012, .04, .10, None)):             # the sides: not quite plumb, a little rough; the chips run out downwards
        rows.append([(p[0] + o[0] * .004 * (float(n(np.array(p[0] + p[1]), np.array(p[2] - (h or 0)), .07, 1508)) if k else 0), (y0 + (p[1] - y0) * (1, .75, .30, .08, 0)[k] if o[1] else p[1]) + o[1] * .006 * (float(n(np.array(p[0] + p[1]), np.array(k * 1.0), .09, 1509)) if k else 0), foot if h is None else p[2] - h) for p, o in zip(ring, out)])
    for a, b in zip(rows, rows[1:]):
        for i in range(len(ring) - 1):
            P.face("Step", [a[i], b[i], b[i + 1]], True); P.face("Step", [a[i], b[i + 1], a[i + 1]], True)
    C = H.Part(q["collider"]); H.box(C, "Collider", H.Frame((x0, y0), (x1, y0)), 0, x1 - x0, -(50.4 - y0), 0, foot, zt, skip=("z0",)); return P, C


def outline(g, X, Y, level):
    """Closed lines g = level on a grid, inside on the left; points in the units of X and Y, thinned out to 1.5 mm."""
    ny, nx = g.shape; at, nxt = {}, {}; cut = lambda p, q: tuple(np.round((lambda t: (X[p[1]] + (X[q[1]] - X[p[1]]) * t, Y[p[0]] + (Y[q[0]] - Y[p[0]]) * t))((level - g[p]) / (g[q] - g[p])), 7))
    for j in range(ny - 1):
        for i in range(nx - 1):
            for t in (((j, i), (j, i + 1), (j + 1, i + 1)), ((j, i), (j + 1, i + 1), (j + 1, i))):
                s = [g[p] > level for p in t]
                if 0 < sum(s) < 3:
                    a, b = [cut(*(sorted((t[k], t[(k + 1) % 3])))) for k in range(3) if s[k] and not s[(k + 1) % 3]][0], [cut(*(sorted((t[k], t[(k + 1) % 3])))) for k in range(3) if not s[k] and s[(k + 1) % 3]][0]; nxt[a] = b
    loops = []
    while nxt:
        p, q = nxt.popitem(); L = [p]
        while q != p and q in nxt:
            L.append(q); q = nxt.pop(q)
        L = np.array(L)
        if len(L) < 6:
            continue
        def thin(a, b):                                           # Douglas-Peucker
            if b - a < 2:
                return [a]
            e = L[b % len(L)] - L[a]; d = L[a + 1:b] - L[a]; r = np.abs(e[0] * d[:, 1] - e[1] * d[:, 0]) / max(np.hypot(*e), 1e-9) if np.hypot(*e) > 1e-6 else np.hypot(*d.T); k = int(r.argmax()); return [a] if r[k] < .0015 else thin(a, a + 1 + k) + thin(a + 1 + k, b)
        half = int(np.hypot(*(L - L[0]).T).argmax()); L = L[thin(0, half) + thin(half, len(L))]
        if len(L) > 3 and abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(L, np.roll(L, -1, 0)))) / 2 > 1.2e-4:
            loops.append(L)
    return loops


def brick_patches():
    """The two places on S5B_C03 where the plaster has come off (approved_turn of A-SCENE1-LANE-04): brick 4 mm in front of the painted wall, which stays as it is, with a ragged rim of grey undercoat. The large one runs around the corner."""
    P = H.Part("S5B_C03_Bricks"); c = np.array((11.8167, 47.742)); north, west = H.Frame((16.151, 47.522), tuple(c)), H.Frame(tuple(c), (11.794, 47.2925)); off = .004; bend = off * math.tan(math.acos(np.clip(north.a @ west.a, -1, 1)) / 2); step = .008; big = FIX["brick_patches_S5B_C03"]["large"]; small = FIX["brick_patches_S5B_C03"]["small"]; n = W.noise
    zc, zh = sum(big["z"]) / 2, (big["z"][1] - big["z"][0]) / 2; wide = big["x"][1] - c[0]; far = (c[0] - np.array(small["x"][::-1])) / north.a[0] * -1

    def ragged(u, z):                                            # u: metres along the wall, positive on the north wall, negative around the corner
        return .055 * (W.fbm(u + 7, z, .22, 1521, 3) - .5) * 2 + .034 * (n(u + 7, z, .050, 1525) - .5) * 2 + .018 * (n(u + 7, z, .019, 1526) - .5) * 2

    def field(u, z):
        w = np.where(u > 0, wide * (.80 + .28 * W.line(z, 1531, 3.2)), .335 * (.85 + .25 * W.line(z, 1532, 2.7))); v = (z - zc) / zh; a = np.clip(1 - np.abs(v) ** 2.4, 0, 1) ** .62; g = w * a * np.where(np.abs(v) < 1, 1, 0) - np.abs(u) - .10 * np.clip(np.abs(v) - .93, 0, 9) * 9 + ragged(u, z)
        u0, z0 = north.L - (north.p[0] - sum(small["x"]) / 2) / -north.a[0], sum(small["z"]) / 2; e = np.hypot((u - u0) / ((small["x"][1] - small["x"][0]) / 2), (z - z0) / ((small["z"][1] - small["z"][0]) / 2)); return np.maximum(g, np.where(u > 0, .13 * (1 - e) + .8 * ragged(u, z) * (e < 1.35), -1))
    rim = lambda u, z: .006 + .030 * W.smooth(.45, .75, n(u + 3, z, .075, 1541))
    for f, lo, hi, sign in ((north, 0, .66, 1), (west, 0, .435, -1)):
        U = np.concatenate([[-bend], np.arange(0, hi, step)]) if sign > 0 else np.concatenate([[-bend], np.arange(0, hi, step)]); Z = np.arange(6.40, 8.12, step); u, z = np.meshgrid(U, Z); g = field(np.maximum(u, 1e-4) * sign, z); band = rim(np.maximum(u, 0) * sign, z); wall = lambda q: f.at(f.L - q[0], off, q[1]) if sign > 0 else f.at(q[0], off, q[1])
        edge = np.pad(g, 1, constant_values=-.05); inner = np.pad(g - band, 1, constant_values=-.05); e = 1e-5; Ue, Ze = np.concatenate([[U[0] - e], U, [U[-1] + e]]), np.concatenate([[Z[0] - e], Z, [Z[-1] + e]]); A, B = outline(edge, Ue, Ze, 0.0), outline(inner, Ue, Ze, 0.0); area = lambda L: sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(L, np.roll(L, -1, 0))) / 2

        def fill(mat, loops):                                     # outer lines and holes together, one island at a time
            outer = [L for L in loops if area(L) > 0]; holes = [L for L in loops if area(L) < 0]
            for O in outer:
                mine = [h for h in holes if bool(W.inside(np.array([h[0][0]]), np.array([h[0][1]]), O)[0]) and not any(o is not O and abs(area(o)) < abs(area(O)) and bool(W.inside(np.array([h[0][0]]), np.array([h[0][1]]), o)[0]) for o in outer)]; pts = np.concatenate([O, *mine])
                for t in tessellate_polygon([[Vector((*p, 0)) for p in L] for L in [O, *mine]]):
                    q = [pts[i] for i in t]; a = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])
                    if abs(a) < 1e-9:
                        continue
                    q = [wall(p) for p in q]; q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ f.n > 0 else q[::-1]; P.face(mat, q)
        fill("Brick", B); fill("Render_Grey", A + [L[::-1] for L in B])
    return P


# ================================================================================================ cracks in the plaster
# peel scale and threshold: the values of the materials in S1LaneUp.cs, found with fit_peel.py. Then the walls that show to the lane: from, to, lowest and highest plaster
NONE = -1000.0
PLASTER = {
    "S1_C2 lime": ((1.88, .683), [((8.6, 50.4), (12.65, 50.4), 8.62, 11.65), ((8.6, 48.4), (8.6, 50.4), 8.62, 11.65)]),
    "S1_C2 blue": ((1.16, .770), [((12.65, 50.4), (16.2, 50.4), 5.60, 8.35), ((12.65, 50.4), (16.2, 50.4), 8.52, 11.4)]),
    "S1_E4": ((2.18, .639), [((18.9, 47.9), (16.4, 47.9), 4.60, 7.9)]),
    "S1_E5": ((1.29, .713), [((16.2, 50.9), (20.4, 50.9), 4.20, 7.9), ((20.4, 50.9), (20.4, 52.3), 4.05, 7.9)]),
    "S1_C1": ((1.51, .740), [((21.0, 47.6), (18.9, 47.9), 4.1, 6.2), ((22.7, 46.0), (21.0, 47.6), 3.8, 6.2), ((22.7, 43.5), (22.7, 46.0), 3.7, 6.2), ((23.3, 41.5), (22.7, 43.5), 3.6, 6.2), ((23.5, 39.2), (23.3, 41.5), 3.45, 6.2), ((18.9, 39.2), (23.5, 39.2), 3.3, 6.2)]),
    "S5B_C01": ((2.15, .620), [((5.59, 42.92), (9.10, 46.48), 5.70, 8.38)]),      # its north-east wall is bare brick, so nothing cracks there
    "S5B_C03": ((1.25, .687), [((16.15, 47.522), (11.82, 47.742), 5.72, 11.5)]),
    "S5B_C04": ((1.36, .670), [((17.08, 52.025), (22.8, 52.993), 5.0, 7.79), ((22.8, 52.993), (22.1, 57.13), 5.0, 7.79)]),
    "CL08_D02": ((1.03, .668), [((26.385, 54.704), (24.357, 48.423), 4.48, 7.28)]),
    "CL08_D04 white": ((1.19, .694), [((24.884, 45.179), (27.505, 39.122), 3.80, 6.57)]),
    "CL08_D04 grey": ((1.15, .699), [((27.505, 39.122), (31.543, 40.870), 3.80, 6.57)]),
    "CL08_D04 render": ((1.59, .733), [((24.884, 45.179), (27.505, 39.122), 6.72, 9.9)]),
    "CL08_Wedge_D02_D04_LeanTo": ((1.19, .694), [((25.31, 48.204), (25.438, 45.327), 4.0, 6.43)]),
}
SKINS = ("Plaster", "Dado", "Render_Splash", "CL08_D04/M_B2_Brick")          # the bricks above S1_D04 get a cement render in Unity


def break_maps():
    """The two shared textures of the shader as arrays, row 0 at the bottom."""
    out = []
    for n in ("T_S1_BreakNoise", "T_S1_BreakCells"):
        im = bpy.data.images.load(str(BREAK / f"{n}.png")); im.colorspace_settings.name = "Non-Color"; a = np.empty(im.size[0] * im.size[1] * im.channels, "f4"); im.pixels.foreach_get(a); a = np.round(a.reshape(im.size[1], im.size[0], im.channels) * 255); out.append(a[..., 0] if n.endswith("Noise") else a[..., :3]); bpy.data.images.remove(im)
    return out


def cracks(built):
    v, f, m = [], [], []
    for q in built:
        k = len(v); v += q.v; f += [tuple(i + k for i in g) for g in q.f]; m += q.m
    old = np.load(DATA / "old_walls_up.npz"); k = len(v); t = old["tris"].astype(float); v += [tuple(p) for p in t.reshape(-1, 3).tolist()]; f += [(k + 3 * i, k + 3 * i + 1, k + 3 * i + 2) for i in range(len(t))]; m += [str(old["names"][i]) for i in old["mat"]]
    tree = BVHTree.FromPolygons(v, f); maps = break_maps(); out, count = {}, {}
    for n, (house, ((scale, cut), walls)) in enumerate(PLASTER.items()):
        if house == "S5B_C01":                                    # all brick since A-SCENE1-LANE-05; it keeps its number, so that the cracks of the others stay
            continue
        P, uv = out.setdefault(house.split()[0], (H.Part(house.split()[0] + "_Cracks"), []))
        for k, (a, b, lo, hi) in enumerate(walls):
            count[f"{house} wall {k}"] = W.wall_cracks(P, uv, W.Wall(H.Frame(a, b), (scale, cut, cut, NONE), maps), lo, hi, tree, m, 1300 + 10 * n + k, SKINS)
    return list(out.values()), count


# ================================================================================================ lane
MARGIN = .04                                                       # the pictures reach 8 pixels past the pieces, so that no border bleeds in from a smaller copy
FRAME = {k: (a - MARGIN, b - MARGIN, c + MARGIN, d + MARGIN) for k, (a, b, c, d) in LANE.PIECES.items()}


def hidden(x, y):
    """Pixels nobody can see: deep under the houses and under the stair."""
    m = np.zeros(x.shape, bool)
    for P, d in zip(LANE.walls, LANE.deep):
        m |= W.edge_distance(x, y, P) < -d - .02
    for P in FOOTPRINT:
        m |= W.edge_distance(x, y, P) < -.12
    return m & ~((x > 15.4) & (x < 16.45) & (y > 47.3) & (W.edge_distance(x, y, LANE.stair_side) > -.42) & ~np.logical_or.reduce([W.edge_distance(x, y, P) < -.12 for P in LANE.walls]))      # the lane laps over the end of the landing


def paint():
    """The five pieces: returns the relief of each for the mesh; their maps are written at once."""
    def one(name):
        F, M = LANE.paint(name); relief = M["h"].copy() if name != "D" else LANE.paint(name, old_walls=True)[1]["h"]; W.fade_out(F, M, *((LANE.dusty_edge(F.x, F.y), True) if name in "AB" else (LANE.flat_edge(F.x, F.y),))); c = F.cut(*FRAME[name]); fine = M["fine"] - W.blur(W.blur(M["h"], 8), 8); hid = hidden(F.x[c], F.y[c])
        W.write_maps(dict(col=M["col"][c], gloss=M["gloss"][c], fine=fine[c], h=np.zeros(fine[c].shape, "f4")), hid, TEX / f"T_S1_LaneUp_{name}_BaseSmooth.png", TEX / f"T_S1_LaneUp_{name}_Normal.png"); seen = relief[c][~hid]; return name, (F, relief), (float(seen.min()), float(seen.max())), int(np.round(M["gloss"][c][~hid].max() * 255))
    with ThreadPoolExecutor(3) as ex:
        return list(ex.map(one, LANE.PIECES))


def corner_ground():
    """Visible and walking surface of the finished corner as search trees."""
    before = set(bpy.data.materials)
    with bpy.data.libraries.load(str(ROOT / "blend/active/favela_scene1_corner_r1.blend")) as (_, to):
        to.meshes = ["S1_Lane", "S1_Lane_Walk"]
    trees = [BVHTree.FromPolygons([tuple(p.co) for p in m.vertices], [tuple(f.vertices) for f in m.polygons]) for m in to.meshes]
    for m in list(to.meshes):
        bpy.data.meshes.remove(m)
    for m in set(bpy.data.materials) - before:
        bpy.data.materials.remove(m)
    return trees


def between(marks, step):
    return np.unique(np.round(np.concatenate([np.linspace(a, b, max(1, round((b - a) / step)) + 1) for a, b in zip(marks, marks[1:])]), 6))


def belongs(x, y, rects):
    cx, cy = (x[:-1, :-1] + x[1:, 1:]) / 2, (y[:-1, :-1] + y[1:, 1:]) / 2; return np.logical_or.reduce([(cx > a) & (cx < c) & (cy > b) & (cy < d) for a, b, c, d in rects])


OPEN = [(0, 31.4, 1), (1, 36.9, -1, 19.7, 31.4), (1, 36.6, -1), (1, 53.6, 1)]
XM, YM = [15.6, 16.3, 17.0, 19.7, 22.2, 24.2, 26.9, 27.6, 31.4], [36.6, 36.9, 39.45, 45.9, 47.35, 48.0, 51.0, 53.6]


def lane_visible(Z):
    low = np.linspace(15.6, 19.7, 69); xs = np.concatenate([[7.9], np.round(np.linspace(8.0, 15.6, 128), 6), between(XM[:3], .069)[1:], low[(low > 17.02) & (low < 19.69)], between(XM[3:], .069)]); x, y, keep = W.cells(xs, between(YM, .069), LANE.walls, LANE.deep); P = W.grid_part("S1_LaneUp", "LaneUp", x, y, Z(x, y), keep & belongs(x, y, LANE.RECTS)); W.skirt(P, "LaneUp", OPEN); W.cut_part(P, FOOTPRINT)      # between x = 8 and 15.6 the grid lines of the corner, between 17.0 and 19.7 those of the lower lane
    for i, f in enumerate(P.f):
        cx, cy = np.mean([P.v[k][:2] for k in f], 0); P.m[i] = "LaneUp_" + next(k for k, (a, b, c, d) in LANE.PIECES.items() if a - .1 < cx < c + .1 and b - .1 < cy < d + .1 and (k != "D" or cx < c) and (k not in "BC" or cy > b))
    return P


def lap_over(P, st):
    """The line between landing and lane (A-SCENE1-LANE-05): a thin ragged layer of lane concrete that starts under the lane, runs over the end of the landing and stops there at different places. It takes its colours from the lane map. Added to the mesh of the lane."""
    L, S = BVHTree.FromPolygons(P.v, P.f), BVHTree.FromPolygons(st.v, st.f); X, Y = np.arange(15.55, 16.3301, .015), np.arange(47.485, 50.93, .015); x, y = np.meshgrid(X, Y); lap = LANE.lap(x, y); q = -W.edge_distance(x, y, LANE.stair_side); z = np.full(x.shape, np.nan)
    hit = lambda T, a, b: (lambda h: h.z if h else math.nan)(T.ray_cast(Vector((a, b, 9)), Vector((0, 0, -1)))[0])
    for j, i in zip(*np.where((q > -.09) & (lap > -.03))):
        a, b = x[j, i], y[j, i]; lane, stair = hit(L, a, b), hit(S, a if q[j, i] > .012 else a + .012 - q[j, i], b); z[j, i] = np.nanmax([lane if q[j, i] < .02 else math.nan, stair - max(0, -q[j, i]) * .1 if q[j, i] > -.05 else math.nan, -9]) + lap[j, i]
    ok = ~np.isnan(z) & (z > 0); cell = np.stack([z[:-1, :-1], z[1:, :-1], z[:-1, 1:], z[1:, 1:]]); keep = (np.max(cell, 0) - np.min(cell, 0) < .02) & ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:] & (np.maximum.reduce([lap[:-1, :-1], lap[1:, :-1], lap[:-1, 1:], lap[1:, 1:]]) > -.004); T = W.grid_part("lap", "LaneUp", x, y, np.where(ok, z, 0), keep); k = len(P.v); P.v += T.v; P.f += [tuple(i + k for i in f) for f in T.f]; P.m += ["LaneUp_A"] * len(T.f); P.smooth += T.smooth; seen = q > 0; return dict(faces=len(T.f), reach_m=[round(float(v), 3) for v in np.quantile(LANE.reach(X[:1] * 0 + 16, np.linspace(48, 50.85, 200)), (0, .5, 1))], highest_m=round(float(lap[seen].max()), 4))


def lane_walk(Z0, lane, corner):
    """Walking surface: the visible height, smoothed over 0.4 m and never more than 1 cm from what is seen."""
    s = .05; xs, ys = 7.9 + s * np.arange(471), 36.6 + s * np.arange(341); deep = [max(.30, d) for d in LANE.deep]; x, y, keep = W.cells(xs, ys, LANE.walls, deep); z = Z0(x, y); free = np.ones(x.shape, bool)
    for P in LANE.walls:
        free &= W.edge_distance(x, y, P) > -.02
    near = np.minimum.reduce([np.where(x < 21.3, 9, LANE.open_edge(x, y)), 53.6 - y, 31.4 - x, y - 36.6, LANE.joint(x, y), *(W.segment_distance(x, y, *q) for q in [LANE.foot, *LANE.head])]); sm = W.smooth_walk(z, free, np.maximum(near, 0)); T = BVHTree.FromPolygons(lane.v, lane.f)
    def seen(a, b):
        for dx, dy in ((0, 0), (1e-4, 1e-4), (-1e-4, -1e-4)):
            if h := T.ray_cast(Vector((a + dx, b + dy, 20)), Vector((0, 0, -1)))[0]:
                return h.z
        return math.nan
    v = np.array([seen(a, b) if k else math.nan for a, b, k in zip(x.ravel(), y.ravel(), np.pad(keep, 1)[:-1, :-1].ravel() | np.pad(keep, 1)[1:, 1:].ravel())]).reshape(x.shape); z = np.where(np.isnan(v), z, v); sm = np.clip(sm, z - .010, z + .010); G = LANE.fitted(lambda a, b, relief=True: W.bilinear(sm, a, b, xs[0], ys[0], s), corner)
    P = W.grid_part("S1_LaneUp_Walk", "Collider", x, y, G(x, y), keep & belongs(x, y, LANE.RECTS)); W.skirt(P, "Collider", OPEN); return W.cut_part(P, FOOTPRINT)


WEEDS = [(x, 50.36) for x in (8.9, 10.6, 12.6, 12.75, 14.3, 15.95)] + [(22.74, y) for y in (43.6, 44.9, 45.8)] + [(23.46, 40.2), (23.5, 39.35), (21.9, 46.86), (21.3, 47.42), (20.45, 50.95), (12.9, 47.72), (14.6, 47.64)]


def lane_uv(P):
    """The map coordinates of every corner: each piece has a picture of its own."""
    out = []
    for f, m in zip(P.f, P.m):
        a, b, c, d = FRAME[m[-1]]; out += [((P.v[i][0] - a) / (c - a), (P.v[i][1] - b) / (d - b)) for i in f]
    return out


# ================================================================================================ file
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; coll = bpy.data.collections.new("SCENE1_LANE_UP_R1"); sc.collection.children.link(coll)
    houses = lambda: [p for f in (house_c2, house_e4, house_e5, house_c1) for p in f() if p.f] + [wires()]; RAISE[0] = False; before = houses(); RAISE[0] = True; built = houses(); step, step_walk = doorstep(); bricks = brick_patches()
    with ThreadPoolExecutor(2) as ex:
        a, b = ex.submit(paint), ex.submit(cracks, before); pieces = a.result(); crack, crack_count = b.result()
    old = np.load(DATA / "old_walls_up.npz"); wall = H.Part("old"); [wall.face(str(old["names"][m]), t) for t, m in zip(old["tris"].astype(float).tolist(), old["mat"])]; print("LANEUP pieces of cracks left out at the raised doors and the brick patches:", W.keep_cracks(crack, before + [wall], built + [wall, bricks])); built += [step, bricks]
    trees = corner_ground(); Z0 = LANE.height([p[1] for p in pieces]); Z = LANE.fitted(Z0, trees[0]); lane = lane_visible(Z); gaps = {"visible": LANE.gap}; walk = lane_walk(Z, lane, trees[1]); gaps["walk"] = LANE.gap; grass = W.weeds("S1_LaneUp_Weeds", Z, WEEDS); (st, st_uv, st_col), tufts, st_walk = STAIR.visible(), STAIR.tufts(), STAIR.walk(); stair_m = STAIR.map.paint(TEX); lap = lap_over(lane, st); print("LANEUP lap over the landing:", lap)

    def area(x, y):                                                # the lane, and the stair as a slope
        t, p = STAIR.local(x, y); on = (t > 0) & (t < STAIR.end) & (y < 50.9) & (y > np.interp(x, *STAIR.SOUTH)); lane = np.where(np.logical_or.reduce([(x > a) & (x < c) & (y > b) & (y < d) for a, b, c, d in LANE.RECTS[:5]]), Z(x, y, False), np.nan); return np.where(on, np.minimum(STAIR.z0 + STAIR.rise * (.5 + t / .4259), STAIR.top(9)), lane)
    wo = GROUND["wide_origin"]; ground = W.damp_map(TEX / "T_S1_LaneUp_GroundHeightMap.png", GROUND["wide"].astype("f8"), tuple(float(v) for v in wo[:2]), float(wo[2]), LANE.old_walls, area)
    every = built + [c for c, _ in crack if c.f] + [lane, walk, st, tufts, st_walk, step_walk, grass]; mats = {}
    for n in sorted({m for p in every for m in p.m}):              # flat preview colours; the real materials are made in Unity
        m = mats[n] = bpy.data.materials.new("S1_" + n); c = LAYOUT["looks_linear_rgb"].get(n) or CORNER["looks_linear_rgb"].get(n) or {"Stair3": (.2, .18, .15), "Crack": (.05, .045, .04), "Weed": (.12, .19, .05)}.get(n, (.2, .19, .17) if n.startswith("LaneUp") else (.3, .29, .27)); m.diffuse_color = (*c, 1)
    obs = [p.build(coll, mats) for p in built] + [c.build(coll, mats, u) for c, u in crack if c.f] + [lane.build(coll, mats, lane_uv(lane)), W.build_painted(st, coll, mats, st_uv, st_col), tufts.build(coll, mats), grass.build(coll, mats), walk.build(coll, mats), st_walk.build(coll, mats), step_walk.build(coll, mats)]
    joint = W.set_normals(bpy.data.objects["S1_LaneUp"], LANE.joint_normal(Z0)); objects = []; tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    for o in obs:
        role = "collider" if o.name.endswith("_Walk") else "visual"; o["role"] = role; o.data.validate(); v = np.array([v.co for v in o.data.vertices]); objects.append(dict(name=o.name, role=role, triangles=tri(o), materials=[m.name for m in o.data.materials], bbox_min=v.min(0).round(4).tolist(), bbox_max=v.max(0).round(4).tolist()))
    pairs = zfix.same_facing_pairs([o for o in obs if not o.name.startswith(("S1_LaneUp", "S1_Stair", "S5B", "CL08"))]); n = {k: sum(o["triangles"] for o in objects if o["name"].startswith(k + "_") and not o["name"].endswith("_Cracks")) for k in HOUSES}
    report = dict(task="A-SCENE1-LANE-05", frame=LAYOUT["frame"], ground_height_map=ground, stair_map_m=round(stair_m, 6), stair_map=STAIR.map.counts, lane_pieces=[dict(name=k, uv_rect=[round(q, 4) for q in v]) for k, v in FRAME.items()], cut_rects=[dict(rect=list(r)) for r in LANE.CUT], lane_rects=[dict(rect=list(r)) for r in LANE.RECTS], cracks_made_and_wanted=crack_count, joint_points=joint, joint_gap_closed_m=gaps, lap_over_landing=lap, relief_m={k: [round(q, 4) for q in r] for k, _, r, _ in pieces}, smoothness_max_of_255={k: g for k, _, _, g in pieces}, objects=objects,
                  triangles=dict(n, four_houses=sum(n.values()), visible_lane=sum(o["triangles"] for o in objects if o["name"] in ("S1_LaneUp", "S1_LaneUp_Weeds")), third_stair=sum(o["triangles"] for o in objects if o["name"].startswith("S1_Stair3") and o["role"] == "visual"), cracks=sum(o["triangles"] for o in objects if o["name"].endswith("_Cracks"))),
                  coplanar_pairs_in_new_houses=[[*a, *b, round(v, 6)] for (a, b), v in sorted(pairs.items())], textures={p.name: p.stat().st_size for p in sorted([*TEX.glob("T_S1_LaneUp_*.png"), *TEX.glob("T_S1_Stair3_*.*g")])})
    BLEND.parent.mkdir(parents=True, exist_ok=True); FBX.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str(FBX), use_selection=False, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0, axis_forward="-Z", axis_up="Y", use_space_transform=True, bake_space_transform=True, mesh_smooth_type="FACE", use_mesh_modifiers=True, use_custom_props=False, colors_type="LINEAR", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    FBX.with_suffix(".json").write_text(json.dumps({k: report[k] for k in ("task", "frame", "ground_height_map", "stair_map_m", "lane_pieces", "cut_rects", "lane_rects", "objects", "triangles")}, indent=1) + "\n", encoding="utf-8", newline="\n")
    BLEND.with_suffix(".report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n"); bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
    print("LANEUP", json.dumps(report["triangles"]), "cracks", crack_count, "joint points", joint, "gap", gaps, "relief", report["relief_m"], "smooth", report["smoothness_max_of_255"], "pairs", len(pairs), "textures", report["textures"])
    for q in report["coplanar_pairs_in_new_houses"][:40]:
        a, b = bpy.data.objects[q[0]].data, bpy.data.objects[q[2]].data; print("PAIR", q, a.materials[a.polygons[q[1]].material_index].name, [round(c, 2) for c in a.polygons[q[1]].center], b.materials[b.polygons[q[3]].material_index].name, [round(c, 2) for c in b.polygons[q[3]].center])


main()
