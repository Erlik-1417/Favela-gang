"""A-SCENE1-LANE-01: the lower part of the narrow lane of Scene 1, from the foot of the first stair to the test corner. Five new houses, cracks in the plaster of two existing ones, and the worn lane.
A-SCENE1-LANE-02: the first stair runs from wall to wall and is worn and broken (S1_Stair1, places and sizes from lane_stairs.json), and S1_D1 is painted on both floors.
A-SCENE1-LANE-03: the concrete of that stair is a map of its own (T_S1_Stair1_Base.jpg, T_S1_Stair1_Normal.png). Shapes are unchanged.

    blender -b --factory-startup --python-exit-code 1 --python src/build_scene1_lane_low_r1.py [-- --blend OUT.blend --assets OUT_DIR]

Reads    verification/A-SCENE1-LANE-01/data/lane_low_layout.json, old_ground_low.npz, old_walls_w12.npz (both from extract_ground.py), verification/A-SCENE1-CORNER-01/data/corner_layout.json,
         verification/A-SCENE1-MOCKUP-09/data/mockup_layout.json (stairs), blend/active/favela_scene1_corner_r1.blend (run the corner generator first: the ground must meet its edge), verification/A-SCENE1-LANE-02/data/lane_stairs.json, stair_edges.json (from extract_stair_edges.py and extract_joint_points.py) and T_S1_BreakNoise.png, T_S1_BreakCells.png (made by the corner generator, never changed here)
Writes   blend/active/favela_scene1_lane_low_r1.blend + .report.json, the FBX + JSON pair in Models/Scene1LaneLowR1 and T_S1_LaneLow_*.png, T_S1_Stair1_* in Textures/Scene1
Frame    Blender metres, +X east, +Y north and uphill, +Z up. Unity position = (-X, Z, -Y).
Objects  S1_<house>_Structure/_Walls/_Openings/_Roof/_Details/_Cracks, NEW_W1_Cracks, NEW_W2_Cracks, S1_LaneLow, S1_Stair1 and S1_Stair1_Grass, S1_LaneLow_Weeds, S1_LaneLow_Wires,
         and, collider only, S1_LaneLow_Walk: the smooth walking surface, and S1_Stair1_Walk: the straight steps
Numbers for roofs, slabs, pipes and cables come from verification/A-SCENE1-ROUTES-01/scripts/look_lane_low.py. Deterministic: every random number has a seed.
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
from favela_res import polyhouse as H  # noqa: E402
from favela_res import worn_lane as W  # noqa: E402
from favela_res import zfix  # noqa: E402

V = ROOT / "verification"
DATA = V / "A-SCENE1-LANE-01/data"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return Path(ARGS[ARGS.index(name) + 1]) if name in ARGS else default


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


BLEND = arg("--blend", ROOT / "blend/active/favela_scene1_lane_low_r1.blend")
ASSETS = arg("--assets", ROOT / "unity/FavelaURPTest/Assets/Favela")
FBX = ASSETS / "Models/Scene1LaneLowR1/favela_scene1_lane_low_r1.fbx"
TEX = ASSETS / "Textures/Scene1"
BREAK = ROOT / "unity/FavelaURPTest/Assets/Favela/Textures/Scene1"
LAYOUT = read(DATA / "lane_low_layout.json")
HOUSES = {h["id"]: h for h in LAYOUT["houses"]}
FIX = json.loads((ROOT / "verification/A-SCENE1-LANE-05/data/lane_fix.json").read_text(encoding="utf-8"))      # raised doors and the corrections of A-SCENE1-LANE-05
RAISE = [True]                                                    # off while the cracks are laid out, so that they stay where they are
door = lambda hid, o: H.raised(o, FIX["doors"].get(hid) if RAISE[0] else None)
GROUND = np.load(DATA / "old_ground_low.npz")
CORNER = read(V / "A-SCENE1-CORNER-01/data/corner_layout.json")
LANE = W.LowerLane(LAYOUT, CORNER, read(V / "A-SCENE1-MOCKUP-09/data/mockup_layout.json"), GROUND, read(V / "A-SCENE1-LANE-02/data/lane_stairs.json"), read(V / "A-SCENE1-LANE-02/data/stair_edges.json"))
UP = W.UpperLane(read(V / "A-SCENE1-LANE-04/data/lane_up_layout.json"), CORNER, np.load(V / "A-SCENE1-LANE-04/data/old_ground_up.npz"))      # it goes on north of y = 36.6, under the passage gate
X0, Y0, X1, Y1 = LANE.rect
XE, YS = LANE.east, LANE.south                                    # the corner lies west of XE and north of YS


# ================================================================================================ houses
def opening(o):
    """The short keys of the layout file -> the keys of polyhouse."""
    q = dict(kind=o.get("k", "win"), frame=o.get("fr", "Frame_Alu"), **{k: o[k] for k in ("s0", "s1", "z0", "z1")}); q |= {b: o[a] for a, b in (("m", "leaf"), ("gr", "grille"), ("sh", "shutters"), ("surr", "surround"), ("aw", "awning")) if a in o}; return q


def skins(hid, S, O):
    for w in HOUSES[hid]["walls"]:
        f = H.Frame(w["wall_from"], w["wall_to"]); s0, s1 = w["s_range"]; s1 = f.L if abs(s1 - f.L) < .002 else s1; ops = [door(hid, opening(o)) for o in w["openings"]]; look = lambda b: b["look"]
        if hid == "S1_D1":                                        # A-SCENE1-LANE-02: painted on both floors, the window above gets the white surround of the windows below
            look = lambda b: "PlasterOld_Coral" if b["look"] == "Brick" else b["look"]; ops = [o | dict(surround="White_Trim") for o in ops]
        H.wall(S, f, [(b["z0"], b["z1"], look(b)) for b in w["bands"]], ops, w["inset_m"], s0, s1)
        for o in ops:
            H.fit_opening(O, f, o, w["inset_m"])


def parts(hid):
    return [H.Part(f"{hid}_{s}") for s in ("Structure", "Walls", "Openings", "Roof", "Details")]


def turned(P, build):
    """Lets build work with x and y exchanged, so that the waves of a sheet run down a roof that slopes along y."""
    Q = H.Part("turned"); build(Q); k = len(P.v); P.v += [(y, x, z) for x, y, z in Q.v]; P.f += [tuple(i + k for i in f[::-1]) for f in Q.f]; P.m += Q.m; P.smooth += Q.smooth


def swap(P):
    return [(y, x) for x, y in P][::-1]


def bracket(S, x, y, zf):
    """Haunched concrete bracket under a projecting room, as on S1_C3."""
    H.extrude(S, "Concrete", H.Frame((x, y), (x, y + .16)), 0, .16, [(0, zf - .20), (.18, zf - .20), (.45, zf - .09), (.45, zf - .004), (0, zf - .004)], skip=(3, 4))


def washing_line(D, p, q, z, seed):
    """washing_line of polyhouse; both sides of a cloth split along the same diagonal, so that they never cross."""
    T = H.Part("line"); H.washing_line(T, p, q, z, seed); front = False
    for f, m, s in zip(T.f, T.m, T.smooth):
        v = [T.v[i] for i in f]
        if not m.startswith("Cloth_"):
            D.face(m, v, s); continue
        front = not front                                         # front and back come in turn, the back in reverse order
        for t in ((0, 1, 2), (0, 2, 3)) if front else ((0, 1, 3), (1, 2, 3)):
            D.face(m, [v[i] for i in t], s)


def underlay(Q, poly, height):
    """Closed board 7 cm under a sheet roof, inside the walls. Never seen: the thin sheet alone lets stripes of sun through in the shadow map."""
    t = [np.array((x, y, height(x, y) - .07)) for x, y in H.offset(poly, -.04)]; d = np.array([0, 0, .05]); Q.face("Concrete", t); Q.face("Concrete", [p - d for p in t][::-1])
    for p, q in zip(t, t[1:] + t[:1]):
        Q.face("Concrete", [p, p - d, q - d, q])


def house_a1():
    """Low old house at the foot of the first stair: faded blue, rusty sheet roof that falls to the north."""
    S, Wa, O, R, D = out = parts("S1_A1"); P = HOUSES["S1_A1"]["polygon_xy"]; r = H.ring(P); skins("S1_A1", Wa, O); t = 3.95; height = lambda y, x: t + .10 + .09 * (16.6 - y)
    turned(R, lambda Q: H.sheet_roof(Q, H.offset(swap(P), .22), height)); turned(R, lambda Q: underlay(Q, swap(P), height)); turned(Wa, lambda Q: [H.gable(Q, "PlasterOld_BlueDeep", f, t, height) for f in H.ring(swap(P))])
    H.pipe(D, r[2], .35, 1.4, 3.95); H.meter(D, r[2], 2.1, 2.35, 3.9)
    return out


def house_d0():
    """Raw brick beside the iron gate, one sheet over it. The sheet ends at the wall of S1_D1."""
    S, Wa, O, R, D = out = parts("S1_D0"); P = HOUSES["S1_D0"]["polygon_xy"]; skins("S1_D0", Wa, O); height = lambda x, y: 4.05 + .08 * (x - 11.6)
    H.sheet_roof(R, [(11.38, 13.18), (14.52, 13.18), (14.52, 16.975), (11.38, 16.975)], height); underlay(R, P, height)
    for f in H.ring(P):
        H.gable(Wa, "Brick", f, 3.95, height)
    return out


def projecting(S, R, P, x, y0, y1, zf, zt, top, brackets):
    """Slab and roof of a house whose upper room leans over the lane from wall x to the front of the room."""
    front = x + .5; H.prism(S, "Concrete", H.offset(P, .02), zf, zf + .18); H.prism(S, "Concrete", [(x + .01, y0 - .03), (front + .03, y0 - .03), (front + .03, y1 + .03), (x + .01, y1 + .03)], zf - .004, zf + .182)
    H.prism(R, "Concrete", H.offset(P, .05), zt, top); H.prism(R, "Concrete", [(x + .04, y0 - .05), (front + .05, y0 - .05), (front + .05, y1 + .05), (x + .04, y1 + .05)], zt + .002, top - .015)
    for y in brackets:
        bracket(S, x, y, zf)


def house_d1():
    """Coral on both floors with white surrounds; the room above came later and leans over the lane on concrete brackets."""
    S, Wa, O, R, D = out = parts("S1_D1"); P = HOUSES["S1_D1"]["polygon_xy"]; r = H.ring(P); skins("S1_D1", Wa, O); zf, t = 4.28, 7.05
    projecting(S, R, P, 14.5, 18.6, 22.8, zf, t, 7.20, (18.95, 20.8, 22.6)); q = H.Frame((15.0, 18.6), (15.0, 22.8))
    for a, b in ((-.006, .2), (2.151, 2.3), (4.0, 4.206)):       # concrete posts in the front of the room; the middle one stands beside the window
        H.box(S, "Concrete", q, a, b, -.2, .006, zf + .176, t, skip=("z0", "z1"))
    for x, y in ((14.3, 17.2), (14.8, 20.7), (14.3, 23.4), (12.2, 17.2)):
        H.column_stub(R, x, y, 7.185 if x > 14.6 else 7.20)
    H.meter(D, r[1], 4.25, 2.75, 4.2); H.pipe(D, r[1], 6.4, 1.7, 7.05)
    return out


def house_a2():
    """Cream house with a green foot, painted on both floors; parapet, tank and washing line on the roof."""
    S, Wa, O, R, D = out = parts("S1_A2"); P = HOUSES["S1_A2"]["polygon_xy"]; r = H.ring(P); skins("S1_A2", Wa, O); zf, t, z = 4.73, 7.75, 7.90; projecting(S, R, P, 14.2, 26.2, 29.8, zf, t, z, (26.4, 29.55))
    x0, y0, x1, y1 = 9.4, 25.4, 14.2, 30.4; w = .12; f = H.Frame((x0, y0), (x1, y0)); n = lambda y: y0 - y                       # frame along x, n points south
    for a, b, c, d, h in ((x0, x1, y0, y0 + w, .65), (x0, x0 + w, y0 + w, y1, .65), (x1 - w, x1, y0 + w, y1, .65), (x0 + w, x1 - w, y1 - w, y1, .35)):      # lower on the north side, under the roof edge of S1_E1
        H.box(R, "PlasterOld_White", f, a - x0, b - x0, n(d), n(c), z, z + h, skip=("z0", "z1"))
    o, i = .03, w + .02                                          # coping, butted: south runs through, then the two sides, north lower between them
    for a, b, c, d, h in ((x0 - o, x1 + o, y0 - o, y0 + i, .65), (x0 - o, x0 + i, y0 + i, y1 + o, .65), (x1 - i, x1 + o, y0 + i, y1 + o, .65), (x0 + i, x1 - i, y1 - i, y1 + o, .35)):
        H.box(R, "Concrete_Sill", f, a - x0, b - x0, n(d), n(c), z + h, z + h + .05)
    H.meter(D, r[1], 2.35, 3.1, 4.7); H.pipe(D, r[1], .15, 2.0, 7.75); H.tank(D, 11, 29, z); washing_line(D, (13.9, 25.9), (13.9, 30.0), 9.7, 2)
    for y in (25.9, 30.0):
        H.lathe(D, "Metal_Dark", 13.9, y, [(.025, z), (.025, 9.75), (.025, 9.75), (.001, 9.75)], 8)
    return out


def house_c4():
    """Narrow end of the block beside the passage gate: faded pink over a grey cement foot, unfinished roof."""
    S, Wa, O, R, D = out = parts("S1_C4"); P = HOUSES["S1_C4"]["polygon_xy"]; r = H.ring(P); skins("S1_C4", Wa, O)
    H.prism(S, "Concrete", H.offset(P, .03), 5.30, 5.45); H.prism(R, "Concrete", H.offset(P, .06), 8.25, 8.40); H.pipe(D, r[4], 1.95, 2.6, 8.25); H.tank(D, 19.9, 33.2, 8.40)
    for x, y in ((16.95, 31.35), (16.95, 33.2), (19.4, 36.5), (20.9, 36.6)):
        H.column_stub(R, x, y, 8.40)
    return out


def wires():
    P = H.Part("S1_LaneLow_Wires")
    for p, q, s in (((16.9, 19.4, 6.9), (14.98, 18.8, 6.9), .12), ((16.88, 23.0, 7.2), (14.98, 22.5, 6.8), .15), ((14.98, 22.6, 6.9), (14.68, 26.4, 7.4), .2), ((14.68, 29.6, 7.5), (16.72, 32.9, 7.9), .25), ((16.8, 30.6, 7.9), (14.68, 28.0, 7.4), .2)):
        H.cable(P, p, q, s)
    return P


# ================================================================================================ cracks in the plaster
# peel scale, threshold, threshold in the band, top of the band: the values of the materials in S1LaneLow.cs, found with fit_peel.py. Then the walls: from, to, lowest and highest plaster
NONE = -1000.0
PLASTER = {
    "S1_A1": ((1.02, .742, .665, 2.25), [((20.2, 16.4), (15.9, 16.4), 1.40, 3.95), ((15.9, 16.4), (15.9, 12.6), 1.30, 3.95)]),
    "S1_D1": ((1.21, .670, .755, 2.15), [((14.5, 17.0), (14.5, 23.6), 1.45, 4.28), ((14.5, 23.6), (12.8, 23.6), 1.85, 4.28),
                                                 ((15.0, 18.6), (15.0, 22.8), 4.48, 7.03), ((11.9, 17.0), (14.5, 17.0), 4.48, 7.03), ((14.45, 18.6), (15.0, 18.6), 4.48, 7.03), ((14.5, 17.0), (14.5, 18.6), 4.48, 7.03)]),      # upper floor
    "S1_A2": ((1.90, .690, .735, 2.85), [((14.2, 25.4), (14.2, 30.4), 2.0, 7.75), ((14.7, 26.2), (14.7, 29.8), 4.91, 7.75), ((12.9, 25.4), (14.2, 25.4), 1.9, 7.75)]),
    "S1_C4": ((1.50, .631, .631, NONE), [((16.7, 33.3), (16.7, 31.1), 3.25, 8.25), ((19.5, 36.92), (16.7, 33.3), 3.25, 8.25)]),
    "NEW_W1": ((1.58, .613, .613, NONE), [((16.9, 25.0), (16.9, 19.0), 2.0, 4.8)]),
    "NEW_W2": ((1.06, .735, .735, NONE), [((16.8, 31.0), (16.8, 25.0), 2.5, 5.3)]),
    "NEW_W2 upper": ((1.29, .690, .690, NONE), [((16.8, 31.0), (16.8, 25.0), 5.45, 9.4)]),
}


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
    old = np.load(DATA / "old_walls_w12.npz"); k = len(v); t = old["tris"].astype(float); v += [tuple(p) for p in t.reshape(-1, 3).tolist()]; f += [(k + 3 * i, k + 3 * i + 1, k + 3 * i + 2) for i in range(len(t))]; m += [str(old["names"][i]) for i in old["mat"]]
    tree = BVHTree.FromPolygons(v, f); maps = break_maps(); out, count = {}, {}
    for n, (house, (peel, walls)) in enumerate(PLASTER.items()):
        P, uv = out.setdefault(house.split()[0], (H.Part(house.split()[0] + "_Cracks"), []))
        for k, (a, b, lo, hi) in enumerate(walls):
            count[f"{house} wall {k}"] = W.wall_cracks(P, uv, W.Wall(H.Frame(a, b), peel, maps), lo, hi, tree, m, 900 + 10 * n + k)
    return list(out.values()), count


# ================================================================================================ lane
STAIR = LANE.stair1
FOOTPRINT = LANE.stair1.footprint() + LANE.stair2.footprint()    # both stairs stand on this lane; the ground ends 1 cm inside them
BESIDE = (30.30, 32.40)                                           # A-SCENE1-LOT-01: between these y the lane goes on past the border of its image to the wall of S1_E1, 0.4 m at most; the image runs back there like in a mirror
WEST = X0 - np.arange(1, 13) * .05
uv_at = lambda x, y: ((X0 + abs(x - X0) - X0) / (X1 - X0), (y - Y0) / (Y1 - Y0))


def paint():
    F = W.Field(X0, Y0, X1, Y1); M = W.paint(F, LANE.recipe); M["ground"] = M["h"].copy(); LANE.join_north(F, M, UP); x, y = F.x, F.y; W.fade_out(F, M, LANE.dusty_edge(x, y), True); hidden = M["walls"].copy()
    for P in LANE.walls:                                          # nothing to see deep under the houses
        hidden &= ~(W.inside(x, y, P) & (W.edge_distance(x, y, P) > -.12))
    for P in FOOTPRINT:                                           # and under the stairs
        hidden |= W.edge_distance(x, y, P) < -.12
    return F, M, hidden


def corner_ground():
    """Visible and walking surface of the finished corner: search trees, and the points of the visible one on the two shared edges."""
    before = set(bpy.data.materials)
    with bpy.data.libraries.load(str(ROOT / "blend/active/favela_scene1_corner_r1.blend")) as (_, to):
        to.meshes = ["S1_Lane", "S1_Lane_Walk"]
    v = [np.array([p.co for p in m.vertices], float) for m in to.meshes]; trees = [BVHTree.FromPolygons(p.tolist(), [tuple(f.vertices) for f in m.polygons]) for p, m in zip(v, to.meshes)]
    for m in list(to.meshes):
        bpy.data.meshes.remove(m)
    for m in set(bpy.data.materials) - before:                    # they came with the meshes and would take the names of ours
        bpy.data.materials.remove(m)
    e = LANE.stair1.edges["joint"]; return trees, np.array(e["x"]), np.array(e["y_on_x_edge"])      # the border points of A-SCENE1-LANE-01: the second stair now covers a part of these edges, and the grid lines must stay


def lines(ex, ey):
    """Grid lines of the visible lane. On the shared edges they run through the border points of the corner (ex, ey), so that both grounds share them."""
    def thin(v, fixed):                                           # points less than 3 mm apart are one line; the fixed ones win
        out = sorted(fixed)
        for q in sorted(set(np.round(v, 5))):
            if min(abs(q - o) for o in out) > .003:
                out.append(q)
        return np.array(sorted(out))
    return np.concatenate([WEST[::-1], thin(ex, [X0, *np.linspace(XE, X1, 69)])]), thin(np.concatenate([np.linspace(YS, Y1, 71)[40:], ey]), list(np.linspace(Y0, YS, 284)) + [Y1])


def mine(x, y):
    """Squares that belong to this lane, not to the corner."""
    cx, cy = (x[:-1, :-1] + x[1:, 1:]) / 2, (y[:-1, :-1] + y[1:, 1:]) / 2; return ~((cx < XE) & (cy > YS)) & ((cx > X0) | (cy > BESIDE[0]) & (cy < BESIDE[1]))


OPEN = [(0, X0, -1, -99, BESIDE[0]), (0, X0, -1, BESIDE[1], 99), (0, X1, 1), (1, Y0, -1), (1, Y1, 1)]


def lane_visible(Z, edge):
    x, y, keep = W.cells(*lines(*edge), LANE.walls, [.10] * 5 + [.16] * 2 + [.10] * 2); P = W.grid_part("S1_LaneLow", "LaneLow", x, y, Z(x, y), keep & mine(x, y)); W.skirt(P, "LaneLow", OPEN); return W.cut_part(P, FOOTPRINT)


def bilinear_of(A, x, y):
    return W.bilinear(A, x, y, X0, Y0, .05)


def lane_walk(Z, lane, corner):
    """Walking surface: the visible height, smoothed over 0.4 m and never more than 1 cm from what is seen."""
    s = .05; xs, ys = X0 + s * np.arange(int(round((X1 - X0) / s)) + 1), Y0 + s * np.arange(int(round((Y1 - Y0) / s)) + 1); x, y, keep = W.cells(xs, ys, LANE.walls, [.30] * len(LANE.walls)); z = Z(x, y); free = np.ones(x.shape, bool)
    for P in LANE.walls:
        free &= W.edge_distance(x, y, P) > -.02
    sm = W.smooth_walk(z, free, np.minimum.reduce([X1 - x, y - Y0, Y1 - y, LANE.joint(x, y)])); T = BVHTree.FromPolygons(lane.v, lane.f); e = 1e-4
    seen = np.array([(lambda h: h.z if h else math.nan)(T.ray_cast(Vector((min(max(a, X0 + e), X1 - e), min(max(b, Y0 + e), Y1 - e), 20)), Vector((0, 0, -1)))[0]) for a, b in zip(x.ravel(), y.ravel())]).reshape(x.shape); z = np.where(np.isnan(seen), z, seen); sm = np.clip(sm, z - .010, z + .010)
    sm0 = sm      # below it is made to meet the walking surface of the corner
    x, y, keep = W.cells(np.concatenate([WEST[::-1], np.union1d(np.round(xs, 6), np.round(np.arange(X0, X0 + .45, s / 4), 6))]), ys, LANE.walls, [.30] * len(LANE.walls)); sm = LANE.fitted(lambda a, b, relief=True: bilinear_of(sm0, a, b), corner)(x, y)      # finer beside the house where the walking surface of the corner is finer, too
    P = W.grid_part("S1_LaneLow_Walk", "Collider", x, y, sm, keep & mine(x, y)); W.skirt(P, "Collider", OPEN); return W.cut_part(P, FOOTPRINT)


WEEDS = [(14.55, y) for y in (17.3, 19.5, 21.0, 21.3, 23.2, 23.5)] + [(16.86, y) for y in (19.2, 21.6, 22.6, 24.9)] + [(16.76, y) for y in (25.1, 27.4, 29.3, 30.9)] + [(14.25, y) for y in (25.5, 27.6, 28.3, 30.2)] + [(16.66, y) for y in (31.4, 32.2, 33.1)] + [(x, 16.45) for x in (16.1, 18.0, 18.9)]


# ================================================================================================ file
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; coll = bpy.data.collections.new("SCENE1_LANE_LOW_R1"); sc.collection.children.link(coll)
    houses = lambda: [p for f in (house_a1, house_d0, house_d1, house_a2, house_c4) for p in f() if p.f] + [wires()]; RAISE[0] = False; before = houses(); RAISE[0] = True; built = houses()
    with ThreadPoolExecutor(2) as ex:
        a, b = ex.submit(paint), ex.submit(cracks, before); F, M, hidden = a.result(); crack, crack_count = b.result()
    print("LANELOW pieces of cracks left out at the raised doors:", W.keep_cracks(crack, before, built))
    trees, *edge = corner_ground(); Z = LANE.fitted(LANE.height(F, M["ground"]), trees[0]); lane = lane_visible(Z, edge); walk = lane_walk(Z, lane, trees[1]); grass = W.weeds("S1_LaneLow_Weeds", Z, WEEDS); (st, st_uv, st_col), tufts, st_walk = STAIR.visible(), STAIR.tufts(), STAIR.walk()
    stair_m = STAIR.map.paint(TEX); W.write_maps(M, hidden, TEX / "T_S1_LaneLow_BaseSmooth.png", TEX / "T_S1_LaneLow_Normal.png")
    def area(x, y):                                                # the lane, and the first stair as a slope
        lane = np.where((x > X0) & (x < X1) & (y > Y0) & (y < Y1) & ~((x < XE) & (y > YS)), Z(x, y, False), np.nan); t = x - STAIR.X; on = (t > 0) & (t < STAIR.end) & (y < STAIR.NORTH) & (y > np.where(x < STAIR.CORNER, STAIR.WALL, STAIR.SOUTH)); return np.where(on, np.minimum(STAIR.z0 + STAIR.rise * (.5 + t / .32), STAIR.top(6)), lane)
    wo = GROUND["wide_origin"]; ground = W.damp_map(TEX / "T_S1_LaneLow_GroundHeightMap.png", GROUND["wide"].astype("f8"), wo[:2], float(wo[2]), LANE.walls, area)
    every = built + [c for c, _ in crack if c.f] + [lane, walk, st, tufts, st_walk, grass]; mats = {}
    for n in sorted({m for p in every for m in p.m}):              # flat preview colours; the real materials are made in Unity
        m = mats[n] = bpy.data.materials.new("S1_" + n); c = LAYOUT["looks_linear_rgb"].get(n) or CORNER["looks_linear_rgb"].get(n) or {"Brick": (.32, .12, .07), "LaneLow": (.2, .19, .17), "Stair1": (.2, .18, .15), "Crack": (.05, .045, .04), "Weed": (.12, .19, .05)}.get(n, (.3, .29, .27)); m.diffuse_color = (*c, 1)
    flat = lambda P: [uv_at(*P.v[i][:2]) for f in P.f for i in f]
    obs = [p.build(coll, mats) for p in built] + [c.build(coll, mats, u) for c, u in crack if c.f] + [lane.build(coll, mats, flat(lane)), W.build_painted(st, coll, mats, st_uv, st_col), tufts.build(coll, mats), grass.build(coll, mats), walk.build(coll, mats, flat(walk)), st_walk.build(coll, mats)]
    joint = W.set_normals(bpy.data.objects["S1_LaneLow"], LANE.joint_normal(Z)); objects = []; tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    for o in obs:
        role = "collider" if o.name.endswith("_Walk") else "visual"; o["role"] = role; o.data.validate(); v = np.array([v.co for v in o.data.vertices]); objects.append(dict(name=o.name, role=role, triangles=tri(o), materials=[m.name for m in o.data.materials], bbox_min=v.min(0).round(4).tolist(), bbox_max=v.max(0).round(4).tolist()))
    pairs = zfix.same_facing_pairs([o for o in obs if not o.name.startswith(("S1_LaneLow", "S1_Stair", "NEW_"))]); n = {k: sum(o["triangles"] for o in objects if o["name"].startswith(k + "_") and not o["name"].endswith("_Cracks")) for k in HOUSES}
    report = dict(task="A-SCENE1-LANE-05", frame=LAYOUT["frame"], ground_height_map=ground, stair_map_m=round(stair_m, 6), stair_map=STAIR.map.counts, lane_uv_rect=LANE.rect, without_rect=LAYOUT["lane"]["without_rect_xy"], beside_rect=[round(float(WEST[-1]), 4), BESIDE[0], X0, BESIDE[1]], cracks_made_and_wanted=crack_count, joint_points=joint, relief_m=[round(float(M["h"][~hidden].min()), 4), round(float(M["h"][~hidden].max()), 4)], objects=objects,
                  triangles=dict(n, five_houses=sum(n.values()), visible_lane=sum(o["triangles"] for o in objects if o["name"] in ("S1_LaneLow", "S1_LaneLow_Weeds")), first_stair=sum(o["triangles"] for o in objects if o["name"].startswith("S1_Stair1") and o["role"] == "visual"), cracks=sum(o["triangles"] for o in objects if o["name"].endswith("_Cracks"))),
                  coplanar_pairs_in_new_houses=[[*a, *b, round(v, 6)] for (a, b), v in sorted(pairs.items())], textures={p.name: p.stat().st_size for p in sorted([*TEX.glob("T_S1_LaneLow_*.png"), *TEX.glob("T_S1_Stair1_*.*g")])})
    BLEND.parent.mkdir(parents=True, exist_ok=True); FBX.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str(FBX), use_selection=False, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0, axis_forward="-Z", axis_up="Y", use_space_transform=True, bake_space_transform=True, mesh_smooth_type="FACE", use_mesh_modifiers=True, use_custom_props=False, colors_type="LINEAR", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    FBX.with_suffix(".json").write_text(json.dumps({k: report[k] for k in ("task", "frame", "ground_height_map", "stair_map_m", "lane_uv_rect", "without_rect", "beside_rect", "objects", "triangles")}, indent=1) + "\n", encoding="utf-8", newline="\n")
    BLEND.with_suffix(".report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n"); bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
    print("LANELOW", json.dumps(report["triangles"]), "cracks", crack_count, "joint points", joint, "relief", report["relief_m"], "pairs", len(pairs), "textures", report["textures"])
    for q in report["coplanar_pairs_in_new_houses"][:25]:
        a, b = bpy.data.objects[q[0]].data, bpy.data.objects[q[2]].data; print("PAIR", q, a.materials[a.polygons[q[1]].material_index].name, [round(c, 2) for c in a.polygons[q[1]].center], b.materials[b.polygons[q[3]].material_index].name, [round(c, 2) for c in b.polygons[q[3]].center])


main()
