# Contact sheet. Scene rows: third delivery, now, difference x 8. Then the sixteen views of the former puddles: third delivery and now going up, third delivery and now going down.
# blender -b --factory-startup --python-exit-code 1 --python sheet.py -- THIRD_CAPTURES   (pictures of the third delivery from the same cameras)
import bpy, numpy as np, os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = sys.argv[-1]; N = T + "/captures/"; W, H = 640, 360
P = "road house lane top stair back over2 close_puddle eye_puddle eye_puddle_2 eye_wedge eye_wedge_child close_broken_edge_S1_E3 close_turquoise_S1_E3 close_plaster_S5B_C02".split()


def load(p):
    im = bpy.data.images.load(p); im.scale(W, H); a = np.array(im.pixels[:], "f4").reshape(H, W, 4); bpy.data.images.remove(im); return a


rows = []
for n in P:
    p, q = load(f"{F}/{n}.jpg"), load(N + n + ".jpg"); d = np.clip(np.abs(p - q) * 8, 0, 1); d[..., 3] = 1; rows.append([p, q, d, np.ones((H, W, 4), "f4")])
for i in range(1, 5):
    for eye in ("child", "adult"): rows.append([load(f"{d}/puddle_{i}_{way}_{eye}.jpg") for way in ("up", "down") for d in (F, N)])
gap = np.ones((H, 8, 4), "f4"); out = []
for r in rows[::-1]:
    r = np.concatenate([r[0], gap, r[1], gap, r[2], gap, r[3]], 1); out += [r, np.ones((8, r.shape[1], 4), "f4")]
a = np.concatenate(out[:-1], 0); im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "JPEG"; s.quality = 84; im.filepath_raw = N + "contact_sheet.jpg"; im.file_format = "JPEG"; im.save()
