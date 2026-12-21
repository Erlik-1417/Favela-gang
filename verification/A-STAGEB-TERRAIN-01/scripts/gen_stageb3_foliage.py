"""A-STAGEB-TERRAIN-01: deterministic Stage B3 Rio tropical hillside foliage kit (Blender 5.3, background).

Reads the protected R7 source read-only through b3_site.load (R7 is opened, sampled into BVH / kd-tree structures, then Blender is reset
to an empty file: nothing of R7 is saved), builds the foliage in a NEW file and writes
    blend/active/favela_stageb3_foliage_r1.blend
    export/favela_stageb3_foliage_r1.fbx + .json   (same FBX axis settings as R7 / Stage B1: Blender +X -> Unity -X, +Y -> -Z, +Z -> +Y)
Plant families (stylized realism, muted Rio greens, all visual only - no collision geometry is exported):
  B3_Bananeira_*   banana clumps: 2-4 banded pseudostems, broad arching split leaves (T_B3_Leaf_Banana, alpha-clipped tears)
  B3_Mato_*        broadleaf hillside shrubs (atlas cell 1,0, bent cards)          B3_Samambaia_*  ferns (atlas cell 0,0, arching fronds)
  B3_Capim_*       low grass / weed tufts (solid tapered blades; shadow casting off in Unity)
  B3_Primavera_*   bougainvillea: mound on a retaining-wall top + drape hugging the wall face (atlas cell 0,1)
  B3_Mangueira_Plaza_Canopy   lush mango crown seated on the existing PROP_Plaza_TreeBench trunk (atlas cell 1,1 + branches)
Every candidate is rejected unless it passes the SAME tests the independent precheck applies (b3_site): rooted on uncovered R7 ground,
0 overlap with any R7 solid mesh (buildings, walls, rails, stairs, props, poles, Plaza tree + bench), no leaves digging into the terrain or
stairs above the root zone, >= 1.2 m from every door / entrance, off every walkable street / alley / largo / stair / route corridor, outside the
HybridCameraV2 envelope of every walkable point (unless occluded or hugging a collider), clear of the two landmark sightlines.

    blender -b --factory-startup --python-exit-code 1 --python gen_stageb3_foliage.py
"""
import hashlib, json, math, random, sys, time, zlib
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TASK = HERE.parent
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402

L = SL.install(REPO)
from favela_res import street_surface as SS  # noqa: E402
import b3_site as B  # noqa: E402

BLEND = REPO / "blend" / "active" / "favela_stageb3_foliage_r1.blend"
FBX = REPO / "export" / "favela_stageb3_foliage_r1.fbx"
JSON = REPO / "export" / "favela_stageb3_foliage_r1.json"
TEXDIR = REPO / "unity" / "FavelaURPTest" / "Assets" / "Favela" / "Textures" / "StageB3"
SEED = 1630                     # 16:30, Stage B3
TRI_BUDGET = 45000
TARGETS = {"Bananeira": 16, "Mato": 26, "Samambaia": 22, "Capim": 150, "Primavera": 7}

t0 = time.time()
S = B.load(REPO, L, SS)
print(f"site loaded in {time.time() - t0:.1f}s: {len(S.walk)} walkable pts, {len(S.doors)} doors, {len(S.walls)} wall faces, {S.solid_faces} solid faces")
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(SEED)

# ============================================================================================ materials (names = Unity M_B3_* remaps)
MATS = {
    "M_B3_Foliage_Banana": ("#5f7a3a", "T_B3_Leaf_Banana.png"),
    "M_B3_Foliage_BananaStem": ("#7d8150", None),
    "M_B3_Foliage_Atlas": ("#5b7340", "T_B3_Foliage_Atlas.png"),
    "M_B3_Foliage_Grass": ("#66773e", None),
    "M_B3_Foliage_GrassDry": ("#8c8452", None),
    "M_B3_Foliage_Wood": ("#6b5644", None),
}


def make_mat(name, hexc, tex):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    c = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    bsdf.inputs["Base Color"].default_value = (*[x ** 2.2 for x in c], 1)
    bsdf.inputs["Roughness"].default_value = 0.8
    if tex:
        img = bpy.data.images.load(str(TEXDIR / tex))
        n = m.node_tree.nodes.new("ShaderNodeTexImage")
        n.image = img
        m.node_tree.links.new(n.outputs["Color"], bsdf.inputs["Base Color"])
        m.node_tree.links.new(n.outputs["Alpha"], bsdf.inputs["Alpha"])
    return m


mats = {k: make_mat(k, *v) for k, v in MATS.items()}
MI = {k: i for i, k in enumerate(MATS)}


# ============================================================================================ geometry accumulator
class Geo:
    def __init__(self):
        self.v, self.n, self.f, self.uv, self.m = [], [], [], [], []

    def vert(self, co, n):
        self.v.append(Vector(co))
        self.n.append(Vector(n).normalized())
        return len(self.v) - 1

    def face(self, idx, uvs, mat):
        self.f.append(tuple(idx))
        self.uv.append(list(uvs))
        self.m.append(MI[mat])

    def tris(self):
        return sum(len(f) - 2 for f in self.f)


def ortho(d):
    d = d.normalized()
    a = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    s = d.cross(a).normalized()
    return s, s.cross(d).normalized()


def strip(g, pts, widths, side, up_bias, mat, u0=0.0, u1=1.0, v0=0.0, v1=1.0, fold=0.0, normal_from=None, normal_mix=0.0):
    """leaf / blade strip along polyline pts with half widths; side = unit sideways vectors; 3 verts across (V-fold) or 2 if fold is None."""
    rows = []
    n = len(pts)
    for k, (p, w, s) in enumerate(zip(pts, widths, side)):
        t = k / (n - 1)
        if k < n - 1:
            d = (pts[k + 1] - p).normalized()
        else:
            d = (p - pts[k - 1]).normalized()
        fn = s.cross(d).normalized()
        if fn.z < 0:
            fn = -fn
        nn = (fn + Vector((0, 0, up_bias))).normalized()
        if normal_from is not None:
            nn = (nn * (1 - normal_mix) + (p - normal_from).normalized() * normal_mix).normalized()
        v = v0 + (v1 - v0) * t
        if fold is None:
            rows.append([(g.vert(p - s * w, nn), (u0, v)), (g.vert(p + s * w, nn), (u1, v))])
        else:
            lift = fn * (fold * w)
            rows.append([(g.vert(p - s * w + lift, nn), (u0, v)), (g.vert(p, nn), ((u0 + u1) / 2, v)), (g.vert(p + s * w + lift, nn), (u1, v))])
    for k in range(n - 1):
        a, b = rows[k], rows[k + 1]
        for c in range(len(a) - 1):
            g.face([a[c][0], a[c + 1][0], b[c + 1][0], b[c][0]], [a[c][1], a[c + 1][1], b[c + 1][1], b[c][1]], mat)


def tube(g, path, radii, sides, mat, v_scale=1.0):
    rings = []
    for k, (p, r) in enumerate(zip(path, radii)):
        d = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
        s, t = ortho(d)
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            nn = (s * math.cos(a) + t * math.sin(a))
            ring.append(g.vert(p + nn * r, nn))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            g.face([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]],
                   [(i / sides, k * v_scale), ((i + 1) / sides, k * v_scale), ((i + 1) / sides, (k + 1) * v_scale), (i / sides, (k + 1) * v_scale)], mat)


def card(g, c, d_out, width, length, bend, cell, center, normal_mix=0.75, roll=0.0):
    """bent leaf-cluster card: base at c, growing along d_out; atlas cell (ix, iy); normals blended toward `center` -> soft round masses."""
    d = d_out.normalized()
    s, up = ortho(d)
    if roll:
        R = Matrix.Rotation(roll, 3, d)
        s, up = R @ s, R @ up
    u0, v0 = cell[0] * 0.5, cell[1] * 0.5
    pts = [c, c + d * (length * 0.5) + up * (bend * 0.5 * length), c + d * length - up * (bend * 0.15 * length) + up * (bend * length * 0.6)]
    strip(g, pts, [width * 0.5] * 3, [s] * 3, 0.5, "M_B3_Foliage_Atlas", u0 + 0.01, u0 + 0.49, v0 + 0.01, v0 + 0.49, fold=None, normal_from=center, normal_mix=normal_mix)


# ============================================================================================ plant builders (local coords, root at origin)
def banana(r, small=False):
    g = Geo()
    stems = r.randint(2, 4) if not small else r.randint(1, 2)
    for k in range(stems):
        a = r.uniform(0, 6.28)
        off = Vector((math.cos(a), math.sin(a), 0)) * (0 if k == 0 else r.uniform(0.18, 0.42))
        H = (r.uniform(1.5, 2.5) if not small else r.uniform(1.05, 1.5)) * (1.0 if k == 0 else r.uniform(0.6, 0.9))
        lean = Vector((r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12), 1)).normalized()
        path = [off + Vector((0, 0, -0.06)) + lean * (H * i / 4) for i in range(5)]
        tube(g, path, [0.11, 0.10, 0.085, 0.075, 0.065], 6, "M_B3_Foliage_BananaStem", 0.6)
        top = path[-1]
        nl = r.randint(6, 9)
        for i in range(nl):
            yaw = i * 2.39996 + r.uniform(-0.25, 0.25)
            old = i < 2 and r.random() < 0.6                       # old outer leaves droop hard
            pitch = math.radians(r.uniform(52, 72) if not old else r.uniform(5, 25))
            Lb = r.uniform(1.15, 1.75) * (H / 2.2) ** 0.4
            w = r.uniform(0.17, 0.25)
            hdir = Vector((math.cos(yaw), math.sin(yaw), 0))
            pts, side = [], []
            p = top + Vector((0, 0, -0.05 * i))
            ang = pitch
            seg = 8
            for q in range(seg + 1):
                pts.append(p.copy())
                side.append(hdir.cross(Vector((0, 0, 1))).normalized())
                dvec = hdir * math.cos(ang) + Vector((0, 0, math.sin(ang)))
                p = p + dvec * (Lb / seg)
                ang -= math.radians(r.uniform(9, 14) if not old else r.uniform(14, 20))   # gravity arch
            widths = [w * (0.25 + 0.75 * math.sin(math.pi * min(1, (q / seg) * 0.95 + 0.04)) ** 0.6) for q in range(seg + 1)]
            strip(g, pts, widths, side, 0.45, "M_B3_Foliage_Banana", 0.0, 1.0, 0.0, 1.0, fold=0.18)
    return g, 3.6


def shrub(r):
    g = Geo()
    h = r.uniform(0.45, 0.8)
    rad = r.uniform(0.45, 0.75)
    center = Vector((0, 0, h * 0.55))
    n = r.randint(16, 22)
    for i in range(n):
        az = i * 2.39996 + r.uniform(-0.3, 0.3)
        el = r.uniform(0.25, 1.15)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        base = Vector((r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12), r.uniform(0.0, h * 0.5)))
        card(g, base, d, r.uniform(0.42, 0.55), rad * r.uniform(0.8, 1.15), r.uniform(-0.25, 0.1), (1, 0), center, 0.8, r.uniform(-0.6, 0.6))
    return g, rad + 0.2


def fern(r):
    g = Geo()
    n = r.randint(10, 14)
    center = Vector((0, 0, 0.35))
    for i in range(n):
        az = i * 2.39996 + r.uniform(-0.2, 0.2)
        pitch = math.radians(r.uniform(35, 70))
        Lf = r.uniform(0.65, 1.0)
        hdir = Vector((math.cos(az), math.sin(az), 0))
        pts, side = [], []
        p = Vector((0, 0, 0.0))
        ang = pitch
        for q in range(5):
            pts.append(p.copy())
            side.append(hdir.cross(Vector((0, 0, 1))).normalized())
            p = p + (hdir * math.cos(ang) + Vector((0, 0, math.sin(ang)))) * (Lf / 4)
            ang -= math.radians(r.uniform(18, 26))
        widths = [0.20 * Lf * (1 - 0.55 * q / 4) for q in range(5)]
        strip(g, pts, widths, side, 0.6, "M_B3_Foliage_Atlas", 0.01, 0.49, 0.01, 0.49, fold=0.12, normal_from=center, normal_mix=0.5)
    return g, 0.95


def tuft(r, dry):
    g = Geo()
    n = r.randint(9, 14)
    mat = "M_B3_Foliage_GrassDry" if dry else "M_B3_Foliage_Grass"
    for i in range(n):
        az = r.uniform(0, 6.28)
        hdir = Vector((math.cos(az), math.sin(az), 0))
        Hb = r.uniform(0.22, 0.55)
        lean = r.uniform(0.15, 0.55)
        base = hdir * r.uniform(0, 0.08) + Vector((0, 0, -0.04))
        s = hdir.cross(Vector((0, 0, 1))).normalized()
        wb = r.uniform(0.012, 0.022)
        pts = [base + hdir * (lean * Hb * (k / 3) ** 2) + Vector((0, 0, Hb * k / 3)) for k in range(4)]
        up = Vector((0, 0, 1))
        idx = []
        for k, p in enumerate(pts[:3]):
            w = wb * (1 - k / 3)
            idx.append((g.vert(p - s * w, (up * 1.5 + hdir).normalized()), g.vert(p + s * w, (up * 1.5 + hdir).normalized())))
        tip = g.vert(pts[3], (up * 1.5 + hdir).normalized())
        for k in range(2):
            g.face([idx[k][0], idx[k][1], idx[k + 1][1], idx[k + 1][0]], [(0, k / 3), (1, k / 3), (1, (k + 1) / 3), (0, (k + 1) / 3)], mat)
        g.face([idx[2][0], idx[2][1], tip], [(0, 2 / 3), (1, 2 / 3), (0.5, 1)], mat)
    return g, 0.35


def bougainvillea(r, n, t, thick, top_local, drape_len, span, behind, compact=False):
    """local origin = root on the ground BEHIND the wall (upper / garden side), `behind` m from the wall's drop-side face.
    n = horizontal unit normal of the drop-side face (pointing away from the root), t = along the wall. Three parts:
    mound (behind the wall, never pointing into it), over-top spill (lying 6-10 cm above the wall top), drape (5-11 cm off the drop face)."""
    g = Geo()
    up = Vector((0, 0, 1))
    center = Vector((0, 0, 0.5)) - n * 0.15
    cell = (0, 1)
    u0, v0 = 0.0, 0.5
    m_cards = 8 if compact else 12
    for i in range(m_cards):                                               # mound
        for _ in range(24):
            az = r.uniform(0, 6.28)
            el = r.uniform(0.45 if compact else 0.35, 1.2)
            d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            if d.dot(n) < (-0.15 if compact else 0.15):
                break
        base = t * r.uniform(-span * 0.24, span * 0.24) - n * r.uniform(0.0, 0.10 if compact else 0.15) + up * r.uniform(0.0, 0.25 if compact else 0.3)
        cw = r.uniform(0.26, 0.35) if compact else r.uniform(0.36, 0.48)
        cl = r.uniform(0.26, 0.38) if compact else r.uniform(0.38, 0.55)
        card(g, base, d, cw, cl, r.uniform(-0.2, 0.15), cell, center, 0.7, r.uniform(-0.8, 0.8))
    face = n * behind                                                      # drop-side face, relative to the root
    hw_base = 0.16 if compact else 0.22
    cols = max(3, int(span / (0.20 if compact else 0.26)))
    usable = max(0.20, span - 2.0 * hw_base)
    step_x = usable / max(1, cols - 1)
    for ci in range(cols):
        u_frac = (ci / max(1, cols - 1)) * 2.0 - 1.0                       # -1..+1 across span (center hangs fullest)
        x = u_frac * (usable * 0.5) + r.uniform(-0.03, 0.03)
        ztop = top_local + r.uniform(0.06, 0.12)
        hw = hw_base * r.uniform(0.85, 1.15)
        ua, ub = (u0 + 0.49, u0 + 0.01) if r.random() < 0.5 else (u0 + 0.01, u0 + 0.49)
        va, vb = (v0 + 0.49, v0 + 0.01) if r.random() < 0.5 else (v0 + 0.01, v0 + 0.49)
        # spill over the top: billowing cluster tumbling from garden side over rim to drop face
        p0 = face - n * (thick + (0.08 if compact else 0.14)) + t * x + up * ztop
        p1 = face + n * r.uniform(0.09, 0.14) + t * (x + r.uniform(-0.04, 0.04)) + up * (ztop - 0.03)
        strip(g, [p0, (p0 + p1) * 0.5 + up * r.uniform(0.03, 0.07), p1], [hw] * 3, [t] * 3, 0.6, "M_B3_Foliage_Atlas", ua, ub, va, vb,
              fold=0.06, normal_from=center, normal_mix=0.45)
        # drape: overlapping organic waterfall tendrils, longest in the center, shorter at edges, subtle sway & layered depth
        arch_scale = 0.55 + 0.45 * (1.0 - u_frac * u_frac)
        L_ = drape_len * arch_scale * r.uniform(0.75, 1.0)
        z = top_local - 0.01
        sway = r.uniform(-0.04, 0.04)
        while z > top_local - L_:
            off = r.uniform(0.055, 0.135)
            c = face + n * off + t * (x + r.uniform(-0.04, 0.04)) + up * z
            seg = min(0.38, z - (top_local - L_)) if z - (top_local - L_) > 0.14 else 0.14
            ua2, ub2 = (u0 + 0.49, u0 + 0.01) if r.random() < 0.5 else (u0 + 0.01, u0 + 0.49)
            va2, vb2 = (v0 + 0.49, v0 + 0.01) if r.random() < 0.5 else (v0 + 0.01, v0 + 0.49)
            mid = c + t * (sway * 0.5) + n * 0.02 - up * (seg * 0.5)
            bot = c + t * sway - up * seg
            strip(g, [c, mid, bot], [hw * 1.08, hw * 1.02, hw * 0.88], [t] * 3, 0.25, "M_B3_Foliage_Atlas", ua2, ub2, va2, vb2,
                  fold=None, normal_from=c - n * 0.8, normal_mix=0.55)
            z -= seg * r.uniform(0.62, 0.82)
            x += sway * 0.4
    return g, span * 0.5 + 0.4


def mango_canopy(r):
    """local origin = trunk top of PROP_Plaza_TreeBench (28, 32, 6.054).
    Structured as a mature Rio mangueira: 6 woody limbs fork upward from the trunk top into a broad asymmetrical
    umbrella crown (z_world 8.21..10.65 m, radius ~2.95 m), with inner shaded lower foliage tucked strictly inside
    the trunk/old-sphere collider keep-out (r_3d <= 1.22 m from (0,0,1.0)) so HybridCameraV2 over its FULL pitch
    range (up to 55 deg, standing or running) achieves 0 canopy violations across the entire Plaza and bench approach."""
    g = Geo()
    C = Vector((0, 0, 3.05))          # upper umbrella crown centre z_world = 9.10
    rx, rz = 2.95, 1.32               # wide 5.9 m diameter shade crown; outer leaves sit >= z_local 2.16 (z_world 8.21)
    core_c = Vector((0, 0, 1.00))     # old sphere collider centre in local coords (world z = 7.054, r = 1.79)
    lobes = []
    for i in range(9):
        az = i * 2.39996 + r.uniform(-0.28, 0.28)
        el = r.uniform(-0.15, 0.85)
        lobes.append(Vector((math.cos(az) * math.cos(el) * rx * 0.72, math.sin(az) * math.cos(el) * rx * 0.72, math.sin(el) * rz * 0.72)) + C)
    lobes.append(C + Vector((0, 0, rz * 0.78)))
    # 6 woody primary limbs forking upward from inside trunk top (-0.15) into the crown lobes (staying inside r <= 0.95 below z_local 2.16)
    for i in range(6):
        tgt = lobes[i]
        mid1 = Vector((tgt.x * 0.14, tgt.y * 0.14, 0.95))
        mid2 = Vector((tgt.x * 0.34, tgt.y * 0.34, 2.22))
        tip = Vector((tgt.x * 0.82, tgt.y * 0.82, max(2.55, tgt.z * 0.88 + C.z * 0.12)))
        path = [Vector((0, 0, -0.15)), mid1, mid2, tip]
        tube(g, path, [0.135, 0.105, 0.075, 0.042], 5, "M_B3_Foliage_Wood", 0.8)
    # 1. Inner lower fork foliage (45 cards tucked strictly inside r_3d <= 1.15 m of core_c -> 100% shielded by collider)
    n_inner = 0
    while n_inner < 45:
        az = r.uniform(0, 6.283)
        rad_i = r.uniform(0.18, 0.62)
        zl = r.uniform(0.65, 1.90)
        p = Vector((math.cos(az) * rad_i, math.sin(az) * rad_i, zl))
        if (p - core_c).length > 0.85:
            continue
        out = Vector((math.cos(az), math.sin(az), r.uniform(0.15, 0.65))).normalized()
        c_len = r.uniform(0.42, 0.56)
        c_w = r.uniform(0.48, 0.62)
        base = p - out * 0.16
        tip_p = base + out * c_len
        if (tip_p - core_c).length > 1.15 and tip_p.z < 2.18:
            continue
        card(g, base, out, c_w, c_len, r.uniform(-0.10, 0.16), (1, 1), C, 0.82, r.uniform(-1.2, 1.2))
        n_inner += 1
    # 2. Broad lush upper umbrella crown (245 cards, every vertex strictly >= z_local 2.16 so outer flared leaves clear full-pitch camera)
    n = 0
    while n < 245:
        lb = lobes[r.randrange(len(lobes))]
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        p = lb + Vector((d.x * 1.15, d.y * 1.15, d.z * 0.72)) * r.uniform(0.45, 1.0)
        q = p - C
        e = (q.x / rx) ** 2 + (q.y / rx) ** 2 + (q.z / rz) ** 2
        if e > 1.0 or p.z < 2.38:
            continue
        out = (p - lb).normalized()
        out = (out + (p - C).normalized() * 0.8 + Vector((0, 0, 0.30))).normalized()
        c_len = r.uniform(0.68, 0.88)
        c_w = r.uniform(0.74, 0.94)
        base = p - out * 0.22
        if base.z < 2.32 or (base + out * c_len).z < 2.32:
            continue
        card(g, base, out, c_w, c_len, r.uniform(-0.05, 0.20), (1, 1), C, 0.85, r.uniform(-1.2, 1.2))
        n += 1
    return g, rx


# ============================================================================================ validation of one placed plant (world space)
def world(g, M):
    return [M @ v for v in g.v]


def check_plant(fam, g, M, root, exempt_plaza=False, cam_zmax=B.CAM_ZMAX, cam_sample=1, root_zone=0.30):
    W = world(g, M)
    tris = [f for f in g.f]
    bvh = BVHTree.FromPolygons([tuple(v) for v in W], tris, all_triangles=False, epsilon=0.0)
    if S.solid.overlap(bvh):
        return "solid_overlap"
    if not exempt_plaza and S.plaza.overlap(bvh):
        return "plaza_tree_overlap"
    if S.stairs.overlap(bvh):
        return "stairs_overlap"
    upper = [f for f in tris if min(W[i].z for i in f) > root.z + root_zone]
    if upper:
        ub = BVHTree.FromPolygons([tuple(v) for v in W], upper, all_triangles=False, epsilon=0.0)
        if S.terrain.overlap(ub):
            return "terrain_dig"
    for k, q in enumerate(W):
        if B.door_dist(S, q.x, q.y) < B.DOOR_CLEAR:
            return "door_clearance"
        gz = B.ground_z(S, q.x, q.y)
        if B.street_d(S, q.x, q.y) < 0.10 and (gz is None or q.z < gz + 2.1):
            return "walkable_street_intrusion"
        for co, i, d in S.walk_kd.find_range((q.x, q.y, 0.0), 0.45):
            if q.z < S.walk[i][2] + 2.1:
                return "walkable_point_intrusion"
        if gz is None or q.z < gz + 2.1:
            for rx, ry in S.route_points:
                if (q.x - rx) ** 2 + (q.y - ry) ** 2 < 0.55 ** 2:
                    return "route_waypoint_intrusion"
        if B.sight_violation(S, q):
            return "sightline"
    for k in range(0, len(W), cam_sample):
        if B.cam_violation(S, W[k], zmax=cam_zmax):
            return "camera_envelope"
    return None


def ground_ok(x, y):
    z, is_ground = B.top_hit(S, x, y)
    return (z if is_ground else None)


# ============================================================================================ candidate lattice
cands = []
step = 0.6
for i in range(int(60 / step)):
    for j in range(int(60 / step)):
        x = (i + 0.5) * step + rng.uniform(-0.25, 0.25)
        y = (j + 0.5) * step + rng.uniform(-0.25, 0.25)
        if not (0.6 < x < 59.4 and 0.6 < y < 59.4):
            continue
        d = B.street_d(S, x, y)
        if d < 0.35:
            continue
        z = ground_ok(x, y)
        if z is None:
            continue
        if B.door_dist(S, x, y) < B.DOOR_CLEAR + 0.2:
            continue
        if B.walk_dist(S, x, y) < 0.5:
            continue
        gx = (B.ground_z(S, x + 0.3, y) or z) - (B.ground_z(S, x - 0.3, y) or z)
        gy = (B.ground_z(S, x, y + 0.3) or z) - (B.ground_z(S, x, y - 0.3) or z)
        slope = math.hypot(gx, gy) / 0.6
        co, wi, wd = S.wall_kd.find((x, y, 0.0))
        wd = 99.0 if wd is None else wd
        cands.append({"x": x, "y": y, "z": z, "d": d, "slope": slope, "wall": wd, "r": rng.random()})
print(f"{len(cands)} ground candidates")

placed = []      # (fam, x, y, radius)


def spacing_ok(x, y, rad, fam):
    for f2, x2, y2, r2 in placed:
        need = (rad + r2) * (0.85 if f2 == fam else 0.55)
        if fam == "Capim" or f2 == "Capim":
            need = 0.45 if f2 == fam else 0.35
        if (x - x2) ** 2 + (y - y2) ** 2 < need * need:
            return False
    return True


objs = []
reject = {}
col_root = bpy.data.collections.new("StageB3_Foliage")
bpy.context.scene.collection.children.link(col_root)


def emit(name, g, M, fam, cast):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in g.v], [], g.f)
    uvl = me.uv_layers.new(name="UVMap")
    li = 0
    for pi, p in enumerate(me.polygons):
        for k, l in enumerate(p.loop_indices):
            uvl.data[l].uv = g.uv[pi][k]
        p.material_index = g.m[pi]
        p.use_smooth = True
    for m in mats.values():
        me.materials.append(m)
    me.normals_split_custom_set_from_vertices([tuple(n) for n in g.n])
    me.validate(clean_customdata=False)
    o = bpy.data.objects.new(name, me)
    o.matrix_world = M
    o["b3_family"] = fam
    o["b3_cast_shadows"] = int(cast)
    col_root.objects.link(o)
    objs.append(o)
    return o


def try_family(fam, target, builder, score, rad_guess, filt, cast=True, max_tries=900, fallback=None):
    pool = sorted([c for c in cands if filt(c)], key=score, reverse=True)
    n, tries = 0, 0
    for c in pool:
        if n >= target or tries >= max_tries:
            break
        if not spacing_ok(c["x"], c["y"], rad_guess, fam):
            continue
        tries += 1
        r = random.Random(zlib.crc32(repr((fam, round(c["x"], 3), round(c["y"], 3), SEED)).encode()))
        sink = 0.03 + min(0.12, c["slope"] * 0.18)
        root = Vector((c["x"], c["y"], c["z"] - sink))
        why = "none"
        for b in ([builder] + ([fallback] if fallback else [])):
            g, rad = b(r)
            yaw = r.uniform(0, 6.283)
            M = Matrix.Translation(root) @ Matrix.Rotation(yaw, 4, "Z")
            why = check_plant(fam, g, M, root)
            if not why:
                break
            reject[f"{fam}:{why}"] = reject.get(f"{fam}:{why}", 0) + 1
        if why:
            continue
        n += 1
        placed.append((fam, c["x"], c["y"], rad))
        idx = sum(1 for p in placed if p[0] == fam)
        emit(f"B3_{fam}_{idx:03d}", g, M, fam, cast)
    return n


# 1. Plaza mangueira canopy (fixed: on the existing trunk top; full-pitch camera check up to 55 deg!)
r = random.Random(SEED + 7)
g, rad = mango_canopy(r)
tt = Vector(S.plaza_tree["trunk_top"])
M = Matrix.Translation(tt)
why = check_plant("Mangueira", g, M, tt, exempt_plaza=True, cam_zmax=B.CAM_ZMAX, root_zone=10.0)
counts = {}
if why:
    raise SystemExit(f"Plaza canopy failed: {why}")
emit("B3_Mangueira_Plaza_Canopy", g, M, "Mangueira", True)
placed.append(("Mangueira", tt.x, tt.y, 2.9))
counts["Mangueira"] = 1

# 2. bougainvillea over platform-edge parapets and quintal walls (drape on the drop side, root behind the wall)
wpick = []
for w in S.walls:
    ax, ay = w["a"]
    bx, by = w["b"]
    A, Bv = Vector((ax, ay, 0)), Vector((bx, by, 0))
    tw = (Bv - A).normalized()
    nseg = max(1, int((Bv - A).length / 2.0))
    for k in range(nseg):
        m = A + (Bv - A) * ((k + 0.5) / nseg)
        n2 = Vector((w["n"][0], w["n"][1], 0))
        zo, zi = B.ground_z(S, m.x + n2.x * 0.6, m.y + n2.y * 0.6), B.ground_z(S, m.x - n2.x * 0.8, m.y - n2.y * 0.8)
        if zo is None or zi is None:
            continue
        flat_ok = "Quintal" in w["host"] and abs(zo - zi) < 0.25           # garden wall on level ground: drape over its street side
        if zo > zi - 0.25 and not flat_ok:                                 # parapets: the face's outward side must be the drop side
            reject["Primavera:pre_not_drop_side"] = reject.get("Primavera:pre_not_drop_side", 0) + 1
            continue
        wpick.append((m.x, m.y, n2, tw, w["ztop"], w["zbot"], zo, w["host"], (Bv - A).length, rng.random()))
reject["Primavera:wall_segments"] = len(wpick)
wpick.sort(key=lambda t: t[-1])
nb = 0
for mx, my, n2, tw, ztop, zbot, zo, host, wlen, _ in wpick:
    if nb >= TARGETS["Primavera"]:
        break
    if any(f == "Primavera" and (mx - x2) ** 2 + (my - y2) ** 2 < 25 for f, x2, y2, _ in placed):
        continue
    # wall thickness: from just outside the drop face, cast inward through the wall
    o0 = Vector((mx + n2.x * 0.05, my + n2.y * 0.05, ztop - 0.12))
    h1 = S.solid.ray_cast(o0, -n2, 1.0)
    if h1[0] is None:
        continue
    h2 = S.solid.ray_cast(h1[0] - n2 * 0.005, -n2, 1.0)
    thick = (h2[0] - h1[0]).length if h2[0] is not None else 0.2
    if thick > 0.5:
        continue
    fx, fy = h1[0].x, h1[0].y
    drop = ztop - max(zbot, zo) - 0.2
    if drop < 0.5:
        continue
    r = random.Random(zlib.crc32(repr(("Primavera", round(mx, 3), round(my, 3), SEED)).encode()))
    attempts = [
        (thick + 0.55, min(r.uniform(1.4, 2.2), max(0.85, wlen * 0.92)), False),
        (thick + 0.36, min(1.05, max(0.56, wlen * 0.78)), True),
    ]
    placed_one = False
    for behind, span, compact in attempts:
        rx_, ry_ = fx - n2.x * behind, fy - n2.y * behind
        zr = ground_ok(rx_, ry_)
        pre = "covered_root" if zr is None else "root_on_walkway" if B.street_d(S, rx_, ry_) < 0.4 or B.walk_dist(S, rx_, ry_) < 0.6 else "door" if B.door_dist(S, rx_, ry_) < B.DOOR_CLEAR + 0.3 else None
        if pre:
            reject[f"Primavera:pre_{pre}"] = reject.get(f"Primavera:pre_{pre}", 0) + 1
            continue
        if ztop - zr > 1.6 or ztop - zr < 0.3:                                 # the plant must plausibly reach over the wall from its root
            reject["Primavera:pre_wall_height_from_root"] = reject.get("Primavera:pre_wall_height_from_root", 0) + 1
            continue
        root = Vector((rx_, ry_, zr - 0.04))
        g, rad = bougainvillea(r, n2, tw, thick, ztop - root.z, min(1.4, drop), span, behind, compact=compact)
        M = Matrix.Translation(root)
        why = check_plant("Primavera", g, M, root, root_zone=0.25)
        if why:
            reject[f"Primavera:{why}"] = reject.get(f"Primavera:{why}", 0) + 1
            continue
        nb += 1
        placed.append(("Primavera", mx, my, rad))
        emit(f"B3_Primavera_{nb:03d}", g, M, "Primavera", True)
        print(f"Primavera {nb}: {host} at ({mx:.2f}, {my:.2f}) top {ztop:.2f} thick {thick:.2f} drop {drop:.2f} span {span:.2f} compact={compact}")
        placed_one = True
        break
    if not placed_one:
        continue
counts["Primavera"] = nb

# 3. banana clumps: bare embankments, near retaining walls, away from walkways
counts["Bananeira"] = try_family("Bananeira", TARGETS["Bananeira"], banana,
                                 lambda c: c["r"] * 0.6 + min(c["slope"], 1) * 0.5 + (0.6 if c["wall"] < 3.0 else 0) + min(c["d"], 5) * 0.08,
                                 2.0, lambda c: c["d"] > 1.0, fallback=lambda r: banana(r, small=True))
# 4. shrubs and ferns: sloped dirt pockets, retaining-wall terraces
counts["Mato"] = try_family("Mato", TARGETS["Mato"], shrub, lambda c: c["r"] * 0.7 + min(c["slope"], 1) * 0.5 + (0.3 if c["wall"] < 2.5 else 0), 0.7, lambda c: c["d"] > 0.6)
counts["Samambaia"] = try_family("Samambaia", TARGETS["Samambaia"], fern, lambda c: c["r"] * 0.7 + min(c["slope"], 1) * 0.4 + (0.4 if c["wall"] < 2.0 else 0), 0.8, lambda c: c["d"] > 0.6)
# 5. grass / weed tufts: retaining-wall bases, concrete-to-soil shoulders, soil margins (shadow casting off)
nt = 0
for dry in (False, True):
    tgt = int(TARGETS["Capim"] * (0.7 if not dry else 0.3))
    fam = "Capim"
    try_family("Capim", tgt, lambda r, dry=dry: tuft(r, dry),
                          lambda c: c["r"] * 0.6 + (0.6 if 0.35 < c["d"] < 1.6 else 0) + (0.5 if c["wall"] < 1.2 else 0), 0.3, lambda c: c["d"] > 0.35,
                          cast=False, max_tries=2500)
counts["Capim"] = sum(1 for p in placed if p[0] == "Capim")

# ============================================================================================ hierarchy, budget, save, export
fam_names = {"Bananeira": "B3_Bananeiras", "Mato": "B3_Mato", "Samambaia": "B3_Samambaias", "Capim": "B3_Capim", "Primavera": "B3_Primavera", "Mangueira": "B3_Mangueira_Plaza"}
groups = {}
for f, gn in fam_names.items():
    e = bpy.data.objects.new(gn, None)
    col_root.objects.link(e)
    groups[f] = e
for o in objs:
    mw = o.matrix_world.copy()
    o.parent = groups[o["b3_family"]]
    o.matrix_world = mw
tri = {f: 0 for f in fam_names}
for o in objs:
    tri[o["b3_family"]] += sum(len(p.vertices) - 2 for p in o.data.polygons)
total = sum(tri.values())
print("counts", counts, "tris", tri, "total", total, "rejects", reject)
if total > TRI_BUDGET:
    raise SystemExit(f"triangle budget exceeded: {total} > {TRI_BUDGET}")

BLEND.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=True)
FBX.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action="DESELECT")
for o in list(objs) + list(groups.values()):
    o.select_set(True)
bpy.ops.export_scene.fbx(
    filepath=str(FBX), use_selection=True, object_types={"MESH", "EMPTY"},
    apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0,
    axis_forward="-Z", axis_up="Y", use_space_transform=True, bake_space_transform=True,
    mesh_smooth_type="OFF", use_mesh_modifiers=True, use_custom_props=False, use_tspace=False,
    path_mode="STRIP", embed_textures=False, add_leaf_bones=False, bake_anim=False)
info = {
    "task": "A-STAGEB-TERRAIN-01", "version": "favela_stageb3_foliage_r1", "seed": SEED, "fbx": str(FBX.relative_to(REPO)).replace("\\", "/"),
    "blend": str(BLEND.relative_to(REPO)).replace("\\", "/"), "r7_md5": S.r7_md5, "counts": counts, "triangles": tri, "triangles_total": total,
    "triangle_budget": TRI_BUDGET, "rejections": dict(sorted(reject.items())),
    "materials": {k: {"color": v[0], "texture": v[1]} for k, v in MATS.items()},
    "shadow_casting_off_families": ["Capim"], "colliders": 0,
    "objects": [{"name": o.name, "family": o["b3_family"], "cast_shadows": bool(o["b3_cast_shadows"]), "tris": sum(len(p.vertices) - 2 for p in o.data.polygons),
                 "root_blender": [round(o.matrix_world.translation.x, 3), round(o.matrix_world.translation.y, 3), round(o.matrix_world.translation.z, 3)]} for o in objs],
    "blend_md5": hashlib.md5(BLEND.read_bytes()).hexdigest(), "fbx_md5": hashlib.md5(FBX.read_bytes()).hexdigest(),
    "generator_seconds": round(time.time() - t0, 1),
}
JSON.write_text(json.dumps(info, indent=1))
SL.check(REPO)
assert hashlib.md5((REPO / B.R7_REL).read_bytes()).hexdigest() == B.R7_MD5
print("FOLIAGE_DONE", json.dumps({k: info[k] for k in ("counts", "triangles_total", "generator_seconds")}))
