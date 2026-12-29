"""A-SCENE1-LOT-01: the lot of Scene 1. Ten houses, closures, the painted advertisement, the torn paint edges of two old houses, the ground, and the goal with the ball.

    blender -b --factory-startup --python-exit-code 1 --python src/build_scene1_lot_r1.py [-- --blend OUT.blend --assets OUT_DIR] [--no-ground]

Reads    verification/A-SCENE1-LOT-01/data/lot_layout.json, old_ground_lot.npz (extract_lot_ground.py), blend/active/favela_scene1_lane_up_r1.blend (run its generator first: the ground must meet its edge), T_S1_BreakNoise.png and T_S1_BreakCells.png
Writes   blend/active/favela_scene1_lot_r1.blend + .report.json, the FBX + JSON pair in Models/Scene1LotR1 and T_S1_Lot_*.png in Textures/Scene1
Frame    Blender metres, +X east, +Y north and uphill, +Z up. Unity position = (-X, Z, -Y).
Objects  S1_<house>_Structure/_Walls/_Openings/_Roof/_Details/_Cracks, S1_Lot_Steps, S1_Lot_Wires, S1_LotGate, S1_N2_Joint, S1_Fretes_Coat and S1_Fretes_Paint, CL08_D02_PaintEdge, CL08_D04_PaintEdge, S1_LotGround (one mesh, five maps), S1_LotGround_Crumbs,
         S1_Goal_Pile_A, S1_Goal_Pile_B, S1_Goal_Ball (own pivots), and, collider only, S1_LotGround_Walk and S1_Lot_Steps_Walk
Numbers for roofs, slabs, pipes, tanks and wires come from verification/A-SCENE1-ROUTES-01/scripts/look_lot/lot_parts.py. Deterministic: every random number has a seed.
--no-ground leaves the ground out, for quick looks at the houses only.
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from favela_res import lot_ground as G  # noqa: E402
from favela_res import polyhouse as H  # noqa: E402
from favela_res import scene1_parts as S1  # noqa: E402
from favela_res import sign_letters as L  # noqa: E402
from favela_res import worn_lane as W  # noqa: E402
from favela_res import zfix  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
arg = lambda name, default: Path(ARGS[ARGS.index(name) + 1]) if name in ARGS else default
BLEND = arg("--blend", ROOT / "blend/active/favela_scene1_lot_r1.blend"); ASSETS = arg("--assets", ROOT / "unity/FavelaURPTest/Assets/Favela")
FBX = ASSETS / "Models/Scene1LotR1/favela_scene1_lot_r1.fbx"; TEX = ASSETS / "Textures/Scene1"; BREAK = ROOT / "unity/FavelaURPTest/Assets/Favela/Textures/Scene1"
LAYOUT = G.LAYOUT; HOUSES = {h["id"]: h for h in LAYOUT["houses"]}; LOOKS = {k: v for k, v in LAYOUT["looks_linear_rgb"].items() if v}

# How the plaster of each look breaks off: scale, threshold, threshold in the colour band at the foot, top of that band. S1Lot.cs reads the same numbers from the JSON file. A higher threshold leaves more plaster.
NONE = -1000.0
PEEL = {"PlasterOld_LotBlue": (1.35, .700, .690, 4.287), "Dado_Navy": (1.35, .700, .690, 4.287), "PlasterOld_LotRose": (1.62, .705, .705, NONE), "PlasterOld_LotLime": (1.22, .700, .700, NONE), "PlasterOld_LotMustard": (1.22, .700, .700, NONE), "Dado_LotBrown": (1.22, .700, .700, NONE),
        "Render_Splash": (1.45, .735, .735, NONE), "PlasterOld_Turq": (1.31, .705, .705, NONE), "PlasterOld_LotMint": (1.53, .705, .705, NONE), "PlasterOld_LotTerra": (1.11, .695, .695, NONE), "PlasterOld_White": (1.88, .700, .690, 4.10), "Dado_Turq": (1.88, .700, .690, 4.10), "PlasterInc_Pink": (1.40, .710, .710, NONE)}
CRACKED = {"S1_F1": (0, 1), "S1_F23": (0, 1), "S1_F4": (0,), "S1_F5": (0, 3), "S1_F6": (0,), "S1_F7": (2, 3), "S1_A4": (2, 3), "S1_N2": (2,), "S1_G1": (3,), "S1_G2": (3,)}      # walls that show to the lot


# ================================================================================================ houses
def opening(o):
    """The short keys of the layout file -> the keys of polyhouse."""
    q = dict(kind=o.get("k", "win"), frame=o.get("fr", "Frame_Alu"), **{k: o[k] for k in ("s0", "s1", "z0", "z1")}); q |= {b: o[a] for a, b in (("m", "leaf"), ("gr", "grille"), ("sh", "shutters"), ("surr", "surround"), ("aw", "awning")) if a in o}; return q


def skins(hid, S, O):
    for w in HOUSES[hid]["walls"]:
        f = H.Frame(w["wall_from"], w["wall_to"]); s0, s1 = w["s_range"]; s1 = f.L if abs(s1 - f.L) < .002 else s1; ops = [opening(o) for o in w["openings"]]; H.wall(S, f, [(b["z0"], b["z1"], b["look"]) for b in w["bands"]], ops, w["inset_m"], s0, s1)
        for o in ops:
            if o["kind"] == "door" and o["z0"] > 6: o["sill_drop"] = .04      # the balcony door: its sill rests on the slab
            near = [q["s0"] - o["s1"] for q in ops if q is not o and q["z0"] < o["z1"] and o["z0"] < q["z1"] and q["s0"] > o["s1"]] + [o["s0"] - q["s1"] for q in ops if q is not o and q["z0"] < o["z1"] and o["z0"] < q["z1"] and q["s1"] < o["s0"]]
            if o.get("shutters") and near and min(near) < o["s1"] - o["s0"] + .03: o["shutter_width"] = min(near) / 2 - .02      # two pairs of shutters side by side
            H.fit_opening(O, f, o, w["inset_m"])


def parts(hid):
    return [H.Part(f"{hid}_{s}") for s in ("Structure", "Walls", "Openings", "Roof", "Details")]


STEPS, STEP_COL = H.Part("S1_Lot_Steps"), H.Part("S1_Lot_Steps_Walk")


def step(f, s0, s1, sill, ground, deep, seed):
    """Doorstep: its top 3.5 to 4 cm under the sill."""
    S1.doorstep(STEPS, STEP_COL, f, s0, s1, deep, sill - .037, ground - .22, seed, even=True)


def stubs(R, z, *at):
    for x, y in at: H.column_stub(R, x, y, z)


def house_f1():
    """Three floors from three decades: painted blue with a dark foot, bare cement, bare brick in a concrete frame."""
    S, Wa, O, R, D = out = parts("S1_F1"); P = HOUSES["S1_F1"]["polygon_xy"]; r = H.ring(P); skins("S1_F1", Wa, O); H.prism(S, "Concrete", H.offset(P, .03), 5.9, 6.05); H.prism(S, "Concrete", H.offset(P, .04), 8.6, 8.75); H.prism(R, "Concrete", H.offset(P, .06), 11.35, 11.5)
    S1.posts(S, H.offset(P, .006), 6.048, 8.602); S1.posts(S, H.offset(P, .006), 8.748, 11.352); step(r[0], .33, 1.37, 3.377, 3.29, .30, 1); stubs(R, 11.5, (31.62, 39.62), (34.68, 39.62), (34.68, 42.78)); H.tank(D, 32.6, 41.9, 11.5); H.meter(D, r[0], 1.45, 4.6, 5.9); H.pipe(D, r[0], 3.28, 3.15, 11.349)
    S1.washing_line(D, (32.0, 39.75), (34.4, 39.75), 12.5, 4); [S1.pole(D, x, 39.75, 11.5, 12.6, .022) for x in (32.0, 34.4)]; return out


def house_f23():
    """One block, two homes: rose with a balcony and an attic sheet roof, lime with shutters and a door awning."""
    S, Wa, O, R, D = out = parts("S1_F23"); P = HOUSES["S1_F23"]["polygon_xy"]; r = H.ring(P); f = r[0]; skins("S1_F23", Wa, O); west, east = S1.rect(34.9, 40.5, 38.05, 43.7), S1.rect(38.05, 40.5, 41.6, 43.7); rose, lime = "PlasterOld_LotRose", "PlasterOld_LotLime"
    H.prism(S, "Concrete", H.offset(P, .03), 6.1, 6.25); H.prism(R, "Concrete", H.offset(west, .06), 9.1, 9.25); H.prism(R, "Concrete", H.offset(east, .055), 8.75, 8.9); H.quad(Wa, rose, H.Frame((38.05, 40.5), (38.05, 43.7)), 0, 3.2, 8.86, 9.12); H.quad(Wa, rose, r[2], 3.55, 6.7, 8.75, 9.1); m = 3.15
    H.box(D, "PVC", f, m - .04, m + .04, .035, .115, 3.32, 9.10); [H.box(D, "Metal_Dark", f, m - .06, m + .06, 0, .125, z, z + .03, skip=("n0",)) for z in (3.9, 5.3, 7.4, 8.4)]
    H.box(S, "Concrete", f, .35, 2.85, 0, .62, 6.085, 6.243, skip=("n0",)); H.box(D, "Metal_Dark", f, .372, 2.828, .562, .602, 7.16, 7.20)      # balcony and its rail
    for s in np.arange(.42, 2.80, .115): H.box(D, "Grille", f, s - .007, s + .007, .575, .589, 6.243, 7.162, skip=("z0", "z1"))
    for s in (.40, 2.80):
        H.box(D, "Metal_Dark", f, s - .018, s + .018, 0, .562, 7.161, 7.199, skip=("n0", "n1")); [H.box(D, "Grille", f, s - .007, s + .007, n - .007, n + .007, 6.243, 7.162, skip=("z0", "z1")) for n in np.arange(.06, .56, .115)]
    S1.washing_line(D, (35.32, 39.86), (37.68, 39.86), 7.26, 1); [H.lathe(D, "Metal_Dark", x, 39.8865, [(.0005, 7.12), (.012, 7.12), (.012, 7.30), (.0005, 7.30)], 8) for x in (35.32, 37.68)]; H.meter(D, f, 2.74, 4.75, 6.084); H.meter(D, f, 4.85, 4.75, 6.1)
    A = S1.rect(35.0, 40.6, 37.95, 43.6); h = lambda x, y: 11.15 - .09 * (x - 35.0); H.sheet_roof(R, [tuple(p) for p in H.offset(A, .2)], h); S1.underlay(R, A, h); [S1.pole(D, x, y, 9.25, h(x, y) - .06, .03) for x, y in S1.rect(35.06, 40.66, 37.89, 43.54)]
    Q = S1.rect(38.13, 40.5, 41.6, 43.7); H.curb(R, lime, H.offset(Q, 0), H.offset(Q, -.12), 8.9, 9.45); H.curb(R, "Concrete_Sill", H.offset(Q, .03), H.offset(Q, -.14), 9.45, 9.5, True); H.tank(D, 40.4, 42.6, 8.9); step(f, .43, 1.47, 3.446, 3.36, .32, 2); step(f, 5.23, 6.27, 3.446, 3.36, .30, 3); return out


def house_f4():
    """Low and never painted: cement below, brick above, sheet roof."""
    S, Wa, O, R, D = out = parts("S1_F4"); P = HOUSES["S1_F4"]["polygon_xy"]; r = H.ring(P); skins("S1_F4", Wa, O); S1.shed_roof(R, Wa, P, .25, "Brick", lambda y: 6.35 + .10 * (y - 43.6), 6.2); step(r[0], .38, 1.42, 3.64, 3.55, .30, 4); H.meter(D, r[0], 1.5, 4.9, 6.2); return out


def house_f5():
    """Mustard with a brown foot."""
    S, Wa, O, R, D = out = parts("S1_F5"); P = HOUSES["S1_F5"]["polygon_xy"]; r = H.ring(P); skins("S1_F5", Wa, O); H.prism(R, "Concrete", H.offset(P, .06), 6.7, 6.85); step(r[0], .43, 1.47, 3.565, 3.46, .30, 5); H.tank(D, 49.2, 44.8, 6.85); stubs(R, 6.85, (47.02, 42.62), (50.18, 42.62)); H.meter(D, r[0], 1.5, 4.7, 6.7); H.pipe(D, r[0], 3.38, 3.4, 6.7); return out


def house_f6():
    """Turquoise, at the top of the climbing alley; seen from below."""
    S, Wa, O, R, D = out = parts("S1_F6"); P = HOUSES["S1_F6"]["polygon_xy"]; skins("S1_F6", Wa, O); H.prism(R, "Concrete", H.offset(P, .06), 8.35, 8.5); H.tank(D, 43.6, 51.6, 8.5); H.pipe(D, H.ring(P)[0], 3.38, 5.2, 8.35); return out


def house_f7():
    """Mint in one colour down to the ground, washing on the roof."""
    S, Wa, O, R, D = out = parts("S1_F7"); P = HOUSES["S1_F7"]["polygon_xy"]; r = H.ring(P); skins("S1_F7", Wa, O); H.prism(R, "Concrete", H.offset(P, .06), 5.95, 6.1); step(r[3], .63, 1.67, 3.29, 3.2, .30, 6); H.meter(D, r[3], 1.75, 4.5, 5.95)
    bend = [(46.4, 34.6), (46.52, 34.6), (46.52, 38.48), (50.2, 38.48), (50.2, 38.6), (46.4, 38.6)]; H.prism(R, "PlasterOld_LotMint", bend, 6.1, 6.5, top=False, bottom=False); H.prism(R, "Concrete_Sill", H.offset(bend, .025), 6.5, 6.55)
    S1.washing_line(D, (46.95, 35.0), (46.95, 38.2), 7.75, 0); [S1.pole(D, 46.95, y, 6.1, 7.8) for y in (35.0, 38.2)]; H.pipe(D, r[3], .12, 3.1, 5.95); return out


def house_a4():
    """Terracotta below, an unfinished brick floor in a concrete frame above."""
    S, Wa, O, R, D = out = parts("S1_A4"); P = HOUSES["S1_A4"]["polygon_xy"]; r = H.ring(P); skins("S1_A4", Wa, O); H.prism(S, "Concrete", H.offset(P, .03), 5.85, 6.0); H.prism(R, "Concrete", H.offset(P, .06), 8.35, 8.5); S1.posts(S, H.offset(P, .006), 5.998, 8.352)
    for f in r: H.box(S, "Concrete", f, f.L / 2 - .1, f.L / 2 + .1, -.2, .006, 5.998, 8.352, skip=("z0", "z1"))
    step(r[2], .63, 1.67, 3.29, 3.2, .32, 7); H.pipe(D, r[2], 3.95, 3.1, 8.35); H.meter(D, r[2], 1.75, 4.6, 5.85); H.tank(D, 44.9, 28.3, 8.5); stubs(R, 8.5, (42.02, 31.38), (45.78, 31.38), (42.02, 27.17)); return out


def house_n2():
    """Low, white with a turquoise foot, sheet roof."""
    S, Wa, O, R, D = out = parts("S1_N2"); P = HOUSES["S1_N2"]["polygon_xy"]; r = H.ring(P); skins("S1_N2", Wa, O); S1.shed_roof(R, Wa, P, .16, "PlasterOld_White", lambda y: 5.42 + .10 * (28.45 - y), 5.3); step(r[2], .38, 1.42, 3.29, 3.2, .30, 8); H.meter(D, r[2], 1.45, 4.35, 5.3); return out


def house_g1():
    """Pink with two floors, far away in the east."""
    S, Wa, O, R, D = out = parts("S1_G1"); P = HOUSES["S1_G1"]["polygon_xy"]; skins("S1_G1", Wa, O); H.prism(R, "Concrete", H.offset(P, .06), 8.95, 9.1); H.tank(D, 56.8, 42.6, 9.1); stubs(R, 9.1, (54.82, 39.82), (54.82, 44.18)); H.pipe(D, H.ring(P)[3], 4.55, 3.2, 8.95); return out


def house_g2():
    """Low brick house in the east. The ground in front of its door lies 3.00 to 3.09 high, so it needs a real step."""
    S, Wa, O, R, D = out = parts("S1_G2"); P = HOUSES["S1_G2"]["polygon_xy"]; r = H.ring(P); skins("S1_G2", Wa, O); S1.shed_roof(R, Wa, P, .2, "Brick", lambda x: 6.15 + .07 * (x - 54.6), 6.0, along="x"); step(r[3], .5, 1.6, 3.22, 3.02, .34, 9); return out


BUILD = dict(S1_F1=house_f1, S1_F23=house_f23, S1_F4=house_f4, S1_F5=house_f5, S1_F6=house_f6, S1_F7=house_f7, S1_A4=house_a4, S1_N2=house_n2, S1_G1=house_g1, S1_G2=house_g2)


def wires():
    P = H.Part("S1_Lot_Wires")
    for p, q, s in (((34.8, 28.86, 9.2), (34.7, 39.36, 8.4), .45), ((36.7, 28.86, 8.9), (41.76, 31.5, 8.2), .3), ((41.9, 31.64, 8.1), (46.36, 36.6, 5.9), .35), ((31.5, 39.36, 8.3), (30.8, 36.96, 6.5), .12), ((38.1, 40.45, 8.8), (43.3, 43.56, 6.1), .3)): H.cable(P, p, q, s)
    return P


# ================================================================================================ closures, joint, advertisement, paint edges
def lot_gate():
    """S1_Closure_h: posts of rusty square tube, a beam with short bars above, a leaf of thin sheet with bars whose blue has washed out, hinges, a bolt and a lock. It never opens."""
    P = H.Part("S1_LotGate"); f = H.Frame((41.8, 28.32), (40.6, 28.32)); T = f.L; r = "Gate_LotRust"; b = "Gate_LotBlue"; bar = lambda m, s0, s1, n0, n1, z0, z1, **k: H.box(P, m, f, s0, s1, n0, n1, z0, z1, **k)
    for s in (0, T - .05): bar(r, s, s + .05, -.025, .025, 2.9, 5.40, skip=("z0",))
    for z in (5.05, 5.36): bar(r, .05, T - .05, -.022, .022, z, z + .036, skip=("s0", "s1"))
    for s in np.linspace(.14, T - .14, 9): bar(r, s - .008, s + .008, -.008, .008, 5.086, 5.36, skip=("z0", "z1"))
    for z in (3.27, 4.05, 4.98): bar(b, .10, T - .10, -.017, .017, z, z + .038, skip=("s0", "s1"))
    for s in (.08, T - .118): bar(b, s, s + .038, -.020, .020, 3.262, 5.026)
    for i in range(1, 11): s = .118 + (T - .236) * i / 11; bar(b, s - .009, s + .009, -.009, .009, 4.088, 4.98, skip=("z0", "z1"))
    N = 14; S_, Z_ = np.linspace(.118, T - .118, N + 1), np.linspace(3.308, 4.05, 9); dent = lambda s, z: .0012 * (float(W.noise(np.array(s), np.array(z), .30, 2501)) - .5) * 2 * math.sin(math.pi * (s - .118) / (T - .236)) - .003 * math.exp(-(((s - .42) / .10) ** 2 + ((z - 3.62) / .09) ** 2))
    for n0, back in ((.003, False), (-.003, True)):               # one sheet, both sides; the points are shared, so that the dents are shaded smoothly
        base = len(P.v); P.v += [tuple(f.at(s, n0 + dent(s, z), z)) for z in Z_ for s in S_]
        for j in range(8):
            for i in range(N): q = (base + j * (N + 1) + i, base + j * (N + 1) + i + 1, base + (j + 1) * (N + 1) + i + 1, base + (j + 1) * (N + 1) + i); P.f.append(q[::-1] if back else q); P.m.append(b); P.smooth.append(True)
    for z in (3.45, 4.60): H.tube(P, r, [f.at(.065, 0, z), f.at(.065, 0, z + .09)], .012, 8)
    s = T - .165; bar(r, s, s + .125, .0175, .0215, 4.13, 4.21); H.tube(P, r, [f.at(s - .10, .030, 4.17), f.at(T - .02, .030, 4.17)], .008, 8); H.tube(P, r, [f.at(s - .03, .030, 4.17), f.at(s - .03, .075, 4.155)], .007, 8); bar("Gate_LotLock", s + .03, s + .085, .042, .066, 4.05, 4.115)
    H.tube(P, "Gate_LotLock", [f.at(s + .0575 + .019 * math.cos(a), .052, 4.113 + .042 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], .0042, 6); return P


FRETES = H.Frame((36.78, 28.80), (32.02, 28.80))                  # north wall of BLD_Residential_004, plane of the bricks
FR = dict(front=.039, step=.0335, z0=2.95, x0=.40, x1=4.42, y0=3.64, y1=4.84, px=.003)      # the painted field: metres along the wall and height


def fretes_top(s):
    return 4.96 + .17 * (W.fbm(s * 0 + 2, s, .95, 2601, 2) - .5) * 2 + .10 * (W.noise(s * 0 + 5, s, .30, 2605) - .5) * 2 + .05 * (W.noise(s * 0 + 8, s, .09, 2606) - .5) * 2


def fretes_coat():
    """Coat of plaster on the bricks with a broken upper edge."""
    P = H.Part("S1_Fretes_Coat"); U, Z = np.arange(0, FRETES.L + .004, .010), np.concatenate([[FR["z0"]], np.arange(4.35, 5.206, .010)]); U[-1] = min(U[-1], FRETES.L); u, z = np.meshgrid(U, Z); top = np.minimum(fretes_top(u), 5.165); g = top - z + .022 * (W.noise(u, z, .045, 2611) - .5) * 2 + .010 * (W.noise(u, z, .019, 2612) - .5) * 2; g = np.where(z < 4.4, .3, g)
    rim = .010 + .045 * W.smooth(.45, .78, W.noise(u + 3, z, .12, 2613)); S1.ragged_layer(P, FRETES, U, Z, g, rim, "PlasterOld_White", "Render_Grey", FR["front"], FR["step"], straight=("s0", "s1", "z0")); return P


def fretes_paint():
    """The old painted words on that coat, as one picture with holes where the brush paint has worn off. Returns the part, its texture corners and the file size."""
    q = FR; nx, ny = int(round((q["x1"] - q["x0"]) / q["px"])), int(round((q["y1"] - q["y0"]) / q["px"])); u, z = np.meshgrid(q["x0"] + (np.arange(nx) + .5) * q["px"], q["y0"] + (np.arange(ny) + .5) * q["px"]); ink = {k: np.zeros(u.shape, "f4") for k in ("blue", "red")}
    for i, t in enumerate(t for t in LAYOUT["letters"] if t["on"].startswith("BLD_Residential_004")):
        letters, w = L.line(t["text"], "tall", t["cap_height_m"], .15, 70 + i); ink[t["colour"]] = np.maximum(ink[t["colour"]], L.paint(u - t["s"], z - t["z"], letters, "tall", t["cap_height_m"], 80 + 5 * i, q["px"] * 1.3))
    wave = lambda k: .006 * (W.noise(u, z * 0 + k, .5, 2621) - .5) * 2
    for k, z0 in enumerate((4.72, 3.72)): ink["blue"] = np.maximum(ink["blue"], np.clip((.019 - np.abs(z - z0 - .02 - wave(k))) / q["px"] + .5, 0, 1) * np.clip(np.minimum(u - .45, 4.30 - u) / q["px"], 0, 1))
    flat = H.Frame((36.78, 28.80 + q["front"]), (32.02, 28.80 + q["front"])); W.png(TEX / "T_S1_Lot_Fretes.png", L.brush(ink, LAYOUT["letter_colours_linear_rgb"], u, z, 2630, (fretes_top(u) - z > .07) & L.sound(flat, PEEL["PlasterOld_White"], S1.break_maps(BREAK), u, z, np.maximum(ink["blue"], ink["red"]) > 0), .40)); P = H.Part("S1_Fretes_Paint"); P.face("Lot_Fretes", [FRETES.at(s, q["front"] + .004, h) for s, h in ((q["x0"], q["y0"]), (q["x1"], q["y0"]), (q["x1"], q["y1"]), (q["x0"], q["y1"]))]); return P, [(0, 0), (1, 0), (1, 1), (0, 1)]


def paint_edges():
    """The front paint of CL08_D02 and CL08_D04 wraps around the corner and breaks off unevenly. The straight 15 cm end of the old front wall gets the material of the wall beside it, in the test scene only."""
    a, b = H.Part("CL08_D02_PaintEdge"), H.Part("CL08_D04_PaintEdge"); eps = .0006
    S1.wrapped_edge(a, (24.357, 48.423), (.9519, -.3075), (-.307, -.952), 4.482, 7.276, [(4.48, .05), (4.75, .02), (5.0, .06), (5.25, .06), (5.45, .15), (5.65, .05), (5.85, -.03), (6.05, .02), (6.25, .13), (6.45, .28), (6.75, .35), (7.0, .25), (7.28, .42)], 2701, "PlasterInc_Sage", "Render_Grey")
    S1.wrapped_edge(b, (24.884, 45.179), (.9180, .3966), (-.397, .918), 3.772, 6.565, [(3.77, .02), (4.1, .10), (4.4, .22), (4.7, .09), (5.0, -.04), (5.3, .06), (5.6, .20), (5.9, .30), (6.2, .18), (6.57, .33)], 2721, "PlasterOld_White", "Render_Grey")
    S1.wrapped_edge(b, (27.505, 39.122), (.9180, .3966), (.397, -.918), 3.772, 6.565, [(3.77, .03), (4.05, .05), (4.35, .19), (4.65, .27), (4.95, .12), (5.2, -.02), (5.5, .08), (5.8, .15), (6.1, .34), (6.35, .22), (6.57, .30)], 2741, "PlasterOld_White", "Render_Grey"); return a, b


def joint_n2():
    """The 15 cm between S1_N2 and BLD_Residential_004, walled up with cement a hand's breadth behind both fronts. The grey joint of the mockup is hidden, its collider stays."""
    P = H.Part("S1_N2_Joint"); H.box(P, "Render_Splash", H.Frame((36.98, 28.34), (36.76, 28.34)), 0, .22, -.10, 0, 2.7, 5.46, skip=("s0", "s1", "z0", "n0")); return P


# ================================================================================================ cracks
def cracks(built):
    v, f, m = [], [], []
    for q in built:
        k = len(v); v += q.v; f += [tuple(i + k for i in g) for g in q.f]; m += q.m
    tree = BVHTree.FromPolygons(v, f); maps = S1.break_maps(BREAK); out, count = [], {}
    for n, (hid, walls) in enumerate(CRACKED.items()):
        P, uv = H.Part(hid + "_Cracks"), []; k = 0
        for w in HOUSES[hid]["walls"]:
            f = H.Frame(w["wall_from"], w["wall_to"]); side = next(i for i, r in enumerate(H.ring(HOUSES[hid]["polygon_xy"])) if np.allclose(r.p, f.p)); look = [b for b in w["bands"] if b["look"] in PEEL]
            if side in walls and look:
                s0, s1 = w["s_range"]; lo = max(look[0]["z0"], 3.45 if hid != "S1_F6" else 5.6); g = f if s0 < .01 and abs(s1 - f.L) < .01 else H.Frame(f.at(s0, 0, 0)[:2], f.at(s1, 0, 0)[:2])
                for a in ([look] if all(abs(p["z1"] - q["z0"]) < .001 for p, q in zip(look, look[1:])) else [look[:-1], look[-1:]]): count[f"{hid} wall {k}"] = W.wall_cracks(P, uv, W.Wall(g, PEEL[a[-1]["look"]], maps), max(lo, a[0]["z0"]), a[-1]["z1"] - .05, tree, m, 2800 + 20 * n + k, ("Plaster", "Dado", "Render_Splash")); k += 1
        out.append((P, uv))
    return out, count


# ================================================================================================ goal and ball
PROP = 1024                                                       # T_S1_Lot_Props: lower half fired clay, 1 mm a pixel; upper half the ball, unrolled


def props_map():
    n = W.noise; x, y = np.meshgrid(np.arange(PROP) * .001, np.arange(PROP // 2) * .001); c3 = lambda *a: np.array(a, "f4"); mix = lambda a, c, m: a * (1 - m[..., None]) + c * m[..., None]; f = lambda c, k, o=5: W.fbm(x, y, c, k, o)
    clay = c3(.50, .185, .095) * (.62 + .70 * f(.06, 3001) + .22 * (n(x, y, .003, 3002) - .5))[..., None]; clay = mix(clay, c3(.155, .070, .050), .7 * W.smooth(.58, .72, f(.09, 3003))); clay = mix(clay, c3(.60, .33, .20), .5 * W.smooth(.60, .72, f(.045, 3004))); lime = W.smooth(.60, .655, f(.075, 3005, 6)); clay = mix(clay, c3(.50, .47, .41) * (.75 + .5 * f(.012, 3006, 3))[..., None], .88 * lime); pit = W.smooth(.80, .88, n(x, y, .0065, 3007)); clay = mix(clay, c3(.09, .045, .03), .75 * pit); clay = mix(clay, c3(.33, .215, .125), .45 * W.smooth(.45, .7, f(.05, 3008)))
    hc = .0014 * lime + .0010 * (f(.010, 3009, 4) - .5) - .0016 * pit + .0005 * (n(x, y, .003, 3002) - .5)
    # the ball: 12 dark and 20 pale fields of an old leather football, scuffed, dusty, the dark paint half gone
    v, u = np.meshgrid((np.arange(PROP // 2) + .5) / (PROP // 2) * math.pi, (np.arange(PROP) + .5) / PROP * 2 * math.pi, indexing="ij"); d = np.stack([np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), -np.cos(v)], -1); g = (1 + 5 ** .5) / 2
    ico = np.array([(0, a, b * g) for a in (1, -1) for b in (1, -1)] + [(a, b * g, 0) for a in (1, -1) for b in (1, -1)] + [(b * g, 0, a) for a in (1, -1) for b in (1, -1)], float); ico /= np.linalg.norm(ico[0]); q = math.cos(.5); ico = ico @ np.array([[q, -math.sin(.5), 0], [math.sin(.5), q, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, .92, -.392], [0, .392, .92]])
    tri = [ico[i] + ico[j] + ico[k] for i in range(12) for j in range(i) for k in range(j) if min(ico[i] @ ico[j], ico[j] @ ico[k], ico[i] @ ico[k]) > .4]; tri = np.array(tri) / np.linalg.norm(tri[0]); a = np.concatenate([(d @ ico.T) * 1.0 - .9393 * 0 - .0, (d @ tri.T)], -1); ang = np.arccos(np.clip(a, -1, 1)); ang[..., :12] += .0584; near = np.sort(ang, -1); dark = ang[..., :12].min(-1) <= ang[..., 12:].min(-1); seam = near[..., 1] - near[..., 0]
    w = lambda c, k, o=5: sum(.55 ** i * W.value3(d[..., 0] / c * 2 ** i + k, d[..., 1] / c * 2 ** i, d[..., 2] / c * 2 ** i) for i in range(o)) / sum(.55 ** i for i in range(o)); s1, s2, s3 = w(.45, 3), w(.12, 17), w(.9, 29); pale, ink = c3(.50, .455, .375), c3(.060, .058, .062); col = np.where(dark[..., None], ink, pale) * (.70 + .60 * s1)[..., None].astype("f4")
    col = mix(col, c3(.41, .36, .285), (.80 * W.smooth(.52, .62, s2) * dark).astype("f4")); col = mix(col, c3(.27, .185, .115), (.72 * W.smooth(.44, .68, s3 * .6 + s1 * .4)).astype("f4")); col = mix(col, c3(.16, .115, .080), (.6 * W.smooth(.62, .74, s2) * ~dark).astype("f4")); col = mix(col, c3(.045, .035, .028), (.80 * (1 - W.smooth(.010, .030, seam))).astype("f4"))
    hb = -.0011 * (1 - W.smooth(.0, .055, seam)) + .00035 * s2; rgb = np.concatenate([clay, col]).astype("f4"); gy, gx = np.gradient(hc, .001); gv, gu = np.gradient(hb, .11 * math.pi / (PROP // 2)); gu = gu / np.maximum(np.sin(v), .1)
    m = np.concatenate([np.stack([-gx, -gy, np.ones_like(gx)], -1), np.stack([-gu, -gv, np.ones_like(gu)], -1)]); m /= np.linalg.norm(m, axis=-1, keepdims=True); W.png(TEX / "T_S1_Lot_Props_Base.png", W.u8(W.srgb(rgb * np.array((1.12, 1.18, 1.22), "f4")))); W.png(TEX / "T_S1_Lot_Props_Normal.png", W.u8(m * .5 + .5) // 2 * 2)


def goal(Z):
    """Two piles of five old bricks and the ball. Vertices around the pivot, the object stands at its place. Returns (part, uv, place)."""
    r = np.random.default_rng(12); out = []; size = LAYOUT["goal"]["brick_m"]
    for tag, (x, y), an in zip("AB", LAYOUT["goal"]["piles_xy"], (.3, -.25)):
        P, uv = H.Part(f"S1_Goal_Pile_{tag}"), []; z = float(Z(x, y)); spots = [(float(r.normal(0, .010)), float(r.normal(0, .010)), i * .0665 - .004, an + float(r.normal(0, .16)), 0.0) for i in range(4)] + [(.185, .165 if tag == "B" else -.175, float(Z(x + .185, y + (.165 if tag == "B" else -.175))) - z - .006, 1.1, .0)]
        for j, (dx, dy, dz, a, tip) in enumerate(spots):
            v, faces = S1.soft_box(size, .0055, seed=31 * j + (7 if tag == "B" else 0), wob=.0013, chips=.045, div=(9, 5, 3)); c, s = math.cos(a), math.sin(a); base = len(P.v); q = v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + (dx, dy, dz + size[2] / 2); P.v += [tuple(p) for p in q]; o = r.random((3, 2)) * (.70, .36)
            for g, (axis, side) in faces:
                P.f.append(tuple(base + i for i in g)); P.m.append("Lot_Props"); P.smooth.append(True); k = [i for i in range(3) if i != axis]; uv += [(o[axis, 0] + .12 + v[i][k[0]] / 1.024, (o[axis, 1] + .06 + v[i][k[1]] / 1.024 * 1.0)) for i in g]
        out.append((P, uv, (x, y, z)))
    P, uv = H.Part("S1_Goal_Ball"), []; R = LAYOUT["goal"]["ball"]["radius_m"]; bx, by = LAYOUT["goal"]["ball"]["place"]; nu, nv = 40, 24; ring = [[(R * math.sin(math.pi * j / nv) * math.cos(2 * math.pi * i / nu), R * math.sin(math.pi * j / nv) * math.sin(2 * math.pi * i / nu), -R * math.cos(math.pi * j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]; idx = lambda j, i: 0 if j == 0 else 1 + (j - 1) * nu + i % nu if j < nv else 1 + (nv - 1) * nu
    P.v = [ring[0][0]] + [ring[j][i] for j in range(1, nv) for i in range(nu)] + [ring[nv][0]]
    for j in range(nv):
        for i in range(nu):
            c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]; c = [q for k, q in enumerate(c) if not (j == 0 and k == 1) and not (j == nv - 1 and k == 2)]; P.f.append(tuple(idx(*q) for q in c)); P.m.append("Lot_Props"); P.smooth.append(True); uv += [((q[1] + (.5 if q[0] in (0, nv) else 0)) / nu, .5 + q[0] / nv / 2) for q in c]
    out.append((P, uv, (bx, by, float(Z(bx, by)) + R - .002))); return out


# ================================================================================================ ground
MARGIN = .05                                                      # the pictures reach 8 pixels past the pieces
FRAME = {k: (a - MARGIN, b - MARGIN, c + MARGIN, d + MARGIN) for k, (a, b, c, d) in G.PIECES.items()}
DEEP = [.10] * len(G.WALLS)


def paint_ground():
    """The five pieces at 6.7 mm a pixel. Returns {name: (Field, relief)} and what the report needs."""
    W.PX = G.PX

    def one(name):
        a, b, c, d = G.PIECES[name]; F = W.Field(a - .8, b - .8, c + .8, d + .8); M = G.paint(F); W.fade_out(F, M, np.full(F.x.shape, 9.0, "f4")); cut = F.cut(*FRAME[name]); hid = np.zeros(F.x[cut].shape, bool); x, y = F.x[cut], F.y[cut]
        for P in G.WALLS: hid |= W.edge_distance(x, y, P) < -.12
        hid |= ~np.logical_or.reduce([(x > p - .06) & (x < r + .06) & (y > q - .06) & (y < s + .06) for p, q, r, s in G.RECTS]); fine = M["fine"] - W.blur(W.blur(M["h"], W.px(8)), W.px(8)); W.write_maps(dict(col=M["col"][cut], gloss=M["gloss"][cut], fine=fine[cut], h=np.zeros(hid.shape, "f4")), hid, TEX / f"T_S1_Lot_{name}_BaseSmooth.png", TEX / f"T_S1_Lot_{name}_Normal.png")
        inner = F.cut(a, b, c, d); bare = float((M["mask"][inner] > 0).sum()) * W.PX ** 2; return name, F, M["h"], bare, int(np.round(M["gloss"][cut][~hid].max() * 255)), [hid.shape[1], hid.shape[0]]
    with ThreadPoolExecutor(2) as ex:
        got = list(ex.map(one, sorted(G.PIECES, key=lambda k: "BADCF".index(k))))
    got = sorted(got); return [(F, h) for _, F, h, *_ in got], dict(bare_earth_m2=round(sum(q[3] for q in got), 2), smoothness_max_of_255={q[0]: q[4] for q in got}, pixels={q[0]: q[5] for q in got})


def lane_trees():
    """Visible and walking surface of the finished lane."""
    before = set(bpy.data.materials)
    with bpy.data.libraries.load(str(ROOT / "blend/active/favela_scene1_lane_up_r1.blend")) as (_, to): to.meshes = ["S1_LaneUp", "S1_LaneUp_Walk"]
    trees = [BVHTree.FromPolygons([tuple(p.co) for p in m.vertices], [tuple(f.vertices) for f in m.polygons]) for m in to.meshes]
    for m in list(to.meshes): bpy.data.meshes.remove(m)
    for m in set(bpy.data.materials) - before: bpy.data.materials.remove(m)
    return trees


def height(fields):
    R = [(F, W.blur(h, W.px(4)).astype("f8")) for F, h in fields]

    def z(x, y, relief=True):
        x, y = np.asarray(x, float), np.asarray(y, float); v = G.base(x, y)
        if relief:
            r, done = np.zeros(x.shape), np.zeros(x.shape, bool)
            for F, h in R:
                m = ~done & (x > F.x0 + .1) & (x < F.x1 - .1) & (y > F.y0 + .1) & (y < F.y1 - .1); r = np.where(m, W.bilinear(h, x, y, F.x0 + W.PX / 2, F.y0 + W.PX / 2, W.PX), r); done = done | m
            v = v + r * G.weight(x, y)
        return G.low(x, y, v)
    return z


def fitted(Z, tree, reach=.6):
    """Z corrected so that it meets the finished lane exactly on both shared edges; the correction runs out over reach metres."""
    e = 2e-5; ys, xs = np.arange(G.SEAM_Y + .001, 39.44, .0025), np.arange(G.FACE - .09, G.JOINT, .0025)

    def gaps(points):
        v = np.array([(lambda h: h.z - float(Z(x, y)) if h else np.nan)(tree.ray_cast(Vector((x, y, 20)), Vector((0, 0, -1)))[0]) for x, y in points]); k = np.arange(len(v)); ok = ~np.isnan(v); return np.interp(k, k[ok], v[ok])
    a, b = gaps([(G.JOINT - e, y) for y in ys]), gaps([(x, G.SEAM_Y + e) for x in xs]); fitted.gap = (round(float(np.abs(a).max()), 4), round(float(np.abs(b).max()), 4))

    def z(x, y, relief=True):
        x, y = np.asarray(x, float), np.asarray(y, float); north = y >= G.SEAM_Y; d = np.where(north, np.abs(x - G.JOINT), np.hypot(np.maximum(x - G.JOINT, 0), G.SEAM_Y - y)); return Z(x, y, relief) + np.where(north, np.interp(y, ys, a), np.interp(x, xs, b)) * (1 - W.smooth(0, reach, d))
    return z


def between(marks, step):
    return np.unique(np.round(np.concatenate([np.linspace(a, b, max(1, round((b - a) / step)) + 1) for a, b in zip(marks, marks[1:])]), 6))


def belongs(x, y):
    cx, cy = (x[:-1, :-1] + x[1:, 1:]) / 2, (y[:-1, :-1] + y[1:, 1:]) / 2; return np.logical_or.reduce([(cx > a) & (cx < c) & (cy > b) & (cy < d) for a, b, c, d in G.RECTS]) & ~((cx < 46.5) & (cx > 46.12 + (cy - 31.5) * .125) & (cy < 34.6)) & ~((cx < G.JOINT) & (cy > G.SEAM_Y))


OPEN = [(0, 31.4, -1), (1, 36.9, 1, 30.7, 31.4), (0, 54.8, 1), (1, 44.6, 1), (1, 44.0, 1, 41.6, 43.2), (1, 35.6, -1, 50.0, 54.9), (1, 25.9, -1), (0, 40.4, -1), (0, 42.0, 1, 25.8, 28.3), (1, 29.1, -1, 30.7, 31.95)]
LANE_X, LANE_Y = np.round(np.linspace(27.6, 31.4, 56), 6), np.round(np.linspace(36.9, 39.45, 38), 6)      # the grid lines of the lane at the joint


def grid(step, edge=True):
    a = [30.75, 31.4, 31.9, 40.4, 42.0, 43.0, 46.5, 50.05, 54.8]; b = [25.9, 28.2, 29.1, 29.35, 31.4, 35.6, 36.9, 39.45, 44.0, 44.6]; X, Y = between(a, step), between(b, step)
    if edge: X, Y = np.unique(np.concatenate([X[X >= 31.39], LANE_X[LANE_X > 30.74]])), np.unique(np.concatenate([Y[(Y <= 36.9) | (Y >= 39.45)], LANE_Y]))
    return X, Y


def ground_visible(Z):
    x, y, keep = W.cells(*grid(.0985), G.WALLS, DEEP); P = W.grid_part("S1_LotGround", "Lot", x, y, Z(x, y), keep & belongs(x, y)); W.skirt(P, "Lot", OPEN)
    for i, f in enumerate(P.f):
        cx, cy = np.mean([P.v[k][:2] for k in f], 0); P.m[i] = "Lot_" + next((k for k, (a, b, c, d) in G.PIECES.items() if a <= cx <= c and b <= cy <= d), min(G.PIECES, key=lambda k: max(G.PIECES[k][0] - cx, cx - G.PIECES[k][2], 0) + max(G.PIECES[k][1] - cy, cy - G.PIECES[k][3], 0)))
    return P


def ground_uv(P):
    out = []
    for f, m in zip(P.f, P.m): a, b, c, d = FRAME[m[-1]]; out += [((P.v[i][0] - a) / (c - a), (P.v[i][1] - b) / (d - b)) for i in f]
    return out


def ground_walk(Z, seen_part, lane):
    """Walking surface: the visible height, smoothed over 0.4 m and never more than 1 cm from what is seen."""
    s = .075; xs, ys = 30.70 + s * np.arange(323), 25.875 + s * np.arange(251); wide = [.30] * len(G.WALLS); x, y = np.meshgrid(xs, ys); z = Z(x, y); free = np.ones(x.shape, bool)
    for P in G.WALLS: free &= W.edge_distance(x, y, P) > -.02
    near = np.minimum.reduce([np.where(y > G.SEAM_Y, np.abs(x - G.JOINT), W.segment_distance(x, y, (G.FACE - .1, G.SEAM_Y), (G.JOINT, G.SEAM_Y))), 54.8 - x, np.where(x < 32.3, y - 29.1, 9), np.where(x > 50, y - 35.6, 9)]); sm = W.smooth_walk(z, free, np.maximum(near, 0), s); sm = np.clip(sm, z - .010, z + .010); at = fitted(lambda a, b, relief=True: W.bilinear(sm, a, b, xs[0], ys[0], s), lane, .3)
    x, y, keep = W.cells(*grid(.080), G.WALLS, wide); P = W.grid_part("S1_LotGround_Walk", "Collider", x, y, G.low(x, y, at(x, y)), keep & belongs(x, y)); W.skirt(P, "Collider", OPEN); return P


def crumbs(Z):
    """Loose crumbs of concrete along the broken edge, and clods of earth."""
    r = np.random.default_rng(12); P = H.Part("S1_LotGround_Crumbs"); C = [np.array(p) for p in G.EARTH]; n = len(C); made = 0
    spots = []
    while len(spots) < 1500:
        i = int(r.integers(n)); p = C[i] + (C[(i + 1) % n] - C[i]) * r.random() + r.normal(0, .26, 2) if r.random() < .72 else np.array([r.uniform(33.8, 41), r.uniform(29.3, 33.9)]) if r.random() < .6 else np.array([r.uniform(47, 54.3), r.uniform(38.8, 43.5)]); spots.append(p)
    X = np.array(spots); s, q, b = G.earth_field(X[:, 0], X[:, 1]); free = np.min([W.edge_distance(X[:, 0], X[:, 1], P_) for P_ in G.WALLS], 0) > .04
    for p, e, ok in zip(X, np.maximum(q, b), free):
        size = float(r.uniform(.004, .017)) * (1 if r.random() < .94 else 1.8); clod = e > .05 and r.random() < .62; v = r.normal(0, 1, (6, 3)); v[0], v[1] = (0, 0, 1), (0, 0, -1); a = r.random() * 6.28; k = np.arange(4) * math.pi / 2 + a + r.normal(0, .25, 4); v[2:] = np.stack([np.cos(k), np.sin(k), r.normal(0, .22, 4)], 1); v *= r.uniform(.62, 1.15, (6, 1)) * size * np.array([1, 1, .72])
        if not ok or (e < -.75) or made >= 1100: continue
        o = np.array([p[0], p[1], float(Z(p[0], p[1])) + size * .30]); made += 1
        for i in range(4):
            c, d = 2 + i, 2 + (i + 1) % 4; P.face("Lot_Clod" if clod else "Lot_Crumb", [o + v[0], o + v[c], o + v[d]]); P.face("Lot_Clod" if clod else "Lot_Crumb", [o + v[1], o + v[d], o + v[c]])
    return P


# ================================================================================================ file
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; coll = bpy.data.collections.new("SCENE1_LOT_R1"); sc.collection.children.link(coll); TEX.mkdir(parents=True, exist_ok=True); full = "--no-ground" not in ARGS
    built = [p for f in BUILD.values() for p in f()]; coat, (ink, ink_uv) = fretes_coat(), fretes_paint(); edges = paint_edges(); extra = [STEPS, wires(), lot_gate(), joint_n2(), coat, *edges]
    with ThreadPoolExecutor(3) as ex:
        a, b, c = ex.submit(cracks, built + extra), ex.submit(paint_ground) if full else None, ex.submit(props_map); crack, crack_count = a.result(); fields, info = b.result() if full else ([], {}); c.result()
    if full: trees = lane_trees(); Z = fitted(height(fields), trees[0]); gap = fitted.gap; seen = ground_visible(Z); walk = ground_walk(Z, seen, trees[1]); info |= dict(joint_gap_closed_m=dict(visible=gap, walk=fitted.gap)); loose = crumbs(Z)
    else: Z = lambda x, y, relief=True: G.base(x, y)
    balls = goal(Z); every = built + extra + [ink, STEP_COL] + [p for p, _ in crack] + [p for p, *_ in balls] + ([seen, walk, loose] if full else []); mats = S1.preview(every, LOOKS | {f"Lot_{k}": (.3, .27, .23) for k in "ABCDF"} | dict(Lot_Fretes=(.1, .15, .4), Lot_Props=(.42, .15, .08), Gate_LotBlue=(.3, .4, .5), Gate_LotRust=(.25, .12, .06)))
    obs = S1.link_all(coll, built + extra + [STEP_COL], mats) + [ink.build(coll, mats, ink_uv)] + [p.build(coll, mats, uv) for p, uv in crack if p.f]
    for p, uv, at in balls: o = p.build(coll, mats, uv); o.location = at; obs.append(o)
    if full:
        g = seen.build(coll, mats, ground_uv(seen)); near = lambda x, y, z: W.slope_normal(Z, x, y) if (abs(x - G.JOINT) < 1e-5 and y > 36.89 or abs(y - G.SEAM_Y) < 1e-5 and x < G.JOINT + 1e-5) and abs(z - float(Z(x, y))) < .02 else None; info["joint_points"] = W.set_normals(g, near); obs += [g, walk.build(coll, mats), loose.build(coll, mats)]
        damp = W.damp_map(TEX / "T_S1_Lot_GroundHeightMap.png", G.OLD["top"].astype("f8"), tuple(float(v) for v in G.OLD["origin"][:2]), float(G.OLD["origin"][2]), G.WALLS, lambda x, y: np.where(np.logical_or.reduce([(x > a) & (x < c) & (y > b) & (y < d) for a, b, c, d in G.RECTS]), Z(x, y, False), np.nan))
    bpy.context.view_layer.update(); objects = S1.describe(obs); pairs = zfix.same_facing_pairs([o for o in obs if not o.name.startswith(("S1_LotGround", "S1_Goal")) and not o.name.endswith("_Walk")]); n = {k: sum(o["triangles"] for o in objects if o["name"].startswith(k + "_") and not o["name"].endswith("_Cracks")) for k in HOUSES if k != "S1_mkt"}; count = lambda *k: sum(o["triangles"] for o in objects if o["name"].startswith(k) and o["role"] == "visual")
    report = dict(task="A-SCENE1-LOT-01", frame=LAYOUT["frame"], peel=[dict(look=k, scale=v[0], cut=v[1], below=v[2], band=v[3]) for k, v in PEEL.items()], ground_height_map=damp if full else None, ground_pieces=[dict(name=k, uv_rect=[round(q, 4) for q in v]) for k, v in FRAME.items()], cut_rects=[dict(rect=list(r)) for r in G.RECTS], ground=info, cracks_made_and_wanted=crack_count, objects=objects,
                  triangles=dict(n, ten_houses=sum(n.values()), houses_closures_cracks=sum(o["triangles"] for o in objects if o["role"] == "visual") - count("S1_LotGround"), visible_ground=count("S1_LotGround"), goal=count("S1_Goal")), coplanar_pairs=[[*a, *b, round(v, 6)] for (a, b), v in sorted(pairs.items()) if "_Cracks" not in a[0] + b[0]], textures={p.name: p.stat().st_size for p in sorted(TEX.glob("T_S1_Lot_*.png"))})
    S1.export(BLEND, FBX, report, ("task", "frame", "peel", "ground_height_map", "ground_pieces", "cut_rects", "objects", "triangles")); print("LOT", json.dumps(report["triangles"]), "cracks", crack_count, "ground", info, "pairs", len(report["coplanar_pairs"]), "textures", report["textures"], sum(report["textures"].values()))
    for q in report["coplanar_pairs"][:40]: a, b = bpy.data.objects[q[0]].data, bpy.data.objects[q[2]].data; print("PAIR", q, a.materials[a.polygons[q[1]].material_index].name, [round(c, 2) for c in a.polygons[q[1]].center], b.materials[b.polygons[q[3]].material_index].name, [round(c, 2) for c in b.polygons[q[3]].center])


main()
