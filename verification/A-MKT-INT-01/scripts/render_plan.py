# A-MKT-INT-01: Blender top-down layout plan of the Mercadinho interior (Workbench, orthographic). The .blend is NEVER saved: the roof slab and
# parapet faces are removed in memory only, thin dark caps are added over the cut walls / partition, and labels + clearance dimensions are text
# objects created for this render.
#   blender -b <r3.blend> --factory-startup --python-exit-code 1 --python render_plan.py -- <out.png> <precheck.json>
import bpy, bmesh, json, sys
from mathutils import Vector
out, pre = sys.argv[sys.argv.index("--") + 1:][:2]
P = json.load(open(pre)); C = P["clearances_m"]
sc = bpy.context.scene
sh = bpy.data.objects["BLD_M1_Mercadinho_Shell"]
bm = bmesh.new(); bm.from_mesh(sh.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(v.co.z for v in f.verts) >= 3.549], context="FACES")
bm.to_mesh(sh.data); bm.free()
for o in bpy.data.objects:   # hide everything that is not the Mercadinho
    if o.type in ("MESH", "FONT", "CURVE") and not o.name.startswith("BLD_M1_Mercadinho"):
        o.hide_render = True
def mat(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); return m
dark, ink, red, blue = mat("cap", (0.08, 0.08, 0.08)), mat("ink", (0.02, 0.02, 0.02)), mat("dim", (0.75, 0.05, 0.05)), mat("path", (0.05, 0.25, 0.75))
def quad(name, x0, x1, y0, y1, z, m):
    me = bpy.data.meshes.new(name); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
caps = [(39.5, 39.8, 12.4, 20.0), (48.7, 49.0, 12.4, 20.0), (39.5, 49.0, 19.7, 20.0), (39.5, 40.3, 12.4, 12.7), (45.5, 49.0, 12.4, 12.7),
        (39.8, 44.2, 17.5, 17.7), (45.1, 48.7, 17.5, 17.7)]
for i, c in enumerate(caps): quad(f"cap{i}", *c, 3.60, dark)
def text(s, x, y, size=0.16, m=ink, rot=0.0):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    o = bpy.data.objects.new("t", cu); o.location = (x, y, 3.7); o.rotation_euler[2] = rot; o.data.materials.append(m); sc.collection.objects.link(o)
def dim(x0, y0, x1, y1, label, off=(0, 0), m=red):
    w = 0.025
    if abs(y1 - y0) < 1e-6: quad("d", x0, x1, y0 - w / 2, y0 + w / 2, 3.65, m)
    else: quad("d", x0 - w / 2, x0 + w / 2, y0, y1, 3.65, m)
    text(label, (x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1], 0.15, m)
text("Counter (L) 1.00 h", 41.22, 16.75, 0.12)
text("Shelving", 39.97, 16.2, 0.11, rot=1.5708)
text("Gondola A 1.40 h", 43.27, 15.1, 0.13, rot=1.5708); text("Gondola B 1.40 h", 45.42, 15.1, 0.13, rot=1.5708)
text("3 coolers 1.90 h", 48.3, 15.5, 0.13, rot=1.5708); text("Shelf", 48.48, 17.03, 0.10, rot=1.5708)
text("Produce stand (outside) 0.85 h", 46.28, 11.55, 0.12)
text("POS", 40.62, 15.28, 0.10)
text("Stockroom shelving 2.00 h", 44.25, 19.45, 0.14); text("Stockroom 8.90 x 2.00", 42.4, 18.85, 0.16)
text("Doorway 0.90 x 2.10", 44.65, 17.25, 0.13); text("Shopfront 5.20 m (Rua Principal)", 42.9, 12.15, 0.16)
text("Crates", 40.27, 18.1, 0.11); text("Crates", 48.22, 18.15, 0.11)
dim(41.57, 14.9, 42.97, 14.9, f"{C['counter_to_gondola_A']:.2f}", (0, 0.13))
dim(43.57, 14.9, 45.12, 14.9, f"{C['gondola_A_to_B_central_aisle']:.2f}", (0, 0.13))
dim(45.72, 16.3, 47.96, 16.3, f"{C['gondola_B_to_coolers']:.2f}", (0, 0.13))
dim(44.0, 12.7, 44.0, 14.1, f"{C['gondolas_to_front_wall']:.2f}", (0.22, 0))
dim(44.0, 16.1, 44.0, 17.5, f"{C['gondolas_to_partition']:.2f}", (0.22, 0))
dim(46.0, 17.7, 46.0, 19.23, f"{C['stockroom_aisle_partition_to_shelving']:.2f}", (0.22, 0))
dim(40.12, 15.6, 40.87, 15.6, f"{C['behind_counter_work_aisle']:.2f}", (0, -0.13))
quad("path", 44.62, 44.68, 12.0, 18.9, 3.62, blue); text("direct path to stockroom", 44.65, 13.4, 0.11, blue, rot=1.5708)
text("N", 49.35, 19.6, 0.25); text("Blender plan, metres; Unity = (-x, z, -y)", 44.25, 20.25, 0.14)
cam = bpy.data.cameras.new("plan"); cam.type = "ORTHO"; cam.ortho_scale = 10.6; cam.clip_start = 0.1; cam.clip_end = 50
co = bpy.data.objects.new("plan", cam); co.location = (44.25, 15.9, 20.0); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "BLENDER_WORKBENCH"; sh_ = sc.display.shading
sh_.light = "FLAT"; sh_.color_type = "MATERIAL"; sh_.show_shadows = False; sh_.show_cavity = False; sh_.show_object_outline = True
sh_.object_outline_color = (0.1, 0.1, 0.1)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1400, 1180, 100
sc.render.film_transparent = False; sc.world.color = (1, 1, 1) if sc.world else None
sc.display_settings.display_device = "sRGB"; sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"; sc.render.image_settings.compression = 90
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("PLAN_DONE", out)
