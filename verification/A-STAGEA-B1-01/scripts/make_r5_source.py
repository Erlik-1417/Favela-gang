"""A-STAGEA-B1-01: derive IntegratedR5 StageA-5A from IntegratedR4 CL08 (Blender 5.3, background). Adds Batch 5A (CL01 B01-B02 + B02 side
annex, CL03 B03-B04 + B03/S2 gated drainage gap, CL10 D05-D06 + D05/CL08 infill + quintal wall/gate) into the new collection NEW_STAGEA_5A;
every R4 object stays untouched (signature check before saving). Pattern: verification/A-CL08-PILOT-01/phase4b/scripts/make_r4_source.py.

    blender -b --factory-startup --python-exit-code 1 --python make_r5_source.py -- \
        --r4 blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend \
        --out blend/active/favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend --log verification/A-STAGEA-B1-01/data/r5_source_log.json

Geometry: src/favela_res (families + unit.build_unit with the 1.1 opt-in keys and the new rear_drain key, annex.py, zfix.py), data set
src/favela_res/data/stagea_5a.py. Materials: the existing NEW_* materials of R4 are reused by name (none created). Never overwrites an output.
"""
import hashlib, json, math, sys
from pathlib import Path
import bpy

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402
L = SL.install(REPO)
from favela_res.unit import build_unit  # noqa: E402
from favela_res.site import to_world, unit_ffl, obj_sig  # noqa: E402
from favela_res.core import COMP, H  # noqa: E402
from favela_res import annex as AX  # noqa: E402
from favela_res import zfix as ZF  # noqa: E402
from favela_res.data import stagea_5a as DATA  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("r4", "out", "log")}
R4_MD5 = "c916c48ba289f34cda3e5239be49b1bb"
AVOID = {"NEW_Concrete_Old", "NEW_Paving", "NEW_Fibrocement", "NEW_Cable", "NEW_Sign_Text"}
assert hashlib.md5(A["r4"].read_bytes()).hexdigest() == R4_MD5, "R4 source checksum changed"
assert A["out"].name == "favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend" and A["out"].parent.name == "active"
assert not A["out"].exists(), f"refusing to overwrite {A['out']}"
bpy.ops.wm.open_mainfile(filepath=str(A["r4"]))
before = {o.name: obj_sig(o) for o in bpy.data.objects}
mats_before = {m.name for m in bpy.data.materials}
assert not any(n.startswith(DATA.PREFIX) for n in before)


class Lib(dict):
    """kit material name -> the existing R4 NEW_<name> material (never creates one)"""
    used = set()

    def __missing__(self, k):
        m = bpy.data.materials["NEW_" + k]       # KeyError = the kit asked for a material R4 does not have
        assert m.name not in AVOID, ("avoided material requested", m.name)
        self.used.add(m.name)
        return m


lib = Lib()
sc = bpy.context.scene
coll = bpy.data.collections.new(DATA.COLLECTION)
sc.collection.children.link(coll)
LOG = {"task": "A-STAGEA-B1-01", "source": {"file": A["r4"].name, "md5": R4_MD5}, "units": {}, "annexes": {}, "closures": {}, "objects": [],
       "groups": {}}


def emit(oid, c, origin, theta, kind):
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
    LOG["groups"][oid] = dict(kind=kind, objects=names)
    return names


# ------------------------------------------------------------------ 6 houses
for u in DATA.UNITS:
    ffl = u["plan_ffl"]
    rule = unit_ffl(u)
    assert abs(rule - ffl) < 0.005, (u["id"], rule, ffl)
    gz = lambda x, y, u=u, ffl=ffl: L.ground_z(*to_world(u, x, y)) - ffl  # noqa: E731
    c, info = build_unit(u, gz)
    sb = u.get("stepped_base")
    sb_log = None
    if sb:                                   # B04: a lower plinth course (outset 0.08) on the back / right where the plinth shows 0.68 m
        Wd, Dd = u["W"], u["D"]
        gmin = min(gz(x * Wd / 6, y * Dd / 6) for x in range(7) for y in range(7))
        gback = min(gz(Wd * i / 10, Dd + 0.06) for i in range(11))
        top = gback + sb["rise"]
        o = sb["outset"]
        x0 = 0.03 if "left" in u["party"] else -0.02 - o
        c["Structure"].box(x0, Dd + 0.02, gmin - 0.30, Wd + 0.02 + o, Dd + 0.02 + o, top, "Plinth")
        c["Structure"].box(Wd + 0.02, 2.0, gmin - 0.30, Wd + 0.02 + o, Dd + 0.02, top, "Plinth")
        sb_log = dict(top_local=round(top, 3), top_world=round(top + ffl, 3), ground_back_local=round(gback, 3))
    names = emit(u["id"], c, (u["origin"][0], u["origin"][1], ffl), u["theta"], "unit")
    LOG["units"][u["id"]] = dict(family=u["family"], ffl_plan=ffl, ffl_rule_r4=rule, storeys=len(u["floors"]), party=list(u["party"]),
                                 floor_rects=info["rects"], door_steps=info["door_steps"], openings=len(info["openings"]),
                                 rear_drain=info.get("rear_drain"), stepped_base=sb_log, objects=names, gmin_local=info["gmin_local"],
                                 front_ops=u["floors"][0]["ops"].get("front"), left_ops=u["floors"][0]["ops"].get("left"))

# ------------------------------------------------------------------ R2 annex (B02 side-right)
for an in DATA.ANNEXES:
    c, place, info = AX.build_annex(an, L.ground_z)
    names = emit(an["id"], c, place["origin"], place["theta"], "annex")
    LOG["annexes"][an["id"]] = dict(host=an["host"], kind=an["kind"], floor_z=an["floor_z"], host_ffl=DATA.U[an["host"]]["plan_ffl"],
                                    internal_risers=an["internal_risers"], door_end=an["door_end"], ops=an["ops"],
                                    length=round(info["length"], 3), depth=round(info["depth"], 3), ground=info["ground"], objects=names)
LOG["internal_risers_note"] = DATA.INTERNAL_RISERS_NOTE

# ------------------------------------------------------------------ CL03: B03 / S2 gated drainage gap
gw = DATA.B03_GAP_GATE
c, place, info = AX.build_boundary_wall(gw, L.ground_z)
LOG["closures"]["b03_s2_gate"] = dict(a=[round(v, 3) for v in gw["a"]], b=[round(v, 3) for v in gw["b"]], length=round(info["length"], 3),
                                      gate=gw["gate"], height=gw["height"], objects=emit(gw["id"], c, place["origin"], place["theta"], "closure"))
bw = dict(DATA.B03_GAP_BACK)
g0, g1 = AX.ground_min_max(L.ground_z, bw["poly"], step=0.1)
bw["top_z"] = round(g1 + bw["top_above_ground"], 3)
c, place, info = AX.build_infill(bw, L.ground_z)
LOG["closures"]["b03_s2_rear_wall"] = dict(poly=[[round(v, 3) for v in q] for q in bw["poly"]], top_z=bw["top_z"], ground=info["ground"],
                                           objects=emit(bw["id"], c, place["origin"], place["theta"], "closure"))

# ------------------------------------------------------------------ CL10: D05 / CL08 infill + quintal wall & gate
inf = DATA.INFILL
c, place, info = AX.build_infill(inf, L.ground_z)
LOG["closures"]["d05_infill"] = dict(poly=[[round(v, 3) for v in q] for q in inf["poly"]], top_z=inf["top_z"], ground=info["ground"],
                                     local_d05=[[round(v, 3) for v in DATA.LOC("D05", q)] for q in inf["poly"]], note=DATA.INFILL_NOTE,
                                     objects=emit(inf["id"], c, place["origin"], place["theta"], "closure"))
qw = DATA.QUINTAL_WALL
c, place, info = AX.build_boundary_wall(qw, L.ground_z)
LOG["closures"]["d05_quintal_wall"] = dict(a=[round(v, 3) for v in qw["a"]], b=[round(v, 3) for v in qw["b"]], length=round(info["length"], 3),
                                           gate=qw["gate"], height=qw["height"], note=DATA.YARD_NOTE,
                                           objects=emit(qw["id"], c, place["origin"], place["theta"], "closure"))

# ------------------------------------------------------------------ coplanar z-fight resolver (5A meshes only; R4 context never edited)
bpy.context.view_layer.update()
new = [o for o in bpy.data.objects if o.name.startswith(DATA.PREFIX) and o.type == "MESH"]


def _bounds(o):
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


gb = [_bounds(o) for o in new]                  # per 5A object bounds (+0.5 m): the 5A clusters lie up to 60 m apart
ctx = []
for o in bpy.data.objects:                 # R4 meshes whose bounds meet any 5A object's bounds (+0.5 m): coplanar context (read-only)
    if o.type != "MESH" or o.name.startswith(DATA.PREFIX) or o.name.startswith(("FX_", "FIG_")) or not o.data.vertices:
        continue
    a, b = _bounds(o)
    if any(all(b[i] >= lo[i] - 0.5 and a[i] <= hi[i] + 0.5 for i in range(3)) for lo, hi in gb):
        ctx.append(o)
_ctx_names = {o.name for o in ctx}
_ctx_cache = {}
_tris_orig = ZF._tris


def _tris_cached(ob):
    """R4 context is read-only: triangulate it once and keep only triangles meeting a 5A object's bounds (+0.5 m); 5A meshes as before."""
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
after = {n: obj_sig(bpy.data.objects[n]) for n in before}
changed = sorted(n for n in before if before[n] != after[n])
assert not changed, f"R4 objects changed: {changed[:10]}"
new_mats = sorted({m.name for m in bpy.data.materials} - mats_before)
assert not new_mats, f"materials created: {new_mats}"
LOG["r4_objects_unchanged"] = len(before)
LOG["r4_mesh_objects"] = sum(1 for n in before if bpy.data.objects[n].type == "MESH")
LOG["materials_used"] = sorted(Lib.used)
LOG["new_objects"] = len(LOG["objects"])
SL.check(REPO)
bpy.ops.wm.save_as_mainfile(filepath=str(A["out"]), compress=True)
LOG["out"] = dict(file=A["out"].name, bytes=A["out"].stat().st_size, md5=hashlib.md5(A["out"].read_bytes()).hexdigest())
A["log"].parent.mkdir(parents=True, exist_ok=True)
A["log"].write_text(json.dumps(LOG, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else str(o)), encoding="utf-8")
print("R5_SOURCE_DONE", json.dumps(LOG["out"]), "objects", LOG["new_objects"])
