"""A-STAGEB-TERRAIN-01: shared read-only site model of the protected R7 source for the Stage B3 foliage generator and its precheck.

load(repo) opens R7 (never saved), extracts everything into pure-python / mathutils structures, then the caller may reset Blender.
  ground    BVH of TERRAIN_District_Zones + STAIR_District_Platforms (+ Stage 1 terrain): where roots must sit
  solid     BVH of every visible R7 mesh except FX_ / FIG_ preview helpers and the TERRAIN_* / STAIR ground meshes: buildings, walls,
            rails, stairs' side walls, props, poles, signage, the Plaza tree + bench. Foliage must never overlap it.
  terrain   BVH of TERRAIN_District_Zones alone (retaining-wall faces included): leaves above the root zone must not dig into it
  occluder  BVH of solid + ground: anything that blocks the gameplay camera's line of sight
  walkable  2D kd-tree of every walkable point (exact v3 street field < -0.25 m, the largo, stair treads, Stage 1 home pad, Mercadinho
            laje, the 39-check route waypoints of PlayableSelfTestCompV2R1) with its walking height
  doors     door / shutter / entrance points (probe clusters near local ground + layout door access + Mercadinho opening and stair)
Camera envelope (HybridCameraV2 in R9: pivot 1.5 m, outdoor distance 3.4 m + 0.35 run bonus, shoulder 0.45 m, pitch 0..55 deg default range):
  a foliage point q violates if some walkable point p has |q - p|_xy <= CAM_R and p.z + CAM_ZMIN <= q.z <= p.z + CAM_ZMAX and the segment
  from the camera pivot (p + 1.5 m up) to q is not blocked by the occluder BVH (the camera could be there and see / sit in the leaves).
"""
import hashlib, json, math, re, sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

R7_REL = "blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend"
R7_MD5 = "64b52aeb30456192d2152666658c2259"
SELFTEST_REL = "unity/FavelaURPTest/Assets/Favela/Scripts/PlayableSelfTestCompV2R1.cs"
CAM_R = 4.3          # 3.4 outdoor distance + 0.35 run bonus + 0.45 shoulder + 0.1 near-plane margin
CAM_ZMIN = 1.2       # camera height above the player's feet at pitch >= 0 is >= 1.5 m (pivot); 0.3 m margin
CAM_ZMAX = 5.0       # pivot 1.5 + 3.75 * sin(55 deg) = 4.57 m; + margin
PIVOT = 1.5
DOOR_CLEAR = 1.2     # >= 0.85 m required by the brief
SIGHTLINES = [("Plaza -> NE landmark", (30.5, 32.3), (58.0, 58.0)), ("Rua do Alto -> NE (C11)", (47.0, 33.0), (60.0, 52.0))]
SIGHT_BUFFER = 2.5   # favela_res.parcels.SIGHT_BUFFER
SIGHT_TARGET_UP = 10.0


class Site:
    pass


def _bvh(objs, dg):
    verts, polys = [], []
    for o in objs:
        ev = o.evaluated_get(dg)
        m = ev.to_mesh()
        base = len(verts)
        mw = o.matrix_world
        verts.extend([tuple(mw @ v.co) for v in m.vertices])
        polys.extend([tuple(base + i for i in p.vertices) for p in m.polygons])
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys, all_triangles=False, epsilon=0.0), len(polys)


def load(repo, layout_module, street_surface):
    repo = Path(repo)
    r7 = repo / R7_REL
    md5 = hashlib.md5(r7.read_bytes()).hexdigest()
    assert md5 == R7_MD5, f"protected R7 .blend changed: {md5}"
    bpy.ops.wm.open_mainfile(filepath=str(r7))
    dg = bpy.context.evaluated_depsgraph_get()
    S = Site()
    S.r7_md5 = md5
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.visible_get() and not o.name.startswith(("FX_", "FIG_"))]
    ground_names = ("TERRAIN_", "STAIR_District_Platforms")
    ground = [o for o in meshes if o.name.startswith(ground_names)]
    solid = [o for o in meshes if not o.name.startswith(ground_names) and o.name != "PROP_Plaza_TreeBench"]
    S.ground, _ = _bvh(ground, dg)
    S.solid, S.solid_faces = _bvh(solid, dg)                                   # the Plaza tree is checked separately (the new canopy wraps it)
    S.plaza, _ = _bvh([bpy.data.objects["PROP_Plaza_TreeBench"]], dg)
    S.terrain, _ = _bvh([bpy.data.objects["TERRAIN_District_Zones"]], dg)
    S.stairs, _ = _bvh([bpy.data.objects["STAIR_District_Platforms"]], dg)
    S.stage1, _ = _bvh([o for o in ground if o.name.startswith("TERRAIN_Stage1")], dg)
    S.occ, _ = _bvh(meshes, dg)
    S.solid_names = sorted(o.name for o in solid)
    # bougainvillea hosts: vertical faces of the platform-edge parapet walls (WALL_District_Retaining_Rails) and the quintal / garden walls
    # (the terrain's own BO_Wall_Concrete faces are only the 60 m perimeter skirt). Top edge, face height, horizontal outward normal.
    S.walls = []
    hosts = [o for o in meshes if o.name == "WALL_District_Retaining_Rails" or ("Quintal" in o.name and o.name.endswith(("_Walls", "_Structure")))]
    S.wall_hosts = sorted(o.name for o in hosts)
    for o in hosts:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted().transposed()
        for p in o.data.polygons:
            n = nm @ p.normal
            if abs(n.normalized().z) > 0.2 or p.area < 0.15:
                continue
            vs = [mw @ o.data.vertices[k].co for k in p.vertices]
            zt, zb = max(v.z for v in vs), min(v.z for v in vs)
            if zt - zb < 0.6:
                continue
            top = [v for v in vs if v.z > zt - 0.02]
            if len(top) < 2:
                continue
            top.sort(key=lambda v: (v.x, v.y))
            a, b = top[0], top[-1]
            if (b - a).length < 0.6:
                continue
            n2 = Vector((n.x, n.y, 0)).normalized()
            S.walls.append({"a": (a.x, a.y), "b": (b.x, b.y), "ztop": zt, "zbot": zb, "n": (n2.x, n2.y), "host": o.name})
    S.wall_kd = KDTree(len(S.walls))
    for i, w in enumerate(S.walls):
        S.wall_kd.insert(((w["a"][0] + w["b"][0]) / 2, (w["a"][1] + w["b"][1]) / 2, 0.0), i)
    S.wall_kd.balance()
    S.plaza_tree = {"trunk_top": (28.0, 32.0, 6.054), "leaf_center": (28.0, 32.0, 7.054), "leaf_radius": 1.79}
    S.L = layout_module
    S.SS = street_surface
    S.field = street_surface.StreetField()

    # doors: R7 door / shutter face clusters near their local ground (same rule as gen_splat) + layout access points
    S.doors = []
    DOOR_KW = ("Door", "Shutter")
    cl = {}
    for o in meshes:
        mats = [s.material.name if s.material else "" for s in o.material_slots]
        if not any(any(k in m for k in DOOR_KW) for m in mats):
            continue
        mw = o.matrix_world
        for p in o.data.polygons:
            if any(k in mats[p.material_index] for k in DOOR_KW) and p.area > 0.02:
                c = mw @ p.center
                cl.setdefault((round(c.x / 0.8), round(c.y / 0.8)), []).append(c)
    for k, v in sorted(cl.items()):
        x = sum(c.x for c in v) / len(v)
        y = sum(c.y for c in v) / len(v)
        zmin = min(c.z for c in v)
        g = ground_z(S, x, y)
        if g is not None and zmin - g < 1.6:
            S.doors.append((x, y))
    for e in layout_module.EXISTING.values():
        if e.get("door_access"):
            S.doors.append(tuple(e["door_access"]))
    mk = layout_module.MARKET
    S.doors += [((mk["opening_x"][0] + mk["opening_x"][1]) / 2, mk["rect"][1]), tuple(layout_module.MARKET_STAIR["start"]), tuple(layout_module.MARKET_STAIR["end"])]
    S.door_kd = KDTree(len(S.doors))
    for i, (x, y) in enumerate(S.doors):
        S.door_kd.insert((x, y, 0.0), i)
    S.door_kd.balance()

    # route waypoints of the 39-check self-test (Blender metres)
    src = (repo / SELFTEST_REL).read_text(encoding="utf-8")
    wp = set()
    for m in re.finditer(r"B\((\d+(?:\.\d+)?)f,\s*(\d+(?:\.\d+)?)f", src):
        wp.add((float(m.group(1)), float(m.group(2))))
    for m in re.finditer(r"\((\d+(?:\.\d+)?)f,\s*(\d+(?:\.\d+)?)f,\s*\d+(?:\.\d+)?f\)", src):
        wp.add((float(m.group(1)), float(m.group(2))))
    S.route_points = sorted(p for p in wp if p[0] > 2 and p[1] > 2)

    # walkable points (0.4 m lattice) with walking height
    pts = []
    step = 0.4
    n = int(60 / step) + 1
    px0, py0, px1, py1 = layout_module.bbox(layout_module.PLAZA)
    for i in range(n):
        x = i * step
        for j in range(n):
            y = j * step
            v, kd, _ = S.field(x, y)
            walk = v < -0.25 or (px0 <= x <= px1 and py0 <= y <= py1 and layout_module.pip(x, y, layout_module.PLAZA))
            hs = S.stairs.ray_cast(Vector((x, y, 100.0)), Vector((0, 0, -1)))
            g = ground_z(S, x, y)
            if g is None:
                continue
            if hs[0] is not None and abs(hs[0].z - g) < 0.03:
                walk = True                                             # stair tread / platform
            h1 = S.stage1.ray_cast(Vector((x, y, 100.0)), Vector((0, 0, -1)))
            if h1[0] is not None and abs(h1[0].z - g) < 0.03:
                walk = True                                             # Stage 1 home pad / alley
            mr = mk["rect"]
            if mr[0] + 0.3 <= x <= mr[2] - 0.3 and mr[1] + 0.3 <= y <= mr[3] - 0.3:
                hr = S.occ.ray_cast(Vector((x, y, 100.0)), Vector((0, 0, -1)))
                if hr[0] is not None:
                    pts.append((x, y, hr[0].z))                         # Mercadinho laje walkway (route test climbs it)
            if walk:
                pts.append((x, y, g))
    for x, y in S.route_points:
        g = ground_z(S, x, y)
        if g is not None:
            pts.append((x, y, g))
    S.walk = pts
    S.walk_kd = KDTree(len(pts))
    for i, (x, y, z) in enumerate(pts):
        S.walk_kd.insert((x, y, 0.0), i)
    S.walk_kd.balance()

    # sightlines: eye 1.6 m above ground at the start, target SIGHT_TARGET_UP above ground at the end
    S.sight = []
    for name, a, b in SIGHTLINES:
        za, zb = ground_z(S, *a), ground_z(S, min(b[0], 59.9), min(b[1], 59.9))
        S.sight.append((name, (a[0], a[1], za + 1.6), (b[0], b[1], zb + SIGHT_TARGET_UP)))
    return S


def ground_z(S, x, y):
    h = S.ground.ray_cast(Vector((x, y, 100.0)), Vector((0, 0, -1)))
    return h[0].z if h[0] is not None else None


def top_hit(S, x, y):
    """first surface straight down from the sky: (z, is_ground)."""
    hs = S.solid.ray_cast(Vector((x, y, 100.0)), Vector((0, 0, -1)))
    hg = S.ground.ray_cast(Vector((x, y, 100.0)), Vector((0, 0, -1)))
    if hg[0] is None:
        return None, False
    if hs[0] is not None and hs[0].z > hg[0].z + 0.02:
        return hs[0].z, False
    return hg[0].z, True


def street_d(S, x, y):
    """signed distance (m) to the nearest paved edge (street field or largo), < 0 on paving."""
    v, kd, _ = S.field(x, y)
    L = S.L
    px0, py0, px1, py1 = L.bbox(L.PLAZA)
    if px0 - 3 <= x <= px1 + 3 and py0 - 3 <= y <= py1 + 3:
        d = min(L.seg_dist_pt(x, y, *L.PLAZA[i], *L.PLAZA[(i + 1) % len(L.PLAZA)]) for i in range(len(L.PLAZA)))
        d = -d if L.pip(x, y, L.PLAZA) else d
        v = min(v, d)
    return v


def door_dist(S, x, y):
    co, i, d = S.door_kd.find((x, y, 0.0))
    return d


HUG = 0.15          # camera centre keeps >= collisionRadius 0.2 + padding 0.05 from colliders: leaves within 0.15 m of one are unreachable


def hugging(S, q):
    for tree in (S.solid, S.terrain):
        h = tree.find_nearest(q, HUG)
        if h[0] is not None:
            return True
    return False


def cam_violation(S, q, occluder=True, zmax=CAM_ZMAX):
    """walkable point whose camera envelope contains foliage point q (Vector) with clear line of sight from its pivot, else None."""
    if hugging(S, q):
        return None
    for co, i, d in S.walk_kd.find_range((q.x, q.y, 0.0), CAM_R):
        px, py, pz = S.walk[i]
        if not (pz + CAM_ZMIN <= q.z <= pz + zmax):
            continue
        if not occluder:
            return (px, py, pz)
        piv = Vector((px, py, pz + PIVOT))
        dv = q - piv
        dist = dv.length
        if dist < 1e-4:
            return (px, py, pz)
        h = S.occ.ray_cast(piv, dv / dist, dist - 0.02)
        if h[0] is None:
            return (px, py, pz)
    return None


def walk_dist(S, x, y):
    co, i, d = S.walk_kd.find((x, y, 0.0))
    return d


def sight_violation(S, q):
    """q inside the view cone eye -> target (radius 1.0 m + 4 % of the distance, ignoring the first 1.5 m around the eye)."""
    for name, a, b in S.sight:
        A, B = Vector(a), Vector(b)
        d = B - A
        L_ = d.length
        t = (q - A).dot(d) / L_
        if t < 1.5 or t > L_:
            continue
        perp = (q - (A + d * (t / L_))).length
        if perp < 1.0 + 0.04 * t:
            return name
    return None
