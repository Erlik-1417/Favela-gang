"""A-STAGEA-B2-01: derive IntegratedR6 StageA-5B from IntegratedR5 StageA-5A (Blender 5.3, background). Adds Batch 5B (C01-C04, E01-E03,
F01-F02 + C01 / C02 side annexes) into the new collection NEW_STAGEA_5B and reroutes CABLE_Pole_P_1 to F01 facade anchors (D-6a, the only
authorized edit of an R5 object); every other R5 object stays untouched (signature check before saving).
Pattern: verification/A-STAGEA-B1-01/scripts/make_r5_source.py (cached R5 context triangles for zfix, _safe_layout guard).

    blender -b --factory-startup --python-exit-code 1 --python make_r6_source.py -- \
        --r5 blend/active/favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend \
        --out blend/active/favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend --log verification/A-STAGEA-B2-01/data/r6_source_log.json

Geometry: src/favela_res (families + unit.build_unit with the 1.1 opt-ins, rear_drain and the new entrance_recess steps="outward" opt-in,
annex.py, zfix.py), data set src/favela_res/data/stagea_5b.py. E01 (D-1a chamfer) and the porao courses are assembled here from kit parts.
Materials: the existing NEW_* materials of R5 are reused by name (none created). Never overwrites an output.
"""
import hashlib, json, math, sys
from pathlib import Path
import bpy

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402
L = SL.install(REPO)
from favela_res import unit as UNIT  # noqa: E402
from favela_res.unit import build_unit  # noqa: E402
from favela_res.site import to_world, unit_ffl, obj_sig  # noqa: E402
from favela_res.core import COMP, H, CLEAR, OPEN, K, MB  # noqa: E402
from favela_res.parts import comps, edge_guard  # noqa: E402
from favela_res import annex as AX  # noqa: E402
from favela_res import zfix as ZF  # noqa: E402
from favela_res.data import stagea_5b as DATA  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("r5", "out", "log")}
R5_MD5 = "a5142560f735e47193892827a22c9baf"
AVOID = {"NEW_Concrete_Old", "NEW_Paving", "NEW_Fibrocement", "NEW_Cable", "NEW_Sign_Text"}
assert hashlib.md5(A["r5"].read_bytes()).hexdigest() == R5_MD5, "R5 source checksum changed"
assert A["out"].name == "favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend" and A["out"].parent.name == "active"
assert not A["out"].exists(), f"refusing to overwrite {A['out']}"
bpy.ops.wm.open_mainfile(filepath=str(A["r5"]))


def curve_sig(o):
    if o.type != "CURVE":
        return None
    return [[(round(p.co[0], 5), round(p.co[1], 5), round(p.co[2], 5), round(p.co[3], 5), round(p.radius, 5)) for p in s.points]
            + [(round(b.co[0], 5), round(b.co[1], 5), round(b.co[2], 5)) for b in s.bezier_points] for s in o.data.splines]


before = {o.name: (obj_sig(o), curve_sig(o)) for o in bpy.data.objects}
mats_before = {m.name for m in bpy.data.materials}
assert not any(n.startswith(DATA.PREFIX) for n in before)


class Lib(dict):
    """kit material name -> the existing R5 NEW_<name> material (never creates one)"""
    used = set()

    def __missing__(self, k):
        m = bpy.data.materials["NEW_" + k]       # KeyError = the kit asked for a material R5 does not have
        assert m.name not in AVOID, ("avoided material requested", m.name)
        self.used.add(m.name)
        return m


lib = Lib()
sc = bpy.context.scene
coll = bpy.data.collections.new(DATA.COLLECTION)
sc.collection.children.link(coll)
LOG = {"task": "A-STAGEA-B2-01", "source": {"file": A["r5"].name, "md5": R5_MD5}, "units": {}, "annexes": {}, "objects": [], "groups": {}}


def emit(oid, c, origin, theta, kind, group=None):
    sub = bpy.data.collections.new(f"{DATA.PREFIX}{oid}")
    coll.children.link(sub)
    r = bpy.data.objects.new(f"{DATA.PREFIX}{oid}_Root", None)
    r.location = origin
    r.rotation_euler = (0, 0, math.radians(theta))
    sub.objects.link(r)
    names = []
    for comp in COMP:
        ob = c[comp].to_object(f"{DATA.PREFIX}{oid}_{comp}", sub, lib)
        if ob:
            ob.parent = r
            ob.location = (0, 0, 0)
            names.append(ob.name)
    LOG["objects"] += names
    g = LOG["groups"].setdefault(group or oid, dict(kind=kind, objects=[]))
    g["objects"] += names
    return names


# ------------------------------------------------------------------ helpers: MB solids (closed boxes) and half-plane clipping
def solids(mb):
    """split an MB into its closed solids (consecutive faces over a private vertex block) -> [(verts, faces_local, mat)]"""
    par = list(range(len(mb.v)))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for f in mb.f:
        for k in f[1:]:
            a, b = find(f[0]), find(k)
            if a != b:
                par[max(a, b)] = min(a, b)
    groups = {}
    for fi, f in enumerate(mb.f):
        groups.setdefault(find(f[0]), []).append(fi)
    out = []
    for root in sorted(groups):
        fis = groups[root]
        vs = sorted({k for fi in fis for k in mb.f[fi]})
        remap = {k: j for j, k in enumerate(vs)}
        mats = {mb.m[fi] for fi in fis}
        assert len(mats) == 1, "solid with several materials"
        out.append(([mb.v[k] for k in vs], [[remap[k] for k in mb.f[fi]] for fi in fis], mb.mats[mats.pop()]))
    return out


def clip_half(poly, n, c):
    """Sutherland-Hodgman: keep the part of a convex poly where n . p >= c"""
    f = lambda p: n[0] * p[0] + n[1] * p[1] - c  # noqa: E731
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = f(p), f(q)
        if fp >= -1e-9:
            out.append(p)
        if (fp >= -1e-9) != (fq >= -1e-9):
            t = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def area(poly):
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))) / 2


# ------------------------------------------------------------------ E01 (D-1a): chamfered front-right corner
CH = DATA.CHAMFER
_B, _C = CH["B"], CH["C"]
_UX, _UY = CH["ux"], CH["uy"]
_N_LOC = _UY                                                  # inward normal of the chamfer in E01 local coords
_C_PL = _N_LOC[0] * CH["Bp"][0] + _N_LOC[1] * CH["Bp"][1]     # plinth / slab edge line: n . p >= _C_PL (= corridor boundary)


def _e01_patch_on():
    orig_sw, orig_eg = K.storey_walls, UNIT.edge_guard
    Wd, Dd = DATA.U["E01"]["W"], DATA.U["E01"]["D"]

    def sw(mw, mo, x0, y0, x1, y1, z0, z1, mats, openings, ffl, style, t=0.15, sides=("front", "back", "left", "right")):
        assert (x0, y0, x1, y1) == (0.0, 0.0, Wd, Dd) and tuple(sides) == ("front", "back", "left", "right")
        assert not openings.get("front")
        rec = orig_sw(mw, mo, x0, y0, x1, y1, z0, z1, mats, openings, ffl, style, t, sides=("back", "left"))
        rec += orig_sw(mw, mo, x0 + t, y0, _B[0], y1, z0, z1, mats, {}, ffl, style, t, sides=("front",))          # front stub
        ro = [(round(uu - _C[1], 3), k) for uu, k in openings.get("right", [])]
        rec += orig_sw(mw, mo, x0, _C[1], x1, y1 - t, z0, z1, mats, {"right": ro}, ffl, style, t, sides=("right",))  # right remnant
        return rec

    def eg(R, Dt, lo, side, a0, a1, z, kind, h, **kw):
        if side == "front":
            a1 = min(a1, _B[0])
        elif side == "right":
            a0 = max(a0, _C[1])
        return orig_eg(R, Dt, lo, side, a0, a1, z, kind, h, **kw)
    K.storey_walls, UNIT.edge_guard = sw, eg
    return orig_sw, orig_eg


def e01_structure(c, u, gz):
    """drop build_unit's rectangular plinth, clip slabs / boxes to the chamfer edge line, add the chamfered plinth split round the alcove"""
    S = c["Structure"]
    sol = solids(S)
    assert sol[0][2] == "Plinth" and len(sol[0][0]) == 8, "first Structure solid must be the unit plinth"
    S2 = MB()
    clipped = []
    for k, (V, Fc, mat) in enumerate(sol):
        if k == 0:
            continue
        assert len(V) == 8 and len(Fc) == 6, ("E01 Structure solid is not a box", mat, len(V))
        xs, ys, zs = [v[0] for v in V], [v[1] for v in V], [v[2] for v in V]
        foot = [(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))]
        kept = clip_half(foot, _N_LOC, _C_PL)
        if len(kept) < 3 or area(kept) < 1e-6:
            clipped.append(dict(mat=mat, dropped=True))
            continue
        if abs(area(kept) - area(foot)) < 1e-9:
            S2.box(min(xs), min(ys), min(zs), max(xs), max(ys), max(zs), mat)
        else:
            AX.prism(S2, kept, min(zs), max(zs), mat)
            clipped.append(dict(mat=mat, z=[round(min(zs), 3), round(max(zs), 3)], area=round(area(foot), 3), kept=round(area(kept), 3)))
    Wd, Dd = u["W"], u["D"]
    gmin = min(gz(x * Wd / 6, y * Dd / 6) for x in range(7) for y in range(7))
    d = CH["door"]
    w = OPEN[d["key"]]["w"]
    # alcove in E01 local coords: chamfer-frame x' in [u, u + w], y' < recess (cut out of the plinth, the steps fill it)
    a_lo, a_hi = d["u"], d["u"] + w
    ux, uy, Bx, By = _UX, _UY, _B[0], _B[1]
    cx = lambda p: (p[0] - Bx) * ux[0] + (p[1] - By) * ux[1]  # noqa: E731,F841
    cl = ux[0] * Bx + ux[1] * By
    cy = uy[0] * Bx + uy[1] * By
    poly = CH["plinth_poly"]
    left = clip_half(poly, (-ux[0], -ux[1]), -(cl + a_lo))
    right = clip_half(poly, ux, cl + a_hi)
    mid = clip_half(clip_half(clip_half(poly, ux, cl + a_lo), (-ux[0], -ux[1]), -(cl + a_hi)), uy, cy + d["recess"])
    for pc, dz in ((left, 0.0), (right, 0.0), (mid, -0.003)):
        AX.prism(S2, pc, gmin - 0.30 + dz, 0.0 + dz, "Plinth")
    c["Structure"] = S2
    return dict(clipped=clipped, plinth_pieces_m2=[round(area(p), 3) for p in (left, right, mid)], gmin_local=round(gmin, 3))


def e01_facade(u, gz_world, ffl):
    """chamfer facade group (chamfer frame: origin B, x along B->C, y into the house): 2 storeys of wall with openings, the recessed door
    with outward risers, the chamfer parapet and a meter box"""
    c = comps()
    S, Wm, O, R, Dt = (c[k] for k in COMP)
    Lc = CH["L"]
    o = DATA.UW("E01", *_B)
    th = math.radians(u["theta"] + CH["theta_off"])
    to_w = lambda x, y: (o[0] + math.cos(th) * x - math.sin(th) * y, o[1] + math.sin(th) * x + math.cos(th) * y)  # noqa: E731
    gz = lambda x, y: gz_world(*to_w(x, y)) - ffl  # noqa: E731
    d = CH["door"]
    uu, key, dp = d["u"], d["key"], d["recess"]
    w = OPEN[key]["w"]
    rec = []
    T = 0.15
    for i, f in enumerate(u["floors"]):
        z0 = i * H
        mats = CH["mats"][i]
        ops = {"front": CH["ops"][i]}
        st = f["style"]
        if i == 0:
            kfill = K.fill

            def _fill(mo, axis, u0, u1, c0, c1, out, zs, zh, kind, s_, _k=kfill):
                if not (axis == "x" and out < 0 and abs(c0) < 1e-6 and abs(u0 - uu) < 1e-6):
                    _k(mo, axis, u0, u1, c0, c1, out, zs, zh, kind, s_)
            K.fill = _fill
            try:
                rec += K.storey_walls(Wm, O, 0.0, 0.0, Lc, 1.0, z0, z0 + CLEAR, mats, ops, z0, st, sides=("front",))
            finally:
                K.fill = kfill
            hd = OPEN[key]["head"]
            for xa, xb in ((uu - 0.12, uu), (uu + w, uu + w + 0.12)):         # alcove returns
                Wm.box(xa, T, 0.0, xb, dp + T, hd + 0.15, mats["front"])
            Wm.box(uu, T, hd, uu + w, dp + T, hd + 0.15, mats["front"])          # soffit
            K.fill(O, "x", uu, uu + w, dp, dp + T, -1, 0.0, hd, "door", st)
        else:
            rec += K.storey_walls(Wm, O, 0.0, 0.0, Lc, 1.0, z0, z0 + CLEAR, mats, ops, z0, st, sides=("front",))
    # recessed door, risers run outward (unit.py steps="outward" geometry, chamfer frame)
    g = gz(uu + w / 2, -0.6)
    n = max(1, int(math.ceil(-g / 0.18))) if g < -0.04 else 1
    r = -g / n if g < -0.04 else 0.0
    for i in range(n):
        ya, yb = dp - 0.30 * (i + 1), dp - 0.30 * i
        zt, zb = -i * r, (g if g < -0.04 else min(g, 0.0)) - 0.15
        if yb > -0.02:
            S.box(uu + 0.003, max(ya, -0.02), zb, uu + w - 0.003, yb, zt, "Concrete")
        if ya < -0.02:
            S.box(uu - 0.1, ya, zb, uu + w + 0.1, min(yb, -0.02), zt, "Concrete")
    steps = dict(door=key, risers=n if g < -0.04 else 0, riser_m=round(r, 3), depth_m=round(max(0.0, 0.30 * n - dp), 2), recess_m=dp,
                 mode="outward", frame="chamfer", u=uu)
    # chamfer parapet (rough brick like the D_row parapet) on the roof slab edge
    mat, h, cap = u["roof"]["parapet"]
    edge_guard(R, Dt, (0.0, 0.0, Lc, 1.0), "front", 0.0, Lc, len(u["floors"]) * H, "brick", h, mat=mat, cap=cap and not u["roof"].get("rough"),
               rough=u["roof"].get("rough", False))
    return c, dict(origin=(o[0], o[1], ffl), theta=u["theta"] + CH["theta_off"]), dict(openings=rec, steps=steps, length=round(Lc, 3))


# ------------------------------------------------------------------ porao (D-8 deep plinths): stepped course + vent grilles
def porao(c, u, gz):
    pr = u.get("porao")
    if not pr:
        return None
    S, Dt = c["Structure"], c["Details"]
    Wd, Dd, o = u["W"], u["D"], pr["outset"]
    gmin = min(gz(x * Wd / 6, y * Dd / 6) for x in range(7) for y in range(7))
    log = dict(courses={}, vents=[])

    def side_ground(side, off=0.06):
        if side == "back":
            return min(gz(Wd * i / 10, Dd + off) for i in range(11))
        if side == "right":
            return min(gz(Wd + off, Dd * i / 10) for i in range(11))
        if side == "left":
            return min(gz(-off, Dd * i / 10) for i in range(11))
        return min(gz(Wd * i / 10, -off) for i in range(11))
    for side in pr["sides"]:
        top = side_ground(side) + pr["rise"]
        if top > -0.20:
            log["courses"][side] = dict(skipped=True, top_local=round(top, 3))
            continue
        if side == "back":
            S.box(-0.02 - o, Dd + 0.02, gmin - 0.30, Wd + 0.02 + o, Dd + 0.02 + o, top, "Plinth")
        elif side == "right":
            S.box(Wd + 0.02, 1.0, gmin - 0.30, Wd + 0.02 + o, Dd + 0.02, top, "Plinth")
        elif side == "left":
            S.box(-0.02 - o, 1.0, gmin - 0.30, -0.02, Dd + 0.02, top, "Plinth")
        log["courses"][side] = dict(top_local=round(top, 3), top_world=round(top + u["plan_ffl"], 3), exposed_above_m=round(-top, 3))
    for side, uc in pr["vents"]:
        g = side_ground(side)
        base = log["courses"].get(side, {}).get("top_local", g)
        if base is None or base > -0.40:
            continue
        zc = base + min(0.25, (-base) / 2)
        zb, zt = zc - 0.075, zc + 0.075
        if zt > -0.08:
            continue
        if side == "back":
            Dt.box(uc - 0.20, Dd + 0.02, zb, uc + 0.20, Dd + 0.035, zt, "Grille")
        elif side == "right":
            Dt.box(Wd + 0.02, uc - 0.20, zb, Wd + 0.035, uc + 0.20, zt, "Grille")
        elif side == "left":
            Dt.box(-0.035, uc - 0.20, zb, -0.02, uc + 0.20, zt, "Grille")
        log["vents"].append(dict(side=side, u=uc, z_local=[round(zb, 3), round(zt, 3)]))
    return log


# ------------------------------------------------------------------ 9 houses
for u in DATA.UNITS:
    ffl = u["plan_ffl"]
    rule = unit_ffl(u)
    assert rule <= ffl + 0.005, (u["id"], "plan FFL below the unit rule", rule, ffl)
    gz = lambda x, y, u=u, ffl=ffl: L.ground_z(*to_world(u, x, y)) - ffl  # noqa: E731
    patch = _e01_patch_on() if u["id"] == "E01" else None
    try:
        c, info = build_unit(u, gz)
    finally:
        if patch:
            K.storey_walls, UNIT.edge_guard = patch
    extra = {}
    if u["id"] == "E01":
        extra["chamfer_structure"] = e01_structure(c, u, gz)
        y0, y1 = CH["meter_left"]                         # meter + conduit on the left wall (the chamfer stays clear of the corridor)
        c["Details"].box(-0.10, y0, 1.10, 0.0, y1, 1.60, "Meter")
        c["Details"].box(-0.07, (y0 + y1) / 2 - 0.02, 1.60, -0.03, (y0 + y1) / 2 + 0.02, CLEAR - 0.05, "PVC")
    pl = porao(c, u, gz)
    if u["id"] == "F01":                                   # D-6a: cable wall brackets on the floor-1 / floor-2 slab band
        z = DATA.CABLE_Z_LOCAL
        for k, (bx, by) in DATA.CABLE_BRACKETS.items():
            if k == "A":                                   # front slab face y = -0.02
                c["Details"].box(bx - 0.06, -0.035, z - 0.075, bx + 0.06, -0.02, z + 0.075, "Metal_Dark")
                c["Details"].box(bx - 0.012, -0.095, z - 0.030, bx + 0.012, -0.035, z - 0.012, "Metal_Dark")
            else:                                          # left slab face x = -0.02
                c["Details"].box(-0.035, by - 0.06, z - 0.075, -0.02, by + 0.06, z + 0.075, "Metal_Dark")
                c["Details"].box(-0.095, by - 0.012, z - 0.030, -0.035, by + 0.012, z - 0.012, "Metal_Dark")
        extra["cable_brackets_local"] = {k: list(v) for k, v in DATA.CABLE_BRACKETS.items()}
    names = emit(u["id"], c, (u["origin"][0], u["origin"][1], ffl), u["theta"], "unit")
    if u["id"] == "E01":
        fc, place, finfo = e01_facade(u, L.ground_z, ffl)
        names += emit("E01_Facade", fc, place["origin"], place["theta"], "unit", group="E01")
        info["door_steps"] = info["door_steps"] + [finfo["steps"]]
        extra["chamfer"] = dict(B_local=[round(v, 3) for v in CH["B"]], C_local=[round(v, 3) for v in CH["C"]], length=finfo["length"],
                                theta_off=round(CH["theta_off"], 3), footprint_m2=CH["footprint_m2"], plan_m2=CH["plan_m2"],
                                facade_openings=len(finfo["openings"]))
    LOG["units"][u["id"]] = dict(family=u["family"], ffl_plan=ffl, ffl_rule_r5=rule, storeys=len(u["floors"]), W=u["W"], D=u["D"],
                                 shift_x=u.get("shift_x", 0.0), floor_rects=info["rects"], door_steps=info["door_steps"],
                                 openings=len(info["openings"]), rear_drain=info.get("rear_drain"), porao=pl, objects=names,
                                 gmin_local=info["gmin_local"], front_ops=u["floors"][0]["ops"].get("front"), **extra)

# ------------------------------------------------------------------ side annexes (C01, C02)
for an in DATA.ANNEXES:
    c, place, info = AX.build_annex(an, L.ground_z)
    names = emit(an["id"], c, place["origin"], place["theta"], "annex")
    LOG["annexes"][an["id"]] = dict(host=an["host"], kind=an["kind"], floor_z=an["floor_z"], host_ffl=DATA.U[an["host"]]["plan_ffl"],
                                    internal_risers=an["internal_risers"], ops=an["ops"], length=round(info["length"], 3),
                                    depth=round(info["depth"], 3), ground=info["ground"], objects=names)
LOG["internal_risers_note"] = DATA.INTERNAL_RISERS_NOTE

# ------------------------------------------------------------------ D-6a: CABLE_Pole_P_1 reroute (only spline points change)
cab = bpy.data.objects[DATA.CABLE]
cd = cab.data
assert cab.type == "CURVE" and len(cd.splines) == 1 and cd.splines[0].type == "POLY" and cd.users == 1
assert cab.matrix_world == cab.matrix_world.Identity(4)
s0 = cd.splines[0]
old = [tuple(p.co) for p in s0.points]
assert math.dist(old[0][:3], DATA.CABLE_POLES[0]) < 1e-3 and math.dist(old[-1][:3], DATA.CABLE_POLES[1]) < 1e-3
keep = dict(order=s0.order_u, res=s0.resolution_u, cyc=s0.use_cyclic_u, endp=s0.use_endpoint_u, smooth=s0.use_smooth,
            radius=s0.points[0].radius, tilt=s0.points[0].tilt, mat=s0.material_index)
pts = DATA.cable_points()
cd.splines.remove(s0)
s1 = cd.splines.new("POLY")
s1.points.add(len(pts) - 1)
for p, q in zip(s1.points, pts):
    p.co = (q[0], q[1], q[2], 1.0)
    p.radius, p.tilt = keep["radius"], keep["tilt"]
s1.order_u, s1.resolution_u, s1.use_cyclic_u, s1.use_endpoint_u, s1.use_smooth = keep["order"], keep["res"], keep["cyc"], keep["endp"], keep["smooth"]
s1.material_index = keep["mat"]
LOG["cable"] = dict(object=DATA.CABLE, old_points=[[round(v, 4) for v in p[:3]] for p in old], new_points=[list(p) for p in pts],
                    anchors_local=DATA.CABLE_ANCHORS_LOCAL, z_world=round(DATA.U["F01"]["plan_ffl"] + DATA.CABLE_Z_LOCAL, 3), kept=keep)

# ------------------------------------------------------------------ coplanar z-fight resolver (5B meshes only; R5 context never edited)
bpy.context.view_layer.update()
new = [o for o in bpy.data.objects if o.name.startswith(DATA.PREFIX) and o.type == "MESH"]


def _bounds(o):
    pts_ = [o.matrix_world @ v.co for v in o.data.vertices]
    return [min(p[i] for p in pts_) for i in range(3)], [max(p[i] for p in pts_) for i in range(3)]


gb = [_bounds(o) for o in new]
ctx = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith(DATA.PREFIX) or o.name.startswith(("FX_", "FIG_")) or not o.data.vertices:
        continue
    a, b = _bounds(o)
    if any(all(b[i] >= lo[i] - 0.5 and a[i] <= hi[i] + 0.5 for i in range(3)) for lo, hi in gb):
        ctx.append(o)
_ctx_names = {o.name for o in ctx}
_ctx_cache = {}
_tris_orig = ZF._tris


def _tris_cached(ob):
    """R5 context is read-only: triangulate it once and keep only triangles meeting a 5B object's bounds (+0.5 m); 5B meshes as before."""
    if ob.name not in _ctx_names:
        return _tris_orig(ob)
    if ob.name not in _ctx_cache:
        _ctx_cache[ob.name] = [t for t in _tris_orig(ob)
                               if any(all(max(p[i] for p in t[2]) >= lo[i] - 0.5 and min(p[i] for p in t[2]) <= hi[i] + 0.5 for i in range(3))
                                      for lo, hi in gb)]
    return _ctx_cache[ob.name]


ZF._tris = _tris_cached                         # this script only; src/favela_res/zfix.py unchanged
print("ZFIX_START new", len(new), "context", len(ctx), flush=True)
LOG["zfix"] = dict(step_m=ZF.STEP, context=sorted(o.name for o in ctx), iterations=ZF.resolve(new, ctx))
ZF._tris = _tris_orig
print("ZFIX_DONE", LOG["zfix"]["iterations"], flush=True)

# ------------------------------------------------------------------ integrity + save
bpy.context.view_layer.update()
after = {n: (obj_sig(bpy.data.objects[n]), curve_sig(bpy.data.objects[n])) for n in before}
changed = sorted(n for n in before if before[n] != after[n])
assert changed == [DATA.CABLE], f"R5 objects changed: {changed[:10]}"
new_mats = sorted({m.name for m in bpy.data.materials} - mats_before)
assert not new_mats, f"materials created: {new_mats}"
LOG["r5_objects_unchanged"] = len(before) - 1
LOG["r5_objects_changed"] = changed
LOG["r5_mesh_objects"] = sum(1 for n in before if bpy.data.objects[n].type == "MESH")
LOG["materials_used"] = sorted(Lib.used)
LOG["new_objects"] = len(LOG["objects"])
SL.check(REPO)
bpy.ops.wm.save_as_mainfile(filepath=str(A["out"]), compress=True)
LOG["out"] = dict(file=A["out"].name, bytes=A["out"].stat().st_size, md5=hashlib.md5(A["out"].read_bytes()).hexdigest())
A["log"].parent.mkdir(parents=True, exist_ok=True)
A["log"].write_text(json.dumps(LOG, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else str(o)), encoding="utf-8")
print("R6_SOURCE_DONE", json.dumps(LOG["out"]), "objects", LOG["new_objects"])
