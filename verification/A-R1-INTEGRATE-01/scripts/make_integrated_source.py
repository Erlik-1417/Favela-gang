"""A-R1-INTEGRATE-01: build the combined Composition V2 source (Blender 5.3, background).

1. Opens the HF candidate and the approved source read-only and records BLD_Residential_001_Concrete_Gray: world matrix, topology
   (polygon vertex lists, material indices, smooth flags), UV loops and vertex coordinates. The HF delta is the set of vertices whose
   coordinates differ from the approved source (must be exactly the 30 reviewed vertices).
2. Opens the C1 candidate (md5 3134f408...) and saves it unchanged as the new versioned file under blend/active/ (paths remapped).
3. Re-opens the new file, asserts that its Concrete_Gray equals the approved one (C1 never touched it) and that topology, UVs and
   matrix equal the HF mesh, then writes the HF coordinates onto exactly those 30 vertices. BLD_M1_Mercadinho_Shell stays as in C1.
4. Saves and writes a log. None of the three input files is saved (md5 re-checked).

    blender --background --factory-startup --python-exit-code 1 --python make_integrated_source.py -- \
        --approved <approved.blend> --c1 <c1.blend> --hf <hf.blend> --out <active.blend> --log <json>
"""
import hashlib, json, sys
from pathlib import Path
import bpy

MD5 = {"approved": "dbbc540cbca4bdfcd4ea0281bcef0492", "c1": "3134f408831eb862237c3a2f13b51865", "hf": "353451ed03ba73a2a0d8f341caf17df8"}
OBJ = "BLD_Residential_001_Concrete_Gray"
argv = sys.argv[sys.argv.index("--") + 1:]
P = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("approved", "c1", "hf", "out", "log")}
md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest()
h = lambda o: hashlib.md5(repr(o).encode()).hexdigest()
for k in ("approved", "c1", "hf"):
    assert md5(P[k]) == MD5[k], f"{k} checksum mismatch"
assert not P["out"].exists(), f"refusing to overwrite {P['out']}"
log = {"task": "A-R1-INTEGRATE-01", "inputs": {k: {"file": P[k].name, "md5": MD5[k]} for k in MD5}, "out": P["out"].name, "object": OBJ}


def grab():
    o = bpy.data.objects[OBJ]; me = o.data
    assert o.data.users == 1 and not o.modifiers
    return {"matrix": [list(r) for r in o.matrix_world],
            "topology": h([(tuple(p.vertices), p.material_index, p.use_smooth) for p in me.polygons]),
            "loops": h([l.vertex_index for l in me.loops]),
            "uv": h([[tuple(l.uv) for l in u.data] for u in me.uv_layers]),
            "slots": [s.material.name if s.material else None for s in o.material_slots],
            "co": [tuple(v.co) for v in me.vertices]}


bpy.ops.wm.open_mainfile(filepath=str(P["hf"])); HF = grab()
bpy.ops.wm.open_mainfile(filepath=str(P["approved"])); AP = grab()
for k in ("matrix", "topology", "loops", "uv", "slots"):
    assert HF[k] == AP[k], f"HF vs approved {k} mismatch"
assert len(HF["co"]) == len(AP["co"])
delta = [i for i in range(len(AP["co"])) if HF["co"][i] != AP["co"][i]]
assert len(delta) == 30, f"expected 30 HF vertices, found {len(delta)}"
log["hf_delta_vertices"] = delta

bpy.ops.wm.open_mainfile(filepath=str(P["c1"]))
P["out"].parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(P["out"]), copy=False, relative_remap=True)
log["copy_md5_pre_edit"] = md5(P["out"])

bpy.ops.wm.open_mainfile(filepath=str(P["out"]))
CU = grab()
for k in ("matrix", "topology", "loops", "uv", "slots"):
    assert CU[k] == HF[k], f"C1 copy vs HF {k} mismatch"
assert CU["co"] == AP["co"], "Concrete_Gray in the C1 copy differs from the approved source"
me = bpy.data.objects[OBJ].data
moved = []
for i in delta:
    before = tuple(me.vertices[i].co)
    me.vertices[i].co = HF["co"][i]
    moved.append({"vertex": i, "before": [round(c, 6) for c in before], "after": [round(c, 6) for c in me.vertices[i].co]})
me.update()
after = [tuple(v.co) for v in me.vertices]
assert after == HF["co"], "transferred coordinates are not bit-identical to HF"
log["moved_vertices"] = moved
log["concrete_gray_bit_identical_to_hf"] = True

bpy.ops.wm.save_mainfile(filepath=str(P["out"]))
log["out_md5"] = md5(P["out"])
for k in ("approved", "c1", "hf"):
    log.setdefault("inputs_md5_after", {})[k] = md5(P[k]); assert log["inputs_md5_after"][k] == MD5[k]
imgs = [(i.name, i.filepath, Path(bpy.path.abspath(i.filepath)).is_file()) for i in bpy.data.images if i.source == "FILE"]
log["images"] = {"count": len(imgs), "unresolved": [i for i in imgs if not i[2]], "sample": imgs[:3]}
P["log"].parent.mkdir(parents=True, exist_ok=True)
P["log"].write_text(json.dumps(log, indent=1), encoding="utf-8")
print("INT_SOURCE_DONE", json.dumps({"moved": len(moved), "out_md5": log["out_md5"], "unresolved_images": len(log["images"]["unresolved"])}))
