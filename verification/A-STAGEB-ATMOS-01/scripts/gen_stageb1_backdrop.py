"""A-STAGEB-ATMOS-01: deterministic generator for the Stage B1 360-degree distant hillside / favela silhouette backdrop (Blender 5.3).

Builds a NEW file from factory startup (never opens or modifies the protected R7 .blend; its terrain rim heights are read from
verification/A-STAGEB-ATMOS-01/data/probe_r7_site.json, produced read-only by probe_r7_site.py) and writes
    blend/active/favela_stageb1_backdrop_r1.blend
    export/favela_stageb1_backdrop_r1.fbx + .json            (same FBX axis settings as the R7 exporter: Blender +X -> Unity -X, +Y -> -Z, +Z -> +Y)
    unity/FavelaURPTest/Assets/Favela/Materials/StageB1/T_BKD_FacadeWindows.png   (window-band facade tile, tinted per material in Unity)

Coordinates: Blender plan of the R7 block (x 0..60 east, y 0..60 north = uphill, z up). The block keep-out is the R7 world XY bbox
[-0.496, 60.245] x [0, 60.234] (retaining rails included); the backdrop starts on the rectangle 0.75 m beyond it and never enters it.

Layout (radial rays from the block centre (30, 30) through the keep-out rectangle; d = distance beyond the rectangle):
  BKD_Hills_Ring        terrain ring d 0..530 m; inward-facing skirt curtain at d = 0 (rim - 0.3 -> rim - 4.0) closes any view into the gap;
                        camera-safe band: z <= rim - 0.3 for d <= 5 m (the gameplay camera can swing up to ~4 m beyond the block edge);
                        north rises to the morros (~150-200 m), east / west shoulders (~40-90 m), south descends under the bay.
  BKD_Favela_*          low-poly favela houses (5-sided boxes, front/sides/back windows from the tiled texture, laje roofs, blue water tanks),
                        grouped by sector: NE_Near (swappable, d < 95 m, azimuth 20-75 deg), North, East, West, South_Lower.
  BKD_Bay_Water         southern bay plane z = -47 (radius 140..950 m from the block centre).
  BKD_FarRidge          far morros ring (radius 650..1100 m), cool hazy material; tallest behind the north hills, rounded domes across the bay.

    blender -b --factory-startup --python-exit-code 1 --python gen_stageb1_backdrop.py -- [--force]
"""
import hashlib, json, math, random, sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

REPO = Path(__file__).resolve().parents[3]
TASK = REPO / "verification" / "A-STAGEB-ATMOS-01"
BLEND = REPO / "blend" / "active" / "favela_stageb1_backdrop_r1.blend"
FBX = REPO / "export" / "favela_stageb1_backdrop_r1.fbx"
JSON = REPO / "export" / "favela_stageb1_backdrop_r1.json"
TEX = REPO / "unity" / "FavelaURPTest" / "Assets" / "Favela" / "Materials" / "StageB1" / "T_BKD_FacadeWindows.png"
PROBE = TASK / "data" / "probe_r7_site.json"
R7 = REPO / "blend" / "active" / "favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend"
R7_MD5 = "64b52aeb30456192d2152666658c2259"

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FORCE = "--force" in argv
SEED = 1608   # 16:08, Stage B1
rng = random.Random(SEED)

KEEP = (-0.496, 0.0, 60.245, 60.234)          # R7 world XY bbox (x0, y0, x1, y1)
MARGIN = 0.75
RX0, RY0, RX1, RY1 = KEEP[0] - MARGIN, KEEP[1] - MARGIN, KEEP[2] + MARGIN, KEEP[3] + MARGIN
CX, CY = 30.0, 30.0
N_ANG = 160
ROWS = [0, 2, 5, 9, 14, 20, 28, 38, 50, 65, 82, 102, 125, 152, 185, 225, 270, 320, 380, 450, 530]
FLOOR_H = 2.85
WIN_W = 3.0
WATER_Z = -47.0

# ---------------------------------------------------------------- palette (sRGB, muted / slightly desaturated for atmospheric separation)
PAL = {
    "M_BKD_Wall_Brick": "#8f6252", "M_BKD_Wall_Ochre": "#a99070", "M_BKD_Wall_OffWhite": "#b3ab9c", "M_BKD_Wall_Concrete": "#86837d",
    "M_BKD_Wall_Coral": "#a37a6a", "M_BKD_Wall_Turquoise": "#76918d", "M_BKD_Laje": "#7f7a72", "M_BKD_Tank": "#566f80", "M_BKD_Plinth": "#6b645a",
    "M_BKD_Hill_Earth": "#6e5f4e", "M_BKD_Hill_Green": "#4f5d43", "M_BKD_Hill_Skirt": "#5f5244", "M_BKD_Water": "#5a7682",
    "M_BKD_FarRidge": "#71808c",
}
WALLS = [("M_BKD_Wall_Brick", 0.30), ("M_BKD_Wall_Ochre", 0.18), ("M_BKD_Wall_OffWhite", 0.17), ("M_BKD_Wall_Concrete", 0.15),
         ("M_BKD_Wall_Coral", 0.11), ("M_BKD_Wall_Turquoise", 0.09)]


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexcol(h):
    return tuple(srgb_to_lin(int(h[i:i + 2], 16) / 255.0) for i in (1, 3, 5))


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- R7 rim heights (read-only probe of the protected source)
probe = json.loads(PROBE.read_text(encoding="utf-8"))
assert probe["md5"] == R7_MD5, "probe was not taken on the verified R7 source"
RIM = {s: [(r[0], r[1], r[2]) for r in rows if r[2] is not None] for s, rows in probe["terrain_rim"].items()}


def rim_at(px, py):
    """terrain rim height at the block edge nearest to (px, py) (linear along the side; corners take the lower side)."""
    x, y = min(max(px, 0.0), 60.0), min(max(py, 0.0), 60.0)
    cands = []
    for side, rows in RIM.items():
        dist = {"S": abs(py - 0), "N": abs(py - 60), "W": abs(px - 0), "E": abs(px - 60)}[side]
        t = x if side in ("S", "N") else y
        ts = [r[0] if side in ("S", "N") else r[1] for r in rows]
        zs = [r[2] for r in rows]
        z = min(float(np.interp(t + o, ts, zs)) for o in (-1.5, 0.0, 1.5))   # local minimum: conservative under the camera band
        cands.append((round(dist, 3), z))
    cands.sort()
    best = [z for dd, z in cands if dd <= cands[0][0] + 0.6]   # near a corner: both sides
    return min(best)


def rect_exit(ux, uy):
    ts = []
    if ux > 1e-9: ts.append((RX1 - CX) / ux)
    if ux < -1e-9: ts.append((RX0 - CX) / ux)
    if uy > 1e-9: ts.append((RY1 - CY) / uy)
    if uy < -1e-9: ts.append((RY0 - CY) / uy)
    return min(ts)


def polar(x, y):
    """(theta, d) of a plan point: angle about the block centre and distance beyond the keep-out rectangle along that ray."""
    th = math.atan2(y - CY, x - CX)
    ux, uy = math.cos(th), math.sin(th)
    t = rect_exit(ux, uy)
    return th, math.hypot(x - CX, y - CY) - t


DOMES = [  # (azimuth deg, d, height, radius) generic rounded morro summits on the near ring
    (95, 330, 55, 120), (60, 260, 38, 90), (128, 300, 46, 110), (20, 210, 28, 80), (160, 230, 30, 90), (-15, 190, 20, 70),
]


def height(th, d):
    ux, uy = math.cos(th), math.sin(th)
    te = rect_exit(ux, uy)
    px, py = CX + ux * (te + min(d, 6.0)), CY + uy * (te + min(d, 6.0))   # rim nearest to the vertex itself (corners, rim steps)
    rim = rim_at(px, py)
    if d <= 5.0:
        return rim - 0.45 - 0.06 * d
    e = d - 5.0
    n = uy
    fN = smoothstep(-0.15, 0.75, n)
    fS = smoothstep(0.10, 0.80, -n)
    fSide = max(0.0, 1.0 - fN - fS)
    riseN = 110.0 * (1 - math.exp(-e / 260.0)) + 4.0 * (1 - math.exp(-e / 15.0))
    riseSide = 62.0 * (1 - math.exp(-e / 170.0)) + (0.5 * n + 0.5) * 34.0 * (1 - math.exp(-e / 200.0))
    dropS = -70.0 * (1 - math.exp(-e / 90.0))
    prof = fN * riseN + fSide * riseSide + fS * dropS
    ease = smoothstep(0.0, 12.0, e)
    amp = min(1.0, e / 60.0) * (7.0 + 0.045 * e) * (1.0 - 0.6 * fS)
    nz = 0.5 * math.sin(3 * th + 1.3) + 0.3 * math.sin(7 * th + 0.4 + e / 140.0) + 0.2 * math.sin(13 * th + 2.1 + e / 90.0)
    dome = 0.0
    for az, dd, hh, rr in DOMES:
        da = math.atan2(math.sin(th - math.radians(az)), math.cos(th - math.radians(az)))
        arc = da * (60.0 + dd)
        dome += hh * math.exp(-((arc / rr) ** 2 + ((d - dd) / rr) ** 2))
    return rim - 0.75 + ease * (prof + amp * nz + dome)


def favela_mask(th, d, h):
    """True where the hillside is built up (dense lived-in favela), False for Atlantic-forest green / beyond the shoreline."""
    n = math.sin(th)
    if h < WATER_Z + 4.0:
        return False
    if n > 0.25:          # north: favela climbs to ~300 m, forest on the summits
        lim = 300.0
    elif n < -0.45:       # south: lower slope roofs down to the shore
        lim = 230.0
    else:
        lim = 210.0
    if d < 10.0 or d > lim:
        return False
    patch = 0.55 * math.sin(5 * th + d / 55.0) + 0.45 * math.sin(11 * th - d / 37.0 + 0.7)
    return patch > -0.55 + 0.9 * (d / lim) ** 2   # patchier towards the top edge


# ---------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
root = bpy.data.collections.new("StageB1_Backdrop")
sc.collection.children.link(root)

MATS = {}
for name, hx in PAL.items():
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    col = hexcol(hx)
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.35 if name == "M_BKD_Water" else 0.92
    m.diffuse_color = (*col, 1.0)
    MATS[name] = m


def new_obj(name, coll=root):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


class Builder:
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.mats = []; self.uvs = []; self.mat_index = {}

    def mi(self, m):
        if m not in self.mat_index:
            self.mat_index[m] = len(self.mat_index)
        return self.mat_index[m]

    def quad(self, pts, mat, uv=None):
        b = len(self.verts)
        self.verts += pts
        self.faces.append(tuple(range(b, b + len(pts))))
        self.mats.append(self.mi(mat))
        self.uvs.append(uv or [(0, 0), (1, 0), (1, 1), (0, 1)][:len(pts)])

    def build(self, merge=False):
        ob = new_obj(self.name)
        me = ob.data
        me.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        for m, _ in sorted(self.mat_index.items(), key=lambda kv: kv[1]):
            me.materials.append(MATS[m])
        for p, mi in zip(me.polygons, self.mats):
            p.material_index = mi
        uvl = me.uv_layers.new(name="UVMap")
        for p, uv in zip(me.polygons, self.uvs):
            for li, u in zip(p.loop_indices, uv):
                uvl.data[li].uv = u
        if merge:
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
            bm.to_mesh(me); bm.free()
        me.update()
        return ob


# ---------------------------------------------------------------- 1. hills ring (+ skirt curtain)
angs = [2 * math.pi * i / N_ANG for i in range(N_ANG)]
grid = []
for th in angs:
    ux, uy = math.cos(th), math.sin(th)
    t = rect_exit(ux, uy)
    col = []
    for d in ROWS:
        x, y = CX + ux * (t + d), CY + uy * (t + d)
        col.append(Vector((x, y, height(th, d))))
    grid.append(col)

hb = Builder("BKD_Hills_Ring")
for i in range(N_ANG):
    j = (i + 1) % N_ANG
    a0 = grid[i][0]; a1 = grid[j][0]
    # skirt: inward-facing vertical curtain under the inner edge (normal toward the block centre)
    hb.quad([Vector((a1.x, a1.y, a1.z - 3.7)), Vector((a0.x, a0.y, a0.z - 3.7)), a0.copy(), a1.copy()], "M_BKD_Hill_Skirt")
    for k in range(len(ROWS) - 1):
        p00, p10, p11, p01 = grid[i][k], grid[j][k], grid[j][k + 1], grid[i][k + 1]
        thm = (angs[i] + 2 * math.pi * 0.5 / N_ANG)
        dm = 0.5 * (ROWS[k] + ROWS[k + 1])
        hm = 0.25 * (p00.z + p10.z + p11.z + p01.z)
        built = favela_mask(thm, dm, hm)
        mat = "M_BKD_Hill_Earth" if (built or dm < 12 or (math.sin(thm) < -0.45 and hm > WATER_Z and dm < 260)) else "M_BKD_Hill_Green"
        hb.quad([p00.copy(), p01.copy(), p11.copy(), p10.copy()], mat)   # CCW seen from above: normal +Z (asserted below)
hills = hb.build(merge=True)

# ---------------------------------------------------------------- 2. favela houses
sectors = {"BKD_Favela_NE_Near": Builder("BKD_Favela_NE_Near"), "BKD_Favela_North": Builder("BKD_Favela_North"),
           "BKD_Favela_East": Builder("BKD_Favela_East"), "BKD_Favela_West": Builder("BKD_Favela_West"),
           "BKD_Favela_South_Lower": Builder("BKD_Favela_South_Lower")}


def sector_of(th, d):
    az = math.degrees(th) % 360.0
    if 20.0 <= az <= 75.0 and d < 95.0:
        return "BKD_Favela_NE_Near"
    if 45.0 <= az < 135.0: return "BKD_Favela_North"
    if 135.0 <= az < 225.0: return "BKD_Favela_West"
    if 225.0 <= az < 315.0: return "BKD_Favela_South_Lower"
    return "BKD_Favela_East"


def pick_wall():
    r = rng.random(); acc = 0.0
    for m, w in WALLS:
        acc += w
        if r <= acc: return m
    return WALLS[-1][0]


def add_house(B, cx, cy, yaw, w, dep, floors, wall, tank):
    ca, sa = math.cos(yaw), math.sin(yaw)          # local +X = along the facade, local +Y = toward the back (away from the block)
    loc = [(-w / 2, -dep / 2), (w / 2, -dep / 2), (w / 2, dep / 2), (-w / 2, dep / 2)]   # CCW from above
    xy = [(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca) for lx, ly in loc]
    zs = [height(*polar(x, y)) for x, y in xy]
    base = min(zs) - 0.8
    top = max(zs) + floors * FLOOR_H
    ref = top - floors * FLOOR_H                    # = uphill ground line: window rows only on the real floors above it
    bot = [Vector((x, y, base)) for x, y in xy]
    mid = [Vector((x, y, ref)) for x, y in xy]
    tp = [Vector((x, y, top)) for x, y in xy]
    for i in range(4):
        j = (i + 1) % 4
        L = (bot[j] - bot[i]).length
        u1 = round(L / WIN_W) or 1
        # untextured concrete plinth / retaining base from the downhill ground up to the uphill ground line
        B.quad([bot[i], bot[j], mid[j], mid[i]], "M_BKD_Plinth", [(0, 0), (1, 0), (1, 1), (0, 1)])
        B.quad([mid[i], mid[j], tp[j], tp[i]], wall, [(0, 0), (u1, 0), (u1, floors), (0, floors)])
    B.quad(tp, "M_BKD_Laje")
    n = 5
    if tank:   # caixa d'agua on the laje, toward the back corner
        s = 1.25; hz = 1.05
        ox, oy = rng.uniform(-w / 2 + 1.0, w / 2 - 1.0 - s), dep / 2 - 1.0 - s
        t_loc = [(ox, oy), (ox + s, oy), (ox + s, oy + s), (ox, oy + s)]
        txy = [(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca) for lx, ly in t_loc]
        tb = [Vector((x, y, top - 0.05)) for x, y in txy]
        tt = [Vector((x, y, top + hz)) for x, y in txy]
        for i in range(4):
            j = (i + 1) % 4
            B.quad([tb[i], tb[j], tt[j], tt[i]], "M_BKD_Tank")
        B.quad(tt, "M_BKD_Tank")
        n += 5
    return n


houses = 0; tanks = 0; per_sector = {k: 0 for k in sectors}
d = 12.0
while d < 300.0:
    step = 9.5 + 0.045 * d
    ring_r = 42.0 + d
    arc_sp = 8.8 + 0.04 * d
    count = int(2 * math.pi * ring_r / arc_sp)
    off = rng.random()
    for q in range(count):
        th = 2 * math.pi * (q + off + rng.uniform(-0.18, 0.18)) / count
        dd = d + rng.uniform(-0.12, 0.12) * step
        ux, uy = math.cos(th), math.sin(th)
        t = rect_exit(ux, uy)
        h0 = height(th, dd)
        if not favela_mask(th, dd, h0):
            continue
        n = math.sin(th)
        dens = 0.92 if n > 0.25 else (0.80 if n < -0.45 else 0.70)
        if rng.random() > dens:
            continue
        cx, cy = CX + ux * (t + dd), CY + uy * (t + dd)
        sc_ = 1.0 + dd / 420.0
        w = rng.uniform(6.0, 9.5) * sc_
        dep = rng.uniform(6.0, 9.0) * sc_
        if n > 0.25:
            floors = rng.choices([1, 2, 3, 4], [0.22, 0.45, 0.27, 0.06])[0]
        elif n < -0.45:
            floors = rng.choices([1, 2, 3], [0.3, 0.5, 0.2])[0]
        else:
            floors = rng.choices([1, 2, 3], [0.2, 0.5, 0.3])[0]
        # facade faces the block centre; slope limiter keeps the downhill plinth believable
        yaw = math.atan2(uy, ux) - math.pi / 2 + math.radians(rng.uniform(-12, 12))
        for _ in range(3):
            ca, sa = math.cos(yaw), math.sin(yaw)
            zs = [height(*polar(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)) for lx, ly in
                  [(-w / 2, -dep / 2), (w / 2, -dep / 2), (w / 2, dep / 2), (-w / 2, dep / 2)]]
            if max(zs) - min(zs) <= 3.5:
                break
            dep *= 0.7; w *= 0.85
        ca, sa = math.cos(yaw), math.sin(yaw)
        if min(math.hypot(max(KEEP[0] - x, 0.0, x - KEEP[2]), max(KEEP[1] - y, 0.0, y - KEEP[3])) for x, y in
               [(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca) for lx, ly in [(-w / 2, -dep / 2), (w / 2, -dep / 2), (w / 2, dep / 2), (-w / 2, dep / 2)]]) < 8.0:
            continue   # keep houses >= 8 m from the block bounds (camera can swing ~4 m beyond the edge)
        sec = sector_of(th, dd)
        tank = dd < 200.0 and rng.random() < 0.38
        add_house(sectors[sec], cx, cy, yaw, w, dep, floors, pick_wall(), tank)
        houses += 1; tanks += int(tank); per_sector[sec] += 1
    d += step
house_objs = [b.build() for b in sectors.values() if b.faces]

# ---------------------------------------------------------------- 3. bay water (southern half, under the hills elsewhere)
wb = Builder("BKD_Bay_Water")
WA = 48
a0, a1 = math.radians(150), math.radians(390)
for i in range(WA):
    t0 = a0 + (a1 - a0) * i / WA; t1 = a0 + (a1 - a0) * (i + 1) / WA
    r0, r1 = 140.0, 950.0
    p = [Vector((CX + r0 * math.cos(t0), CY + r0 * math.sin(t0), WATER_Z)), Vector((CX + r1 * math.cos(t0), CY + r1 * math.sin(t0), WATER_Z)),
         Vector((CX + r1 * math.cos(t1), CY + r1 * math.sin(t1), WATER_Z)), Vector((CX + r0 * math.cos(t1), CY + r0 * math.sin(t1), WATER_Z))]
    wb.quad([p[0], p[1], p[2], p[3]], "M_BKD_Water")     # CCW from above (normal +Z, asserted below)
water = wb.build(merge=True)

# ---------------------------------------------------------------- 4. far ridge
FR = 96
RR = [650.0, 760.0, 880.0, 1100.0]
FDOMES = [(-90, 140, 22), (-62, 210, 14), (-118, 120, 18), (-35, 95, 20), (-148, 160, 16), (90, 300, 40), (55, 250, 35), (125, 270, 38),
          (0, 160, 30), (180, 180, 30)]


def ridge_h(th, r):
    az = math.degrees(th)
    n = math.sin(th)
    base = 40.0 + 105.0 * smoothstep(-0.2, 0.9, n)
    rough = 12.0 * math.sin(5 * th + 0.8) + 7.0 * math.sin(11 * th + 2.3)
    dome = 0.0
    for a, hh, wd in FDOMES:
        da = math.degrees(math.atan2(math.sin(math.radians(az - a)), math.cos(math.radians(az - a))))
        dome += 0.6 * hh * math.exp(-(da / wd) ** 2)
    peak = base + rough + dome
    prof = {650.0: -0.02, 760.0: 0.55, 880.0: 1.0, 1100.0: 0.45}[r]
    return WATER_Z - 2.0 + max(0.0, peak - WATER_Z) * max(prof, 0.0) if prof > 0 else WATER_Z - 6.0


fb = Builder("BKD_FarRidge")
fg = [[Vector((CX + r * math.cos(2 * math.pi * i / FR), CY + r * math.sin(2 * math.pi * i / FR), ridge_h(2 * math.pi * i / FR, r))) for r in RR] for i in range(FR)]
for i in range(FR):
    j = (i + 1) % FR
    for k in range(len(RR) - 1):
        fb.quad([fg[i][k].copy(), fg[i][k + 1].copy(), fg[j][k + 1].copy(), fg[j][k].copy()], "M_BKD_FarRidge")
ridge = fb.build(merge=True)

# ---------------------------------------------------------------- facade window texture (tile = one 3.0 m x 2.85 m bay; tinted per material)
S = 128
img = np.ones((S, S, 4), dtype=np.float32)
yy, xx = np.mgrid[0:S, 0:S] / float(S)          # row 0 = bottom (Blender image pixels start bottom-left)
wall = 0.86 + 0.05 * np.sin(xx * 37.0) * np.sin(yy * 23.0)
img[..., 0] = img[..., 1] = img[..., 2] = wall
win = (xx > 0.30) & (xx < 0.70) & (yy > 0.30) & (yy < 0.80)
frame = (xx > 0.27) & (xx < 0.73) & (yy > 0.27) & (yy < 0.83) & ~win
slab = yy < 0.07
img[frame, :3] = 0.70
img[win, 0] = 0.07; img[win, 1] = 0.075; img[win, 2] = 0.085
img[slab, :3] = 0.62
TEX.parent.mkdir(parents=True, exist_ok=True)
im = bpy.data.images.new("T_BKD_FacadeWindows", S, S, alpha=False)
im.colorspace_settings.name = "sRGB"
im.pixels.foreach_set(img.ravel())
im.filepath_raw = str(TEX)
im.file_format = "PNG"
if TEX.exists() and not FORCE:
    raise SystemExit(f"refusing to overwrite {TEX} (use --force for this task's own outputs)")
im.save()
for name in PAL:
    if name.startswith("M_BKD_Wall_"):
        nt = MATS[name].node_tree
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = im
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
        mix.inputs[6].default_value = (*hexcol(PAL[name]), 1.0)
        nt.links.new(tn.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])

# ---------------------------------------------------------------- outputs
objs = [hills] + house_objs + [water, ridge]
for o in objs:
    o.data.validate()
    if o.name in ("BKD_Hills_Ring", "BKD_Bay_Water", "BKD_FarRidge"):
        down = sum(1 for p in o.data.polygons if p.material_index != o.data.materials.find("M_BKD_Hill_Skirt") and p.normal.z <= 0.0)
        assert down == 0, f"{o.name}: {down} ground faces face down"
tri = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}
total = sum(tri.values())
assert total <= 25000, f"triangle budget exceeded: {total}"
kx0, ky0, kx1, ky1 = KEEP
inside = 0; min_gap = 1e9
for o in objs:
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        dx = max(kx0 - p.x, 0.0, p.x - kx1); dy = max(ky0 - p.y, 0.0, p.y - ky1)
        g = math.hypot(dx, dy)
        min_gap = min(min_gap, g)
        if g <= 0.0:
            inside += 1
assert inside == 0, f"{inside} vertices inside the R7 keep-out"

for p in (BLEND, FBX, JSON):
    if p.exists() and not FORCE:
        raise SystemExit(f"refusing to overwrite {p} (use --force for this task's own outputs)")
for p in (BLEND, FBX, JSON):
    p.parent.mkdir(parents=True, exist_ok=True)
im.filepath = "//../../unity/FavelaURPTest/Assets/Favela/Materials/StageB1/T_BKD_FacadeWindows.png"   # relative to blend/active/
im.source = "FILE"
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), relative_remap=False, compress=False)
assert Path(bpy.path.abspath(im.filepath)).resolve() == TEX.resolve(), "texture path does not resolve from the saved file"
for o in bpy.context.view_layer.objects:
    o.select_set(o in objs)
bpy.context.view_layer.objects.active = hills
bpy.ops.export_scene.fbx(
    filepath=str(FBX), use_selection=True, object_types={"MESH"},
    apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0,
    axis_forward="-Z", axis_up="Y", use_space_transform=True, bake_space_transform=True,
    mesh_smooth_type="FACE", use_mesh_modifiers=True, use_custom_props=False,
    path_mode="STRIP", embed_textures=False, add_leaf_bones=False, bake_anim=False)


def bbox(o):
    xs = [o.matrix_world @ v.co for v in o.data.vertices]
    return [[round(min(p[i] for p in xs), 3) for i in range(3)], [round(max(p[i] for p in xs), 3) for i in range(3)]]


data = {
    "version": "stageb1_backdrop_r1", "task": "A-STAGEB-ATMOS-01", "fbx": FBX.name, "source_blend": BLEND.name,
    "source_md5": hashlib.md5(BLEND.read_bytes()).hexdigest(), "fbx_md5": hashlib.md5(FBX.read_bytes()).hexdigest(),
    "generator": "verification/A-STAGEB-ATMOS-01/scripts/gen_stageb1_backdrop.py", "seed": SEED,
    "r7_rim_probe": {"file": "verification/A-STAGEB-ATMOS-01/data/probe_r7_site.json", "r7_md5": R7_MD5},
    "axis": "Blender +X -> Unity -X, +Y -> -Z, +Z -> +Y (R7 exporter settings)",
    "keep_out_xy": {"bbox": list(KEEP), "inner_ring_margin_m": MARGIN, "vertices_inside": inside, "min_gap_m": round(min_gap, 3)},
    "role": "visual", "colliders": 0, "cast_shadows": False,
    "triangles": {"total": total, "per_object": tri}, "houses": houses, "water_tanks": tanks, "houses_per_sector": per_sector,
    "objects": [{"name": o.name, "materials": [m.name for m in o.data.materials], "tris": tri[o.name], "bounds": bbox(o)} for o in objs],
    "materials": [{"name": n, "colorHex": h, "texture": TEX.name if n.startswith("M_BKD_Wall_") else None,
                   "smoothness": 0.62 if n == "M_BKD_Water" else 0.06} for n, h in PAL.items()],
    "texture": {"file": TEX.name, "size": S, "tile_m": [WIN_W, FLOOR_H]},
}
JSON.write_text(json.dumps(data, indent=1), encoding="utf-8")
print("BACKDROP_DONE", json.dumps({"tris": total, "per_object": tri, "houses": houses, "tanks": tanks, "min_gap": round(min_gap, 3)}))
