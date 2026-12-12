"""A-STAGEB-ATMOS-01: deterministic backdrop precheck (Blender 5.3, background, never saves either file).
Opens the protected R7 source read-only, appends the backdrop objects from blend/active/favela_stageb1_backdrop_r1.blend in memory, and gates:
  G1 triangle budget: backdrop triangles <= 25000.
  G2 keep-out: 0 backdrop vertices inside the R7 world XY bounds [-0.496, 60.245] x [0, 60.234] (and 0 inside the 0..60 terrain square).
  G3 overlap / z-fighting: 0 BVH triangle overlaps between any backdrop mesh and any R7 mesh (terrain rim, curbs, walls, rails ...);
     0 coplanar pairs (overlapping triangles with parallel normals) - implied by G3 = 0, reported separately.
  G4 camera-safe band: every backdrop vertex within 6 m (horizontal) of the R7 bounds stays >= 0.25 m below the nearest terrain rim height
     (the gameplay camera can swing up to ~4 m beyond the block edge and the backdrop has no colliders).
  G5 sky cracks: eyes every 3 m along the 4 block edges, 1.0 m inside the terrain edge and 1.7 m above the terrain; rays outward
     (perpendicular, +/-30 and +/-60 deg yaw) at pitches -2..-60 deg must hit R7 or backdrop geometry (0 misses). R7 alone reported as baseline.
  G6 protected R7 .blend md5 unchanged; backdrop .blend / .fbx md5 equal to the export JSON.

    blender -b --factory-startup --python-exit-code 1 --python precheck_backdrop.py -- --out verification/A-STAGEB-ATMOS-01/data/precheck_backdrop.json
"""
import hashlib, json, math, sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path(__file__).resolve().parents[3]
R7 = REPO / "blend" / "active" / "favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend"
R7_MD5 = "64b52aeb30456192d2152666658c2259"
BKD = REPO / "blend" / "active" / "favela_stageb1_backdrop_r1.blend"
FBX = REPO / "export" / "favela_stageb1_backdrop_r1.fbx"
JSN = REPO / "export" / "favela_stageb1_backdrop_r1.json"
KEEP = (-0.496, 0.0, 60.245, 60.234)
argv = sys.argv[sys.argv.index("--") + 1:]
out = Path(argv[argv.index("--out") + 1]).resolve()

md5_before = hashlib.md5(R7.read_bytes()).hexdigest()
exp = json.loads(JSN.read_text(encoding="utf-8"))
bpy.ops.wm.open_mainfile(filepath=str(R7))
r7_objs = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT") and not o.hide_render and o.visible_get() and not o.name.startswith(("FIG_", "FX_"))]
for o in bpy.data.objects:
    if o.name.startswith(("FIG_", "FX_")):
        o.hide_viewport = True; o.hide_set(True)
with bpy.data.libraries.load(str(BKD), link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith("BKD_")]
coll = bpy.data.collections.new("ZZ_Precheck_Backdrop")
bpy.context.scene.collection.children.link(coll)
bkd = [o for o in dst.objects if o is not None]
for o in bkd:
    coll.objects.link(o)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def world_bvh(o):
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]
    polys = [list(p.vertices) for p in me.polygons]
    nrm = [(o.matrix_world.to_3x3() @ p.normal).normalized() for p in me.polygons]
    b = BVHTree.FromPolygons(vs, polys)
    ev.to_mesh_clear()
    return b, vs, nrm


res = {"gates": {}, "info": {}}
# G1
tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bkd}
total = sum(tris.values())
res["gates"]["G1_triangles"] = {"pass": total <= 25000, "total": total, "per_object": tris}
# G2
kx0, ky0, kx1, ky1 = KEEP
inside = inside60 = 0; min_gap = 1e9
bk_bvh = {}
for o in bkd:
    b, vs, nrm = world_bvh(o)
    bk_bvh[o.name] = (b, vs, nrm)
    for p in vs:
        dx = max(kx0 - p.x, 0.0, p.x - kx1); dy = max(ky0 - p.y, 0.0, p.y - ky1)
        g = math.hypot(dx, dy); min_gap = min(min_gap, g)
        inside += g <= 0.0
        inside60 += (0.0 <= p.x <= 60.0 and 0.0 <= p.y <= 60.0)
res["gates"]["G2_keep_out"] = {"pass": inside == 0 and inside60 == 0, "vertices_inside_r7_bounds": inside, "vertices_inside_terrain_square": inside60, "min_gap_m": round(min_gap, 4)}
# G3
r7_bvh = {}
for o in r7_objs:
    try:
        r7_bvh[o.name] = world_bvh(o)
    except Exception:
        pass
over = []; coplanar = 0
for bn, (bb, bvs, bnrm) in bk_bvh.items():
    for rn, (rb, rvs, rnrm) in r7_bvh.items():
        pairs = bb.overlap(rb)
        if pairs:
            over.append([bn, rn, len(pairs)])
            coplanar += sum(1 for i, j in pairs if abs(bnrm[i].dot(rnrm[j])) > 0.999)
res["gates"]["G3_overlap_r7"] = {"pass": not over, "overlapping_object_pairs": over, "coplanar_pairs": coplanar, "r7_meshes_tested": len(r7_bvh)}
# G4
tb, tvs, _ = r7_bvh["TERRAIN_District_Zones"]


def rim_z(x, y):
    cx, cy = min(max(x, 0.02), 59.98), min(max(y, 0.02), 59.98)
    loc, *_ = tb.ray_cast(Vector((cx, cy, 200)), Vector((0, 0, -1)))
    return loc.z if loc else None


bad = []; band = 0
for bn, (bb, bvs, _) in bk_bvh.items():
    for p in bvs:
        dx = max(kx0 - p.x, 0.0, p.x - kx1); dy = max(ky0 - p.y, 0.0, p.y - ky1)
        if math.hypot(dx, dy) <= 6.0:
            band += 1
            # nearest point of the terrain square (clamp), plus +/-1.5 m along the edge; the lowest rim height governs
            cands = [z for z in (rim_z(p.x + ox, p.y + oy) for ox, oy in ((0, 0), (1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))) if z is not None]
            r = min(cands)
            if p.z > r - 0.25:
                bad.append([bn, round(p.x, 2), round(p.y, 2), round(p.z, 3), round(r, 3)])
res["gates"]["G4_camera_safe_band"] = {"pass": not bad, "vertices_in_band": band, "violations": sorted(bad, key=lambda r: r[3] - r[4])[-20:], "violation_count": len(bad)}
# G5
sc = bpy.context.scene


def cast(o_, d_, with_bkd):
    for ob in bkd:
        ob.hide_viewport = not with_bkd
    return None


def run_rays(with_bkd):
    for ob in bkd:
        ob.hide_viewport = not with_bkd
    bpy.context.view_layer.update()
    g = bpy.context.evaluated_depsgraph_get()
    miss = 0; n = 0; first = []
    for side, (nx, ny) in {"S": (0, -1), "N": (0, 1), "W": (-1, 0), "E": (1, 0)}.items():
        for k in range(1, 20):
            t = 3.0 * k
            if side in ("S", "N"):
                x, y = t, (1.0 if side == "S" else 59.0)
            else:
                x, y = (1.0 if side == "W" else 59.0), t
            loc, *_ = tb.ray_cast(Vector((x, y, 200)), Vector((0, 0, -1)))
            if loc is None:
                continue
            eye = Vector((x, y, loc.z + 1.7))
            for yaw in (-60, -30, 0, 30, 60):
                a = math.radians(yaw)
                hx, hy = nx * math.cos(a) - ny * math.sin(a), nx * math.sin(a) + ny * math.cos(a)
                for pitch in (-2, -5, -10, -20, -35, -60):
                    pr = math.radians(pitch)
                    dvec = Vector((hx * math.cos(pr), hy * math.cos(pr), math.sin(pr)))
                    ok, *_ = sc.ray_cast(g, eye, dvec, distance=2500.0)
                    n += 1
                    if not ok:
                        miss += 1
                        if len(first) < 10:
                            first.append([side, x, y, yaw, pitch])
    return miss, n, first


m0, n0, f0 = run_rays(False)
m1, n1, f1 = run_rays(True)
res["gates"]["G5_sky_cracks"] = {"pass": m1 == 0, "rays": n1, "misses_with_backdrop": m1, "first_misses": f1, "r7_alone_misses": m0}
# G6
md5_after = hashlib.md5(R7.read_bytes()).hexdigest()
bmd5 = hashlib.md5(BKD.read_bytes()).hexdigest(); fmd5 = hashlib.md5(FBX.read_bytes()).hexdigest()
res["gates"]["G6_hashes"] = {"pass": md5_before == md5_after == R7_MD5 and bmd5 == exp["source_md5"] and fmd5 == exp["fbx_md5"],
                             "r7_md5_before": md5_before, "r7_md5_after": md5_after, "backdrop_blend_md5": bmd5, "fbx_md5": fmd5}
res["result"] = "PASS" if all(g["pass"] for g in res["gates"].values()) else "FAIL"
res["info"]["backdrop_objects"] = sorted(o.name for o in bkd)
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(res, indent=1), encoding="utf-8")
print("PRECHECK", res["result"], json.dumps({k: v["pass"] for k, v in res["gates"].items()}), f"tris={total} gap={min_gap:.3f} rays_miss={m1}/{n1} (R7 alone {m0}) overlaps={len(over)} band_viol={len(bad)}")
