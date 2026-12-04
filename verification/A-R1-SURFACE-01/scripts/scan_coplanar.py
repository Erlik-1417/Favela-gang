"""A-R1-SURFACE-01: read-only coplanar / near-coplanar overlap scan (Blender background).

Never saves anything. Opens either the approved .blend (--blend) or imports the R1 FBX into an empty factory scene (--fbx),
then, in world space, finds pairs of same-facing triangles whose planes are within GAP_MAX metres of each other and whose
projected areas overlap. Such pairs are depth-test ambiguous (gap 0 => always z-fight; small gap => depth-precision dependent).
It also writes a focused trace of BLD_M1_Mercadinho_Shell faces near the locked side door (Blender X = 49.0).

    blender --background --factory-startup --python-exit-code 1 --python scan_coplanar.py -- --blend <file> --out <json>
    blender --background --factory-startup --python-exit-code 1 --python scan_coplanar.py -- --fbx <file>   --out <json>
"""
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector

GAP_MAX = 0.02          # metres between parallel planes considered "near-coplanar"
MIN_AREA = 2e-4         # m^2 overlap below this is ignored
NORMAL_Q = 400          # normal quantisation (≈0.14 deg bins); neighbour bins are also checked
CELL = 1.0              # 2-D hash cell (m)
EXCLUDE_PREFIX = ("FIG_", "FX_", "TEST_")

argv = sys.argv[sys.argv.index("--") + 1:]
mode = "blend" if "--blend" in argv else "fbx"
src = Path(argv[argv.index("--" + mode) + 1]).resolve()
out = Path(argv[argv.index("--out") + 1]).resolve()
md5_before = hashlib.md5(src.read_bytes()).hexdigest()

if mode == "blend":
    bpy.ops.wm.open_mainfile(filepath=str(src))
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(src))
dg = bpy.context.evaluated_depsgraph_get()

objs = [o for o in bpy.data.objects if o.type in ("MESH", "FONT", "CURVE") and not o.hide_render and o.visible_get()
        and not o.name.startswith(EXCLUDE_PREFIX)]

tris = []   # (obj, poly_index, mat, n(Vector), d, verts[3])
for o in objs:
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    wv = [mw @ v.co for v in me.vertices]
    mats = [s.material.name if s.material else "" for s in o.material_slots]
    for lt in me.loop_triangles:
        a, b, c = (wv[i] for i in lt.vertices)
        n = (b - a).cross(c - a)
        area = n.length / 2
        if area < 1e-5:
            continue
        n.normalize()
        mi = lt.material_index
        tris.append((o.name, lt.polygon_index, mats[mi] if mi < len(mats) else "", n, n.dot(a), (a, b, c)))
    ev.to_mesh_clear()
print(f"[scan] {mode}: {len(objs)} objects, {len(tris)} triangles")


def basis(n):
    t = Vector((1, 0, 0)) if abs(n.x) < 0.9 else Vector((0, 1, 0))
    u = n.cross(t).normalized()
    return u, n.cross(u)


def clip(poly, a, b):
    """Sutherland-Hodgman: keep the part of poly left of edge a->b (CCW)."""
    res = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        sp = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        sq = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
        if sp >= 0:
            res.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            res.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return res


def area2(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))) / 2


def ccw(p):
    return p if area2(p) > 0 else p[::-1]


groups = defaultdict(list)
for i, t in enumerate(tris):
    groups[tuple(round(c * NORMAL_Q) for c in t[3])].append(i)

pairs = {}   # key -> aggregate
seen = set()
for key, idx in groups.items():
    cand = list(idx)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                k2 = (key[0] + dx, key[1] + dy, key[2] + dz)
                if k2 != key and k2 in groups and k2 > key:
                    cand += groups[k2]
    if len(cand) < 2:
        continue
    n0 = tris[idx[0]][3]
    u, v = basis(n0)
    grid = defaultdict(list)
    proj = {}
    for i in cand:
        p2 = [(p.dot(u), p.dot(v)) for p in tris[i][5]]
        proj[i] = ccw(p2)
        xs, ys = [q[0] for q in p2], [q[1] for q in p2]
        db = math.floor(tris[i][4] / GAP_MAX)
        for cx in range(math.floor(min(xs) / CELL), math.floor(max(xs) / CELL) + 1):
            for cy in range(math.floor(min(ys) / CELL), math.floor(max(ys) / CELL) + 1):
                grid[(cx, cy, db)].append(i)
    for (cx, cy, db), lst in grid.items():
        others = lst + grid.get((cx, cy, db + 1), [])
        for i in lst:
            for j in others:
                if j <= i or (i, j) in seen:
                    continue
                ti, tj = tris[i], tris[j]
                if ti[0] == tj[0] and ti[1] == tj[1]:
                    continue
                if ti[3].dot(tj[3]) < 0.9995:
                    continue
                gap = abs(ti[4] - tj[4])
                if gap > GAP_MAX:
                    continue
                seen.add((i, j))
                poly = proj[i]
                q = proj[j]
                for e in range(3):
                    poly = clip(poly, q[e], q[(e + 1) % 3])
                    if len(poly) < 3:
                        break
                if len(poly) < 3:
                    continue
                ar = area2(poly)
                if ar < MIN_AREA:
                    continue
                a_, b_ = sorted([(ti[0], ti[2]), (tj[0], tj[2])])
                gb = "0_exact(<0.1mm)" if gap < 1e-4 else "1_<1mm" if gap < 1e-3 else "2_<5mm" if gap < 5e-3 else "3_<20mm"
                kk = (a_[0], a_[1], b_[0], b_[1], gb, tuple(round(c, 2) for c in ti[3]))
                ag = pairs.setdefault(kk, {"area": 0.0, "min": [1e9] * 3, "max": [-1e9] * 3, "polys": set(), "gap_min": 1e9, "gap_max": 0.0})
                ag["area"] += ar
                ag["gap_min"] = min(ag["gap_min"], gap)
                ag["gap_max"] = max(ag["gap_max"], gap)
                for p in ti[5] + tj[5]:
                    for c in range(3):
                        ag["min"][c] = min(ag["min"][c], p[c])
                        ag["max"][c] = max(ag["max"][c], p[c])
                if len(ag["polys"]) < 24:
                    ag["polys"].add(f"{ti[0]}#{ti[1]}")
                    ag["polys"].add(f"{tj[0]}#{tj[1]}")

rows = []
for (oa, ma, ob, mb, gb, n), ag in sorted(pairs.items(), key=lambda kv: (kv[0][4], -kv[1]["area"])):
    rows.append({"objA": oa, "matA": ma, "objB": ob, "matB": mb, "gap_class": gb, "normal": list(n),
                 "overlap_m2": round(ag["area"], 4), "gap_min_m": round(ag["gap_min"], 6), "gap_max_m": round(ag["gap_max"], 6),
                 "bounds_min": [round(c, 3) for c in ag["min"]], "bounds_max": [round(c, 3) for c in ag["max"]],
                 "polys_sample": sorted(ag["polys"])})

# focused trace: Mercadinho shell faces touching the plane X = 49.0 between Y 14.0-15.3
trace = []
for o in objs:
    if not o.name.startswith("BLD_M1_Mercadinho_Shell"):
        continue
    me = o.evaluated_get(dg).to_mesh()
    mw = o.matrix_world
    mats = [s.material.name if s.material else "" for s in o.material_slots]
    for p in me.polygons:
        wv = [mw @ me.vertices[i].co for i in p.vertices]
        xs, ys, zs = [q.x for q in wv], [q.y for q in wv], [q.z for q in wv]
        if max(xs) > 48.5 and min(xs) < 49.1 and max(ys) > 14.0 and min(ys) < 15.3 and min(zs) < 3.3:
            wn = (mw.to_3x3() @ p.normal).normalized()
            trace.append({"object": o.name, "poly": p.index, "material_index": p.material_index,
                          "material": mats[p.material_index] if p.material_index < len(mats) else "",
                          "normal": [round(c, 4) for c in wn], "min": [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4)],
                          "max": [round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)],
                          "area_m2": round(p.area, 4)})
    trace.append({"object": o.name, "material_slots": mats, "polygons": len(me.polygons), "vertices": len(me.vertices),
                  "matrix_world_translation": [round(c, 5) for c in mw.translation],
                  "matrix_world_is_identity_rot_scale": all(abs(mw[r][c] - (1 if r == c else 0)) < 1e-6 for r in range(3) for c in range(3)),
                  "parent": o.parent.name if o.parent else None})
    o.evaluated_get(dg).to_mesh_clear()

md5_after = hashlib.md5(src.read_bytes()).hexdigest()
out.parent.mkdir(parents=True, exist_ok=True)
summary = defaultdict(lambda: [0, 0.0])
for r in rows:
    summary[r["gap_class"]][0] += 1
    summary[r["gap_class"]][1] += r["overlap_m2"]
out.write_text(json.dumps({"mode": mode, "source": src.name, "md5_before": md5_before, "md5_after": md5_after,
                           "objects": len(objs), "triangles": len(tris), "gap_max_m": GAP_MAX, "min_area_m2": MIN_AREA,
                           "summary": {k: {"pairs": v[0], "overlap_m2": round(v[1], 3)} for k, v in sorted(summary.items())},
                           "mercadinho_side_door_trace": trace, "pairs": rows}, indent=1), encoding="utf-8")
print(f"[scan] done: {len(rows)} aggregated pair groups -> {out}; md5 unchanged: {md5_before == md5_after}")
