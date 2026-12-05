"""A-CL08-PILOT-01B: Blender top-down plan of the built CL08 cluster (Workbench, orthographic; read-only, never saves the .blend).

    blender -b blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend --factory-startup --python-exit-code 1 \
        --python render_plan_r4.py -- --out verification/A-CL08-PILOT-01/phase4b/captures/B01_cl08_plan_topdown.png

CL08 objects keep their materials; every other object is drawn in a flat light grey so the new cluster (houses, R2 annexes, wedge lean-to with
the tank tower, sliver infill, quintal wall + gate) reads against R3. Temporary text labels and the camera exist only in memory. Labels: (a) wedge lean-to with D04's tank tower, (b) quintal wall + gate,
(c) sliver infill. Workbench shadows are off (the text labels would cast them); cavity shading keeps the relief.
"""
import sys
from pathlib import Path
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
out = Path(argv[argv.index("--out") + 1]).resolve()
assert bpy.data.filepath.endswith("favela_neighborhood_composition_v2_integrated_r4_cl08.blend")
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.name.startswith(("FX_", "FIG_")):
        o.hide_render = True
grey = bpy.data.materials.new("TMP_PlanGrey")
grey.diffuse_color = (0.80, 0.80, 0.78, 1.0)
for o in bpy.data.objects:
    if o.type == "MESH" and not o.name.startswith("CL08_") and not o.name.startswith("TERRAIN_"):
        for s in o.material_slots:
            s.link = "OBJECT"
            s.material = grey
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = False; sh.show_cavity = True; sh.cavity_type = "WORLD"
sh.background_type = "VIEWPORT"; sh.background_color = (0.93, 0.93, 0.92)
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 1400, 1600
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"; sc.render.image_settings.compression = 90
cd = bpy.data.cameras.new("TMP_PlanCam"); cd.type = "ORTHO"; cd.ortho_scale = 26.0; cd.clip_start = 1.0; cd.clip_end = 200.0
co = bpy.data.objects.new("TMP_PlanCam", cd); sc.collection.objects.link(co)
co.location = (32.2, 48.6, 60.0); co.rotation_euler = (0.0, 0.0, 0.0)
sc.camera = co
lab_mat = bpy.data.materials.new("TMP_Label"); lab_mat.diffuse_color = (0.05, 0.05, 0.05, 1.0)
LABELS = [("D01", 30.6, 56.3), ("D02", 28.6, 50.6), ("D03", 35.3, 41.4), ("D04", 27.6, 42.9), ("annex D01", 31.8, 60.7),
          ("annex D03 side", 39.7, 44.6), ("annex D03 rear", 35.0, 45.2), ("(a)", 27.7, 46.5), ("(c)", 30.1, 44.4),
          ("(b)", 30.1, 37.7), ("Rua S3", 22.4, 55.6), ("Rua S1", 34.0, 35.4), ("Rua S4", 42.5, 46.0)]
for t, x, y in LABELS:
    fc = bpy.data.curves.new("TMP_L_" + t, "FONT"); fc.body = t; fc.size = 0.62; fc.align_x = "CENTER"
    fo = bpy.data.objects.new("TMP_L_" + t, fc); sc.collection.objects.link(fo); fo.location = (x, y, 16.0)
    fo.data.materials.append(lab_mat)
    fo.visible_shadow = False
sc.render.filepath = str(out)
out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.render.render(write_still=True)
print("PLAN_DONE", out, out.stat().st_size)
