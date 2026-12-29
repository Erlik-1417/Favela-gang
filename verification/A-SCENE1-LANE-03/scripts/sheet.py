# Contact sheet. Rows close, stair1, stair2_near, corner: approved picture, Scene1_LaneLow_R2, Scene1_LaneLow_R3. Rows steps_1_child, stair: last delivery and Scene1_LaneLow_R3.
# blender -b --factory-startup --python-exit-code 1 --python sheet.py -- R2_CAPTURES
import bpy, numpy as np, os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = sys.argv[-1]; N = T + "/captures/"; W, H = 640, 360


def load(p):
    if p is None: return np.ones((H, W, 4), "f4")
    im = bpy.data.images.load(p); im.scale(W, H); a = np.array(im.pixels[:], "f4").reshape(H, W, 4); bpy.data.images.remove(im); return a


rows = [[load(p) for p in (f"{T}/reference/approved_{n}.jpg", f"{F}/{n}.jpg", f"{N}{n}.jpg")] for n in ("close", "stair1", "stair2_near", "corner")] + [[load(p) for p in (None, f"{F}/{n}.jpg", f"{N}{n}.jpg")] for n in ("steps_1_child", "stair")]
gap = np.ones((H, 8, 4), "f4"); out = []
for r in rows[::-1]:
    r = np.concatenate([r[0], gap, r[1], gap, r[2]], 1); out += [r, np.ones((8, r.shape[1], 4), "f4")]
a = np.concatenate(out[:-1], 0); im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "JPEG"; s.quality = 84; im.filepath_raw = N + "contact_sheet.jpg"; im.file_format = "JPEG"; im.save()
