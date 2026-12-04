"""A-R1-INTEGRATE-01: FBX-stage union check (Blender 5.3 background, read-only on all FBX files).

Imports the R1, C1, HF and combined FBX into empty scenes and compares every mesh object's world vertex positions (5 decimals), polygon/
material indices, UVs and slots. Pass: combined vs C1 differs only in Concrete_Gray (30 vertices, -5 mm X/Y inside the two column boxes);
combined vs HF differs only in the Mercadinho shell (12 vertices X 49.000 -> 49.005); combined vs R1 differs in exactly those two;
the combined Mercadinho equals C1's and the combined Concrete_Gray equals HF's.
    blender --background --factory-startup --python-exit-code 1 --python compare_fbx_integrated.py -- --r1 <fbx> --c1 <fbx> --hf <fbx> --int <fbx> --out <json>
"""
import hashlib, json, sys
from pathlib import Path
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
P = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("r1", "c1", "hf", "int", "out")}
MKT, COL = "BLD_M1_Mercadinho_Shell", "BLD_Residential_001_Concrete_Gray"
BOXES = (((23.99, 17.59, 5.49), (24.23, 17.83, 8.31)), ((22.59, 17.59, 5.49), (22.83, 17.83, 8.31)))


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
                     "slots": [s.material.name if s.material else None for s in o.material_slots]}
    return r


def diff(A, B):
    out = {}
    for n in sorted(set(A) | set(B)):
        a, b = A.get(n), B.get(n)
        if a is None or b is None: out[n] = {"missing": True}; continue
        fl = [k for k in ("p", "uv", "slots") if a[k] != b[k]] + (["vertex_count"] if len(a["v"]) != len(b["v"]) else [])
        vd = [{"i": i, "a": a["v"][i], "b": b["v"][i]} for i in range(min(len(a["v"]), len(b["v"]))) if a["v"][i] != b["v"][i]]
        if fl or vd: out[n] = {"fields": fl, "vertices_changed": vd}
    return out


D = {k: load(P[k]) for k in ("r1", "c1", "hf", "int")}
res = {k: {"file": P[k].name, "md5": hashlib.md5(P[k].read_bytes()).hexdigest(), "meshes": len(D[k])} for k in ("r1", "c1", "hf", "int")}
pairs = {"int_vs_c1": diff(D["c1"], D["int"]), "int_vs_hf": diff(D["hf"], D["int"]), "int_vs_r1": diff(D["r1"], D["int"])}
res["pairs"] = {k: {n: {"fields": v.get("fields"), "vertices_changed": len(v.get("vertices_changed", [])), "missing": v.get("missing", False)} for n, v in d.items()} for k, d in pairs.items()}
res["details"] = pairs


def col_ok(v):
    a, b = v["a"], v["b"]; d = [round(b[k] - a[k], 5) for k in range(3)]
    return any(all(lo[k] <= a[k] <= hi[k] for k in range(3)) for lo, hi in BOXES) and d[2] == 0 and all(x in (0.0, -0.005) for x in d[:2]) and (d[0] or d[1])


mkt_ok = lambda v: abs(v["a"][0] - 49.0) < 2e-5 and abs(v["b"][0] - 49.005) < 2e-5 and v["a"][1:] == v["b"][1:]
clean = lambda d, n: not d[n]["fields"] and not d[n].get("missing")
res["checks"] = {
    "int_vs_c1_only_concrete_gray_30": list(pairs["int_vs_c1"]) == [COL] and clean(pairs["int_vs_c1"], COL) and len(pairs["int_vs_c1"][COL]["vertices_changed"]) == 30
                                        and all(col_ok(v) for v in pairs["int_vs_c1"][COL]["vertices_changed"]),
    "int_vs_hf_only_mercadinho_12": list(pairs["int_vs_hf"]) == [MKT] and clean(pairs["int_vs_hf"], MKT) and len(pairs["int_vs_hf"][MKT]["vertices_changed"]) == 12
                                    and all(mkt_ok(v) for v in pairs["int_vs_hf"][MKT]["vertices_changed"]),
    "int_vs_r1_exactly_two": sorted(pairs["int_vs_r1"]) == sorted([MKT, COL]) and clean(pairs["int_vs_r1"], MKT) and clean(pairs["int_vs_r1"], COL),
    "mercadinho_equals_c1": D["int"][MKT] == D["c1"][MKT],
    "concrete_gray_equals_hf": D["int"][COL] == D["hf"][COL],
}
res["pass"] = all(res["checks"].values())
P["out"].write_text(json.dumps(res, indent=1), encoding="utf-8")
print("FBX_UNION", json.dumps({"pass": res["pass"], "checks": res["checks"], "pairs": res["pairs"]}))
