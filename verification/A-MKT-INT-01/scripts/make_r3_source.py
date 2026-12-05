"""A-MKT-INT-01: derive IntegratedR3 MktV2 from IntegratedR2 (Blender 5.3, background). Implements the Owner-approved Alternative A
(classic Brazilian neighborhood grocery) inside the existing Mercadinho shell.

    blender -b --factory-startup --python-exit-code 1 --python make_r3_source.py -- \
        --r2 blend/active/favela_neighborhood_composition_v2_integrated_r2.blend \
        --out blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend --log verification/A-MKT-INT-01/data/r3_source_edit_log.json

Shell edit (BLD_M1_Mercadinho_Shell, one object, 126 disconnected quads in R2):
  * kept bit-identical: faces 0-77 (foundation, floor slab, outer walls, shopfront lintel, sign board, roof slab, parapets) and faces 120-125
    (C1 corrected east door panel, x 48.94-49.005);
  * removed: faces 78-95 (west counter + shelf runs 1/2, F2/F4), 96-107 (coolers 1/2, F3), 108-113 (solid partition box, no real opening) and
    114-119 (door slab embedded in the partition);
  * added: partition y 17.50-17.70 rebuilt with a real 0.90 x 2.10 m stockroom opening at x 44.20-45.10 (header z 3.15-3.55), welded quads
    without T-junctions; faces hidden against the floor slab, roof slab and side walls are omitted (no coincident pairs);
  * the now-unused BO_Furniture material slot is dropped (BO_Shutter stays: the preserved sign board uses it); every kept face keeps its material by name.
New fixture objects (collection MKT_Interior_V2, flat-shaded box blockout, no bottom faces on floor/shelf contact, >= 0.02 m from walls):
  counter (L, west), behind-counter shelving, gondolas A/B, coolers (3), east wall shelving, produce stand, stockroom shelving + crates.
Revision 1 (Owner Play Mode tweaks): the produce stand moves outside, onto the shop frontage against the solid east part of the front wall
(x 45.72-46.68, right beside the 5.20 m opening, west of the route self-test wall-collision capsule at x 47.2 (arrive tolerance 0.15, r 0.30) and clear of the
route's diagonal from that wall stop to the roof-stair approach); the cash register moves onto the
long counter leg directly in front of the shopkeeper's behind-counter aisle (bread case shortened and shifted north to make room).
Never overwrites an existing output.
"""
import hashlib, json, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("r2", "out", "log")}
R2_MD5 = "ff6f234f62e29eb3bd38784a65a9919e"
md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest()
assert md5(A["r2"]) == R2_MD5, "R2 source checksum changed"
assert A["out"].name == "favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend" and A["out"].parent.name == "active"
assert not A["out"].exists(), f"refusing to overwrite {A['out']}"
bpy.ops.wm.open_mainfile(filepath=str(A["r2"]))

SHELL = "BLD_M1_Mercadinho_Shell"
F0 = 1.05            # interior finished floor (floor slab top)
CEIL = 3.55          # roof slab underside (ceiling 2.50)
LOG = {"task": "A-MKT-INT-01", "source": {"file": A["r2"].name, "md5": R2_MD5}, "shell": {}, "objects": {}}


# ------------------------------------------------------------------ geometry helpers
class Builder:
    """Welded vertex pool + faces with material names; boxes are connected components (one loose part per box)."""
    def __init__(self):
        self.v, self.vi, self.f, self.units, self.scope = [], {}, [], [], None

    def vert(self, p):
        k = (self.scope,) + tuple(round(c, 6) for c in p)   # welded within one box only (scope), so every box stays its own loose part
        if k not in self.vi:
            self.vi[k] = len(self.v); self.v.append(k[1:])
        return self.vi[k]

    def face(self, pts, mat):
        self.f.append(([self.vert(p) for p in pts], mat))

    def hexa(self, b, t, mat, omit=(), unit=None):
        """b, t: 4 bottom / 4 top corners in order (x0y0, x1y0, x1y1, x0y1). Faces wound outward."""
        F = {"-Z": [b[0], b[3], b[2], b[1]], "+Z": [t[0], t[1], t[2], t[3]], "-Y": [b[0], b[1], t[1], t[0]],
             "+X": [b[1], b[2], t[2], t[1]], "+Y": [b[2], b[3], t[3], t[2]], "-X": [b[3], b[0], t[0], t[3]]}
        self.scope = len(self.units)
        for k, pts in F.items():
            if k not in omit:
                self.face(pts, mat)
        self.scope = None
        xs = [p[0] for p in b + t]; ys = [p[1] for p in b + t]; zs = [p[2] for p in b + t]
        self.units.append({"unit": unit or mat, "min": [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4)],
                           "max": [round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)], "omit": sorted(omit)})

    def box(self, x0, x1, y0, y1, z0, z1, mat, omit=("-Z",), unit=None):
        assert x1 > x0 and y1 > y0 and z1 > z0, (x0, x1, y0, y1, z0, z1)
        b = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
        t = [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        self.hexa(b, t, mat, omit, unit)

    def sloped(self, x0, x1, y0, y1, z0, zf, zb, mat, omit=("-Z",), unit=None):
        """Box whose top slopes from zf at y0 (front, toward the room) to zb at y1 (back)."""
        b = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
        t = [(x0, y0, zf), (x1, y0, zf), (x1, y1, zb), (x0, y1, zb)]
        self.hexa(b, t, mat, omit, unit)


def link_object(name, bld, coll):
    mats = []
    for _, m in bld.f:
        if m not in mats:
            mats.append(m)
    me = bpy.data.meshes.new(name + "_mesh")
    me.from_pydata([Vector(p) for p in bld.v], [], [f for f, _ in bld.f])
    for m in mats:
        me.materials.append(bpy.data.materials[m])
    for poly, (_, m) in zip(me.polygons, bld.f):
        poly.material_index = mats.index(m); poly.use_smooth = False
    # planar per-face UVs in metres (dominant-axis projection) for later texturing; flat colours in Stage A
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co[a], co[b])
    me.validate(); me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    LOG["objects"][name] = {"faces": len(me.polygons), "verts": len(me.vertices), "materials": mats, "units": bld.units}
    return ob


RNG = random.Random(20261205)
GOODS = ["M_Plastic_Red", "NEW_Cloth_Yellow", "NEW_Tank_Blue", "NEW_Cloth_White", "M_Plastic_Blue", "NEW_Cloth_Red", "BO_TreeLeaf",
         "M_Fabric_Yellow", "NEW_Door_Wood"]


def goods_row_y(bld, x0, x1, y0, y1, z, hmax, unit, palette=GOODS):
    """Stocked-goods silhouettes along a shelf running in Y (depth in X): blocks of varying width/height, 0.02 gaps, no bottom faces."""
    y = y0 + 0.03
    while True:
        w = RNG.choice([0.14, 0.18, 0.22, 0.26, 0.30]); h = RNG.uniform(0.55, 1.0) * hmax
        if y + w > y1 - 0.03:
            break
        bld.box(x0, x1, y, y + w, z, z + h, RNG.choice(palette), unit=unit)
        y += w + 0.025


def goods_row_x(bld, x0, x1, y0, y1, z, hmax, unit, palette=GOODS):
    """Same as goods_row_y for shelves running in X (depth in Y)."""
    x = x0 + 0.03
    while True:
        w = RNG.choice([0.14, 0.18, 0.22, 0.26, 0.30]); h = RNG.uniform(0.55, 1.0) * hmax
        if x + w > x1 - 0.03:
            break
        bld.box(x, x + w, y0, y1, z, z + h, RNG.choice(palette), unit=unit)
        x += w + 0.025


# ------------------------------------------------------------------ 1. shell: remove fixtures + solid partition, rebuild partition with opening
sh = bpy.data.objects[SHELL]; me = sh.data
assert me.users == 1 and len(me.polygons) == 126
mw = sh.matrix_world
assert all(abs(mw[i][j] - (1.0 if i == j else 0.0)) < 1e-9 for i in range(4) for j in range(4)), "shell transform not identity"
slot = [m.name for m in me.materials]
KEEP = list(range(0, 78)) + list(range(120, 126))
REMOVED = {"counter_and_shelf_runs": list(range(78, 96)), "coolers": list(range(96, 108)), "partition_box": list(range(108, 114)),
           "partition_door_slab": list(range(114, 120))}
removed_mats = {k: sorted({slot[me.polygons[i].material_index] for i in v}) for k, v in REMOVED.items()}
assert removed_mats == {"counter_and_shelf_runs": ["BO_Furniture"], "coolers": ["BO_Shutter"], "partition_box": ["BO_Wall_ochre"],
                        "partition_door_slab": ["BO_Door"]}, removed_mats
kept = [([tuple(me.vertices[v].co) for v in me.polygons[i].vertices], slot[me.polygons[i].material_index], me.polygons[i].use_smooth) for i in KEEP]

pb = Builder()
W = "BO_Wall_ochre"
YS, YN, XW, XE, DX0, DX1, ZH = 17.50, 17.70, 39.80, 48.70, 44.20, 45.10, 3.15
for y, sgn in ((YS, -1), (YN, +1)):   # south face (normal -Y) and north face (normal +Y): 5 welded quads each, no T-junctions
    quads = [(XW, DX0, F0, ZH), (DX1, XE, F0, ZH), (XW, DX0, ZH, CEIL), (DX0, DX1, ZH, CEIL), (DX1, XE, ZH, CEIL)]
    for x0, x1, z0, z1 in quads:
        pts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        pb.face(pts if sgn < 0 else pts[::-1], W)
pb.face([(DX0, YS, F0), (DX0, YN, F0), (DX0, YN, ZH), (DX0, YS, ZH)], W)     # west reveal, normal +X
pb.face([(DX1, YN, F0), (DX1, YS, F0), (DX1, YS, ZH), (DX1, YN, ZH)], W)     # east reveal, normal -X
pb.face([(DX0, YS, ZH), (DX0, YN, ZH), (DX1, YN, ZH), (DX1, YS, ZH)], W)     # header soffit, normal -Z

new_slots = []
for _, m, _ in kept:
    if m not in new_slots:
        new_slots.append(m)
verts, faces, fmat, fsmooth = [], [], [], []
for pts, m, sm in kept:   # kept faces stay disconnected quads with their exact coordinates
    faces.append(list(range(len(verts), len(verts) + len(pts)))); verts += pts; fmat.append(m); fsmooth.append(sm)
base = len(verts)
verts += [tuple(p) for p in pb.v]
for f, m in pb.f:
    faces.append([base + i for i in f]); fmat.append(m); fsmooth.append(False)
old_name = me.name
me2 = bpy.data.meshes.new(old_name + "_r3")
me2.from_pydata([Vector(p) for p in verts], [], faces)
for m in new_slots:
    me2.materials.append(bpy.data.materials[m])
for poly, m, sm in zip(me2.polygons, fmat, fsmooth):
    poly.material_index = new_slots.index(m); poly.use_smooth = sm
me2.validate(); me2.update()
sh.data = me2
bpy.data.meshes.remove(me)
me2.name = old_name
LOG["shell"] = {"r2_faces": 126, "kept_faces_r2_index": KEEP, "removed_faces_r2_index": REMOVED, "removed_materials": removed_mats,
                "added_partition_faces": len(pb.f), "r3_faces": len(me2.polygons), "material_slots_r2": slot, "material_slots_r3": new_slots,
                "doorway": {"x": [DX0, DX1], "clear_width": round(DX1 - DX0, 3), "clear_height": round(ZH - F0, 3), "y": [YS, YN]}}

# ------------------------------------------------------------------ 2. fixtures
coll = bpy.data.collections.new("MKT_Interior_V2")
bpy.context.scene.collection.children.link(coll)
P = "BLD_M1_Mercadinho_Int_"

# 2a. L-shaped checkout counter (west wall), 1.00 m high, 0.68 m deep + 0.02 laminate overhang; behind-counter work aisle 0.75 m
c = Builder()
LX0, LX1, LY0, LY1 = 40.87, 41.55, 14.35, 16.35        # long leg (N-S), faces the sales floor (east)
SX0, SY1 = 39.82, 15.03                                  # short leg (E-W) x 39.82-40.87, y 14.35-15.03, faces the shopfront (south)
c.box(LX0, LX1, LY0, LY1, F0, 2.02, "NEW_Wood", omit=("-Z", "+Z"), unit="counter_long_body")
c.box(SX0, LX0, LY0, SY1, F0, 2.02, "NEW_Wood", omit=("-Z", "+Z", "+X"), unit="counter_short_body")
c.box(LX0, LX1 + 0.02, LY0 - 0.02, LY1 + 0.02, 2.02, 2.05, "NEW_Frame_White", omit=(), unit="counter_long_top")
c.box(SX0, LX0, LY0 - 0.02, SY1, 2.02, 2.05, "NEW_Frame_White", omit=("+X",), unit="counter_short_top")
# 12 mm accent boards on the customer faces (back faces omitted: they would coincide with the body faces)
c.box(LX1, LX1 + 0.012, LY0 + 0.10, LY1 - 0.10, 1.10, 1.95, "BO_Furniture", omit=("-X",), unit="counter_front_panel")
c.box(SX0 + 0.10, LX0 - 0.10, LY0 - 0.012, LY0, 1.10, 1.95, "BO_Furniture", omit=("+Y",), unit="counter_front_panel")
# cash register (Revision 1): long leg, directly in front of the shopkeeper standing in the behind-counter aisle (x 40.12-40.87, y >= 15.03);
# keys low on the shopkeeper side (west), display rising toward the customer side (east); scale stays on the short leg toward the street
c.box(40.95, 41.35, 15.12, 15.44, 2.05, 2.17, "NEW_Metal_Dark", unit="register_base")
c.hexa([(41.00, 15.17, 2.17), (41.30, 15.17, 2.17), (41.30, 15.39, 2.17), (41.00, 15.39, 2.17)],
       [(41.00, 15.17, 2.22), (41.30, 15.17, 2.30), (41.30, 15.39, 2.30), (41.00, 15.39, 2.22)], "M_Rubber_Black", omit=("-Z",), unit="register_keys_display")
c.box(40.20, 40.56, 14.47, 14.79, 2.05, 2.12, "NEW_Frame_Alu", unit="scale_base")
c.box(40.24, 40.52, 14.51, 14.75, 2.12, 2.135, "M_Plastic_OffWhite", unit="scale_plate")
# low glass display / bread case on the long leg (Revision 1: north part of the leg, 0.20 m clear of the register)
c.box(40.93, 41.49, 15.64, 16.29, 2.05, 2.40, "M_Glass_Window", unit="bread_case_glass")
for i, (y0, y1) in enumerate([(15.69, 15.95), (15.99, 16.24)]):
    c.box(40.99 + 0.02 * (i % 2), 41.40, y0, y1, 2.05, 2.05 + 0.08 + 0.02 * (i % 3), "NEW_Door_Wood" if i % 2 == 0 else "M_Fabric_Yellow",
          unit="bread_case_goods")
link_object(P + "Counter", c, coll)

# 2b. compact behind-counter wall shelving (west wall), 0.30 deep, 2.00 high
s = Builder()
BX0, BX1, BY0, BY1 = 39.82, 40.12, 15.10, 17.20
s.box(BX0, BX1, BY0, BY0 + 0.025, F0, 3.05, "BO_Wood", unit="shelf_side")
s.box(BX0, BX1, BY1 - 0.025, BY1, F0, 3.05, "BO_Wood", unit="shelf_side")
s.box(BX0, BX0 + 0.015, BY0 + 0.025, BY1 - 0.025, F0, 3.05, "BO_Wood", omit=("-Z", "-Y", "+Y"), unit="shelf_back")
for z in (1.10, 1.50, 1.90, 2.30, 2.70, 3.03):
    s.box(BX0 + 0.015, BX1, BY0 + 0.025, BY1 - 0.025, z, z + 0.02, "BO_Wood", omit=("-X", "-Y", "+Y"), unit="shelf_board")
    if z < 3.0:
        goods_row_y(s, BX0 + 0.04, BX1 - 0.03, BY0 + 0.025, BY1 - 0.025, z + 0.02, 0.30, "shelf_goods")
link_object(P + "CounterShelf", s, coll)

# 2c. two island gondolas (N-S), 0.60 x 2.00 x 1.40, double-sided, 4 tiers per side
GY0, GY1 = 14.10, 16.10
for name, gx0 in (("Gondola_A", 42.97), ("Gondola_B", 45.12)):
    g = Builder(); gx1 = gx0 + 0.60; xc = (gx0 + gx1) / 2
    g.box(gx0 + 0.04, gx1 - 0.04, GY0 + 0.04, GY1 - 0.04, F0, 1.15, "NEW_Metal_Dark", omit=("-Z", "+Z"), unit="gondola_plinth")
    g.box(gx0, gx1, GY0, GY0 + 0.03, F0, 2.40, "NEW_Frame_White", unit="gondola_end")
    g.box(gx0, gx1, GY1 - 0.03, GY1, F0, 2.40, "NEW_Frame_White", unit="gondola_end")
    g.box(xc - 0.02, xc + 0.02, GY0 + 0.03, GY1 - 0.03, 1.15, 2.45, "NEW_Frame_White", omit=("-Z", "-Y", "+Y"), unit="gondola_spine")
    for z, depth in ((1.15, 0.28), (1.50, 0.25), (1.85, 0.25), (2.20, 0.22)):
        g.box(xc - 0.02 - depth, xc - 0.02, GY0 + 0.03, GY1 - 0.03, z, z + 0.02, "NEW_Frame_White", omit=("+X", "-Y", "+Y"), unit="gondola_shelf")
        g.box(xc + 0.02, xc + 0.02 + depth, GY0 + 0.03, GY1 - 0.03, z, z + 0.02, "NEW_Frame_White", omit=("-X", "-Y", "+Y"), unit="gondola_shelf")
        hmax = 0.20 if z > 2.1 else 0.28
        goods_row_y(g, xc - 0.02 - depth + 0.02, xc - 0.04, GY0 + 0.03, GY1 - 0.03, z + 0.02, hmax, "gondola_goods")
        goods_row_y(g, xc + 0.04, xc + 0.02 + depth - 0.02, GY0 + 0.03, GY1 - 0.03, z + 0.02, hmax, "gondola_goods")
    link_object(P + name, g, coll)

# 2d. three glass-front upright beverage coolers (east wall), 0.68 deep x 0.70 wide x 1.90 high
k = Builder()
FX, BXc = 47.98, 48.66
BOTTLES = ["NEW_Tank_Blue", "M_Plastic_Red", "NEW_Cloth_Yellow", "BO_TreeLeaf"]
for i, (y0, y1) in enumerate([(14.40, 15.10), (15.14, 15.84), (15.88, 16.58)]):
    u = f"cooler_{i + 1}"
    k.box(FX, BXc, y0, y0 + 0.04, F0, 2.95, "M_Plastic_Red", unit=u + "_side")
    k.box(FX, BXc, y1 - 0.04, y1, F0, 2.95, "M_Plastic_Red", unit=u + "_side")
    k.box(FX, BXc, y0 + 0.04, y1 - 0.04, 2.75, 2.95, "M_Plastic_Red", omit=("-Y", "+Y"), unit=u + "_top")
    k.box(FX, BXc, y0 + 0.04, y1 - 0.04, F0, 1.15, "NEW_Metal_Dark", omit=("-Z", "-Y", "+Y"), unit=u + "_base")
    k.box(BXc - 0.04, BXc, y0 + 0.04, y1 - 0.04, 1.15, 2.75, "NEW_Frame_White", omit=("-Z", "+Z", "-Y", "+Y"), unit=u + "_back")
    k.box(FX - 0.01, FX, y0 + 0.08, y1 - 0.08, 2.82, 2.92, "NEW_Sign_Board", omit=("+X",), unit=u + "_header_plaque")
    # glass door (single pane facing the room) with aluminium frame strips in front of the carcass
    k.face([(FX + 0.005, y1 - 0.04, 1.15), (FX + 0.005, y0 + 0.04, 1.15), (FX + 0.005, y0 + 0.04, 2.75), (FX + 0.005, y1 - 0.04, 2.75)], "M_Glass_Window")
    k.units.append({"unit": u + "_glass", "min": [FX + 0.005, y0 + 0.04, 1.15], "max": [FX + 0.005, y1 - 0.04, 2.75], "omit": []})
    for (a0, a1, z0, z1) in ((y0, y0 + 0.05, 1.10, 2.80), (y1 - 0.05, y1, 1.10, 2.80), (y0 + 0.05, y1 - 0.05, 1.10, 1.18), (y0 + 0.05, y1 - 0.05, 2.72, 2.80)):
        rail = a0 > y0 + 0.01                      # rails butt against the stiles: their end faces would coincide with the stile faces
        k.box(FX - 0.02, FX, a0, a1, z0, z1, "NEW_Frame_Alu", omit=("+X", "-Y", "+Y") if rail else ("+X",), unit=u + "_frame")
    for j, z in enumerate((1.15, 1.55, 1.95, 2.35)):
        if j > 0:
            k.box(FX + 0.06, BXc - 0.04, y0 + 0.04, y1 - 0.04, z, z + 0.015, "NEW_Frame_Alu", omit=("+X", "-Y", "+Y"), unit=u + "_shelf")
        zt = z + (0.015 if j > 0 else 0.0)
        for row, (rx0, rx1) in enumerate(((FX + 0.10, FX + 0.17), (FX + 0.26, FX + 0.33))):
            yy = y0 + 0.07
            while yy + 0.07 <= y1 - 0.06:
                k.box(rx0, rx1, yy, yy + 0.07, zt, zt + (0.28 if j == 0 else 0.24), BOTTLES[(i + j) % 4], unit=u + "_bottles")
                yy += 0.095
link_object(P + "Coolers", k, coll)

# 2e. east wall shelving north of the coolers, 0.36 deep, 1.80 high
e = Builder()
EX0, EX1, EY0, EY1 = 48.30, 48.66, 16.66, 17.40
e.box(EX0, EX1, EY0, EY0 + 0.025, F0, 2.85, "BO_Wood", unit="eshelf_side")
e.box(EX0, EX1, EY1 - 0.025, EY1, F0, 2.85, "BO_Wood", unit="eshelf_side")
e.box(EX1 - 0.015, EX1, EY0 + 0.025, EY1 - 0.025, F0, 2.85, "BO_Wood", omit=("-Z", "-Y", "+Y"), unit="eshelf_back")
for z in (1.10, 1.45, 1.80, 2.15, 2.50, 2.83):
    e.box(EX0, EX1 - 0.015, EY0 + 0.025, EY1 - 0.025, z, z + 0.02, "BO_Wood", omit=("+X", "-Y", "+Y"), unit="eshelf_board")
    if z < 2.8:
        goods_row_y(e, EX0 + 0.03, EX1 - 0.04, EY0 + 0.025, EY1 - 0.025, z + 0.02, 0.26, "eshelf_goods")
link_object(P + "EastShelf", e, coll)

# 2f. tiered, angled wooden produce stand (hortifruti) - Revision 1: outside on the shop frontage, against the solid east part of the front wall
# (wall face y 12.40, foundation lip y 12.35 up to z 1.03; frontage paving z 1.01 for y >= 11.9, 1.0094 at y 11.70). Back 0.02 m clear of the
# foundation lip, x 45.72-46.68 (opening ends at x 45.50; the route self-test pushes the capsule into the wall at x 47.2 +- 0.15, r 0.30 -> 46.75,
# then walks diagonally (47.2, 12.1) -> (48.5, 11.0): the part of the frontage east of x 46.75 is on the route).
# Bases are sunk 0.01 m below the paving (no bottom faces, no floating edge); crates slope down toward the street (-Y).
p = Builder()
G = 1.01                       # frontage paving level
PX0, PX1, PZ0 = 45.72, 46.68, 1.00
TIERS = [("back", 12.01, 12.33, G + 0.62), ("front", 11.70, 11.99, G + 0.45)]
PRODUCE = ["NEW_Cloth_Red", "M_Fabric_Yellow", "BO_TreeLeaf", "NEW_Door_Wood", "M_Plastic_Red", "NEW_Cloth_Yellow", "BO_TreeLeaf", "M_Fabric_Red"]
pi = 0
for tname, y0, y1, ztop in TIERS:
    p.box(PX0, PX1, y0, y1, PZ0, ztop, "BO_Wood", unit=f"produce_{tname}_base")
    x = PX0 + 0.03
    for n in range(2):
        cx0, cx1 = x, x + 0.44
        cy0, cy1 = y0 + 0.02, y1 - 0.02
        zf, zb = ztop + 0.12, ztop + 0.20     # crate top: front (street side, y0) lower, back (wall side, y1) higher
        p.sloped(cx0, cx1, cy0, cy1, ztop, zf, zb, "NEW_Wood", unit="produce_crate")
        # produce mound: 0.04 thick layer following the crate slope, inset 0.03
        d = cy1 - cy0
        mzf = zf + (zb - zf) * (0.03 / d); mzb = zb - (zb - zf) * (0.03 / d)
        b = [(cx0 + 0.03, cy0 + 0.03, mzf), (cx1 - 0.03, cy0 + 0.03, mzf), (cx1 - 0.03, cy1 - 0.03, mzb), (cx0 + 0.03, cy1 - 0.03, mzb)]
        t = [(q[0], q[1], q[2] + 0.04) for q in b]
        p.hexa(b, t, PRODUCE[pi % len(PRODUCE)], omit=("-Z",), unit="produce_mound"); pi += 1
        x += 0.46
link_object(P + "Produce", p, coll)

# 2g. stockroom: single rear-wall metal shelving run (north wall) + stacked supply boxes / crates clear of the doorway
r = Builder()
RX0, RX1, RY0, RY1 = 40.00, 48.50, 19.23, 19.66
ups = [RX0 + i * (RX1 - RX0 - 0.04) / 5 for i in range(6)]
for ux in ups:
    r.box(ux, ux + 0.04, RY0, RY1, F0, 3.05, "NEW_Metal_Dark", unit="stock_upright")
for a, b2 in zip(ups[:-1], ups[1:]):
    for z in (1.15, 1.60, 2.05, 2.50, 2.95):
        r.box(a + 0.04, b2, RY0 + 0.01, RY1 - 0.01, z, z + 0.02, "BO_Shutter", omit=("-X", "+X"), unit="stock_shelf")
        if z < 2.9:
            goods_row_x(r, a + 0.04, b2, RY0 + 0.04, RY1 - 0.04, z + 0.02, 0.36, "stock_boxes",
                        palette=["NEW_Door_Wood", "NEW_Door_Wood", "BO_Furniture", "NEW_Cloth_White", "M_Plastic_Blue"])
link_object(P + "StockShelf", r, coll)

q = Builder()
# west stack: cardboard boxes (staggered so no two faces are coplanar), x 39.84-40.70, y 17.74-18.50
for lvl, (x0, x1, y0, y1, h) in enumerate([(39.84, 40.24, 17.74, 18.10, 0.34), (40.27, 40.70, 17.76, 18.12, 0.30), (39.86, 40.66, 18.14, 18.50, 0.40)]):
    q.box(x0, x1, y0, y1, F0, F0 + h, "NEW_Door_Wood", unit="stock_stack_w")
q.box(39.87, 40.21, 17.77, 18.07, F0 + 0.34, F0 + 0.62, "BO_Furniture", unit="stock_stack_w")
q.box(39.90, 40.62, 18.17, 18.47, F0 + 0.40, F0 + 0.70, "NEW_Door_Wood", unit="stock_stack_w")
q.box(40.30, 40.67, 17.79, 18.09, F0 + 0.30, F0 + 0.55, "NEW_Door_Wood", unit="stock_stack_w")
# east stack: beverage crates, x 47.80-48.66, y 17.74-18.54, 5 high (each crate slightly inset so faces never coincide)
for col, (x0, x1) in enumerate([(47.80, 48.20), (48.24, 48.64)]):
    for row, (y0, y1) in enumerate([(17.76, 18.12), (18.16, 18.52)]):
        z = F0
        for lvl in range(5 - (col + row) % 2):
            d = 0.004 * (lvl % 2)
            q.box(x0 + d, x1 - d, y0 + d, y1 - d, z, z + 0.29, ["M_Plastic_Red", "M_Plastic_Blue"][(col + row + lvl) % 2], unit="stock_stack_e")
            z += 0.29
link_object(P + "StockCrates", q, coll)

# ------------------------------------------------------------------ 3. save (new path only)
bpy.ops.wm.save_as_mainfile(filepath=str(A["out"]), compress=True, copy=False)
LOG["output"] = {"file": A["out"].name, "md5": md5(A["out"])}
A["log"].parent.mkdir(parents=True, exist_ok=True)
A["log"].write_text(json.dumps(LOG, indent=1), encoding="utf-8")
print("R3_SOURCE_DONE", json.dumps({"out": A["out"].name, "md5": LOG["output"]["md5"], "shell_faces": LOG["shell"]["r3_faces"],
                                     "objects": {k: v["faces"] for k, v in LOG["objects"].items()}}))
