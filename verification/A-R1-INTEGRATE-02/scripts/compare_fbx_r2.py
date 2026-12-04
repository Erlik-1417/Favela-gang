"""A-R1-INTEGRATE-02: FBX-stage locality check IntegratedR2 vs IntegratedR1 (adapted from A-R1-INTEGRATE-01/scripts/compare_fbx_integrated.py),
plus the JSON pair comparison. Pass: only Concrete_Gray (36 vertices: +-5 mm X/Y inside the NW/NE column boxes) and Brick_Red (72 vertices:
Y -0.220 inside the six corner islands) differ; topology/UV/slots unchanged; Mercadinho and every other mesh identical; JSON identical to R1
apart from version and the added rear_facade_fix block.
    blender -b --factory-startup --python-exit-code 1 --python compare_fbx_r2.py -- --r1 <fbx> --r2 <fbx> --j1 <json> --j2 <json> --out <json>
"""
import hashlib, json, sys
from pathlib import Path
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
P = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("r1", "r2", "j1", "j2", "out")}
COL, BRK = "BLD_Residential_001_Concrete_Gray", "BLD_Residential_001_Brick_Red"
CBOX = (((22.59, 24.77, 5.49), (22.83, 25.01, 8.31)), ((29.77, 24.77, 5.49), (30.01, 25.01, 8.31)))
BBOX = (((22.59, 17.59, 2.39), (22.83, 25.01, 5.31)), ((29.77, 17.59, 2.39), (30.01, 25.01, 5.31)))
inb = lambda c, b: all(b[0][k] <= c[k] <= b[1][k] for k in range(3))


def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(p))
    r = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        me, mw = o.data, o.matrix_world
        r[o.name] = {"v": [tuple(round(c, 5) for c in (mw @ v.co)) for v in me.vertices],
                     "p": hashlib.md5(repr([(tuple(q.vertices), q.material_index) for q in me.polygons]).encode()).hexdigest(),
                     "uv": hashlib.md5(repr([[tuple(round(c, 5) for c in l.uv) for l in u.data] for u in me.uv_layers]).encode()).hexdigest(),
                     "n": [tuple(round(c, 4) for c in q.normal) for q in me.polygons],
                     "slots": [s.material.name if s.material else None for s in o.material_slots]}
    return r


A, B = load(P["r1"]), load(P["r2"])
diff = {}
for n in sorted(set(A) | set(B)):
    a, b = A.get(n), B.get(n)
    if a is None or b is None: diff[n] = {"missing": True}; continue
    fl = [k for k in ("p", "uv", "slots", "n") if a[k] != b[k]] + (["vertex_count"] if len(a["v"]) != len(b["v"]) else [])
    vd = [{"i": i, "a": a["v"][i], "b": b["v"][i]} for i in range(min(len(a["v"]), len(b["v"]))) if a["v"][i] != b["v"][i]]
    if fl or vd: diff[n] = {"fields": fl, "vertices_changed": vd}


def col_ok(v):
    d = [round(v["b"][k] - v["a"][k], 5) for k in range(3)]
    return any(inb(v["a"], bx) for bx in CBOX) and d[2] == 0 and all(abs(abs(x) - 0.005) < 2e-5 or x == 0 for x in d[:2]) and any(d[:2])


def brk_ok(v):
    d = [round(v["b"][k] - v["a"][k], 5) for k in range(3)]
    return any(inb(v["a"], bx) for bx in BBOX) and d[0] == 0 and d[2] == 0 and abs(d[1] + 0.22) < 2e-5 and v["a"][1] > 24.99


cv, bv = diff.get(COL, {}).get("vertices_changed", []), diff.get(BRK, {}).get("vertices_changed", [])
j1, j2 = json.loads(P["j1"].read_text(encoding="utf-8")), json.loads(P["j2"].read_text(encoding="utf-8"))
jkeys = sorted(k for k in set(j1) | set(j2) if j1.get(k) != j2.get(k))
res = {"r1_fbx": P["r1"].name, "r2_fbx": P["r2"].name, "mesh_objects": [len(A), len(B)], "changed_objects": sorted(diff),
       "fields_changed": {n: d.get("fields") for n, d in diff.items()},
       "concrete_gray": {"changed": len(cv), "invalid": [v for v in cv if not col_ok(v)]},
       "brick_red": {"changed": len(bv), "invalid": [v for v in bv if not brk_ok(v)]},
       "json_top_level_keys_changed": jkeys, "json_preserved_blocks_equal": all(j1[k] == j2[k] for k in ("c1_fix", "hf_fix", "integration")),
       "json_objects_equal": j1.get("objects") == j2.get("objects"), "json_materials_equal": j1.get("materials") == j2.get("materials")}
res["json_provenance"] = {k: [j1.get(k), j2.get(k)] for k in ("fbx", "source_blend", "source_md5")}
res["json_provenance"]["ok"] = (str(j2.get("fbx", "")).endswith("Favela_CompositionV2_IntegratedR2.fbx") and "integrated_r2" in str(j2.get("source_blend")) and j2.get("source_md5") == "ff6f234f62e29eb3bd38784a65a9919e")
res["pass"] = (res["changed_objects"] == sorted([COL, BRK]) and not any(res["fields_changed"].values()) and len(cv) == 36 and len(bv) == 72
               and not res["concrete_gray"]["invalid"] and not res["brick_red"]["invalid"] and sorted(jkeys) == ["fbx", "rear_facade_fix", "source_blend", "source_md5", "version"] and res["json_provenance"]["ok"]
               and res["json_preserved_blocks_equal"] and j2["version"] == "composition_v2_integrated_r2")
res["concrete_gray"]["sample"] = cv[:3]; res["brick_red"]["sample"] = bv[:3]
P["out"].write_text(json.dumps(res, indent=1), encoding="utf-8")
print("FBX_R2_COMPARE", json.dumps({k: res[k] for k in ("pass", "changed_objects", "json_top_level_keys_changed", "json_objects_equal", "json_materials_equal")}),
      len(cv), len(bv), len(res["concrete_gray"]["invalid"]), len(res["brick_red"]["invalid"]))
