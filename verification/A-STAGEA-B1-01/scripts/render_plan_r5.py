"""A-STAGEA-B1-01: Blender top-down plan of Batch 5A (Workbench, orthographic; read-only, never saves the .blend).
Pattern: verification/A-CL08-PILOT-01/phase4b/scripts/render_plan_r4.py.

    blender -b blend/active/favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend --factory-startup --python-exit-code 1 \
        --python render_plan_r5.py -- --out verification/A-STAGEA-B1-01/captures/B01_stagea_5a_plan_topdown.jpg

One 3000 x 1000 JPEG (q90), three square panels side by side (CL01 on Rua S12, CL03 on Rua Principal, CL10 on Rua S4 with the D05 / CL08
closures), each 17 m across. S5A_* objects keep their materials; every other object is a flat light grey. Temporary labels, cameras and the
compositing scenes exist only in memory.
"""
import sys
from pathlib import Path
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
out = Path(argv[argv.index("--out") + 1]).resolve()
assert bpy.data.filepath.endswith("favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend")
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.name.startswith(("FX_", "FIG_")):
        o.hide_render = True
grey = bpy.data.materials.new("TMP_PlanGrey")
grey.diffuse_color = (0.80, 0.80, 0.78, 1.0)
for o in bpy.data.objects:
    if o.type == "MESH" and not o.name.startswith("S5A_") and not o.name.startswith("TERRAIN_"):
        for s in o.material_slots:
            s.link = "OBJECT"
            s.material = grey
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = False; sh.show_cavity = True; sh.cavity_type = "WORLD"
sh.background_type = "VIEWPORT"; sh.background_color = (0.93, 0.93, 0.92)
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 1000, 1000
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"; sc.render.image_settings.compression = 90
cd = bpy.data.cameras.new("TMP_PlanCam"); cd.type = "ORTHO"; cd.ortho_scale = 17.0; cd.clip_start = 1.0; cd.clip_end = 200.0
co = bpy.data.objects.new("TMP_PlanCam", cd); sc.collection.objects.link(co); sc.camera = co
lab_mat = bpy.data.materials.new("TMP_Label"); lab_mat.diffuse_color = (0.85, 0.0, 0.65, 1.0)
PANELS = [("CL01", (7.6, 19.6)), ("CL03", (8.2, 5.2)), ("CL10", (37.4, 51.6))]
LABELS = [("B01", 3.6, 20.7), ("B02", 8.6, 20.0), ("B02 annex", 12.0, 19.4), ("Rua S12", 4.0, 15.0), ("Rua S11", 8.5, 26.3),
          ("B03", 9.8, 3.2), ("B04", 4.0, 3.2), ("S2 stair", 14.4, 2.6), ("gated gap", 13.6, 7.4), ("Rua Principal", 6.0, 10.2),
          ("D05", 36.9, 51.4), ("D06", 38.8, 56.8), ("(c) infill", 32.4, 51.0), ("(b) quintal + gate", 38.2, 45.7), ("yard door", 37.4, 47.0),
          ("CL08 D02", 29.6, 50.0), ("CL08 D01", 31.0, 56.6), ("D03 rear annex", 33.9, 45.4), ("D03 back yard", 34.7, 47.9),
          ("Rua S4", 43.0, 50.0), ("beco", 36.4, 58.9)]
for t, x, y in LABELS:
    fc = bpy.data.curves.new("TMP_L_" + t, "FONT"); fc.body = t; fc.size = 0.42; fc.align_x = "CENTER"
    fo = bpy.data.objects.new("TMP_L_" + t, fc); sc.collection.objects.link(fo); fo.location = (x, y, 22.0)
    fo.data.materials.append(lab_mat)
    fo.visible_shadow = False
tmp = Path(bpy.app.tempdir)
parts = []
for name, (x, y) in PANELS:
    co.location = (x, y, 60.0)
    p = tmp / f"plan_{name}.png"
    sc.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
    parts.append(bpy.data.images.load(str(p)))
w, h = 1000, 1000
canvas = bpy.data.images.new("TMP_Plan", 3 * w, h)
px = [0.0] * (3 * w * h * 4)
for k, im in enumerate(parts):
    src = list(im.pixels)
    for row in range(h):
        a = (row * 3 * w + k * w) * 4
        px[a:a + w * 4] = src[row * w * 4:(row + 1) * w * 4]
        if k:                                     # 3 px divider
            for c in range(3):
                px[a + c * 4:a + c * 4 + 4] = [0.2, 0.2, 0.2, 1.0]
canvas.pixels = px
canvas.filepath_raw = str(out)
canvas.file_format = "JPEG"; bpy.context.scene.render.image_settings.quality = 90
out.parent.mkdir(parents=True, exist_ok=True)
canvas.save()
print("PLAN_DONE", out, out.stat().st_size)
