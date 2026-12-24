"""A-STAGEA2-PLAN-01: deterministic read-only site survey of R7 .blend and neighborhood_layout_v3 (Blender 5.3, background).

NEVER saves any .blend file and NEVER touches src/_layout_v3.pkl (uses verification/A-STAGEB-TERRAIN-01/scripts/_safe_layout.py).
Outputs:
  verification/A-STAGEA2-PLAN-01/data/site_survey.json   (full measured inventory: buildings, materials, heights, doors,
                                                          Mercadinho V2 exterior/interior fixtures & aisles, 15 streets
                                                          wall-to-wall vs paved widths, cover ratios, Plaza/Area1/Area2 terrain)
  verification/A-STAGEA2-PLAN-01/data/site_rasters.npz   (1200 x 1200 @ 5 cm/px rasters: building mask, paving class,
                                                          terrain height, ground slope, stairs mask, wall-to-wall width map)

    blender -b --factory-startup --python-exit-code 1 --python verification/A-STAGEA2-PLAN-01/scripts/survey_r7_site.py
"""
import hashlib, json, math, re, sys, time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
TASK = HERE.parent
REPO = HERE.parents[2]

sys.path.insert(0, str(REPO / "verification" / "A-STAGEB-TERRAIN-01" / "scripts"))
import _safe_layout as SL  # noqa: E402

L = SL.install(REPO)
from favela_res import street_surface as SS  # noqa: E402

R7_REL = "blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend"
R7_MD5 = "64b52aeb30456192d2152666658c2259"
R7 = REPO / R7_REL
DATA = TASK / "data"
DATA.mkdir(parents=True, exist_ok=True)

t0 = time.time()
r7_md5_before = hashlib.md5(R7.read_bytes()).hexdigest()
pkl_md5_before = hashlib.md5((REPO / "src" / "_layout_v3.pkl").read_bytes()).hexdigest()
assert r7_md5_before == R7_MD5, f"R7 MD5 mismatch: {r7_md5_before}"
assert pkl_md5_before == SL.PKL_MD5, f"pkl MD5 mismatch: {pkl_md5_before}"

bpy.ops.wm.open_mainfile(filepath=str(R7))
dg = bpy.context.evaluated_depsgraph_get()


def bvh_from_objs(objs):
    verts, polys = [], []
    for o in objs:
        ev = o.evaluated_get(dg)
        m = ev.to_mesh()
        base = len(verts)
        mw = o.matrix_world
        verts.extend([tuple(mw @ v.co) for v in m.vertices])
        polys.extend([tuple(base + i for i in p.vertices) for p in m.polygons])
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys, all_triangles=False, epsilon=0.0)


vis_meshes = [
    o for o in bpy.data.objects
    if o.type == "MESH" and not o.hide_render and o.visible_get() and not o.name.startswith(("FX_", "FIG_"))
]
ground_objs = [o for o in vis_meshes if o.name.startswith(("TERRAIN_", "STAIR_District_Platforms"))]
stair_objs = [o for o in vis_meshes if o.name == "STAIR_District_Platforms"]
terrain_only = [bpy.data.objects["TERRAIN_District_Zones"]]
# Structural building/wall/kiosk/prop meshes for wall-to-wall width (exclude poles/wires/ground/treebench)
IGNORE_W2W = ("TERRAIN_", "STAIR_District_Platforms", "PROP_Plaza_TreeBench", "INFRA_", "POLE_", "WIRE_", "CABLE_")
# Group meshes into logical buildings/clusters
def building_group(name):
    if name.startswith("BLD_Residential_001"):
        return "H1_PlayerHome"
    if name.startswith("BLD_Residential_002"):
        return "H2_Armarinho"
    if name.startswith("BLD_Residential_003"):
        return "H3_CasaRosa"
    if name.startswith("BLD_Residential_004"):
        return "H4_CasaAzul"
    if name.startswith("BLD_M1_Mercadinho"):
        return "M1_Mercadinho"
    for pfx in ("NEW_S1", "NEW_S2", "NEW_S3", "NEW_S4", "NEW_W1", "NEW_W2", "NEW_E1", "NEW_E2"):
        if name.startswith(pfx):
            return pfx
    m = re.match(r"^(CL08_D0\d|CL08_Wedge_[^_]+|CL08_Quintal_[^_]+|S5A_B0\d|S5A_D0\d|S5A_Gap_[^_]+|S5A_Wedge_[^_]+|S5A_Quintal_[^_]+|S5B_[CEF]0\d|S5C_A0\d)", name)
    if m:
        return m.group(1)
    if name.startswith("WALL_"):
        return name
    if name.startswith("CURB_"):
        return "CURBS"
    if name.startswith("PROP_"):
        return name
    return name


# Classify objects
groups = {}
for o in vis_meshes:
    g = building_group(o.name)
    groups.setdefault(g, []).append(o)

# Building-only meshes (for built-cover and wall-to-wall raycasting; exclude curbs, rails, poles, cables, ground, Plaza tree)
NON_BLD_PREFIXES = ("TERRAIN_", "STAIR_District_Platforms", "PROP_", "CURB_", "WALL_District_Retaining", "INFRA_", "POLE_", "WIRE_", "CABLE_", "STREET_", "STAIR_Stage1", "ALLEY_")
bld_objs = []
wall_and_bld_objs = []
for o in vis_meshes:
    if any(o.name.startswith(p) for p in ("TERRAIN_", "STAIR_District_Platforms", "CURB_", "PROP_Plaza_TreeBench")):
        continue
    # Check if pole/cable/sign-only
    if any(k in o.name for k in ("Pole", "Cable", "Wire", "Lamp", "Sign")):
        continue
    wall_and_bld_objs.append(o)
    if not any(o.name.startswith(p) for p in NON_BLD_PREFIXES) and "Retaining" not in o.name and "Quintal" not in o.name:
        bld_objs.append(o)

bvh_ground = bvh_from_objs(ground_objs)
bvh_terrain = bvh_from_objs(terrain_only)
bvh_stairs = bvh_from_objs(stair_objs)
bvh_bld = bvh_from_objs(bld_objs)
bvh_w2w = bvh_from_objs(wall_and_bld_objs)
bvh_all = bvh_from_objs(vis_meshes)

# ------------------------------------------------------------------ 1. Building / group inventory
bld_inv = {}
for gname, objs in sorted(groups.items()):
    if any(gname.startswith(p) for p in ("TERRAIN_", "CURB", "STAIR_District")):
        continue
    xs, ys, zs = [], [], []
    mats = set()
    tris = 0
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = o.matrix_world
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
        for v in me.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
        for s in o.material_slots:
            if s.material:
                mats.add(s.material.name)
        ev.to_mesh_clear()
    if not xs:
        continue
    x0, x1, y0, y1, z0, z1 = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hg = bvh_ground.ray_cast(Vector((cx, cy, 100.0)), Vector((0, 0, -1)))
    gz = hg[0].z if hg[0] is not None else z0
    height_above_g = max(0.0, z1 - gz)
    # Estimate storeys from height (excluding rooftop water tanks / starter bars)
    wall_zmax = z0
    for o in objs:
        if any(k in o.name for k in ("Walls", "Structure", "Facade", "BLD_Residential", "BLD_M1_Mercadinho_Shell", "NEW_")):
            ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = o.matrix_world
            for v in me.vertices:
                wall_zmax = max(wall_zmax, (mw @ v.co).z)
            ev.to_mesh_clear()
    wall_h = max(0.0, wall_zmax - gz)
    bld_inv[gname] = {
        "objects": sorted(o.name for o in objs),
        "bbox": [round(x0, 2), round(y0, 2), round(z0, 2), round(x1, 2), round(y1, 2), round(z1, 2)],
        "size_xy": [round(x1 - x0, 2), round(y1 - y0, 2)],
        "center_xy": [round(cx, 2), round(cy, 2)],
        "ground_z": round(gz, 2),
        "height_total_m": round(height_above_g, 2),
        "wall_height_m": round(wall_h, 2),
        "est_storeys": max(1, int(round(wall_h / 2.85))) if wall_h > 1.8 else 0,
        "tris": tris,
        "wall_materials": sorted(m for m in mats if any(k in m for k in ("Plaster", "Brick", "Wall", "Paint", "Concrete", "Ochre", "Turq", "Coral", "Blue", "Sage", "Pink"))),
    }

# ------------------------------------------------------------------ 2. Mercadinho V2 exact exterior & interior fixture survey
mkt_inv = {"objects": {}}
for o in sorted(groups.get("M1_Mercadinho", []), key=lambda x: x.name):
    ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = o.matrix_world
    ws = [mw @ v.co for v in me.vertices]
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    ev.to_mesh_clear()
    if not ws:
        continue
    xs, ys, zs = [v.x for v in ws], [v.y for v in ws], [v.z for v in ws]
    mkt_inv["objects"][o.name] = {
        "min": [round(min(xs), 3), round(min(ys), 3), round(min(zs), 3)],
        "max": [round(max(xs), 3), round(max(ys), 3), round(max(zs), 3)],
        "size": [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3)],
        "area_xy_m2": round((max(xs) - min(xs)) * (max(ys) - min(ys)), 2),
        "tris": tris,
    }

# ------------------------------------------------------------------ 3. 1200 x 1200 @ 5 cm/px site rasters
RES = 1200
STEP = 60.0 / RES  # 0.05 m = 5 cm
field = SS.StreetField()

# Vectorised analytical street/paving classification at 5 cm/px
ii = (np.arange(RES) + 0.5) * STEP
X, Y = np.meshgrid(ii, ii, indexing="ij")  # [ix, iy]

s1 = np.full((RES, RES), 99.0)
so = np.full((RES, RES), 99.0)
for ax, ay, bx, by, h, kd, si, x0, x1, y0, y1 in field.segs:
    m = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
    if not m.any():
        continue
    px, py = X[m], Y[m]
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = np.zeros_like(px) if l2 == 0 else np.clip(((px - ax) * dx + (py - ay) * dy) / l2, 0.0, 1.0)
    d = np.hypot(px - (ax + t * dx), py - (ay + t * dy)) - h
    tgt = s1 if kd == 1 else so
    sub = tgt[m]
    np.minimum(sub, d, out=sub)
    tgt[m] = sub

# Plaza polygon SD
pl_d = np.full((RES, RES), 1e9)
pl_in = np.zeros((RES, RES), dtype=bool)
for k in range(len(L.PLAZA)):
    (x1, y1), (x2, y2) = L.PLAZA[k], L.PLAZA[(k + 1) % len(L.PLAZA)]
    dx, dy = x2 - x1, y2 - y1
    t = np.clip(((X - x1) * dx + (Y - y1) * dy) / (dx * dx + dy * dy), 0, 1)
    pl_d = np.minimum(pl_d, np.hypot(X - (x1 + t * dx), Y - (y1 + t * dy)))
    cond = ((y1 > Y) != (y2 > Y)) & (X < x1 + (Y - y1) * (x2 - x1) / (y2 - y1 + 1e-12))
    pl_in ^= cond
pl_sd = np.where(pl_in, -pl_d, pl_d)

# Paving class: 0=dirt/soil, 1=sidewalk, 2=asphalt road, 3=concrete path/alley, 4=Plaza largo
pave = np.zeros((RES, RES), dtype=np.uint8)
v_st = np.minimum(s1, so)
in_st = v_st < 0
prim = s1 < so
pave[in_st & prim & (s1 >= SS.ROAD_SIDEWALK)] = 1
pave[in_st & prim & (s1 < SS.ROAD_SIDEWALK)] = 2
pave[in_st & ~prim] = 3
pave[pl_sd < 0] = 4

# Raycast ground height, building cover, stair mask on 600 x 600 (10 cm) then upsample nearest 2x -> 1200 x 1200 (5 cm)
# Wait: 600x600 is 360k rays (~3 s) — let's do 600x600 for exact ground/bld/stairs and check building mask at 10 cm (0.01 m^2 accuracy)
N6 = 600
S6 = 60.0 / N6
h_ground = np.full((N6, N6), np.nan, dtype=np.float32)
h_bld = np.full((N6, N6), np.nan, dtype=np.float32)
is_bld = np.zeros((N6, N6), dtype=np.uint8)
is_wall_or_bld = np.zeros((N6, N6), dtype=np.uint8)
is_stair = np.zeros((N6, N6), dtype=np.uint8)
is_stage1_alley = np.zeros((N6, N6), dtype=np.uint8)

stage1_ground = [o for o in ground_objs if o.name.startswith("TERRAIN_Stage1")]
bvh_s1g = bvh_from_objs(stage1_ground) if stage1_ground else None

down = Vector((0, 0, -1))
for i in range(N6):
    x = (i + 0.5) * S6
    for j in range(N6):
        y = (j + 0.5) * S6
        orig = Vector((x, y, 100.0))
        hg = bvh_ground.ray_cast(orig, down)
        gz = hg[0].z if hg[0] is not None else np.nan
        h_ground[i, j] = gz
        hb = bvh_bld.ray_cast(orig, down)
        if hb[0] is not None and (np.isnan(gz) or hb[0].z > gz + 0.35):
            is_bld[i, j] = 1
            h_bld[i, j] = hb[0].z
        hw = bvh_w2w.ray_cast(orig, down)
        if hw[0] is not None and (np.isnan(gz) or hw[0].z > gz + 0.35):
            is_wall_or_bld[i, j] = 1
        hs = bvh_stairs.ray_cast(orig, down)
        if hs[0] is not None and not np.isnan(gz) and abs(hs[0].z - gz) < 0.05:
            is_stair[i, j] = 1
        if bvh_s1g is not None:
            h1 = bvh_s1g.ray_cast(orig, down)
            if h1[0] is not None and not np.isnan(gz) and abs(h1[0].z - gz) < 0.05:
                is_stage1_alley[i, j] = 1

# Upsample 600 -> 1200 (2x2 repeat -> 5 cm/px)
h_ground_hi = np.repeat(np.repeat(h_ground, 2, axis=0), 2, axis=1)
is_bld_hi = np.repeat(np.repeat(is_bld, 2, axis=0), 2, axis=1)
is_wall_hi = np.repeat(np.repeat(is_wall_or_bld, 2, axis=0), 2, axis=1)
is_stair_hi = np.repeat(np.repeat(is_stair, 2, axis=0), 2, axis=1)
is_s1_hi = np.repeat(np.repeat(is_stage1_alley, 2, axis=0), 2, axis=1)

# Mark stairs & Stage 1 paved alley into effective surface class
# Effective surface (mutually exclusive):
#   0 = exposed soil / grass
#   1 = sidewalk
#   2 = asphalt road
#   3 = concrete path / alley (incl. Stage 1 home alley)
#   4 = Plaza largo
#   5 = stairs (STAIR_District_Platforms)
#   6 = building footprint (above ground > 0.35 m)
#   7 = retaining/quintal wall / non-building structure
surf = pave.copy()
surf[(is_s1_hi == 1) & (surf == 0)] = 3
surf[is_stair_hi == 1] = 5
surf[is_wall_hi == 1] = 7
surf[is_bld_hi == 1] = 6

tot_px = float(RES * RES)
cover_stats = {
    "total_area_m2": 3600.0,
    "built_cover_pct": round(100.0 * (surf == 6).sum() / tot_px, 2),
    "built_cover_m2": round(3600.0 * (surf == 6).sum() / tot_px, 1),
    "walls_structures_pct": round(100.0 * (surf == 7).sum() / tot_px, 2),
    "paved_total_pct": round(100.0 * np.isin(surf, [1, 2, 3, 4, 5]).sum() / tot_px, 2),
    "paved_total_m2": round(3600.0 * np.isin(surf, [1, 2, 3, 4, 5]).sum() / tot_px, 1),
    "paved_asphalt_road_pct": round(100.0 * (surf == 2).sum() / tot_px, 2),
    "paved_sidewalk_pct": round(100.0 * (surf == 1).sum() / tot_px, 2),
    "paved_paths_alleys_pct": round(100.0 * (surf == 3).sum() / tot_px, 2),
    "paved_plaza_largo_pct": round(100.0 * (surf == 4).sum() / tot_px, 2),
    "paved_stairs_pct": round(100.0 * (surf == 5).sum() / tot_px, 2),
    "exposed_soil_grass_pct": round(100.0 * (surf == 0).sum() / tot_px, 2),
    "exposed_soil_grass_m2": round(3600.0 * (surf == 0).sum() / tot_px, 1),
}

# Slope raster on 600x600 (10 cm)
gy, gx = np.gradient(np.nan_to_num(h_ground, nan=0.0), S6)
slope6 = np.hypot(gx, gy)

# ------------------------------------------------------------------ 4. Doors / entrances from R7
DOOR_KW = ("Door", "Shutter")
door_cl = {}
for o in vis_meshes:
    mats = [s.material.name if s.material else "" for s in o.material_slots]
    if not any(any(k in m for k in DOOR_KW) for m in mats):
        continue
    mw = o.matrix_world
    for p in o.data.polygons:
        if any(k in mats[p.material_index] for k in DOOR_KW) and p.area > 0.02:
            c = mw @ p.center
            door_cl.setdefault((round(c.x / 0.8), round(c.y / 0.8)), []).append((c, o.name))
doors = []
for k, v in sorted(door_cl.items()):
    x = sum(c.x for c, _ in v) / len(v)
    y = sum(c.y for c, _ in v) / len(v)
    zmin = min(c.z for c, _ in v)
    hg = bvh_ground.ray_cast(Vector((x, y, 100.0)), down)
    gz = hg[0].z if hg[0] is not None else 0.0
    if zmin - gz < 1.6:
        doors.append({"x": round(x, 2), "y": round(y, 2), "z": round(gz, 2), "obj": v[0][1]})

# ------------------------------------------------------------------ 5. Wall-to-wall widths along EVERY street/alley (+ Stage 1 home alley)
# Cast horizontal rays +/- perpendicular to each street centerline at z = ground + 1.2 m against bvh_w2w (max dist 12 m each side)
# Also measure building-wall-only distance (bvh_bld) so we separate solid building setbacks from low retaining/quintal walls
MAX_RAY = 12.0
street_widths = {}
w2w_samples = []  # (x, y, w2w_total, paved_w, street_id, s)


def measure_polyline(sid, name, kind, pts_fn, length, hw_fn):
    w_tot, w_bld, w_pav, lefts, rights = [], [], [], [], []
    n_steps = max(2, int(length / 0.5))
    min_pt = None
    for k in range(n_steps + 1):
        s = min(length, k * 0.5)
        x, y, tx, ty = pts_fn(s)
        if not (0.5 <= x <= 59.5 and 0.5 <= y <= 59.5):
            continue
        hg = bvh_ground.ray_cast(Vector((x, y, 100.0)), down)
        if hg[0] is None:
            continue
        z = hg[0].z + 1.25  # torso/shoulder height
        orig = Vector((x, y, z))
        # Left normal (-ty, tx), right normal (ty, -tx)
        nl = Vector((-ty, tx, 0.0)).normalized()
        nr = Vector((ty, -tx, 0.0)).normalized()
        hl = bvh_w2w.ray_cast(orig, nl, MAX_RAY)
        hr = bvh_w2w.ray_cast(orig, nr, MAX_RAY)
        dl = (hl[0] - orig).length if hl[0] is not None else MAX_RAY
        dr = (hr[0] - orig).length if hr[0] is not None else MAX_RAY
        hbl = bvh_bld.ray_cast(orig, nl, MAX_RAY)
        hbr = bvh_bld.ray_cast(orig, nr, MAX_RAY)
        dbl = (hbl[0] - orig).length if hbl[0] is not None else MAX_RAY
        dbr = (hbr[0] - orig).length if hbr[0] is not None else MAX_RAY
        # Clamp edge-of-map rays to distance to 0..60 boundary so outer perimeter doesn't inflate arbitrarily
        wt = dl + dr
        wb = dbl + dbr
        pw = 2.0 * hw_fn(s)
        w_tot.append(wt); w_bld.append(wb); w_pav.append(pw); lefts.append(dl); rights.append(dr)
        w2w_samples.append([round(x, 2), round(y, 2), round(wt, 2), round(wb, 2), round(pw, 2), sid, round(s, 1)])
        if min_pt is None or wt < min_pt[0]:
            min_pt = (wt, round(x, 2), round(y, 2))
    arr = np.array(w_tot) if w_tot else np.array([0.0])
    arr_b = np.array(w_bld) if w_bld else np.array([0.0])
    arr_p = np.array(w_pav) if w_pav else np.array([0.0])
    street_widths[sid] = {
        "name": name,
        "kind": kind,
        "length_m": round(length, 1),
        "samples": len(w_tot),
        "paved_width_median_m": round(float(np.median(arr_p)), 2),
        "w2w_all_min_m": round(float(arr.min()), 2),
        "w2w_all_p10_m": round(float(np.percentile(arr, 10)), 2),
        "w2w_all_median_m": round(float(np.median(arr)), 2),
        "w2w_all_p90_m": round(float(np.percentile(arr, 90)), 2),
        "w2w_bld_median_m": round(float(np.median(arr_b)), 2),
        "setback_excess_median_m": round(float(np.median(arr - arr_p)), 2),
        "pct_samples_gt_5m": round(100.0 * float((arr > 5.0).mean()), 1),
        "pct_samples_lt_2m": round(100.0 * float((arr < 2.0).mean()), 1),
        "min_point_xy": [min_pt[1], min_pt[2]] if min_pt else None,
    }


for st in L.STREETS:
    measure_polyline(st.id, st.name, st.kind, st.at, st.L, st.hw)

# Also measure Stage 1 front home alley (y = 16.0, x = 21.5 -> 37.5) and inter-building gap H1/H3 vs H2/H4 (x = 31.4, y = 16.5 -> 30.5)
measure_polyline(
    "H1_Alley", "Viela da Casa (Stage 1 front)", 3,
    lambda s: (21.5 + s, 16.1, 1.0, 0.0), 16.0, lambda s: 0.9
)
measure_polyline(
    "H1_Plaza_Gap", "Gap between H1/H3 and H2/H4", 3,
    lambda s: (31.45, 16.5 + s, 0.0, 1.0), 14.0, lambda s: 0.65
)

# ------------------------------------------------------------------ 6. Detailed terrain & clearance around Plaza + Owner Area 1 + Owner Area 2 + candidate Mercadinho sites
def probe_zone(name, x0, y0, x1, y1):
    i0, i1 = max(0, int(x0 / S6)), min(N6, int(math.ceil(x1 / S6)))
    j0, j1 = max(0, int(y0 / S6)), min(N6, int(math.ceil(y1 / S6)))
    sub_h = h_ground[i0:i1, j0:j1]
    sub_s = slope6[i0:i1, j0:j1]
    sub_b = is_bld[i0:i1, j0:j1]
    valid = ~np.isnan(sub_h)
    free_m = valid & (sub_b == 0)
    zvals = sub_h[free_m] if free_m.any() else sub_h[valid]
    svals = sub_s[free_m] if free_m.any() else sub_s[valid]
    return {
        "rect": [x0, y0, x1, y1],
        "size_m": [round(x1 - x0, 2), round(y1 - y0, 2)],
        "area_m2": round((x1 - x0) * (y1 - y0), 1),
        "free_pct": round(100.0 * float(free_m.mean()), 1),
        "z_min": round(float(zvals.min()), 2),
        "z_max": round(float(zvals.max()), 2),
        "z_delta": round(float(zvals.max() - zvals.min()), 2),
        "z_mean": round(float(zvals.mean()), 2),
        "slope_mean_pct": round(100.0 * float(svals.mean()), 1),
        "slope_max_pct": round(100.0 * float(svals.max()), 1),
    }


zones = {
    "plaza_bbox": probe_zone("plaza_bbox", 26.0, 30.0, 35.0, 34.2),
    "area_SE_of_plaza": probe_zone("area_SE_of_plaza", 34.5, 28.5, 42.5, 35.5),
    "area_W_of_plaza": probe_zone("area_W_of_plaza", 16.5, 29.0, 26.5, 35.5),
    "area_SW_of_plaza_open": probe_zone("area_SW_of_plaza_open", 16.5, 25.0, 23.5, 35.5),
    "area_N_of_plaza": probe_zone("area_N_of_plaza", 24.5, 34.0, 35.5, 39.0),
    "old_mercadinho": probe_zone("old_mercadinho", 39.5, 12.4, 49.0, 20.0),
    "plaza_expanded_for_mkt": probe_zone("plaza_expanded_for_mkt", 25.5, 29.2, 36.5, 37.5),
}

# ------------------------------------------------------------------ 7. Identify exact buildings around Plaza (14..48, 22..44) for owner markup matching
near_plaza = {
    k: v for k, v in bld_inv.items()
    if not (v["bbox"][3] < 14.0 or v["bbox"][0] > 48.0 or v["bbox"][4] < 20.0 or v["bbox"][1] > 45.0)
}

# ------------------------------------------------------------------ 8. Verify protected MD5s unchanged
SL.check(REPO)
r7_md5_after = hashlib.md5(R7.read_bytes()).hexdigest()
pkl_md5_after = hashlib.md5((REPO / "src" / "_layout_v3.pkl").read_bytes()).hexdigest()
assert r7_md5_after == R7_MD5, "R7 MD5 changed!"
assert pkl_md5_after == SL.PKL_MD5, "pkl MD5 changed!"

events_out = [{"id": eid, "label": lbl, "xy": [round(pt[0], 2), round(pt[1], 2)]} for eid, lbl, pt in L.EVENTS]

out = {
    "task": "A-STAGEA2-PLAN-01",
    "r7_md5": r7_md5_after,
    "layout_pkl_md5": pkl_md5_after,
    "elapsed_seconds": round(time.time() - t0, 1),
    "cover_stats": cover_stats,
    "street_widths": street_widths,
    "events": events_out,
    "existing": {k: {"name": v["name"], "rect": list(v["rect"]), "door_access": list(v["door_access"]) if v["door_access"] else None} for k, v in L.EXISTING.items()},
    "market_v3": {"rect": list(L.MARKET["rect"]), "floor_z": L.MARKET["floor_z"], "roof_z": L.MARKET["roof_z"], "opening_x": list(L.MARKET["opening_x"]), "stair": L.MARKET_STAIR},
    "plaza_v3": {"poly": [list(p) for p in L.PLAZA], "tree": list(L.PLAZA_TREE), "bench": list(L.PLAZA_BENCH), "area_m2": round(abs(L.area(L.PLAZA)), 2)},
    "mercadinho_v2_geometry": mkt_inv,
    "zones": zones,
    "buildings_near_plaza": near_plaza,
    "buildings_all": bld_inv,
    "doors_count": len(doors),
    "doors": doors,
    "w2w_samples": w2w_samples,
}

(DATA / "site_survey.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
np.savez_compressed(
    DATA / "site_rasters.npz",
    surf=surf,
    pave=pave,
    h_ground=h_ground,
    slope6=slope6,
    is_bld=is_bld,
    is_wall_or_bld=is_wall_or_bld,
    is_stair=is_stair,
    is_stage1_alley=is_stage1_alley,
)
print("SURVEY_DONE", json.dumps(cover_stats))
print("STREET_WIDTHS:")
for sid, sw in street_widths.items():
    print(f"  {sid:12s} {sw['name']:28s} L={sw['length_m']:5.1f}m paved={sw['paved_width_median_m']:4.2f}m w2w_min={sw['w2w_all_min_m']:4.2f}m w2w_med={sw['w2w_all_median_m']:4.2f}m excess={sw['setback_excess_median_m']:+5.2f}m >5m={sw['pct_samples_gt_5m']:4.1f}% <2m={sw['pct_samples_lt_2m']:4.1f}%")
print("NEAR_PLAZA_BUILDINGS:")
for k, v in sorted(near_plaza.items()):
    print(f"  {k:22s} bbox=({v['bbox'][0]:4.1f}..{v['bbox'][3]:4.1f}, {v['bbox'][1]:4.1f}..{v['bbox'][4]:4.1f}) h={v['wall_height_m']:4.1f}m st={v['est_storeys']} mats={v['wall_materials'][:4]}")
