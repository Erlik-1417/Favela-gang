# A-SCALE-VAL-01: read-only inventory of the R2 Blender source. Never saves the .blend.
#   blender -b blend/active/favela_neighborhood_composition_v2_integrated_r2.blend --python-exit-code 1 \
#       --python verification/A-SCALE-VAL-01/scripts/blend_inventory.py -- <out.json>
import bpy, json, sys
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
dg = bpy.context.evaluated_depsgraph_get()
rows = []
for ob in bpy.data.objects:
    r = {"name": ob.name, "type": ob.type, "parent": ob.parent.name if ob.parent else None,
         "collections": [c.name for c in ob.users_collection],
         "loc": [round(v, 4) for v in ob.matrix_world.translation]}
    if ob.type == "MESH":
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        if len(me.vertices):
            ws = [ev.matrix_world @ v.co for v in me.vertices]
            mn = Vector((min(p.x for p in ws), min(p.y for p in ws), min(p.z for p in ws)))
            mx = Vector((max(p.x for p in ws), max(p.y for p in ws), max(p.z for p in ws)))
            r["bbox_min"] = [round(v, 4) for v in mn]; r["bbox_max"] = [round(v, 4) for v in mx]
            r["verts"] = len(me.vertices); r["polys"] = len(me.polygons)
            r["materials"] = [s.material.name for s in ob.material_slots if s.material]
        ev.to_mesh_clear()
    rows.append(r)
json.dump({"file": bpy.data.filepath, "unit_scale": bpy.context.scene.unit_settings.scale_length,
           "objects": rows}, open(out, "w"), indent=1)
print("INVENTORY_DONE", len(rows))
