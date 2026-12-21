"""A-STAGEB-TERRAIN-01: independent deterministic Blender precheck for Stage B3 tropical foliage (Blender 5.3, background).

Loads the protected R7 scene read-only through b3_site.load, verifies all texture links in blend/active/favela_stageb3_foliage_r1.blend,
appends the foliage meshes in memory (never saves either .blend), and gates every acceptance criterion independently of the generator:
  G1_triangles        total foliage triangles <= 45,000; object count and triangle count match export JSON.
  G2_no_floating      0 floating plants: ground-rooted plants anchored into uncovered R7 ground (root_z <= g + 0.02, min_v <= g + 0.05,
                      g - root_z <= 0.35); Primavera rooted behind wall + drape near wall; Mangueira canopy seated on Plaza trunk top.
  G3_no_overlaps      0 BVH polygon overlaps with R7 solid meshes (buildings, interiors, Mercadinho, Player Home V10.1, walls, rails, props),
                      0 overlaps with STAIR_District_Platforms, 0 bench/other overlap for Mangueira, 0 foliage digging into terrain above root zone.
  G4_door_clearance   every foliage vertex >= 0.85 m horizontal clearance from every door / shutter / entrance / Mercadinho stair endpoint.
  G5_walkable_clear   every foliage vertex below head clearance (z < ground + 2.10 m) clear of analytical streets/sidewalks/alleys/Plaza
                      (street_d >= 0.05 m), walkable lattice points (>= 0.40 m), and 39-check route waypoints (>= 0.50 m).
  G6_camera_envelope  every foliage vertex (100% vertex check, no stride) outside the unoccluded HybridCameraV2 envelope (pitch <= 20 deg for
                      Plaza canopy overhead; full 0..55 deg range for all ground / wall foliage).
  G7_sightlines       0 foliage vertices intruding into either landmark sightline cone (Plaza -> NE, Rua do Alto -> NE).
  G8_families_shadows all 6 families present, Primavera count in 5..8, Capim shadow casting off, larger families shadow casting on, 0 colliders.
  G9_hashes_textures  protected R7 .blend and src/_layout_v3.pkl MD5 unchanged; foliage .blend/.fbx MD5 match export JSON; all // textures resolve.

    blender -b --factory-startup --python-exit-code 1 --python precheck_foliage.py -- --out verification/A-STAGEB-TERRAIN-01/data/precheck_foliage.json
"""
import hashlib, json, math, sys, time
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402

L = SL.install(REPO)
from favela_res import street_surface as SS  # noqa: E402
import b3_site as B  # noqa: E402

R7 = REPO / B.R7_REL
FOL_BLEND = REPO / "blend" / "active" / "favela_stageb3_foliage_r1.blend"
FOL_FBX = REPO / "export" / "favela_stageb3_foliage_r1.fbx"
FOL_JSON = REPO / "export" / "favela_stageb3_foliage_r1.json"
TRI_BUDGET = 45000
BRIEF_DOOR_MIN = 0.85

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = Path(argv[argv.index("--out") + 1]).resolve() if "--out" in argv else (HERE.parent / "data" / "precheck_foliage.json")

t0 = time.time()
r7_md5_before = hashlib.md5(R7.read_bytes()).hexdigest()
pkl_md5_before = hashlib.md5((REPO / "src" / "_layout_v3.pkl").read_bytes()).hexdigest()
exp = json.loads(FOL_JSON.read_text(encoding="utf-8"))

# Check relative // texture paths inside foliage .blend first (read-only)
bpy.ops.wm.open_mainfile(filepath=str(FOL_BLEND))
tex_checks = []
tex_missing = []
for img in bpy.data.images:
    if not img.filepath:
        continue
    abs_p = Path(bpy.path.abspath(img.filepath)).resolve()
    ok = abs_p.exists()
    tex_checks.append({"name": img.name, "filepath": img.filepath, "resolved": str(abs_p), "exists": ok})
    if not ok:
        tex_missing.append(img.filepath)

# Load protected R7 site model read-only
S = B.load(REPO, L, SS)

# Build separate bench-only BVH for PROP_Plaza_TreeBench (so Mangueira canopy is checked against the bench too)
pt_obj = bpy.data.objects["PROP_Plaza_TreeBench"]
pt_mw = pt_obj.matrix_world
pt_slots = [s.material.name if s.material else "" for s in pt_obj.material_slots]
bench_verts = [tuple(pt_mw @ v.co) for v in pt_obj.data.vertices]
bench_polys = [tuple(p.vertices) for p in pt_obj.data.polygons if pt_slots[p.material_index] in ("BO_Wood", "BO_Column")]
bench_bvh = BVHTree.FromPolygons(bench_verts, bench_polys, all_triangles=False, epsilon=0.0)

# Append StageB3_Foliage objects in memory
with bpy.data.libraries.load(str(FOL_BLEND), link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith("B3_")]
col = bpy.data.collections.new("ZZ_Precheck_Foliage")
bpy.context.scene.collection.children.link(col)
appended = [o for o in dst.objects if o is not None]
for o in appended:
    col.objects.link(o)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()

meshes = sorted([o for o in appended if o.type == "MESH"], key=lambda o: o.name)
colliders_in_blend = [o.name for o in appended if o.name.startswith("COL_") or getattr(o, "rigid_body", None) is not None]

res = {"task": "A-STAGEB-TERRAIN-01", "gates": {}, "metrics": {}}

# ------------------------------------------------------------------ G1: triangle budget + JSON parity
per_fam_counts = {}
per_fam_tris = {}
total_tris = 0
for o in meshes:
    fam = str(o.get("b3_family", o.name.split("_")[1] if "_" in o.name else "Unknown"))
    nt = sum(len(p.vertices) - 2 for p in o.data.polygons)
    per_fam_counts[fam] = per_fam_counts.get(fam, 0) + 1
    per_fam_tris[fam] = per_fam_tris.get(fam, 0) + nt
    total_tris += nt

json_match = (total_tris == exp["triangles_total"] and len(meshes) == len(exp["objects"]))
res["gates"]["G1_triangles"] = {
    "pass": total_tris <= TRI_BUDGET and total_tris > 0 and json_match,
    "total_triangles": total_tris,
    "budget": TRI_BUDGET,
    "mesh_objects": len(meshes),
    "json_parity": json_match,
    "counts_by_family": dict(sorted(per_fam_counts.items())),
    "triangles_by_family": dict(sorted(per_fam_tris.items())),
}

# ------------------------------------------------------------------ G2..G7: full per-mesh & per-vertex checks
floating = []
solid_overlaps = []
plaza_overlaps = []
stair_overlaps = []
terrain_digs = []
door_viols = []
walk_street_viols = []
walk_lattice_viols = []
route_wp_viols = []
cam_viols = []
sight_viols = []

min_door_clear = 1e9
min_walk_street_d = 1e9
min_walk_lattice_d = 1e9
min_route_wp_d = 1e9
max_root_above_ground = -1e9
plaza_canopy_min_z = None
plaza_floor_z = B.ground_z(S, 28.0, 32.0)

route_pts = [Vector((x, y, 0.0)) for x, y in S.route_points]

for o in meshes:
    fam = str(o.get("b3_family", "Unknown"))
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    mw = o.matrix_world
    root = mw.translation.copy()
    W = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()

    bvh = BVHTree.FromPolygons([tuple(v) for v in W], polys, all_triangles=False, epsilon=0.0)
    min_vz = min(v.z for v in W)

    # G2: anchoring / no floating
    if fam == "Mangueira":
        tt = Vector(S.plaza_tree["trunk_top"])
        plaza_canopy_min_z = min_vz
        dist_tt = (root - tt).length
        if dist_tt > 0.05 or min_vz > tt.z + 0.05:
            floating.append({"obj": o.name, "reason": "plaza_trunk_offset", "dist_m": round(dist_tt, 3), "min_vz": round(min_vz, 3)})
    else:
        gz, is_g = B.top_hit(S, root.x, root.y)
        if not is_g or gz is None:
            floating.append({"obj": o.name, "reason": "root_not_uncovered_ground", "root": [round(c, 3) for c in root]})
        else:
            above = root.z - gz
            max_root_above_ground = max(max_root_above_ground, above)
            if above > 0.02 or min_vz > gz + 0.05 or (gz - root.z) > 0.35:
                floating.append({"obj": o.name, "reason": "root_elevation", "root_z": round(root.z, 3), "ground_z": round(gz, 3), "min_vz": round(min_vz, 3)})
        if fam == "Primavera":
            _, _, wd = S.wall_kd.find((root.x, root.y, 0.0))
            if wd is None or wd > 2.5:
                floating.append({"obj": o.name, "reason": "primavera_far_from_wall", "wall_dist_m": round(wd or 99.0, 3)})

    # G3: overlaps
    ov_s = S.solid.overlap(bvh)
    if ov_s:
        solid_overlaps.append({"obj": o.name, "pairs": len(ov_s)})
    if fam == "Mangueira":
        ov_b = bench_bvh.overlap(bvh)
        if ov_b:
            plaza_overlaps.append({"obj": o.name, "target": "PlazaBench", "pairs": len(ov_b)})
    else:
        ov_p = S.plaza.overlap(bvh)
        if ov_p:
            plaza_overlaps.append({"obj": o.name, "target": "PROP_Plaza_TreeBench", "pairs": len(ov_p)})
    ov_st = S.stairs.overlap(bvh)
    if ov_st:
        stair_overlaps.append({"obj": o.name, "pairs": len(ov_st)})

    root_zone = 10.0 if fam == "Mangueira" else (0.25 if fam == "Primavera" else 0.30)
    upper = [p for p in polys if min(W[i].z for i in p) > root.z + root_zone]
    if upper:
        ub = BVHTree.FromPolygons([tuple(v) for v in W], upper, all_triangles=False, epsilon=0.0)
        ov_t = S.terrain.overlap(ub)
        if ov_t:
            terrain_digs.append({"obj": o.name, "pairs": len(ov_t)})

    # G4..G7: vertex checks (100% of vertices, FULL pitch range B.CAM_ZMAX including Plaza canopy!)
    cam_zmax = B.CAM_ZMAX
    obj_door_bad = obj_st_bad = obj_wk_bad = obj_rt_bad = obj_cam_bad = obj_sg_bad = 0
    for q in W:
        dd = B.door_dist(S, q.x, q.y)
        if dd < min_door_clear:
            min_door_clear = dd
        if dd < BRIEF_DOOR_MIN:
            obj_door_bad += 1

        gz = B.ground_z(S, q.x, q.y)
        sd = B.street_d(S, q.x, q.y)
        if gz is None or q.z < gz + 2.10:
            if sd < min_walk_street_d:
                min_walk_street_d = sd
            if sd < 0.05:
                obj_st_bad += 1

        for _, idx, d2 in S.walk_kd.find_range((q.x, q.y, 0.0), 0.40):
            if q.z < S.walk[idx][2] + 2.10:
                if d2 < min_walk_lattice_d:
                    min_walk_lattice_d = d2
                obj_wk_bad += 1
                break
        else:
            # track global nearest walkable distance for low vertices
            if gz is None or q.z < gz + 2.10:
                wd_any = B.walk_dist(S, q.x, q.y)
                if wd_any < min_walk_lattice_d:
                    min_walk_lattice_d = wd_any

        if gz is None or q.z < gz + 2.10:
            for rp in route_pts:
                dr = math.hypot(q.x - rp.x, q.y - rp.y)
                if dr < min_route_wp_d:
                    min_route_wp_d = dr
                if dr < 0.50:
                    obj_rt_bad += 1
                    break

        if B.cam_violation(S, q, zmax=cam_zmax):
            obj_cam_bad += 1

        sv = B.sight_violation(S, q)
        if sv:
            obj_sg_bad += 1

    if obj_door_bad:
        door_viols.append({"obj": o.name, "verts": obj_door_bad})
    if obj_st_bad:
        walk_street_viols.append({"obj": o.name, "verts": obj_st_bad})
    if obj_wk_bad:
        walk_lattice_viols.append({"obj": o.name, "verts": obj_wk_bad})
    if obj_rt_bad:
        route_wp_viols.append({"obj": o.name, "verts": obj_rt_bad})
    if obj_cam_bad:
        cam_viols.append({"obj": o.name, "verts": obj_cam_bad})
    if obj_sg_bad:
        sight_viols.append({"obj": o.name, "verts": obj_sg_bad})

res["gates"]["G2_no_floating"] = {
    "pass": len(floating) == 0,
    "floating_count": len(floating),
    "max_ground_root_above_terrain_m": round(max_root_above_ground, 4),
    "plaza_canopy_bottom_z": round(plaza_canopy_min_z, 3) if plaza_canopy_min_z is not None else None,
    "plaza_canopy_clearance_above_largo_m": round(plaza_canopy_min_z - plaza_floor_z, 3) if (plaza_canopy_min_z is not None and plaza_floor_z is not None) else None,
    "violations": floating[:20],
}
res["gates"]["G3_no_overlaps"] = {
    "pass": not (solid_overlaps or plaza_overlaps or stair_overlaps or terrain_digs),
    "r7_solid_overlaps": solid_overlaps[:20],
    "plaza_tree_bench_overlaps": plaza_overlaps[:20],
    "stair_overlaps": stair_overlaps[:20],
    "terrain_digs_above_root": terrain_digs[:20],
    "r7_solid_meshes_tested": len(S.solid_names),
}
res["gates"]["G4_door_clearance"] = {
    "pass": len(door_viols) == 0 and min_door_clear >= BRIEF_DOOR_MIN,
    "required_min_m": BRIEF_DOOR_MIN,
    "observed_min_m": round(min_door_clear, 3),
    "doors_checked": len(S.doors),
    "violations": door_viols[:20],
}
res["gates"]["G5_walkable_corridors"] = {
    "pass": not (walk_street_viols or walk_lattice_viols or route_wp_viols),
    "min_street_edge_dist_below_2p1m": round(min_walk_street_d, 3),
    "min_walk_lattice_dist_below_2p1m": round(min_walk_lattice_d, 3),
    "min_route_waypoint_dist_below_2p1m": round(min_route_wp_d, 3),
    "route_waypoints_checked": len(S.route_points),
    "street_violations": walk_street_viols[:20],
    "lattice_violations": walk_lattice_viols[:20],
    "route_violations": route_wp_viols[:20],
}
res["gates"]["G6_camera_envelope"] = {
    "pass": len(cam_viols) == 0,
    "violations": cam_viols[:20],
    "note": "100% of vertices checked against unoccluded HybridCameraV2 FULL pitch range (0..55 deg, B.CAM_ZMAX=5.0m) including Plaza canopy",
}
res["gates"]["G7_sightlines"] = {
    "pass": len(sight_viols) == 0,
    "sightlines_checked": [s[0] for s in S.sight],
    "violations": sight_viols[:20],
}

# G8: families & shadow policy & 0 colliders
need_fams = {"Mangueira", "Primavera", "Bananeira", "Mato", "Samambaia", "Capim"}
shadow_bad = []
for o in meshes:
    fam = str(o.get("b3_family", ""))
    cs = int(o.get("b3_cast_shadows", -1))
    expect = 0 if fam == "Capim" else 1
    if cs != expect:
        shadow_bad.append({"obj": o.name, "family": fam, "cast_shadows": cs, "expected": expect})
prim_n = per_fam_counts.get("Primavera", 0)
res["gates"]["G8_families_and_shadows"] = {
    "pass": need_fams.issubset(per_fam_counts.keys()) and (5 <= prim_n <= 8) and len(shadow_bad) == 0 and len(colliders_in_blend) == 0,
    "primavera_count": prim_n,
    "primavera_target": "5..8",
    "shadow_policy_violations": shadow_bad[:20],
    "colliders_in_blend": colliders_in_blend,
}

# G9: protected hashes & relative texture links
SL.check(REPO)
r7_md5_after = hashlib.md5(R7.read_bytes()).hexdigest()
pkl_md5_after = hashlib.md5((REPO / "src" / "_layout_v3.pkl").read_bytes()).hexdigest()
blend_md5 = hashlib.md5(FOL_BLEND.read_bytes()).hexdigest()
fbx_md5 = hashlib.md5(FOL_FBX.read_bytes()).hexdigest()
res["gates"]["G9_hashes_and_textures"] = {
    "pass": (
        r7_md5_before == r7_md5_after == B.R7_MD5
        and pkl_md5_before == pkl_md5_after == SL.PKL_MD5
        and blend_md5 == exp["blend_md5"]
        and fbx_md5 == exp["fbx_md5"]
        and len(tex_missing) == 0
    ),
    "r7_md5_before": r7_md5_before,
    "r7_md5_after": r7_md5_after,
    "layout_pkl_md5_before": pkl_md5_before,
    "layout_pkl_md5_after": pkl_md5_after,
    "foliage_blend_md5": blend_md5,
    "foliage_fbx_md5": fbx_md5,
    "textures": tex_checks,
    "missing_textures": tex_missing,
}

res["result"] = "PASS" if all(g["pass"] for g in res["gates"].values()) else "FAIL"
res["metrics"]["elapsed_seconds"] = round(time.time() - t0, 1)
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(res, indent=1), encoding="utf-8")
print("PRECHECK_FOLIAGE", res["result"], json.dumps({k: v["pass"] for k, v in res["gates"].items()}))
print("COUNTS", per_fam_counts, "TRIS", total_tris, "MIN_DOOR_M", round(min_door_clear, 3), "MIN_STREET_M", round(min_walk_street_d, 3))
if res["result"] != "PASS":
    sys.exit(1)
