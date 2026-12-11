"""A-STAGEA-B3-01: derive IntegratedR7 StageAFinal from IntegratedR6 StageA-5B (Blender 5.3, background). Adds Batch 5C (kiosks A04, A05) and
the Stage A Street Edge R2 local rollout (plinth-to-street curbs along every new CL08 / 5A / 5B / 5C frontage) into the new collection
NEW_STAGEA_5C, and reroutes CABLE_S4_Service to facade anchors on A04 (D-6a, the only authorized edit of an R6 object); every other R6 object
stays untouched (signature check before saving).
Revision 1 (Owner Play Mode, 2026-12-12): kiosks A01-A03 dropped from the data set; the 5 S5B_F02_* meshes are rebuilt in place from the
updated stagea_5b F02 spec (floor-1 balcony + railing in front of the floor-1 door), parented to the unchanged R6 S5B_F02_Root and z-fixed with
the 5C meshes. Authorized R6 edits: CABLE_S4_Service and S5B_F02_{Structure,Walls,Openings,Roof,Details}.
Pattern: verification/A-STAGEA-B2-01/scripts/make_r6_source.py (cached R6 context triangles for zfix, _safe_layout guard).

    blender -b --factory-startup --python-exit-code 1 --python make_r7_source.py -- \
        --r6 blend/active/favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend \
        --out blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend --log verification/A-STAGEA-B3-01/data/r7_source_log.json

Geometry: src/favela_res (families.d_low + unit.build_unit with the existing opt-ins steps_clear_plinth / side_door_steps, zfix.py), data set
src/favela_res/data/stagea_5c.py. Kiosk-only parts (counter hatch fill, awnings, A01 back door step, terrain-cut drains, porao course, fascia
boards, A04 cable brackets) and the street-edge curbs are assembled here from kit primitives. Materials: existing NEW_* only (none created).
Never overwrites an output.
"""
import hashlib, json, math, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402
L = SL.install(REPO)
from favela_res.unit import build_unit  # noqa: E402
from favela_res.site import to_world, unit_ffl, obj_sig  # noqa: E402
from favela_res.core import COMP, H, CLEAR, OPEN, K, MB  # noqa: E402
from favela_res.parts import comps  # noqa: E402
from favela_res import zfix as ZF  # noqa: E402
from favela_res.data import stagea_5c as DATA, stagea_5b as D5B, stagea_5a as D5A, cl08_pilot as DCL  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("r6", "out", "log")}
R6_MD5 = "eb10bcca762b719454243fcf5356f40c"
F02_MESHES = [f"S5B_F02_{c_}" for c_ in COMP]                     # Revision 1: rebuilt in place (authorized)
AVOID = {"NEW_Concrete_Old", "NEW_Paving", "NEW_Fibrocement", "NEW_Cable", "NEW_Sign_Text"}
assert hashlib.md5(A["r6"].read_bytes()).hexdigest() == R6_MD5, "R6 source checksum changed"
assert A["out"].name == "favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend" and A["out"].parent.name == "active"
assert not A["out"].exists(), f"refusing to overwrite {A['out']}"
bpy.ops.wm.open_mainfile(filepath=str(A["r6"]))


def curve_sig(o):
    if o.type != "CURVE":
        return None
    return [[(round(p.co[0], 5), round(p.co[1], 5), round(p.co[2], 5), round(p.co[3], 5), round(p.radius, 5)) for p in s.points]
            + [(round(b.co[0], 5), round(b.co[1], 5), round(b.co[2], 5)) for b in s.bezier_points] for s in o.data.splines]


before = {o.name: (obj_sig(o), curve_sig(o)) for o in bpy.data.objects}
mats_before = {m.name for m in bpy.data.materials}
assert not any(n.startswith(DATA.PREFIX) for n in before)


class Lib(dict):
    """kit material name -> the existing R6 NEW_<name> material (never creates one)"""
    used = set()

    def __missing__(self, k):
        m = bpy.data.materials["NEW_" + k]
        assert m.name not in AVOID, ("avoided material requested", m.name)
        self.used.add(m.name)
        return m


lib = Lib()


class LibAny(dict):
    """F02 rebuild: the R6 F02 materials (existing NEW_* only, never creates one); the 5C avoid list does not apply to a 5B unit"""
    def __missing__(self, k):
        m = bpy.data.materials["NEW_" + k]
        Lib.used.add(m.name)
        return m


sc = bpy.context.scene
coll = bpy.data.collections.new(DATA.COLLECTION)
sc.collection.children.link(coll)
LOG = {"task": "A-STAGEA-B3-01", "source": {"file": A["r6"].name, "md5": R6_MD5}, "units": {}, "street_edge": {}, "objects": [], "groups": {}}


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


# ------------------------------------------------------------------ counter hatch fill (kind "counter": open service hatch, no glass, no step)
_fill_orig = K.fill
_COUNTER = {}


def _fill(mo, axis, u0, u1, c0, c1, out, zs, zh, kind, st):
    if kind != "counter":
        return _fill_orig(mo, axis, u0, u1, c0, c1, out, zs, zh, kind, st)
    cs = _COUNTER["spec"]
    ext = c0 if out < 0 else c1
    inn = c1 if out < 0 else c0
    cm = ext - out * 0.06
    fd = 0.035
    K._B(mo, axis, u0, u0 + 0.05, cm - fd, cm + fd, zs + 0.05, zh, "Metal_Dark")           # steel hatch frame
    K._B(mo, axis, u1 - 0.05, u1, cm - fd, cm + fd, zs + 0.05, zh, "Metal_Dark")
    K._B(mo, axis, u0 + 0.05, u1 - 0.05, cm - fd, cm + fd, zh - 0.05, zh, "Metal_Dark")
    lip0, lip1 = sorted((ext, ext + out * cs["shelf_out"]))
    K._B(mo, axis, u0 - 0.05, u1 + 0.05, lip0, lip1, zs, zs + 0.05, cs["mat"])            # counter lip over the street
    in0, in1 = sorted((ext, inn - out * cs["shelf_in"]))
    K._B(mo, axis, u0, u1, in0, in1, zs, zs + 0.05, cs["mat"])                            # counter board through the wall
    for ub in (u0 + 0.10, u1 - 0.13):                                                     # two steel brackets under the lip
        b0, b1 = sorted((ext, ext + out * (cs["shelf_out"] - 0.03)))
        K._B(mo, axis, ub, ub + 0.03, b0, b1, zs - 0.25, zs, "Metal_Dark")
    h0, h1 = sorted((ext, ext + out * 0.12))
    K._B(mo, axis, u0, u1, h0, h1, zh - 0.02, zh + 0.22, "Shutter_Steel")                # rolled-up shutter housing (shutter open)


# ------------------------------------------------------------------ kiosk extras (local frame of the kiosk, z = 0 at the FFL)
def awning(c, a):
    R, Dt = c["Roof"], c["Details"]
    R.slope(a["x0"], a["x1"], -a["depth"], a["z_front"], 0.02, a["z_wall"], 0.025, "Corrugated")
    for xb in (a["x0"] + 0.07, a["x1"] - 0.10):
        Dt.box(xb, -a["depth"] + 0.05, a["z_front"] - 0.09, xb + 0.03, 0.0, a["z_front"] - 0.05, "Metal_Dark")


def drain(c, u, gz, side, a0, a1, w):
    """terrain-cut retaining drain (the unit.py rear_drain detail) along the back (x a0..a1) or the right side (y a0..a1)"""
    S = c["Structure"]
    Wd, Dd = u["W"], u["D"]
    rows = []
    a = a0
    while a < a1 - 1e-6:
        b = min(a1, a + 1.1)
        if side == "back":
            gl = max(gz(xx, yy) for xx in (a, b) for yy in (Dd + 0.03, Dd + 0.03 + w))
            S.box(a, Dd + 0.03, gl - 0.30, b, Dd + 0.03 + w, gl - 0.12, "Concrete")
            S.box(a, Dd + 0.03 + w, gl - 0.30, b, Dd + 0.13 + w, gl + 0.15, "Concrete")
        else:
            gl = max(gz(xx, yy) for yy in (a, b) for xx in (Wd + 0.03, Wd + 0.03 + w))
            S.box(Wd + 0.03, a, gl - 0.30, Wd + 0.03 + w, b, gl - 0.12, "Concrete")
            S.box(Wd + 0.03 + w, a, gl - 0.30, Wd + 0.13 + w, b, gl + 0.15, "Concrete")
        rows.append([round(a, 2), round(b, 2), round(gl, 3)])
        a = b
    return dict(side=side, width=w, panels=rows)


def back_door_steps(c, u, gz, uu, key):
    """steps (or a flush landing) outward from a floor-0 back-wall door, starting at the plinth face y = D + 0.02"""
    S = c["Structure"]
    w, Dd = OPEN[key]["w"], u["D"]
    g = gz(uu + w / 2, Dd + 0.6)
    yb = Dd + 0.02
    gl = min(gz(xx, yy) for xx in (uu - 0.1, uu + w / 2, uu + w + 0.1) for yy in (yb, yb + 0.30, yb + 0.60))   # base below the lowest ground
    if g < -0.04:
        n = int(math.ceil(-g / 0.18))
        r = -g / n
        for i in range(n):
            S.box(uu - 0.1, yb + 0.30 * i, min(g, gl) - 0.15, uu + w + 0.1, yb + 0.30 * (i + 1), -i * r, "Concrete")
        return dict(door=key, side="back", u=uu, risers=n, riser_m=round(r, 3), depth_m=round(0.30 * n, 2), ground_local=round(g, 3))
    S.box(uu - 0.1, yb, min(g, gl, 0.0) - 0.15, uu + w + 0.1, yb + 0.30, 0.0, "Concrete")
    return dict(door=key, side="back", u=uu, risers=0, depth_m=0.30, ground_local=round(g, 3))


def porao_course(c, u, gz, pr):
    """stepped concrete base course on the low sides (D-4a): panels <= pr['panel'] m, top = side ground + rise, skipped near the FFL"""
    S = c["Structure"]
    Wd, Dd, o = u["W"], u["D"], pr["outset"]
    gmin = min(gz(x * Wd / 6, y * Dd / 6) for x in range(7) for y in range(7))
    rows = []
    for side in pr["sides"]:
        length = Wd + 0.04 + o if side == "front" else Dd + 0.02 - (-0.02)
        n = max(1, int(math.ceil(length / pr["panel"])))
        for i in range(n):
            if side == "front":
                a, b = -0.02 - o + length * i / n, -0.02 - o + length * (i + 1) / n
                gs = max(gz(a + (b - a) * k / 4, -0.02 - o - 0.04) for k in range(5))
                top = gs + pr["rise"]
                if top > -0.20:
                    continue
                S.box(a, -0.02 - o, gmin - 0.30, b, -0.02, top, "Plinth")
            else:
                a, b = -0.02 + length * i / n, -0.02 + length * (i + 1) / n
                gs = max(gz(-0.02 - o - 0.04, a + (b - a) * k / 4) for k in range(5))
                top = gs + pr["rise"]
                if top > -0.20:
                    continue
                S.box(-0.02 - o, a, gmin - 0.30, -0.02, b, top, "Plinth")
            rows.append(dict(side=side, a=round(a, 3), b=round(b, 3), top_local=round(top, 3), exposed_m=round(-top, 3)))
    return rows


# ------------------------------------------------------------------ Revision 1: rebuild S5B_F02 in place (floor-1 balcony + railing)
uf = D5B.U["F02"]
assert uf.get("balcony") and uf["balcony"]["floor"] == 1
f02_root = bpy.data.objects["S5B_F02_Root"]
f02_coll = bpy.data.collections["S5B_F02"]
assert math.dist(tuple(f02_root.location), (uf["origin"][0], uf["origin"][1], uf["plan_ffl"])) < 1e-4
for n in F02_MESHES:
    ob = bpy.data.objects.get(n)
    if ob is None:
        continue
    me = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)
gzf = lambda x, y: L.ground_z(*to_world(uf, x, y)) - uf["plan_ffl"]  # noqa: E731
cf, finfo = build_unit(uf, gzf)
libf = LibAny()
f02_names = []
for comp in COMP:
    ob = cf[comp].to_object(f"S5B_F02_{comp}", f02_coll, libf)
    if ob:
        ob.parent = f02_root
        ob.location = (0, 0, 0)
        f02_names.append(ob.name)
assert f02_names == [n for n in F02_MESHES if n in before], (f02_names, "F02 mesh set changed")
LOG["f02_rebuild"] = dict(option="balcony", balcony=uf["balcony"], floor1_front=uf["floors"][1]["ops"]["front"], objects=f02_names,
                          door_steps=finfo["door_steps"], rear_drain=finfo.get("rear_drain"), ffl=uf["plan_ffl"])

# ------------------------------------------------------------------ 5C kiosks (Revision 1: A04, A05)
K.fill = _fill
try:
    for u in DATA.UNITS:
        ffl = u["plan_ffl"]
        rule = unit_ffl(u)
        assert rule <= ffl + 0.005, (u["id"], "FFL below the unit rule", rule, ffl)
        gz = lambda x, y, u=u, ffl=ffl: L.ground_z(*to_world(u, x, y)) - ffl  # noqa: E731
        ks = u.get("kiosk", {})
        _COUNTER["spec"] = ks.get("counter")
        c, info = build_unit(u, gz)
        extra = {}
        if ks.get("awning"):
            awning(c, ks["awning"])
        if ks.get("sign"):
            s = ks["sign"]
            c["Details"].box(s["x0"], -0.08, s["z0"], s["x1"], -0.02, s["z1"], "Sign_Board")
        if ks.get("fascia"):
            s = ks["fascia"]
            c["Details"].box(s["x0"], -0.08, s["z0"], s["x1"], -0.02, s["z1"], "Sign_Board")
        if ks.get("back_door"):
            bd = ks["back_door"]
            info["door_steps"] = info["door_steps"] + [back_door_steps(c, u, gz, bd["u"], bd["key"])]
        if ks.get("drains"):
            extra["drains"] = [drain(c, u, gz, *d) for d in ks["drains"]]
        if ks.get("porao"):
            extra["porao"] = porao_course(c, u, gz, ks["porao"])
        if ks.get("meter"):
            side, y0 = ks["meter"]
            c["Details"].box(-0.10, y0, 1.10, 0.0, y0 + 0.38, 1.60, "Meter")
            c["Details"].box(-0.07, y0 + 0.17, 1.60, -0.03, y0 + 0.21, CLEAR - 0.05, "PVC")
        if u["id"] == "A04":                                       # D-6a: cable wall brackets on the front parapet face (y = 0)
            z = DATA.CABLE_Z_LOCAL
            for k, (bx, by) in DATA.CABLE_BRACKETS.items():
                c["Details"].box(bx - 0.06, -0.015, z - 0.075, bx + 0.06, 0.0, z + 0.075, "Metal_Dark")
                c["Details"].box(bx - 0.012, -0.075, z - 0.050, bx + 0.012, -0.015, z - 0.032, "Metal_Dark")   # hook 0.02 m under the cable tube
            extra["cable_brackets_local"] = {k: list(v) for k, v in DATA.CABLE_BRACKETS.items()}
        names = emit(u["id"], c, (u["origin"][0], u["origin"][1], ffl), u["theta"], "unit")
        LOG["units"][u["id"]] = dict(family=u["family"], use=u["use"], ffl_plan_r2=u["plan_ffl_r2"], ffl_rule=rule, ffl_built=ffl, W=u["W"], D=u["D"],
                                     shift_x=u.get("shift_x", 0.0), shift_y=u.get("shift_y", 0.0), storeys=len(u["floors"]),
                                     door_steps=info["door_steps"], openings=len(info["openings"]), gmin_local=info["gmin_local"],
                                     ops=u["floors"][0]["ops"], sheet_roof=bool(info.get("sheet_roof")), objects=names, **extra)
finally:
    K.fill = _fill_orig

# ------------------------------------------------------------------ D-6a: CABLE_S4_Service reroute (only spline points change)
cab = bpy.data.objects[DATA.CABLE]
cd = cab.data
assert cab.type == "CURVE" and len(cd.splines) == 1 and cd.splines[0].type == "POLY" and cd.users == 1
assert cab.matrix_world == cab.matrix_world.Identity(4)
s0 = cd.splines[0]
old = [tuple(p.co) for p in s0.points]
assert math.dist(old[0][:3], DATA.CABLE_ENDS[0]) < 1e-3 and math.dist(old[-1][:3], DATA.CABLE_ENDS[1]) < 1e-3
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
                    anchors_local=DATA.CABLE_ANCHORS_LOCAL, z_world=round(DATA.U["A04"]["plan_ffl"] + DATA.CABLE_Z_LOCAL, 3), kept=keep)

# ------------------------------------------------------------------ Street Edge R2 local rollout (curbs along every new Stage A frontage)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def world_mesh(ob):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    V = [ob.matrix_world @ v.co for v in me.vertices]
    F = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return V, F


tv, tf = world_mesh(bpy.data.objects["TERRAIN_District_Zones"])
TER = BVHTree.FromPolygons(tv, tf)


def ter_z(x, y):
    h = TER.ray_cast(Vector((x, y, 80.0)), Vector((0, 0, -1)))
    return h[0].z if h[0] else None


SOLIDS = []                                                       # (name, lo, hi, tree) of every non-terrain mesh / curve incl. new kiosks
for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVE") or o.name.startswith(("TERRAIN_", "FX_", "FIG_")):
        continue
    V, F = world_mesh(o)
    if not V or not F:
        continue
    a = np.array([tuple(v) for v in V])
    SOLIDS.append((o.name, a.min(0), a.max(0), BVHTree.FromPolygons(V, F)))
SEG = []
for st in L.STREETS:
    pp = np.array(st.pts)
    SEG.append((st.id, pp[:-1], pp[1:], np.array([st.hw(c_) for c_ in st.cum[:-1]])))
RSEG = np.array([(a_[0], a_[1], b_[0], b_[1]) for a_, b_ in zip(DATA.ROUTE[:-1], DATA.ROUTE[1:])])


def street_sd(xy):
    xy = np.asarray(xy)
    best = np.full(len(xy), 99.0)
    for sid, a_, b_, hw in SEG:
        ab = b_ - a_
        L2 = np.maximum((ab ** 2).sum(1), 1e-12)
        t = np.clip(((xy[:, None, :] - a_[None]) * ab[None]).sum(2) / L2[None], 0, 1)
        best = np.minimum(best, (np.linalg.norm(xy[:, None, :] - (a_[None] + t[..., None] * ab[None]), axis=2) - hw[None]).min(1))
    return best


def route_d(xy):
    xy = np.asarray(xy)
    a_, b_ = RSEG[None, :, :2], RSEG[None, :, 2:]
    ab = b_ - a_
    t = np.clip(((xy[:, None, :] - a_) * ab).sum(2) / np.maximum((ab ** 2).sum(2), 1e-12), 0, 1)
    return np.linalg.norm(xy[:, None, :] - (a_ + t[..., None] * ab), axis=2).min()


def box_tree(q, z0, z1):
    V = [Vector((x, y, z0)) for x, y in q] + [Vector((x, y, z1)) for x, y in q]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return BVHTree.FromPolygons(V, F)


E = DATA.EDGE
HOSTS = [("CL08", u) for u in DCL.UNITS] + [("5A", u) for u in D5A.UNITS] + [("5B", u) for u in D5B.UNITS] + [("5C", u) for u in DATA.UNITS]
accepted = []                                                     # (quad, z0, z1, tree) of kept panels (no panel touches another)
edge_stats = dict(candidates=0, kept=0, dropped=dict(short=0, high=0, street=0, route=0, ground=0, overlap=0, panel=0))
for batch, u in HOSTS:
    uid = u["id"]
    ffl = u["plan_ffl"]
    Wd = u["W"]
    party = u.get("party", ())
    a0 = 0.03 if "left" in party else -0.02
    a1 = Wd - 0.03 if "right" in party else Wd + 0.02
    if uid == "E01":                                              # chamfered corner (D-1a): curb only along the front stub
        a1 = D5B.CHAMFER["Bp"][0] - 0.05
    skips = []
    for uu, k in u["floors"][0]["ops"].get("front", []):
        if OPEN[k]["kind"] == "door":
            skips.append((uu - 0.1 - E["door_clear"], uu + OPEN[k]["w"] + 0.1 + E["door_clear"]))
    segs, x = [], a0
    for s_a, s_b in sorted(skips):
        if s_a > x:
            segs.append((x, min(s_a, a1)))
        x = max(x, s_b)
    if x < a1:
        segs.append((x, a1))
    y1 = -0.02 - E["gap"]
    y0 = y1 - E["width"]
    mb = MB()
    rows = []
    for sa, sb in segs:
        if sb - sa < E["min_panel"]:
            edge_stats["dropped"]["short"] += 1
            continue
        n = max(1, int(math.ceil((sb - sa) / E["panel"] - 1e-9)))
        for i in range(n):
            xa, xb = sa + (sb - sa) * i / n, sa + (sb - sa) * (i + 1) / n
            edge_stats["candidates"] += 1
            q = [to_world(u, xa, y0), to_world(u, xb, y0), to_world(u, xb, y1), to_world(u, xa, y1)]
            gs = [ter_z(*to_world(u, xa + (xb - xa) * kx / 2, yy)) for kx in range(3) for yy in (y0, y1)]
            if any(g is None for g in gs):
                edge_stats["dropped"]["ground"] += 1
                continue
            top, bot = max(gs) + E["rise"], min(gs) - E["below"]
            why = None
            if top > ffl - E["top_below_ffl"]:
                why = "high"
            elif street_sd([to_world(u, xa + (xb - xa) * kx / 4, yy) for kx in range(5) for yy in (y0, y1)]).min() < E["street_clear"]:
                why = "street"
            elif route_d([to_world(u, xa + (xb - xa) * kx / 4, yy) for kx in range(5) for yy in (y0, y1)]) < E["route_clear"]:
                why = "route"
            else:
                c_ = np.array([(sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)])
                sh = 0.003
                qs = [to_world(u, xa + sh, y0 + sh), to_world(u, xb - sh, y0 + sh), to_world(u, xb - sh, y1 - sh), to_world(u, xa + sh, y1 - sh)]
                t = box_tree(qs, bot, top - sh)
                lo, hi = np.array([min(p[0] for p in q), min(p[1] for p in q), bot]), np.array([max(p[0] for p in q), max(p[1] for p in q), top])
                for name, slo, shi, st_ in SOLIDS:
                    if np.all(shi >= lo - 0.01) and np.all(slo <= hi + 0.01) and t.overlap(st_):
                        why = "overlap"
                        break
                if not why:
                    for aq, az0, az1, atree in accepted:
                        if abs(aq[0][0] - c_[0][0]) < 3 and abs(aq[0][1] - c_[0][1]) < 3 and t.overlap(atree):
                            why = "panel"
                            break
                if not why:                                       # panel fully inside a solid (no triangle crossing): vertical ray test
                    mid = Vector((float(c_[0][0]), float(c_[0][1]), top - 0.01))
                    for name, slo, shi, st_ in SOLIDS:
                        if np.all(shi[:2] >= lo[:2]) and np.all(slo[:2] <= hi[:2]) and slo[2] <= top <= shi[2]:
                            hup = st_.ray_cast(mid, Vector((0, 0, 1)), 50.0)
                            if hup[0] is not None and hup[1].z > 0:   # hit a face pointing up from inside -> mid lies inside that solid
                                why = "overlap"
                                break
            if why:
                edge_stats["dropped"][why] += 1
                continue
            accepted.append((q, bot, top, box_tree(q, bot, top)))
            mb.hexa([(x_, y_, bot) for x_, y_ in q], [(x_, y_, top) for x_, y_ in q], E["mat"])
            rows.append(dict(x=[round(xa, 3), round(xb, 3)], top=round(top, 3), bot=round(bot, 3), exposed_max=round(top - min(gs), 3)))
            edge_stats["kept"] += 1
    LOG["street_edge"][uid] = dict(batch=batch, segments=[[round(a_, 3), round(b_, 3)] for a_, b_ in segs], panels=rows)
    if rows:
        c = comps()
        c["Structure"] = mb
        emit(f"Edge_{uid}", c, (0.0, 0.0, 0.0), 0.0, "street_edge")
LOG["street_edge_stats"] = edge_stats
LOG["street_edge_rule"] = E
print("EDGE", json.dumps(edge_stats), flush=True)

# ------------------------------------------------------------------ coplanar z-fight resolver (5C meshes only; R6 context never edited)
bpy.context.view_layer.update()
new = [o for o in bpy.data.objects if (o.name.startswith(DATA.PREFIX) or o.name in F02_MESHES) and o.type == "MESH"]


def _bounds(o):
    pts_ = [o.matrix_world @ v.co for v in o.data.vertices]
    return [min(p[i] for p in pts_) for i in range(3)], [max(p[i] for p in pts_) for i in range(3)]


gb = [_bounds(o) for o in new]
ctx = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith(DATA.PREFIX) or o.name in F02_MESHES or o.name.startswith(("FX_", "FIG_")) or not o.data.vertices:
        continue
    a, b = _bounds(o)
    if any(all(b[i] >= lo[i] - 0.5 and a[i] <= hi[i] + 0.5 for i in range(3)) for lo, hi in gb):
        ctx.append(o)
_ctx_names = {o.name for o in ctx}
_ctx_cache = {}
_tris_orig = ZF._tris


def _tris_cached(ob):
    if ob.name not in _ctx_names:
        return _tris_orig(ob)
    if ob.name not in _ctx_cache:
        _ctx_cache[ob.name] = [t for t in _tris_orig(ob)
                               if any(all(max(p[i] for p in t[2]) >= lo[i] - 0.5 and min(p[i] for p in t[2]) <= hi[i] + 0.5 for i in range(3))
                                      for lo, hi in gb)]
    return _ctx_cache[ob.name]


ZF._tris = _tris_cached
print("ZFIX_START new", len(new), "context", len(ctx), flush=True)
LOG["zfix"] = dict(step_m=ZF.STEP, context=sorted(o.name for o in ctx), iterations=ZF.resolve(new, ctx))
ZF._tris = _tris_orig
print("ZFIX_DONE", LOG["zfix"]["iterations"], flush=True)

# ------------------------------------------------------------------ integrity + save
bpy.context.view_layer.update()
after = {n: (obj_sig(bpy.data.objects[n]), curve_sig(bpy.data.objects[n])) for n in before}
changed = sorted(n for n in before if before[n] != after[n])
assert DATA.CABLE in changed and set(changed) <= {DATA.CABLE, *f02_names}, f"R6 objects changed: {changed[:10]}"
LOG["f02_rebuild"]["changed_vs_r6"] = [n for n in changed if n in f02_names]   # rebuilt meshes identical to R6 are listed as unchanged
new_mats = sorted({m.name for m in bpy.data.materials} - mats_before)
assert not new_mats, f"materials created: {new_mats}"
LOG["r6_objects_unchanged"] = len(before) - len(changed)
LOG["r6_objects_changed"] = changed
LOG["r6_mesh_objects"] = sum(1 for n in before if bpy.data.objects[n].type == "MESH")
LOG["materials_used"] = sorted(Lib.used)
LOG["new_objects"] = len(LOG["objects"])
SL.check(REPO)
bpy.ops.wm.save_as_mainfile(filepath=str(A["out"]), compress=True)
LOG["out"] = dict(file=A["out"].name, bytes=A["out"].stat().st_size, md5=hashlib.md5(A["out"].read_bytes()).hexdigest())
A["log"].parent.mkdir(parents=True, exist_ok=True)
A["log"].write_text(json.dumps(LOG, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else str(o)), encoding="utf-8")
print("R7_SOURCE_DONE", json.dumps(LOG["out"]), "objects", LOG["new_objects"])
