"""A-STAGEA-B3-01: Blender top-down Final Stage A Master Plan of the whole 60 x 60 m neighborhood: all 19 Stage A homes (CL08 D01-D04,
Batch 5A B01-B04 / D05-D06, Batch 5B C01-C04 / E01-E03 / F01-F02 + annexes), the Batch 5C kiosks A04 + A05 (Revision 1: A01-A03 removed) and the Street Edge curbs
(Workbench, orthographic; read-only, never saves the .blend). Pattern: verification/A-STAGEA-B2-01/scripts/render_plan_r6.py.

    blender -b blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend --factory-startup --python-exit-code 1 \
        --python render_plan_r7.py -- --out verification/A-STAGEA-B3-01/captures/B01_stagea_final_master_plan_topdown.jpg

One 2400 x 2400 JPEG (q85). S5C_* / S5B_* / S5A_* / CL08_* objects keep their materials, the Street Edge curbs (S5C_Edge_*) are drawn
cyan, every other object is flat light grey. Labels (magenta), the two key-view sight lines (thin magenta strips), the 5B re-routed
CABLE_Pole_P_1 and the 5C re-routed CABLE_S4_Service (red, widened) exist only in memory.
"""
import sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
out = Path(argv[argv.index("--out") + 1]).resolve()
assert bpy.data.filepath.endswith("favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend")
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
sc = bpy.context.scene
KEEP = ("S5C_", "S5B_", "S5A_", "CL08_")
for o in bpy.data.objects:
    if o.name.startswith(("FX_", "FIG_")):
        o.hide_render = True
grey = bpy.data.materials.new("TMP_PlanGrey"); grey.diffuse_color = (0.80, 0.80, 0.78, 1.0)
for o in bpy.data.objects:
    if o.type == "MESH" and not o.name.startswith(KEEP) and not o.name.startswith("TERRAIN_"):
        for s in o.material_slots:
            s.link = "OBJECT"; s.material = grey
red = bpy.data.materials.new("TMP_Cable"); red.diffuse_color = (0.9, 0.05, 0.05, 1.0)
for cn in ("CABLE_Pole_P_1", "CABLE_S4_Service"):
    cab = bpy.data.objects[cn]
    cab.data.bevel_depth = 0.12
    for s in cab.material_slots:
        s.link = "OBJECT"; s.material = red
    if not cab.material_slots:
        cab.data.materials.append(red)
cyan = bpy.data.materials.new("TMP_Edge"); cyan.diffuse_color = (0.0, 0.75, 0.85, 1.0)
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("S5C_Edge_"):
        for s in o.material_slots:
            s.link = "OBJECT"; s.material = cyan
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = False; sh.show_cavity = True; sh.cavity_type = "WORLD"
sh.background_type = "VIEWPORT"; sh.background_color = (0.93, 0.93, 0.92)
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 2400, 2400
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 85
cd = bpy.data.cameras.new("TMP_PlanCam"); cd.type = "ORTHO"; cd.ortho_scale = 61.0; cd.clip_start = 1.0; cd.clip_end = 200.0
co = bpy.data.objects.new("TMP_PlanCam", cd); sc.collection.objects.link(co); sc.camera = co; co.location = (30.0, 30.0, 80.0)
lab = bpy.data.materials.new("TMP_Label"); lab.diffuse_color = (0.85, 0.0, 0.65, 1.0)


def label(t, x, y, size=0.75):
    fc = bpy.data.curves.new("TMP_L_" + t, "FONT"); fc.body = t; fc.size = size; fc.align_x = "CENTER"; fc.align_y = "CENTER"
    fo = bpy.data.objects.new("TMP_L_" + t, fc); sc.collection.objects.link(fo); fo.location = (x, y, 40.0)
    fo.data.materials.append(lab); fo.visible_shadow = False


homes = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(KEEP):
        continue
    hid = o.name.split("_")[1]
    if hid == "Edge":
        continue
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        homes.setdefault(hid, []).append(w)
for hid, pts in sorted(homes.items()):
    label(hid, sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts))
from favela_res.data import stagea_5b as D  # noqa: E402  (plan JSON only; no layout import)
for name, (a, b) in D.KEY_VIEWS.items():
    bm = bmesh.new(); a, b = Vector((*a, 39.0)), Vector((*b, 39.0)); n = Vector((-(b - a).y, (b - a).x, 0)).normalized() * 0.06
    for v in (a - n, a + n, b + n, b - n):
        bm.verts.new(v)
    bm.faces.new(bm.verts); me = bpy.data.meshes.new("TMP_KV"); bm.to_mesh(me); ob = bpy.data.objects.new("TMP_KV_" + name, me)
    me.materials.append(lab); sc.collection.objects.link(ob)
    label(name.split(" ->")[0] + " eye", a.x, a.y - 1.0, 0.6)
label("landmark", 58.0, 58.8, 0.6)
nh = sum(1 for h in homes if len(h) == 3 and h[1:].isdigit() and not h.startswith("A"))
nk = sum(1 for h in homes if len(h) == 3 and h.startswith("A") and h[1:].isdigit())
label(f"Final Stage A: {nh} homes + {nk} kiosks (A04, A05; Rev 1: A01-A03 removed)   cyan = Street Edge curbs   red = re-routed cables (P_1 at F01, S4_Service at A04)", 30.0, 0.4, 0.55)
sc.render.filepath = str(out)
out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.render.render(write_still=True)
print("PLAN_DONE", out, out.stat().st_size, sorted(homes))  # 5A closures (Gap, Quintal, Wedge) are labelled too, not counted
