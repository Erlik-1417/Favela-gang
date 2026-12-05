"""A-MKT-INT-01: compare every non-Mercadinho object of two blends (type, transform, evaluated mesh hash, materials, collections).
    blender -b --factory-startup --python signature_non_mercadinho.py -- --a <r2.blend> --b <r3.blend> --out <txt>"""
import bpy, hashlib, json, sys
argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: argv[argv.index("--" + k) + 1] for k in ("a", "b", "out")}
skip = lambda n: n.startswith("BLD_M1_Mercadinho")
def sig(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    out = {}
    for ob in bpy.data.objects:
        if skip(ob.name): continue
        h = hashlib.md5()
        h.update(repr([round(v, 6) for row in ob.matrix_world for v in row]).encode())
        if ob.type == "MESH":
            me = ob.data
            for v in me.vertices: h.update(repr(tuple(round(c, 6) for c in v.co)).encode())
            for p in me.polygons: h.update(repr((tuple(p.vertices), p.material_index)).encode())
            h.update(repr([m.name if m else None for m in me.materials]).encode())
        out[ob.name] = (ob.type, h.hexdigest(), sorted(c.name for c in ob.users_collection))
    return out
a, b = sig(A["a"]), sig(A["b"])
same = [n for n in a if n in b and a[n] == b[n]]
lines = [f"non-Mercadinho objects in A: {len(a)}, in B: {len(b)}, identical: {len(same)}"]
lines += [f"DIFF {n}: {a.get(n)} vs {b.get(n)}" for n in sorted(set(a) | set(b)) if a.get(n) != b.get(n)]
open(A["out"], "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("SIG", lines[0], "diffs", len(lines) - 1)
