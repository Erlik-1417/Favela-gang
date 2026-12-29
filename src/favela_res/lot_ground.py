"""The ground of the lot of Scene 1 (A-SCENE1-LOT-01): bare earth in the approved outline, dry broken concrete with repairs of different age around it, and worn cement that runs out into earth in the east.

Both generators that touch this ground read it from here: build_scene1_lot_r1.py paints and builds it, build_scene1_lane_up_r1.py blends the last metre of the lane into the same recipe, so that nothing shows at x = 31.4.
Concrete comes from worn_lane.paint, the earth is laid over it. All noise is taken at world coordinates. Frame: Blender metres, +X east, +Y north, +Z up.
"""
import json
import math
from pathlib import Path

import numpy as np

from . import worn_lane as W

ROOT = Path(__file__).resolve().parents[2]
LAYOUT = json.loads((ROOT / "verification/A-SCENE1-LOT-01/data/lot_layout.json").read_text(encoding="utf-8"))
OLD = np.load(ROOT / "verification/A-SCENE1-LOT-01/data/old_ground_lot.npz")
PX = .0067
JOINT, SEAM_Y, FACE = 31.4, 36.9, 30.85                           # the lane ends at x = JOINT north of SEAM_Y; between the market (FACE) and JOINT the line y = SEAM_Y is the joint
PIECES = {"A": (30.4, 28.2, 43.0, 36.9), "B": (31.4, 36.9, 43.0, 44.0), "C": (43.0, 31.3, 46.5, 44.0), "D": (46.5, 35.6, 54.8, 44.6), "F": (40.4, 25.9, 42.0, 28.2)}
RECTS = [(30.75, 29.10, 43.0, 36.9), (31.9, 28.2, 43.0, 29.10), PIECES["B"], (43.0, 31.4, 46.5, 44.0), (46.5, 38.4, 54.8, 44.6), (50.05, 35.6, 54.8, 38.4), PIECES["F"]]      # what a player can see
EARTH = [tuple(p) for p in LAYOUT["ground"]["bare_earth_polygon_xy"]]
BANK = [[(50.2, 42.0), (51.6, 41.55), (53.2, 41.75), (54.9, 41.3), (54.9, 44.8), (50.2, 44.8)], [(50.0, 35.4), (54.9, 35.4), (54.9, 37.3), (53.4, 37.0), (51.9, 37.5), (50.0, 36.9)]]      # earth of the bank beside S1_F5 and of the open side in the south-east
WALLS = [[tuple(p) for p in h["polygon_xy"]] for h in LAYOUT["houses"]] + [[(32.01, 24.6), (36.8, 24.6), (36.8, 28.8), (32.01, 28.8)], [(45.95, 31.5), (46.07, 31.5), (46.47, 34.7), (46.35, 34.7)]]      # the eleven houses, BLD_Residential_004, S1_Closure_e
PATCHES = [[x, y, rx, ry, a, .50 + .165 * t, .35 if t > 0 else .62, 40 + i] for i, (x, y, rx, ry, a, t) in enumerate(LAYOUT["ground"]["cement_patches_x_y_rx_ry_angle_tone"])] + [[52.4, 39.6, 1.0, .55, .2, .58, .4, 60], [51.0, 40.9, .7, .5, -.3, .43, .6, 61]]
BROKEN = [(33.0, 34.75, .55, .30, .5, 1), (35.4, 34.55, .60, .26, .0, 2), (38.0, 34.5, .55, .24, -.1, 3), (41.9, 33.1, .30, .60, .1, 4), (41.9, 30.2, .28, .5, 0, 5), (32.9, 31.5, .32, .55, .1, 6), (36.1, 37.4, .40, .22, .7, 7), (43.2, 38.0, .45, .30, -.4, 8), (40.6, 39.3, .40, .20, .1, 9), (45.4, 40.0, .38, .42, .3, 10), (33.4, 39.0, .34, .2, 0, 11), (49.6, 39.4, .55, .35, .3, 12), (52.2, 41.2, .9, .35, .1, 13), (51.8, 38.1, .7, .4, .2, 14), (31.5, 29.3, .6, .22, 0, 15), (44.6, 33.0, .4, .3, .8, 16)]
CRACKS = [([(31.0, 38.1), (32.6, 38.35), (34.0, 37.7), (35.6, 38.2)], .010, 1), ([(35.6, 38.2), (36.4, 39.3), (36.7, 40.4)], .008, 2), ([(37.5, 34.6), (37.9, 35.9), (37.4, 37.2), (37.9, 38.0)], .012, 3), ([(41.0, 34.2), (42.3, 35.1), (43.4, 36.7), (43.0, 38.3)], .011, 4), ([(43.0, 38.3), (42.2, 39.8), (42.5, 41.5), (42.2, 43.4)], .009, 5), ([(43.4, 36.7), (44.8, 37.1), (46.2, 36.8)], .008, 6), ([(31.2, 33.9), (32.3, 34.4), (33.2, 34.3)], .009, 7), ([(31.0, 31.2), (32.0, 31.5), (33.3, 31.1)], .008, 8), ([(41.4, 31.3), (42.6, 32.0), (44.2, 31.9), (45.7, 32.5)], .010, 9), ([(43.4, 41.0), (45.0, 41.6), (46.7, 41.2), (48.6, 41.5)], .010, 10), ([(47.0, 38.9), (48.6, 39.7), (50.3, 39.3), (52.0, 39.9)], .009, 11), ([(39.0, 38.3), (39.7, 37.2), (41.0, 36.9)], .008, 12), ([(31.7, 35.6), (32.4, 36.8), (31.3, 37.6)], .008, 13), ([(44.8, 37.1), (45.2, 38.6), (44.6, 39.9)], .007, 14)]
YARD = [(29.5, 39.383), (31.4, 39.402), (31.4, 39.6), (29.5, 39.6)]      # S1_YardWall: its foot is dirty like that of the houses, on both sides of the joint
RECIPE = dict(walls=WALLS + [YARD], pour_at=lambda x, y: x * .80 + y * .60 + .9 * np.sin(y * .7) * .5, pours=[(50.1, .465, .52, .004), (52.9, .560, .34, -.004), (55.8, .440, .60, .003), (58.8, .540, .42, -.002), (62.0, .455, .62, .002), (65.0, .53, .5, 0)], patches=PATCHES, broken=BROKEN, cracks=CRACKS, trail=(-90.0, 0.0), trail_end=(90, 91), shine=0.0)


def share(x, y):
    """Part of the lot recipe in the last metre of the lane: 1 on the joint, 0 from about 1 m on and everywhere west of x = 30.2."""
    d = np.minimum(np.where(y > SEAM_Y, np.abs(JOINT - x), np.hypot(JOINT - x, SEAM_Y - y)), W.segment_distance(x, y, (FACE - .1, SEAM_Y), (JOINT, SEAM_Y))); k = 1 - W.smooth(.06, .92, d + (W.fbm(x, y, .45, 2301, 4) - .5) * .8 * W.smooth(0, .25, d)); return (k * W.smooth(30.42, 30.8, x)).astype("f4")


def earth_field(x, y):
    """Metres inside the ragged edge of the bare earth (positive: earth), and the same for the earth in the east."""
    s = -W.edge_distance(x, y, EARTH); n = lambda c, k, o=4: (W.fbm(x, y, c, k, o) - .5) * 2; q = s + .42 * n(1.3, 2311) + .19 * n(.40, 2321) + .055 * n(.09, 2331, 3); q = np.where((s > -1.5) & (s < 0), np.maximum(q, (n(.7, 2341) - .50 + s * .14) * .9), q)      # small places where the concrete is gone as well
    b = np.maximum.reduce([-W.edge_distance(x, y, P) for P in BANK]) + .55 * n(1.4, 2351) + .30 * n(.4, 2361) + .06 * n(.09, 2371, 3); return s, q, b


TONE = [(36.6, 1.0), (36.9, .93), (37.15, .91), (37.4, .845), (37.65, .80), (37.9, .98), (38.15, 1.15), (38.4, 1.16), (38.65, 1.03), (38.9, 1.16), (39.15, 1.42), (39.4, 1.42)]      # slow brightness of the concrete along the joint, so that both sides of x = JOINT keep the average colour of the lane

EAST = [(36.6, 1.0), (36.95, .90), (37.15, .98), (37.35, .92), (37.5, .83), (37.65, .86), (37.8, .94), (38.0, 1.02), (38.25, 1.13), (38.45, 1.05), (38.65, 1.0), (38.8, 1.06), (38.95, 1.14), (39.1, 1.22), (39.2, 1.36), (39.3, 1.25), (39.4, 1.0)]      # the same for the lot side alone, from nothing on the joint to full 12 cm beside it


def paint(F):
    """Colour, smoothness and relief of the lot in the light of the drawings, like worn_lane.paint."""
    M = W.paint(F, RECIPE); x, y = F.x, F.y; s, q, b = earth_field(x, y); c3 = lambda *a: np.array(a, "f4"); mix = lambda a, c, m: a * (1 - m[..., None]) + c * m[..., None]; f = lambda c, k, o=4: W.fbm(x, y, c, k, o); g = np.maximum(q, b); earth = W.smooth(-.014, .014, g); near = np.where(M["walls"], 1, 0)
    grain = W.noise(x, y, .013, 2381); peb = W.noise(x, y, .024, 2382); clod = W.noise(x, y, .060, 2383); fine = f(.10, 2384, 4)
    e = c3(.318, .182, .098) * (.62 + .52 * f(.45, 2391, 6) + .28 * (grain - .5) + .20 * (fine - .5))[..., None]; e = mix(e, c3(.150, .083, .045), .60 * W.smooth(.52, .70, f(.55, 2401, 6))); e = mix(e, c3(.41, .280, .170), .55 * W.smooth(.50, .72, f(1.1, 2411, 5)))
    worn = np.maximum.reduce([W.blob(x, y, *q_, .5, 2420 + i) for i, q_ in enumerate(((36.4, 31.0, 1.9, .75, .05), (39.0, 32.4, 1.1, .75, .6), (34.6, 33.2, .7, .5, .4), (39.4, 30.1, .8, .5, -.3)))]); e = mix(e, c3(.43, .300, .190) * (.80 + .4 * fine)[..., None], .62 * W.smooth(-.05, .45, worn))      # where feet have run it light and smooth
    few = W.smooth(.44, .66, f(.50, 2385, 4)); e = mix(e, c3(.37, .30, .225), (.18 + .50 * few) * W.smooth(.90 - .06 * few, .95 - .05 * few, peb)); e = mix(e, c3(.075, .045, .028), .55 * W.smooth(.80, .90, 1 - grain) * W.smooth(.4, .6, clod))
    dust = np.clip(np.exp(np.minimum(s, 0) / .60) * (1.0 + .9 * (f(.6, 2431) - .5) * 2) - .16, 0, 1); dust = np.maximum(dust, np.clip(np.exp(np.minimum(b, 0) / .9) * (1 + 1.2 * (f(.5, 2432) - .5) * 2) - .12, 0, 1)); dust = np.maximum(dust, .85 * W.smooth(.18, 0, y - 29.15) * (x < 32.4) * W.smooth(.35, .6, f(.25, 2433)))
    col = mix(M["col"], e, .74 * dust * (.75 + .5 * (fine - .5))); lip = np.clip(1 - np.abs(g + .020) / .020, 0, 1) * W.smooth(.40, .60, f(.30, 2441, 3)); col = mix(col, c3(.055, .040, .028), .50 * lip); pale = np.clip(1 - np.abs(g + .050) / .022, 0, 1) * W.smooth(.45, .6, f(.25, 2442, 3)); col = mix(col, c3(.42, .39, .335), .35 * pale); col = mix(col, e, earth); col = np.where(near[..., None] > 0, M["col"], col)
    rough = (f(.35, 2451, 4) - .5) * .014 * (1 - .6 * W.smooth(-.05, .45, worn)) + W.smooth(.72, .9, clod) * .004 + W.smooth(.90 - .06 * few, .95 - .05 * few, peb) * .003; h = M["h"] * (1 - earth) + (-.017 + rough) * earth + (dust * .004) * (1 - earth); fine_ = M["grain"] * (1 + .5 * earth)
    d = np.abs(x - JOINT); t = 1 + (np.interp(y, *zip(*TONE)) - 1) * (1 - W.smooth(.45, 1.15, d + (f(.4, 2461) - .5) * .4)) * (y < 39.8) * (1 - earth); t = t * (1 + (np.interp(y, *zip(*EAST)) - 1) * W.smooth(0, .12, x - JOINT) * (1 - W.smooth(.45, 1.15, x - JOINT)) * (y < 39.8) * (1 - earth)); col = col * t[..., None].astype("f4")
    return dict(col=col, gloss=np.clip(M["gloss"] * (1 - .5 * np.maximum(earth, dust)), 0, 1), h=h, grain=fine_, walls=M["walls"], earth=earth, mask=q)


def base(x, y):
    """Height without relief: 3.20 up to y = 38, from there a straight slope to 3.55 at y = 43.6 (height_rule); east of x = 46.4 it goes over into the old ground."""
    x, y = np.asarray(x, float), np.asarray(y, float); rule = 3.2 + np.clip(np.minimum(y, 43.6) - 38, 0, None) * .0625; o = OLD["origin"]; T = base.old = getattr(base, "old", None) if getattr(base, "old", None) is not None else W.blur(W.blur(np.where(np.isnan(OLD["top"]) | (OLD["top"] < 0), 3.0, OLD["top"]), 2), 2).astype("f8")
    old = W.bilinear(T, x, y, float(o[0]), float(o[1]), float(o[2])); z = rule + (old - rule) * W.smooth(46.2, 48.4, x) * np.where(y > 34.7, 1, 0); back = W.smooth(28.15, 27.0, y) * (x > 40.3) * (x < 42.2); return z + (np.minimum(old, 3.2) - z) * back      # behind gate h it falls


def weight(x, y):
    """How much of the relief is allowed: nothing where the ground meets the top step and the earth slope at the roadworks, and at the first step of the climbing alley."""
    works = np.where(x < 32.25, W.smooth(29.33, 29.65, y), 1); alley = np.where((x > 41.4) & (x < 43.4), W.smooth(43.88, 43.55, y), 1); edge = W.smooth(35.6, 36.0, y) if False else np.where(x > 50, W.smooth(35.6, 36.0, y), 1); return works * alley * edge * W.smooth(54.8, 54.5, x) * np.where(x > 46.5, W.smooth(44.6, 44.2, y), 1)


def low(x, y, z):
    """At the roadworks the finished street has a top step with its surface at 3.21 up to y = 29.35: the ground runs on under it, 1.5 cm lower."""
    return np.where((x < 32.25) & (y < 29.37), np.minimum(z, 3.195), z)
