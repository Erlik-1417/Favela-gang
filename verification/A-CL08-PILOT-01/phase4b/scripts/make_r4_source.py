"""A-CL08-PILOT-01B: derive IntegratedR4 CL08 from IntegratedR3 MktV2 (Blender 5.3, background). Adds the CL08 pilot (D01-D04, R2 annexes,
approved wedge closures a+b+c) into the new collection NEW_CL08; every R3 object stays untouched (signature check before saving).

    blender -b --factory-startup --python-exit-code 1 --python make_r4_source.py -- \
        --r3 blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend \
        --out blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend --log verification/A-CL08-PILOT-01/phase4b/data/r4_source_log.json

Geometry: src/favela_res (families.d_row / d_sheet + unit.build_unit with the 1.1 opt-in keys, annex.py, zfix.py), data set
src/favela_res/data/cl08_pilot.py. Materials: the existing NEW_* V2 materials of R3 are reused by name (none created).
Never overwrites an existing output.
"""
import hashlib, json, math, sys
from pathlib import Path
import bpy

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402
L = SL.install(REPO)
from favela_res.unit import build_unit  # noqa: E402
from favela_res.site import to_world, unit_ffl, obj_sig  # noqa: E402
from favela_res.core import COMP, H  # noqa: E402
from favela_res import annex as AX  # noqa: E402
from favela_res import zfix as ZF  # noqa: E402
from favela_res.data import cl08_pilot as DATA  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("r3", "out", "log")}
R3_MD5 = "b452ed20fb2cf9a81355ce87c17cd3a2"
assert hashlib.md5(A["r3"].read_bytes()).hexdigest() == R3_MD5, "R3 source checksum changed"
assert A["out"].name == "favela_neighborhood_composition_v2_integrated_r4_cl08.blend" and A["out"].parent.name == "active"
assert not A["out"].exists(), f"refusing to overwrite {A['out']}"
bpy.ops.wm.open_mainfile(filepath=str(A["r3"]))
before = {o.name: obj_sig(o) for o in bpy.data.objects}
mats_before = {m.name for m in bpy.data.materials}
assert not any(n.startswith(DATA.PREFIX) for n in before)


class Lib(dict):
    """kit material name -> the existing R3 NEW_<name> material (never creates one)"""
    used = set()

    def __missing__(self, k):
        m = bpy.data.materials["NEW_" + k]       # KeyError = the kit asked for a material R3 does not have
        self.used.add(m.name)
        return m


lib = Lib()
sc = bpy.context.scene
coll = bpy.data.collections.new(DATA.COLLECTION)
sc.collection.children.link(coll)
LOG = {"task": "A-CL08-PILOT-01B", "source": {"file": A["r3"].name, "md5": R3_MD5}, "units": {}, "annexes": {}, "wedges": {}, "objects": []}


def emit(oid, c, origin, theta):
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
    return names


# ------------------------------------------------------------------ 4 houses
for u in DATA.UNITS:
    ffl = u["plan_ffl"]
    rule = unit_ffl(u)
    assert abs(rule - ffl) < 0.005, (u["id"], rule, ffl)
    gz = lambda x, y, u=u, ffl=ffl: L.ground_z(*to_world(u, x, y)) - ffl  # noqa: E731
    c, info = build_unit(u, gz)
    sc_ = u.get("starter_columns")
    if sc_:
        AX.starter_columns(c, sc_["pts"], sc_["level"] * H)
    names = emit(u["id"], c, (u["origin"][0], u["origin"][1], ffl), u["theta"])
    LOG["units"][u["id"]] = dict(family=u["family"], ffl_plan=ffl, ffl_rule_r3=rule, storeys=len(u["floors"]), party=list(u["party"]),
                                 floor_rects=info["rects"], door_steps=info["door_steps"], openings=len(info["openings"]),
                                 recess=u.get("entrance_recess"), objects=names, gmin_local=info["gmin_local"])

# ------------------------------------------------------------------ R2 annexes
for an in DATA.ANNEXES:
    c, place, info = AX.build_annex(an, L.ground_z)
    names = emit(an["id"], c, place["origin"], place["theta"])
    LOG["annexes"][an["id"]] = dict(host=an["host"], kind=an["kind"], floor_z=an["floor_z"], host_ffl=DATA.U[an["host"]]["plan_ffl"],
                                    internal_risers=an["internal_risers"], drain=an["drain"], length=round(info["length"], 3),
                                    depth=round(info["depth"], 3), ground=info["ground"], objects=names)

# ------------------------------------------------------------------ (a) lean-to with D04's tank tower
lt = dict(DATA.LEAN_TO)
g0, g1 = AX.ground_min_max(L.ground_z, lt["poly"])
lt["floor_z"] = round(g1 + 0.12, 3)
for h in ("D02", "D04"):
    assert abs(lt["floor_z"] - DATA.U[h]["plan_ffl"]) > 0.005
mouth = AX.mul(AX.add(lt["poly"][0], lt["poly"][1]), 0.5)
tip = DATA.C
lt["tower"] = dict(xy=AX.add(tip, AX.mul(AX.norm(AX.sub(mouth, tip)), 2.5)), height=3.0)
_fr = AX.Frame(lt["poly"][0], AX.sub(lt["poly"][1], lt["poly"][0]), 0.0)
if sum(_fr.loc(q)[1] for q in lt["poly"][2:]) < 0:
    _fr = AX.Frame(lt["poly"][1], AX.sub(lt["poly"][0], lt["poly"][1]), 0.0)
_tx, _ty = _fr.loc(lt["tower"]["xy"])
for dx in (-0.6, 0.6):        # tank deck corners (lean-to frame) inside the room, >= 0.15 m from the front wall line
    for dy in (-0.6, 0.6):
        q = _fr.world(_tx + dx, _ty + dy)
        assert AX._pip(q, lt["poly"]) and _ty + dy > 0.15 and _ty - 0.6 > 0.15, ("tank deck outside the lean-to", q)
c, place, info = AX.build_lean_to(lt, L.ground_z)
LOG["wedges"]["a_lean_to"] = dict(poly=[[round(v, 3) for v in q] for q in lt["poly"]], floor_z=lt["floor_z"], ground=info["ground"], wall_ext=info["wall_ext"],
                                  tower=dict(xy=[round(v, 3) for v in lt["tower"]["xy"]], height=3.0), objects=emit(lt["id"], c, place["origin"], place["theta"]))
# ------------------------------------------------------------------ (b) quintal wall + gate
qw = DATA.QUINTAL_WALL
c, place, info = AX.build_boundary_wall(qw, L.ground_z)
LOG["wedges"]["b_quintal_wall"] = dict(a=[round(v, 3) for v in qw["a"]], b=[round(v, 3) for v in qw["b"]], length=round(info["length"], 3),
                                       gate=qw["gate"], height=qw["height"], objects=emit(qw["id"], c, place["origin"], place["theta"]))
# ------------------------------------------------------------------ (c) sliver infill
inf = DATA.INFILL
c, place, info = AX.build_infill(inf, L.ground_z)
LOG["wedges"]["c_infill"] = dict(poly=[[round(v, 3) for v in q] for q in inf["poly"]], top_z=inf["top_z"], ground=info["ground"],
                                 objects=emit(inf["id"], c, place["origin"], place["theta"]))
LOG["internal_risers_note"] = DATA.INTERNAL_RISERS_NOTE

# ------------------------------------------------------------------ coplanar z-fight resolver (CL08 meshes only; R3 context never edited)
bpy.context.view_layer.update()
_cl = [o for o in bpy.data.objects if o.name.startswith(DATA.PREFIX) and o.type == "MESH"]
_ctx = [bpy.data.objects[n] for n in ("TERRAIN_District_Zones", "STAIR_District_Platforms", "WALL_District_Retaining_Rails")]
LOG["zfix"] = dict(step_m=ZF.STEP, iterations=ZF.resolve(_cl, _ctx))

# ------------------------------------------------------------------ integrity + save
bpy.context.view_layer.update()
after = {n: obj_sig(bpy.data.objects[n]) for n in before}
changed = sorted(n for n in before if before[n] != after[n])
assert not changed, f"R3 objects changed: {changed[:10]}"
new_mats = sorted({m.name for m in bpy.data.materials} - mats_before)
assert not new_mats, f"materials created: {new_mats}"
LOG["r3_objects_unchanged"] = len(before)
LOG["materials_used"] = sorted(Lib.used)
LOG["new_objects"] = len(LOG["objects"])
SL.check(REPO)
bpy.ops.wm.save_as_mainfile(filepath=str(A["out"]), compress=True)
LOG["out"] = dict(file=A["out"].name, bytes=A["out"].stat().st_size, md5=hashlib.md5(A["out"].read_bytes()).hexdigest())
A["log"].parent.mkdir(parents=True, exist_ok=True)
A["log"].write_text(json.dumps(LOG, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else str(o)), encoding="utf-8")
print("R4_SOURCE_DONE", json.dumps(LOG["out"]), "objects", LOG["new_objects"])
