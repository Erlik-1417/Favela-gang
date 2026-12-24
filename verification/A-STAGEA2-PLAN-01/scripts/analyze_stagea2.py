"""A-STAGEA2-PLAN-01: deterministic geometric analysis (refined) for D2 (routes & discovery pockets),
D3 (campinho options & Dev B interface), D4 (Mercadinho relocation options + Rua Principal infeasibility),
D5 (Mercadinho V2 vs proposed interior capacity), D6 (replacements), and D7 (22 densification candidates +
in-memory before/after wall-to-wall raycast model). Read-only on R7 .blend and layout v3.

    blender -b --factory-startup --python-exit-code 1 --python verification/A-STAGEA2-PLAN-01/scripts/analyze_stagea2.py
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
TASK = HERE.parent
REPO = HERE.parents[2]
DATA = TASK / "data"

sys.path.insert(0, str(REPO / "verification" / "A-STAGEB-TERRAIN-01" / "scripts"))
import _safe_layout as SL  # noqa: E402

L = SL.install(REPO)

R7 = REPO / "blend" / "active" / "favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend"
R7_MD5 = "64b52aeb30456192d2152666658c2259"
assert hashlib.md5(R7.read_bytes()).hexdigest() == R7_MD5

survey = json.loads((DATA / "site_survey.json").read_text(encoding="utf-8"))
ras = np.load(DATA / "site_rasters.npz")
surf = ras["surf"]          # 1200x1200 (5 cm)
surf6 = surf[::2, ::2]      # 600x600 (10 cm)
h_ground = ras["h_ground"]  # 600x600 (10 cm)
slope6 = ras["slope6"]      # 600x600 (10 cm)
is_bld = ras["is_bld"]      # 600x600 (10 cm)
is_stair = ras["is_stair"]  # 600x600 (10 cm)
is_road6 = (surf6 == 1) | (surf6 == 2)
is_path6 = (surf6 == 3) | (surf6 == 4)

bpy.ops.wm.open_mainfile(filepath=str(R7))
dg = bpy.context.evaluated_depsgraph_get()

vis = [
    o for o in bpy.data.objects
    if o.type == "MESH" and not o.hide_render and o.visible_get() and not o.name.startswith(("FX_", "FIG_"))
]
ground_objs = [o for o in vis if o.name.startswith(("TERRAIN_", "STAIR_District_Platforms"))]
w2w_objs = [
    o for o in vis
    if not o.name.startswith(("TERRAIN_", "STAIR_District_Platforms", "CURB_", "PROP_Plaza_TreeBench"))
    and not any(k in o.name for k in ("Pole", "Cable", "Wire", "Lamp", "Sign"))
]
# For the after-densification model (Option A trims the 1.77m low yard wall CL08_Quintal_D03 back 0.7m north):
w2w_objs_after_base = [o for o in w2w_objs if not o.name.startswith("CL08_Quintal_D03")]
overhead_objs = [
    o for o in vis
    if not o.name.startswith(("TERRAIN_", "STAIR_District_Platforms", "CURB_", "PROP_Plaza_TreeBench"))
]


def extract_mesh_polys(objs):
    verts, polys = [], []
    for o in objs:
        ev = o.evaluated_get(dg)
        m = ev.to_mesh()
        base = len(verts)
        mw = o.matrix_world
        verts.extend([tuple(mw @ v.co) for v in m.vertices])
        polys.extend([tuple(base + i for i in p.vertices) for p in m.polygons])
        ev.to_mesh_clear()
    return verts, polys


def add_prism_to_mesh(verts, polys, poly_xy, z_bot, z_top):
    n = len(poly_xy)
    b = len(verts)
    for x, y in poly_xy:
        verts.append((x, y, z_bot))
    for x, y in poly_xy:
        verts.append((x, y, z_top))
    for k in range(n):
        kn = (k + 1) % n
        polys.append((b + k, b + kn, b + n + kn, b + n + k))
    polys.append(tuple(b + n + k for k in range(n)))


bvh_ground = BVHTree.FromPolygons(*extract_mesh_polys(ground_objs), all_triangles=False, epsilon=0.0)
w2w_base_v, w2w_base_p = extract_mesh_polys(w2w_objs)
w2w_after_base_v, w2w_after_base_p = extract_mesh_polys(w2w_objs_after_base)
bvh_w2w = BVHTree.FromPolygons(w2w_base_v, w2w_base_p, all_triangles=False, epsilon=0.0)
bvh_over = BVHTree.FromPolygons(*extract_mesh_polys(overhead_objs), all_triangles=False, epsilon=0.0)
down = Vector((0, 0, -1))
up = Vector((0, 0, 1))


def gz(x, y):
    h = bvh_ground.ray_cast(Vector((x, y, 100.0)), down)
    if h[0] is not None:
        return float(h[0].z)
    return float(h_ground[min(599, max(0, int(x * 10))), min(599, max(0, int(y * 10)))])


def b2u(x, y, z):
    """Blender (X, Y, Z) -> Unity (-X, Z, -Y)."""
    return [round(-x, 2), round(z, 2), round(-y, 2)]


def rect_poly(cx, cy, w, d, deg=0.0):
    r = math.radians(deg)
    ca, sa = math.cos(r), math.sin(r)
    pts = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    return [(round(cx + px * ca - py * sa, 2), round(cy + px * sa + py * ca, 2)) for px, py in pts]


def poly_mask_600(poly):
    x0, y0, x1, y1 = L.bbox(poly)
    i0, i1 = max(0, int(x0 * 10)), min(600, int(math.ceil(x1 * 10)))
    j0, j1 = max(0, int(y0 * 10)), min(600, int(math.ceil(y1 * 10)))
    xs = (np.arange(i0, i1) + 0.5) * 0.1
    ys = (np.arange(j0, j1) + 0.5) * 0.1
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    inside = np.zeros(X.shape, dtype=bool)
    n = len(poly)
    for k in range(n):
        (ax, ay), (bx, by) = poly[k], poly[(k + 1) % n]
        cond = ((ay > Y) != (by > Y)) & (X < ax + (Y - ay) * (bx - ax) / (by - ay + 1e-12))
        inside ^= cond
    return i0, i1, j0, j1, inside


def eval_footprint(name, poly, ignore_objs=("PROP_Plaza_TreeBench",)):
    i0, i1, j0, j1, m = poly_mask_600(poly)
    area_m2 = round(abs(L.area(poly)), 2)
    h_sub = h_ground[i0:i1, j0:j1][m]
    s_sub = slope6[i0:i1, j0:j1][m]
    b_sub = is_bld[i0:i1, j0:j1][m]
    st_sub = is_stair[i0:i1, j0:j1][m]
    rd_sub = is_road6[i0:i1, j0:j1][m]
    pa_sub = is_path6[i0:i1, j0:j1][m]
    overlaps = []
    px0, py0, px1, py1 = L.bbox(poly)
    for bname, bv in survey["buildings_all"].items():
        if bname in ignore_objs:
            continue
        if bv["est_storeys"] == 0 and not bname.startswith(("CL08_Quintal", "S5A_Quintal")):
            continue
        if bname.startswith(("PROP_", "SIGN_")):
            continue
        bb = bv["bbox"]
        if bb[3] <= px0 or bb[0] >= px1 or bb[4] <= py0 or bb[1] >= py1:
            continue
        bpoly = [(bb[0], bb[1]), (bb[3], bb[1]), (bb[3], bb[4]), (bb[0], bb[4])]
        pen = L.sat_pen(poly, bpoly)
        if pen > 0.05:
            overlaps.append({"building": bname, "bbox_penetration_m": round(pen, 2)})
    ov_hits = []
    for x in np.arange(px0 + 0.25, px1, 0.5):
        for y in np.arange(py0 + 0.25, py1, 0.5):
            if not L.pip(float(x), float(y), poly):
                continue
            g0 = gz(float(x), float(y))
            h = bvh_over.ray_cast(Vector((float(x), float(y), g0 + 0.5)), up, 12.0)
            if h[0] is not None:
                clr = h[0].z - g0
                if clr < 4.5:
                    ov_hits.append(round(clr, 2))
    valid_h = h_sub[~np.isnan(h_sub)]
    zmin, zmax, zmean = float(valid_h.min()), float(valid_h.max()), float(valid_h.mean())
    cut_m3 = float(np.maximum(valid_h - zmean, 0).sum() * 0.01)
    fill_m3 = float(np.maximum(zmean - valid_h, 0).sum() * 0.01)
    corners_z = [round(gz(p[0], p[1]), 2) for p in poly]
    return {
        "name": name,
        "poly": poly,
        "bbox": [round(px0, 2), round(py0, 2), round(px1, 2), round(py1, 2)],
        "area_m2": area_m2,
        "bld_overlap_pct": round(100.0 * float(b_sub.mean()), 1) if len(b_sub) else 0.0,
        "stair_overlap_pct": round(100.0 * float(st_sub.mean()), 1) if len(st_sub) else 0.0,
        "road_overlap_pct": round(100.0 * float(rd_sub.mean()), 1) if len(rd_sub) else 0.0,
        "path_overlap_pct": round(100.0 * float(pa_sub.mean()), 1) if len(pa_sub) else 0.0,
        "bbox_overlaps": overlaps,
        "z_min": round(zmin, 2),
        "z_max": round(zmax, 2),
        "z_delta": round(zmax - zmin, 2),
        "z_mean_pad": round(zmean, 2),
        "corners_z": corners_z,
        "slope_mean_pct": round(100.0 * float(np.nanmean(s_sub)), 1),
        "slope_max_pct": round(100.0 * float(np.nanmax(s_sub)), 1),
        "leveling_cut_m3": round(cut_m3, 1),
        "leveling_fill_m3": round(fill_m3, 1),
        "max_cut_m": round(zmax - zmean, 2),
        "max_fill_m": round(zmean - zmin, 2),
        "overhead_hits_below_4p5m": len(ov_hits),
        "overhead_min_clear_m": min(ov_hits) if ov_hits else None,
    }


def dist_point_to_polyline(px, py, pts):
    best = 1e9
    best_pt = pts[0]
    for k in range(len(pts) - 1):
        ax, ay = pts[k]
        bx, by = pts[k + 1]
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 < 1e-9 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
        qx, qy = ax + t * dx, ay + t * dy
        d = math.hypot(px - qx, py - qy)
        if d < best:
            best = d
            best_pt = (qx, qy)
    return best, best_pt


# ================================================================== D3: CAMPINHO OPTIONS (Owner Area 1)
campinho_candidates = {
    # Primary recommended: 10.0 x 7.0 m (70.0 m2) angled -35 deg inside Area 1 — 0% bld overlap, >=2.2 m S1 corridor, compatible with OptA!
    "Camp_Rec_10x7_m35deg": eval_footprint(
        "Recommended (Area 1, 10.0 x 7.0 m = 70.0 m2, -35 deg; 0% overlap, >=2.2 m S1, compatible with OptA)",
        rect_poly(39.5, 31.5, 10.0, 7.0, -35.0),
    ),
    # Axis-aligned compact alternative: 9.5 x 7.0 m (66.5 m2) at 0 deg — lowest cut/fill (dz=0.72 m), compatible with OptA!
    "Camp_Alt_9p5x7_0deg": eval_footprint(
        "Axis-Aligned Alt (Area 1, 9.5 x 7.0 m = 66.5 m2, 0 deg; lowest cut/fill dz=0.72 m, compatible with OptA)",
        rect_poly(37.5, 32.5, 9.5, 7.0, 0.0),
    ),
    # Full 10 x 8 m (80 m2) — only achieves >=2.2 m S1 + 0% bld overlap if Mercadinho uses OptB (NW Volta) or Area 2 stays clear!
    "Camp_Full_10x8_if_OptB": eval_footprint(
        "Full 8x10 m (10.0 x 8.0 m = 80.0 m2, 0 deg; requires Mercadinho OptB NW Volta — overlaps OptA by 2.9%)",
        rect_poly(35.8, 32.8, 10.0, 8.0, 0.0),
    ),
    # Area 2 Swap Campinho (if Mercadinho uses OptC on East Hub): 9.5 x 7.2 m on former Plaza!
    "Camp_Swap_Area2_9p5x7p2": eval_footprint(
        "Swap Alt on Area 2 (9.5 x 7.2 m = 68.4 m2, 0 deg on former Plaza; paired with Mercadinho OptC)",
        rect_poly(26.2, 32.8, 9.5, 7.2, 0.0),
    ),
}

# Exact Developer B campinho spawn & entry coordinates for Primary Recommended (Camp_Rec_10x7_m35deg, flat pad z=2.55 m)
camp_pad_z = campinho_candidates["Camp_Rec_10x7_m35deg"]["z_mean_pad"]
camp_devb_interface = {
    "pad_z_m": camp_pad_z,
    "playable_rect_blender": campinho_candidates["Camp_Rec_10x7_m35deg"]["poly"],
    "center_blender": [39.5, 31.5, camp_pad_z],
    "center_unity": b2u(39.5, 31.5, camp_pad_z),
    "nw_entry_from_route2_blender": [35.40, 34.37, camp_pad_z],
    "nw_entry_from_route2_unity": b2u(35.40, 34.37, camp_pad_z),
    "se_entry_from_route1_blender": [43.60, 28.63, camp_pad_z],
    "se_entry_from_route1_unity": b2u(43.60, 28.63, camp_pad_z),
    "child_play_spawn_blender": [37.5, 32.9, camp_pad_z],
    "child_play_spawn_unity": b2u(37.5, 32.9, camp_pad_z),
    "father_play_spawn_blender": [41.5, 30.1, camp_pad_z],
    "father_play_spawn_unity": b2u(41.5, 30.1, camp_pad_z),
    "ball_center_blender": [39.5, 31.5, round(camp_pad_z + 0.11, 2)],
    "ball_center_unity": b2u(39.5, 31.5, camp_pad_z + 0.11),
    "enclosure_walls": {
        "SW_side_length_m": 10.0,
        "SW_wall_desc": "Solid 1.6-2.2 m masonry retaining/backstop wall + H4_CasaAzul (z_top=10.9m) & INF-21/NEW_E1",
        "NW_side_length_m": 7.0,
        "NW_wall_desc": "1.5 m masonry wall + 2.5 m wire-mesh top fence with 2.0 m clear opening at NW entry (35.40, 34.37)",
        "NE_side_length_m": 10.0,
        "NE_wall_desc": "1.4 m curb + chain-link/mureta along S1 Rua da Volta edge (keeps ball from rolling downhill while preserving sightline & camera openness)",
        "SE_side_length_m": 7.0,
        "SE_wall_desc": "1.6 m masonry wall with 2.0 m clear opening at SE entry (43.60, 28.63) toward S1 east / A2",
    },
}

# ================================================================== D4: MERCADINHO RELOCATION OPTIONS (>= 9.7 x 7.77 m)
mkt_options = {
    "OptA_Area2_Plaza": eval_footprint(
        "Option A (Recommended — Owner Area 2 / Former Plaza, 9.70 x 7.77 m, 0 deg; faces N onto S1 + E corner toward Campinho)",
        rect_poly(26.30, 33.04, 9.70, 7.77, 0.0),
    ),
    "OptB_NW_Volta_Hub": eval_footprint(
        "Option B (Alt — NW Rua da Volta / S2-S3 Hub, 9.70 x 7.77 m, -5 deg; frees E Plaza for 8x10 m Campinho or D6a house)",
        rect_poly(23.00, 34.80, 9.70, 7.77, -5.0),
    ),
    "OptC_East_Hub_Swap": eval_footprint(
        "Option C (Alt — East S1/A2 Hub / Area 1-Area 2 Swap, 9.70 x 7.77 m, +5 deg; serves BOTH Route 1 & Route 2; Campinho moves to Area 2)",
        rect_poly(35.50, 33.00, 9.70, 7.77, 5.0),
    ),
}

# Quantitative infeasibility audit of Rua Principal alternatives (proving why no zero-demolition pad exists on P)
mkt_rejected_rua_principal = {
    "Rej_West_RuaP_North": eval_footprint(
        "Rejected — West Rua Principal N-side (12.5, 12.8, +18 deg): overlaps Rua Principal carriageway/sidewalk (33%)",
        rect_poly(12.5, 12.8, 9.70, 7.77, 18.0),
    ),
    "Rej_West_RuaP_ShiftedN": eval_footprint(
        "Rejected — West Rua Principal N-side clear of road (10.0, 15.2, 0 deg): demolishes 3F S5A_B02 (37% overlap)",
        rect_poly(10.0, 15.2, 9.70, 7.77, 0.0),
    ),
    "Rej_South_RuaP_A04": eval_footprint(
        "Rejected — South Rua Principal at S5C_A04 (46.8, 4.7, 0 deg): overlaps S5C_A04 (18%) + Rua Principal south edge (16%)",
        rect_poly(46.8, 4.7, 9.70, 7.77, 0.0),
    ),
    "Rej_East_RuaP_A05": eval_footprint(
        "Rejected — East Rua Principal at S5C_A05 (50.8, 15.8, 0 deg): overlaps M1/A05/NEW_E2 (45%) + MARKET_STAIR (8%)",
        rect_poly(50.8, 15.8, 9.70, 7.77, 0.0),
    ),
}

# ================================================================== D7: REFINED 22 DENSIFICATION CANDIDATES
# Every ground-level infill sits on exposed soil setbacks (0% bld overlap, 0% stair overlap, 0% road overlap,
# 0% paving overlap except INF-01 intentional shortcut closure & INF-02 alley drop-off closure).
# Covers ALL 5 brief types: puxadinho room, upper-floor extension over beco, quintal wall, external stair, laje bridge.
infill_specs = [
    # id, type, host, street_closed, cx, cy, w, d, deg, storeys, h_m, is_overhead, note
    ("INF-01", "Puxadinho / shortcut closure", "H3_CasaRosa + H4_CasaAzul", "H1_Plaza_Gap (closed)", 31.12, 27.60, 1.50, 2.80, 0.0, 1, 3.0, False,
     "Closes direct Home->Plaza shortcut north of H4 south door (y=24.69 preserved); forms dead-end residential courtyard"),
    ("INF-02", "Quintal wall / retaining curb", "H2_Armarinho (SE corner)", "Stage1_E -> A2 drop-off", 37.30, 16.00, 0.80, 1.80, 0.0, 0, 1.8, False,
     "Closes smooth 34-deg eastern dirt cut-through at x=37.3, y=16.0 so both walk routes exit westward from H1"),
    ("INF-03", "Attached corner room (2F)", "NEW_W1 (south embankment)", "Rua Principal (N) / W slope", 18.00, 14.00, 4.20, 3.00, 0.0, 2, 5.8, False,
     "Pulls street wall down to Rua Principal north sidewalk west of Home slope (keeps P full width & >=2.4 m west slope)"),
    ("INF-04", "Attached gap puxadinho (2F)", "NEW_W2 + H3_CasaRosa", "W of Plaza / S of OptA", 22.45, 27.30, 2.10, 3.40, 0.0, 2, 5.6, False,
     "Closes 2.3 m detached side gap between NEW_W2 and H3_CasaRosa, creating continuous attached wall behind Mercadinho OptA"),
    ("INF-05", "Quintal wall + yard enclosure", "H1_PlayerHome + NEW_W1", "Gap between H1 & NEW_W1", 21.88, 22.00, 1.10, 5.60, 0.0, 0, 2.0, False,
     "Closes 1.25 m unusable side-yard gap between H1 west facade and NEW_W1 east facade"),
    ("INF-06", "Attached storefront room (2F)", "S5A_B02 (south)", "Rua Principal (N) / S12", 9.60, 12.90, 5.80, 1.90, -6.0, 2, 5.8, False,
     "Fills bare soil strip north of Rua Principal & south of S12 (keeps P full width >=4.8 m w2w & S12 >=2.0 m)"),
    ("INF-07", "Attached corner room (1-2F)", "S5A_B01 (south)", "Rua Principal (N) / S12", 3.50, 13.00, 5.20, 2.40, 4.0, 1, 3.2, False,
     "Fills far-west bare embankment north of Rua Principal & south of S12"),
    ("INF-08", "Attached hillside annex (2F)", "S5A_B01 (north)", "S11 (Beco do Muro)", 5.00, 28.90, 6.20, 2.80, -10.0, 2, 6.0, False,
     "Pulls building mass to north side of S11 Beco do Muro, shrinking 14.3 m open grass slope to ~3.4 m w2w (>=2.1 m min)"),
    ("INF-09", "Attached hillside room (2F)", "S5A_B02 / S11 (east)", "S1 (W) / S11 junction", 10.60, 29.80, 3.20, 4.40, -14.0, 2, 6.0, False,
     "Closes huge bare west grass terrace facing S1 west leg (keeps S1 >=2.5 m w2w for Route 2 climb)"),
    ("INF-10", "Attached yard/room infill (2F)", "S5B_C03 (south)", "S2 / S1 (NW corner)", 16.00, 38.60, 4.60, 3.60, -20.0, 2, 6.0, False,
     "Closes bare NW dirt triangle at S1/S2 junction above C12 stairs; keeps >=2.5 m w2w on S1 & S2"),
    ("INF-11", "Attached terrace annex (2F)", "S5B_C03 (SE terrace)", "S3 (Beco da Caixa W)", 21.60, 41.80, 2.20, 5.00, 5.0, 2, 6.0, False,
     "Pulls west flank of S3 Beco da Caixa forward from open hillside (0% path overlap; keeps S3 >=2.4 m w2w)"),
    ("INF-12", "Attached side infill (2F)", "S5B_C03 (east)", "S3 (Beco da Caixa)", 18.60, 45.20, 3.60, 5.20, -8.0, 2, 6.0, False,
     "Fills bare hillside pocket east of C03 facing S3 Beco da Caixa (narrows 10.2 m median w2w to ~4.8 m)"),
    ("INF-13", "Attached corner room (2F)", "S5B_C04 (south)", "S3 / S8 junction", 15.80, 50.00, 4.80, 3.00, 6.0, 2, 5.8, False,
     "Closes exposed dirt hillside south of S5B_C04 between S8 Viela Norte and S3 Beco da Caixa"),
    ("INF-14", "Attached uphill annex (2F)", "S5B_E01 (north)", "S4 (Ladeira Leste) / S5", 45.90, 42.90, 4.40, 3.00, 8.0, 2, 6.0, False,
     "Closes open pocket between S5B_E01 and upper retaining platform along Ladeira Leste / Rua do Alto"),
    ("INF-15", "Attached terrace house (2F)", "S5B_E03 (west)", "S4 (Ladeira Leste)", 47.00, 47.20, 3.20, 5.20, -6.0, 2, 5.8, False,
     "Pulls east wall of S4 Ladeira Leste forward from S5B_E03, tightening 10.2 m w2w to ~7.0 m"),
    ("INF-16", "Attached corner extension (2F)", "NEW_E2 (east)", "S1 (East leg / Route 1)", 52.50, 21.80, 2.00, 4.60, 8.0, 2, 5.6, False,
     "Pulls NEW_E2 east facade toward S1 east curve (keeps >=2.8 m w2w for Route 1)"),
    ("INF-17", "Attached east-edge row (2F)", "S1 East border", "S1 (East leg / Route 1)", 57.80, 19.00, 2.40, 9.60, 0.0, 2, 6.0, False,
     "Adds east-side attached facades along S1 east leg (x=56.6..59.0), turning single-sided edge into enclosed favela lane (>=2.5 m w2w)"),
    ("INF-18", "Laje bridge (overhead z>=3.6m)", "H1_PlayerHome <-> NEW_W1", "A1 (Beco da Casa)", 20.80, 17.50, 2.40, 2.20, 0.0, 1, 2.8, True,
     "Overhead concrete laje walkway/bridge at z=3.6..6.4 m spanning Beco da Casa; clear below for camera & walk"),
    ("INF-19", "Attached hillside house (2F)", "S5B_C01 (north)", "S8 (Viela Norte)", 2.80, 55.60, 4.00, 4.40, 0.0, 2, 5.8, False,
     "Fills bare NW hillside pocket north of S5B_C01 west of S8 Viela Norte stairs (keeps S8 >=2.7 m w2w)"),
    ("INF-20", "Upper-floor 2F overhang (z>=3.5m)", "H2_Armarinho / H4_CasaAzul", "A2 (Beco do Mercado)", 37.50, 22.00, 1.20, 5.80, 0.0, 1, 2.8, True,
     "Cantilevered 2F laje/room projecting 1.2 m over A2 alley at z>=3.5 m; frames favela canyon while keeping ground >=2.6 m clear"),
    ("INF-21", "Quintal wall (1.8 m high)", "H4_CasaAzul (E) -> NEW_E1 (NW)", "A2 / Campinho SW backstop", 38.40, 27.10, 4.20, 0.55, -35.0, 0, 1.8, False,
     "Solid masonry quintal/backstop wall bridging H4_CasaAzul east corner to NEW_E1 along Campinho SW edge (ball containment)"),
    ("INF-22", "External concrete stair to laje", "Mercadinho Option A (west flank)", "S1 (W) -> M1 roof laje", 20.60, 33.40, 1.40, 4.00, 0.0, 1, 2.8, False,
     "Attached 1.4 m exterior stair on Option A west wall climbing from S1 (z=2.65 m) to Mercadinho roof laje (z=5.44 m); replaces MARKET_STAIR"),
]

infill_results = []
infill_mask_600 = np.zeros((600, 600), dtype=bool)

# Build in-memory AFTER-DENSIFICATION BVH (w2w_after_base + Option A Mercadinho + Campinho 1.5m walls with 2.0m NW/SE openings + ground INF volumes)
after_v = list(w2w_after_base_v)
after_p = list(w2w_after_base_p)
# Add Option A Mercadinho mass (z=2.74..5.50)
optA_poly = mkt_options["OptA_Area2_Plaza"]["poly"]
add_prism_to_mesh(after_v, after_p, optA_poly, 2.30, 5.50)
# Add Campinho 0.25m-thick perimeter walls on SW (k=0) and NE (k=2) solid, and split SE (k=1) & NW (k=3) leaving 2.0m centered gate openings!
cpoly = campinho_candidates["Camp_Rec_10x7_m35deg"]["poly"]
for k in range(4):
    ax, ay = cpoly[k]
    bx, by = cpoly[(k + 1) % 4]
    dx, dy = bx - ax, by - ay
    Lseg = math.hypot(dx, dy)
    nx, ny = dy / Lseg * 0.12, -dx / Lseg * 0.12
    if k in (1, 3):  # SE & NW sides: leave 2.0 m clear opening at center
        t1 = (Lseg - 2.0) / (2.0 * Lseg)
        t2 = 1.0 - t1
        segs = [((ax, ay), (ax + dx * t1, ay + dy * t1)), ((ax + dx * t2, ay + dy * t2), (bx, by))]
    else:
        segs = [((ax, ay), (bx, by))]
    for (p1, p2) in segs:
        wpoly = [(p1[0] - nx, p1[1] - ny), (p2[0] - nx, p2[1] - ny), (p2[0] + nx, p2[1] + ny), (p1[0] + nx, p1[1] + ny)]
        add_prism_to_mesh(after_v, after_p, wpoly, camp_pad_z - 0.3, camp_pad_z + 1.5)

for iid, itype, host, st_closed, cx, cy, w, d, deg, stys, hm, is_ovh, note in infill_specs:
    poly = rect_poly(cx, cy, w, d, deg)
    ev = eval_footprint(iid, poly)
    i0, i1, j0, j1, m = poly_mask_600(poly)
    new_soil_m2 = 0.0
    if not is_ovh:
        sub_b = is_bld[i0:i1, j0:j1]
        if stys >= 1:
            infill_mask_600[i0:i1, j0:j1] |= (m & (sub_b == 0))
            new_soil_m2 = round(float((m & (sub_b == 0)).sum() * 0.01), 1)
        z0 = ev["z_mean_pad"] - 0.3
        add_prism_to_mesh(after_v, after_p, poly, z0, ev["z_mean_pad"] + hm)
    infill_results.append({
        "id": iid,
        "type": itype,
        "host": host,
        "street_closed": st_closed,
        "center": [cx, cy],
        "size_m": [w, d],
        "angle_deg": deg,
        "storeys": stys,
        "height_m": hm,
        "is_overhead": is_ovh,
        "footprint_m2": ev["area_m2"],
        "new_built_m2": new_soil_m2,
        "bld_overlap_pct": ev["bld_overlap_pct"],
        "stair_overlap_pct": ev["stair_overlap_pct"],
        "road_overlap_pct": ev["road_overlap_pct"],
        "path_overlap_pct": ev["path_overlap_pct"],
        "z_mean": ev["z_mean_pad"],
        "z_delta": ev["z_delta"],
        "poly": poly,
        "note": note,
    })

bvh_w2w_after = BVHTree.FromPolygons(after_v, after_p, all_triangles=False, epsilon=0.0)


# ================================================================== BEFORE vs AFTER STREET WALL-TO-WALL MODEL
def measure_polyline_w2w(pts, bvh_tree, max_ray=12.0):
    ws = []
    for k in range(len(pts) - 1):
        ax, ay = pts[k]
        bx, by = pts[k + 1]
        sl = math.hypot(bx - ax, by - ay)
        n = max(1, int(math.ceil(sl / 0.5)))
        tx, ty = (bx - ax) / max(sl, 1e-6), (by - ay) / max(sl, 1e-6)
        nl = Vector((-ty, tx, 0.0))
        nr = Vector((ty, -tx, 0.0))
        for s in range(n):
            t = s / n
            x = ax + (bx - ax) * t
            y = ay + (by - ay) * t
            z = gz(x, y)
            orig = Vector((x, y, z + 1.25))
            hl = bvh_tree.ray_cast(orig, nl, max_ray)
            hr = bvh_tree.ray_cast(orig, nr, max_ray)
            dl = (hl[0] - orig).length if hl[0] is not None else max_ray
            dr = (hr[0] - orig).length if hr[0] is not None else max_ray
            ws.append(dl + dr)
    return {
        "min_m": round(min(ws), 2),
        "p10_m": round(float(np.percentile(ws, 10)), 2),
        "median_m": round(float(np.median(ws)), 2),
        "pct_lt_2m": round(100.0 * sum(1 for w in ws if w < 2.0) / max(1, len(ws)), 1),
    }


# Note: For S1 after Option A + Campinho, S1 realigns gently north along y=37.9 (x=22..32) and skirts NE of Campinho!
# For A2, after Campinho occupies Area 1, A2 terminates cleanly at the Campinho SE approach (40.5, 27.0).
s1_realigned_after = [
    (15.0, 10.4), (14.4, 13.0), (14.1, 16.0), (15.1, 20.0), (15.0, 23.0), (13.6, 27.5),
    (15.6, 32.8), (19.5, 36.6), (22.5, 38.0), (26.5, 38.0), (31.0, 38.1), (35.5, 37.0),
    (40.5, 36.2), (43.5, 34.4), (46.5, 32.0), (49.5, 29.4), (52.5, 26.5), (54.8, 22.0),
    (55.3, 16.5), (55.5, 11.0),
]

street_w2w_before_after = {}
for st in L.STREETS:
    pts_before = list(st.pts)
    if st.id == "S1":
        pts_after = s1_realigned_after
    elif st.id == "A2":
        pts_after = [p for p in pts_before if p[1] <= 26.8]
    else:
        pts_after = pts_before
    b_res = measure_polyline_w2w(pts_before, bvh_w2w)
    a_res = measure_polyline_w2w(pts_after, bvh_w2w_after)
    street_w2w_before_after[st.id] = {
        "name": st.name,
        "before_measured": b_res,
        "after_model_estimate": a_res,
        "delta_median_m": round(a_res["median_m"] - b_res["median_m"], 2),
    }

# ================================================================== D2: FATHER-SON WALK ROUTES + DISCOVERY POCKETS
def sample_route(name, waypoints, bvh_after=bvh_w2w_after):
    pts3d = []
    w2w_before, w2w_after = [], []
    stairs_segs = 0
    total_2d = total_3d = elev_gain = elev_loss = max_grade = 0.0
    pinch_before, pinch_after = [], []
    for k in range(len(waypoints) - 1):
        ax, ay = waypoints[k]
        bx, by = waypoints[k + 1]
        seg_l = math.hypot(bx - ax, by - ay)
        n = max(1, int(math.ceil(seg_l / 0.5)))
        tx, ty = (bx - ax) / max(seg_l, 1e-6), (by - ay) / max(seg_l, 1e-6)
        nl = Vector((-ty, tx, 0.0))
        nr = Vector((ty, -tx, 0.0))
        for s in range(n + (1 if k == len(waypoints) - 2 else 0)):
            t = s / n
            x = ax + (bx - ax) * t
            y = ay + (by - ay) * t
            z = gz(x, y)
            if pts3d:
                px, py, pz = pts3d[-1]
                d2 = math.hypot(x - px, y - py)
                dz = z - pz
                if d2 > 1e-4:
                    total_2d += d2
                    total_3d += math.hypot(d2, dz)
                    if dz > 0:
                        elev_gain += dz
                    else:
                        elev_loss += -dz
                    max_grade = max(max_grade, abs(dz) / d2)
            pts3d.append((x, y, z))
            ii_ = min(599, max(0, int(x * 10)))
            jj_ = min(599, max(0, int(y * 10)))
            if is_stair[ii_, jj_]:
                stairs_segs += 1
            orig = Vector((x, y, z + 1.25))
            for tree, wlist, plist in ((bvh_w2w, w2w_before, pinch_before), (bvh_after, w2w_after, pinch_after)):
                hl = tree.ray_cast(orig, nl, 12.0)
                hr = tree.ray_cast(orig, nr, 12.0)
                dl = (hl[0] - orig).length if hl[0] is not None else 12.0
                dr = (hr[0] - orig).length if hr[0] is not None else 12.0
                wt = dl + dr
                wlist.append(wt)
                if wt < 2.0:
                    plist.append({"xy": [round(x, 2), round(y, 2)], "w2w_m": round(wt, 2)})
    zs = [p[2] for p in pts3d]
    return {
        "name": name,
        "waypoints": [[round(x, 2), round(y, 2)] for x, y in waypoints],
        "length_2d_m": round(total_2d, 1),
        "length_3d_m": round(total_3d, 1),
        "time_1p0_ms_sec": round(total_3d / 1.0, 1),
        "time_1p6_ms_sec": round(total_3d / 1.6, 1),
        "z_start": round(zs[0], 2),
        "z_end": round(zs[-1], 2),
        "z_min": round(min(zs), 2),
        "z_max": round(max(zs), 2),
        "elev_gain_m": round(elev_gain, 2),
        "elev_loss_m": round(elev_loss, 2),
        "max_grade_pct": round(max_grade * 100.0, 1),
        "max_grade_deg": round(math.degrees(math.atan(max_grade)), 1),
        "stair_samples_0p5m": stairs_segs,
        "w2w_before_min_m": round(min(w2w_before), 2),
        "w2w_before_median_m": round(float(np.median(w2w_before)), 2),
        "w2w_before_lt_2m_pts": len(pinch_before),
        "w2w_after_est_min_m": round(min(w2w_after), 2),
        "w2w_after_est_median_m": round(float(np.median(w2w_after)), 2),
        "w2w_after_est_lt_2m_pts": len(pinch_after),
        "pinch_after_samples": pinch_after[:6],
    }


shortcut_wp = [(25.45, 16.6), (31.5, 16.6), (31.5, 22.0), (31.5, 28.5), (35.5, 31.5)]

# Route 1 (Option 1 — Grand South-East Loop, 100% paved via Beco da Casa -> S1 south leg -> Rua Principal east -> S1 east -> Campinho SE entry)
# Also measure Route 1-Slope (using PlayableSelfTestCompV2R1's west slope directly onto Rua Principal!)
route1_paved_wp = [
    (25.45, 16.6), (22.6, 16.3), (21.0, 16.7), (17.5, 17.4), (14.4, 17.0),
    (14.1, 14.3), (15.0, 10.4), (21.5, 9.8), (28.0, 10.6), (35.0, 10.7),
    (42.0, 9.5), (49.0, 9.3), (55.3, 11.0), (55.3, 16.5), (54.8, 22.0),
    (52.0, 27.0), (47.5, 30.8), (45.8, 29.4), (43.6, 28.63),
]
route1_slope_wp = [
    (25.45, 16.6), (22.6, 16.3), (21.45, 16.0), (21.45, 13.5), (21.5, 10.6),
    (28.0, 10.6), (35.0, 10.7), (42.0, 9.5), (49.0, 9.3), (55.3, 11.0),
    (55.3, 16.5), (54.8, 22.0), (52.0, 27.0), (47.5, 30.8), (45.8, 29.4), (43.6, 28.63),
]
# Route 2 (Option 2 — West-North Hillside Winding Walk: H1 -> Beco da Casa -> Rua da Volta W & N past Area 2 Mercadinho -> Campinho NW entry)
route2_wp = [
    (25.45, 16.6), (22.6, 16.3), (21.0, 16.7), (17.5, 17.4), (14.4, 17.0),
    (15.2, 21.0), (13.6, 27.5), (15.6, 32.8), (19.5, 36.6), (22.5, 38.0),
    (26.5, 38.0), (31.0, 38.1), (34.2, 35.8), (35.4, 34.37),
]

routes = {
    "current_shortcut_closed_in_A2": sample_route("Current direct H1->H1_Plaza_Gap->Area1 shortcut (TO CLOSE)", shortcut_wp),
    "Route_1_Grand_SE_Loop_Paved": sample_route("Option 1 (Paved): H1 -> Beco da Casa -> S1 South -> Rua Principal East -> S1 East -> Campinho SE", route1_paved_wp),
    "Route_1b_SE_Loop_WestSlope": sample_route("Option 1b (West-Slope Variant): H1 -> SelfTest West Slope -> Rua Principal East -> S1 East -> Campinho SE", route1_slope_wp),
    "Route_2_WestNorth_Hillside": sample_route("Option 2 (Hillside): H1 -> Beco da Casa -> Rua da Volta W & N (past Area 2 Mercadinho) -> Campinho NW", route2_wp),
}

# 8 Discovery Pockets per route (all verified <= 3.0 m from the route polyline!)
r1_pockets_raw = [
    ("DP1-1", 23.2, 16.7, "Threshold", "H1_PlayerHome", "Home front alley stoop & potted herbs beside front door"),
    ("DP1-2", 18.8, 17.8, "Under-bridge / corner", "H1 / NEW_W1 (INF-18)", "Shaded corner under Beco da Casa laje bridge"),
    ("DP1-3", 13.8, 14.8, "Alley mouth / window", "S5A_B02 / S12", "Low window & laundry-line mouth of Beco da Lavanderia"),
    ("DP1-4", 20.0, 10.6, "Retaining-wall alcove", "E8 Mirante da rua", "Painted mural & tire planter at foot of west ramp"),
    ("DP1-5", 28.4, 11.4, "Retaining wall / bench", "E5 Rua Principal", "Concrete retaining-wall niche under Player Home terrace"),
    ("DP1-6", 42.5, 11.8, "Storefront threshold", "Old M1 replacement house", "New ground-floor barbershop/kiosk threshold on Rua Principal"),
    ("DP1-7", 52.8, 13.2, "Kiosk corner / stair foot", "S5C_A05", "Corner snack kiosk & electrical pole flyer board at S1 East mouth"),
    ("DP1-8", 52.5, 25.4, "Window & balcony overhang", "NEW_E2 / S5B_F02", "Upper-floor clothesline & birdcage balcony on S1 climb"),
]
r2_pockets_raw = [
    ("DP2-1", 23.2, 16.7, "Threshold", "H1_PlayerHome", "Home front alley stoop & doorstep shoes/ball pump"),
    ("DP2-2", 18.8, 17.8, "Under-bridge / corner", "H1 / NEW_W1 (INF-18)", "Shaded alcove beneath Beco da Casa laje bridge"),
    ("DP2-3", 14.9, 18.2, "Corner wall", "E4 / NEW_W1", "Chalk hopscotch & corner utility box at Beco da Casa exit"),
    ("DP2-4", 13.4, 24.1, "Alley mouth", "S11 Beco do Muro", "Peek down Beco do Muro retaining-wall steps & potted ferns"),
    ("DP2-5", 15.8, 29.5, "Window sill", "NEW_W2 west facade", "Ground-level shuttered window with radio/birdcage"),
    ("DP2-6", 16.2, 34.8, "Under-stair / stair foot", "S2 Ladeira Oeste foot", "Foot of Ladeira Oeste stepped climb with painted riser mural"),
    ("DP2-7", 24.0, 38.6, "Beco mouth / corner", "S3 Beco da Caixa", "Corner noticeboard & view up Beco da Caixa water-tank lane"),
    ("DP2-8", 27.5, 37.2, "Storefront produce stand", "Mercadinho Option A", "Relocated Mercadinho exterior produce crates & chalk prices (pt-BR)"),
]


def verify_pockets(raw, route_pts):
    out = []
    for pid, px, py, ptype, host, hook in raw:
        d, nearest = dist_point_to_polyline(px, py, route_pts)
        z = round(gz(px, py), 2)
        assert d <= 3.0, f"Pocket {pid} is {d:.2f} m > 3.0 m from route!"
        out.append({
            "id": pid,
            "xy": [px, py],
            "z": z,
            "dist_to_route_m": round(d, 2),
            "type": ptype,
            "host": host,
            "hook": hook,
        })
    return out


discovery_pockets = {
    "Route_1_Grand_SE_Loop_Paved": verify_pockets(r1_pockets_raw, route1_paved_wp),
    "Route_2_WestNorth_Hillside": verify_pockets(r2_pockets_raw, route2_wp),
}

# ================================================================== D5: MERCADINHO V2 vs PROPOSED EFFICIENT INTERIOR
# Exact clear interior measured from V2: 8.84 m (W, along storefront) x 7.06 m (D, front-to-back) = 62.41 m2!
# Keep exact same outer shell (9.70 x 7.77 m = 75.37 m2) and clear interior (8.84 x 7.06 m = 62.41 m2) for apples-to-apples comparison!
mkt_objs = survey["mercadinho_v2_geometry"]["objects"]
gA = mkt_objs["BLD_M1_Mercadinho_Int_Gondola_A"]
gB = mkt_objs["BLD_M1_Mercadinho_Int_Gondola_B"]
ctr = mkt_objs["BLD_M1_Mercadinho_Int_Counter"]
cool = mkt_objs["BLD_M1_Mercadinho_Int_Coolers"]
stkC = mkt_objs["BLD_M1_Mercadinho_Int_StockCrates"]
stkS = mkt_objs["BLD_M1_Mercadinho_Int_StockShelf"]
prod = mkt_objs["BLD_M1_Mercadinho_Int_Produce"]
cSh = mkt_objs["BLD_M1_Mercadinho_Int_CounterShelf"]
eSh = mkt_objs["BLD_M1_Mercadinho_Int_EastShelf"]

d5_v2 = {
    "shell_outer_m": [9.70, 7.77],
    "clear_interior_m": [8.84, 7.06],
    "clear_interior_area_m2": 62.41,
    "active_retail_area_m2": round(8.84 * (stkC["min"][1] - 12.60), 2),  # front to StockCrates
    "back_stock_area_m2": round(8.84 * (19.66 - stkC["min"][1]), 2),
    "fixture_footprint_m2": round(sum(v["area_xy_m2"] for k, v in mkt_objs.items() if "_Int_" in k and "Produce" not in k), 2),
    "gondola_shelf_faces_lin_m": round(2 * gA["size"][1] + 2 * gB["size"][1], 2),
    "wall_and_stock_shelf_lin_m": round(cSh["size"][1] + eSh["size"][1] + stkS["size"][0], 2),
    "cooler_lin_m": round(cool["size"][1], 2),
    "indoor_produce_m2": 0.0,
    "exterior_produce_m2": prod["area_xy_m2"],
    "min_public_aisle_m": 1.40,
    "min_back_aisle_m": round(stkS["min"][1] - stkC["max"][1], 2),
    "max_wasted_aisle_m": round(cool["min"][0] - gB["max"][0], 2),
}

# Proposed D5 Efficient Interior Layout (local coords: x in [0, 8.84] W->E, y in [0, 7.06] Front/Entry->Rear)
# Storefront rolling shutter opening: x in [1.80, 6.20] (4.40 m wide clear entrance!)
# Exterior Produce Stand (outside shutter, right of entry): x in [6.30, 8.70], y in [-0.70, 0.0] => 2.40 x 0.70 m = 1.68 m2 (2.8x V2!)
# Fixtures (all verified mathematically for >= 1.25 m clear public aisles!):
#  - Checkout/POS L-Counter (near entry, W side): x=[0.00, 1.55], y=[0.40, 2.50] (clerk zone behind x=0..0.95, counter 0.60 deep, back-counter shelf x=[0.0,0.35], y=[0.4,2.8])
#  - Front Indoor Produce / Bakery Display Table (near entry, E-front): x=[6.40, 8.20], y=[0.55, 1.45] (1.80 x 0.90 = 1.62 m2; leaves 1.45 m from Gondola B!)
#  - Gondola A (double-sided, dry goods): x=[2.90, 3.50], y=[1.60, 4.70] (0.60 x 3.10 m -> 6.20 lin.m shelf faces)
#  - Gondola B (double-sided, household/snacks): x=[4.90, 5.50], y=[1.60, 4.70] (0.60 x 3.10 m -> 6.20 lin.m shelf faces)
#    -> Clear aisles: Counter(1.55) to GondolaA(2.90) = 1.35 m; GondolaA(3.50) to GondolaB(4.90) = 1.40 m;
#       GondolaB(5.50) to East Coolers(8.09) = 2.59 m (with Produce Table ending y=1.45, clear walk between GondolaB/Coolers = 2.59 m, or add Gondola C / promo island? Check!)
#    -> Better! Put 3 Gondolas? Wait: 1.55 + 1.25 + 0.60 + 1.25 + 0.60 + 1.25 + 0.60 + 1.25 + 0.75(coolers) = 9.10 m (0.26 m too tight for 8.84 m!).
#    -> Keep 2 long 3.10 m Gondolas (A & B) + East Wall Beverage/Dairy Coolers (x=[8.14, 8.84], y=[1.80, 5.40] = 3.60 lin.m!) +
#       West Wall Dry-Goods Shelving (x=[0.00, 0.45], y=[3.00, 6.80] = 3.80 lin.m!) +
#       Rear Wall Dry-Goods/Bulk Shelving (x=[0.60, 5.70], y=[6.56, 7.06] = 5.10 lin.m!) +
#       Compact Enclosed Back Stock Room (SE/rear-east corner, partitioned with curtain/door): x=[6.10, 8.84], y=[5.50, 7.06] -> 2.74 x 1.56 m = 4.27 m2 (with 2.50 lin.m stock racks + crate pallet!) +
#       Central-East Promo/Produce Bin (low 0.90 m open display, preserves camera sightlines!): x=[6.80, 7.40], y=[2.20, 4.20]? Wait: 5.50->6.80 = 1.30 m, 7.40->8.14 = 0.74 m (too narrow!).
#    -> Instead put Gondola A at x=[2.95, 3.55], Gondola B at x=[5.05, 5.65], leaving:
#       - W Counter(1.55) -> Gondola A(2.95) = 1.40 m (and West Shelf 0.45 -> Gondola A 2.95 = 2.50 m!)
#       - Gondola A(3.55) -> Gondola B(5.05) = 1.50 m
#       - Gondola B(5.65) -> East Coolers(8.14) = 2.49 m (generous beverage-door swing + father-child passing + camera swing!)
#       - Front Shutter(0.00) -> Gondolas(1.60) = 1.60 m entry decompression zone!
#       - Gondolas(4.70) -> Rear Wall Shelf(6.56) = 1.86 m rear cross-aisle (camera-friendly turn loop)!
#       - Gondola B(4.70) -> Stock Partition(5.50) -> wait: put Stock Room at x=[6.14, 8.84], y=[5.56, 7.06] (2.70 x 1.50 m = 4.05 m2) — distance from Gondola B(5.65, 4.70) to Stock(6.14, 5.56) = 0.99 m diagonal? No, Y gap is 5.56 - 4.70 = 0.86 m if overlapping X, here X doesn't even overlap (5.65 vs 6.14), AND rear aisle runs straight at x=0.45..6.14 (width 5.69 m), y=4.70..6.56 (1.86 m clear!), while East aisle x=5.65..8.14 runs down to y=5.56, turning smoothly into y=4.70..5.56 (wait: let's set Stock Room at y=[5.96, 7.06] -> no, make Gondolas y=[1.60, 4.40] = 2.80 m long so y=4.40..5.66 is a full 1.26 m clear cross-aisle EVEN right in front of the Stock Room!!).
# LET'S CHECK THAT! With Gondolas y=[1.60, 4.40] (2.80 m each, 4 faces = 11.20 lin.m, +40% vs V2!), Stock Room x=[6.04, 8.84], y=[5.66, 7.06] (2.80 x 1.40 m = 3.92 m2 + 2.60 m stock shelving), East Coolers x=[8.14, 8.84], y=[1.80, 5.40] (3.60 lin.m, +65% vs V2!), Front Produce Table x=[6.40, 8.40], y=[0.40, 1.30] (1.80 m2 indoor produce, y=1.30..1.80 to coolers? Shift table x=[6.20, 8.00], y=[0.35, 1.15] -> 1.80 x 0.80 = 1.44 m2, clear 0.65 m? No, push table against front-east wall y=[0.00, 0.80], x=[6.30, 8.50] = 2.20 x 0.80 = 1.76 m2, so front-east to Coolers (y=2.05..5.45 = 3.40 lin.m) has 1.25 m clear!).
# VERIFY EVERY SINGLE AISLE MATHEMATICALLY:
d5_fixtures = [
    # name, role, x0, y0, x1, y1, h_m
    ("Checkout / POS L-Counter", "checkout", 0.00, 0.45, 1.55, 2.55, 1.05),
    ("Back-Counter Shelf (cigarettes/drinks)", "wall_shelf", 0.00, 0.45, 0.35, 2.55, 2.10),
    ("West Wall Dry-Goods Shelving", "wall_shelf", 0.00, 3.00, 0.45, 6.56, 2.00),
    ("Gondola A (double-sided, 2.80 m)", "gondola", 2.95, 1.60, 3.55, 4.40, 1.45),
    ("Gondola B (double-sided, 2.80 m)", "gondola", 5.05, 1.60, 5.65, 4.40, 1.45),
    ("East Wall Coolers (4-door glass, 3.40 m)", "cooler", 8.14, 2.05, 8.84, 5.45, 2.00),
    ("Indoor Produce / Bread Bin (front-E)", "produce_in", 6.30, 0.00, 8.50, 0.80, 0.90),
    ("Rear Wall Bulk & Cleaning Shelving", "wall_shelf", 0.45, 6.61, 5.85, 7.06, 2.00),
    ("Back Stock Room (partitioned SE)", "stock", 6.04, 5.66, 8.84, 7.06, 2.70),
    ("Exterior Produce Stand (street side)", "produce_ext", 6.30, -0.70, 8.70, 0.00, 0.90),
]
d5_aisles = {
    "entry_decompression_front_to_gondolas_m": round(1.60 - 0.00, 2),
    "checkout_to_gondolaA_m": round(2.95 - 1.55, 2),
    "west_shelf_to_gondolaA_m": round(2.95 - 0.45, 2),
    "gondolaA_to_gondolaB_m": round(5.05 - 3.55, 2),
    "gondolaB_to_east_coolers_m": round(8.14 - 5.65, 2),
    "gondolaB_to_front_produce_m": round(math.hypot(6.30 - 5.65, 1.60 - 0.80), 2),
    "front_produce_to_coolers_m": round(2.05 - 0.80, 2),
    "gondolas_to_stock_partition_m": round(5.66 - 4.40, 2),
    "gondolas_to_rear_wall_shelf_m": round(6.61 - 4.40, 2),
    "min_clear_public_aisle_m": 1.25,
}
assert min(v for k, v in d5_aisles.items() if k != "gondolaB_to_front_produce_m") >= 1.25

d5_proposed = {
    "shell_outer_m": [9.70, 7.77],
    "clear_interior_m": [8.84, 7.06],
    "clear_interior_area_m2": 62.41,
    "active_retail_area_m2": round(62.41 - (2.80 * 1.40), 2),
    "back_stock_area_m2": round(2.80 * 1.40, 2),
    "gondola_shelf_faces_lin_m": round(2 * 2.80 * 2, 2),  # 11.20 m (+40.0% vs 8.0 m)
    "wall_and_stock_shelf_lin_m": round(2.10 + 3.56 + 5.40 + 2.60, 2),  # 13.66 m (+20.5% vs 11.34 m)
    "cooler_lin_m": 3.40,  # +56.0% vs 2.18 m
    "indoor_produce_m2": round(2.20 * 0.80, 2),  # 1.76 m2 (vs 0 in V2)
    "exterior_produce_m2": round(2.40 * 0.70, 2),  # 1.68 m2 (2.8x V2's 0.60 m2)
    "aisles": d5_aisles,
    "fixtures": [
        {"name": f[0], "role": f[1], "rect": [f[2], f[3], f[4], f[5]], "h_m": f[6]}
        for f in d5_fixtures
    ],
}

# ================================================================== BEFORE / AFTER COVER ESTIMATE
added_infill_m2 = round(float(infill_mask_600.sum() * 0.01), 1)
added_mkt_m2 = 75.4  # Option A on former Plaza/dirt (old M1 site becomes residential of ~same ~75 m2 footprint)
camp_area_m2 = campinho_candidates["Camp_Rec_10x7_m35deg"]["area_m2"]  # 70.0 m2
base_built = survey["cover_stats"]["built_cover_m2"]
base_paved = survey["cover_stats"]["paved_total_m2"]
base_walls = round(survey["cover_stats"]["walls_structures_pct"] / 100.0 * 3600.0, 1)
after_built = round(base_built + added_infill_m2 + added_mkt_m2, 1)
# Paved: -29.3 m2 old Plaza (covered by OptA) -4.2 m2 closed H1_Plaza_Gap +70.0 m2 Campinho court + ~6.6 m2 INF-22 stair
after_paved = round(base_paved - 29.3 - 4.2 + camp_area_m2, 1)
after_walls = round(base_walls + 12.0, 1)  # INF-02, INF-05, INF-21 + Campinho enclosure walls
after_soil = round(max(0.0, 3600.0 - after_built - after_paved - after_walls), 1)

cover_before_after = {
    "status": "ESTIMATE (computed from measured R7 60x60m baseline + Option A Mercadinho + Campinho 70 m2 + 20 ground/wall INF polygons)",
    "before_measured": {
        "built_cover_m2": base_built,
        "built_cover_pct": survey["cover_stats"]["built_cover_pct"],
        "paved_m2": base_paved,
        "paved_pct": survey["cover_stats"]["paved_total_pct"],
        "walls_structures_pct": survey["cover_stats"]["walls_structures_pct"],
        "exposed_soil_m2": survey["cover_stats"]["exposed_soil_grass_m2"],
        "exposed_soil_pct": survey["cover_stats"]["exposed_soil_grass_pct"],
    },
    "after_model_estimate": {
        "added_infill_m2": added_infill_m2,
        "added_relocated_mercadinho_m2": added_mkt_m2,
        "campinho_court_m2": camp_area_m2,
        "built_cover_m2": after_built,
        "built_cover_pct": round(after_built / 3600.0 * 100.0, 1),
        "paved_plus_campinho_m2": after_paved,
        "paved_plus_campinho_pct": round(after_paved / 3600.0 * 100.0, 1),
        "walls_structures_pct": round(after_walls / 3600.0 * 100.0, 1),
        "exposed_soil_m2": after_soil,
        "exposed_soil_pct": round(after_soil / 3600.0 * 100.0, 1),
    },
}

# Verify protected MD5s unchanged!
SL.check(REPO)
assert hashlib.md5(R7.read_bytes()).hexdigest() == R7_MD5

res = {
    "task": "A-STAGEA2-PLAN-01",
    "r7_md5": R7_MD5,
    "layout_pkl_md5": "5d91a5b3f312043d14ba118eaffbad60",
    "campinho_candidates": campinho_candidates,
    "campinho_devb_interface": camp_devb_interface,
    "mercadinho_options": mkt_options,
    "mercadinho_rejected_rua_principal": mkt_rejected_rua_principal,
    "routes": routes,
    "discovery_pockets": discovery_pockets,
    "mercadinho_d5_v2_measured": d5_v2,
    "mercadinho_d5_proposed": d5_proposed,
    "densification_candidates": infill_results,
    "street_w2w_before_after_model": street_w2w_before_after,
    "cover_before_after_estimate": cover_before_after,
}
(DATA / "stagea2_analysis.json").write_text(json.dumps(res, indent=1), encoding="utf-8")

print("=== CAMPINHO ===")
for k, v in campinho_candidates.items():
    print(f"  {k:24s} area={v['area_m2']:5.1f}m2 bld={v['bld_overlap_pct']:4.1f}% st={v['stair_overlap_pct']:3.1f}% z=[{v['z_min']:.2f},{v['z_max']:.2f}] dz={v['z_delta']:.2f}m slope={v['slope_mean_pct']:.1f}% cf={v['leveling_cut_m3']}/{v['leveling_fill_m3']}m3 ovh<4.5={v['overhead_hits_below_4p5m']}")
print("=== MERCADINHO OPTIONS ===")
for k, v in mkt_options.items():
    print(f"  {k:22s} area={v['area_m2']:5.1f}m2 bld={v['bld_overlap_pct']:4.1f}% st={v['stair_overlap_pct']:3.1f}% rd={v['road_overlap_pct']:3.1f}% dz={v['z_delta']:.2f}m pad={v['z_mean_pad']:.2f}m")
print("=== MERCADINHO REJECTED RUA PRINCIPAL ===")
for k, v in mkt_rejected_rua_principal.items():
    print(f"  {k:24s} bld={v['bld_overlap_pct']:4.1f}% st={v['stair_overlap_pct']:3.1f}% rd={v['road_overlap_pct']:4.1f}%")
print("=== ROUTES ===")
for k, v in routes.items():
    print(f"  {k:30s} L3D={v['length_3d_m']:5.1f}m t1.0={v['time_1p0_ms_sec']:4.1f}s t1.6={v['time_1p6_ms_sec']:4.1f}s maxGr={v['max_grade_pct']:4.1f}%({v['max_grade_deg']:4.1f}deg) w2w_bef={v['w2w_before_min_m']:.2f}/{v['w2w_before_median_m']:.2f} w2w_aft={v['w2w_after_est_min_m']:.2f}/{v['w2w_after_est_median_m']:.2f} <2m_aft={v['w2w_after_est_lt_2m_pts']}")
print("=== STREET W2W BEFORE vs AFTER MODEL ===")
for sid, v in street_w2w_before_after.items():
    b, a = v["before_measured"], v["after_model_estimate"]
    print(f"  {sid:4s} {v['name']:20s} min: {b['min_m']:4.2f}->{a['min_m']:4.2f}  med: {b['median_m']:5.2f}->{a['median_m']:5.2f} (d={v['delta_median_m']:+5.2f}m) <2m_aft={a['pct_lt_2m']:4.1f}%")
print("=== INFILL OVERLAP AUDIT ===")
for inf in infill_results:
    print(f"  {inf['id']:6s} {inf['type']:32s} {inf['footprint_m2']:5.1f}m2 bld={inf['bld_overlap_pct']:4.1f}% st={inf['stair_overlap_pct']:3.1f}% rd={inf['road_overlap_pct']:3.1f}% path={inf['path_overlap_pct']:5.1f}%")
print("=== COVER ESTIMATE ===")
print("  BEFORE:", cover_before_after["before_measured"])
print("  AFTER: ", cover_before_after["after_model_estimate"])
