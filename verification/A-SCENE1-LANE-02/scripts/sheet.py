# Contact sheet, two pictures in a row, right the new one. Rows 1 to 4: the approved pictures. Rows 5 to 10: the last delivery (A-SCENE1-LANE-01).
# blender -b --factory-startup --python-exit-code 1 --python sheet.py -- LAST_CAPTURES
import bpy, numpy as np, os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = sys.argv[-1]; N = T + "/captures/"; W, H = 640, 360


def load(p):
    im = bpy.data.images.load(p); im.scale(W, H); a = np.array(im.pixels[:], "f4").reshape(H, W, 4); bpy.data.images.remove(im); return a


rows = [[load(f"{T}/reference/approved_{n}.jpg"), load(f"{N}{n}.jpg")] for n in ("houses", "stair1", "stair2", "stair2_near")] + [[load(f"{F}/{n}.jpg"), load(f"{N}{n}.jpg")] for n in ("low_start", "low_lane", "low_back", "low_end", "stair", "steps_1_child")]
gap = np.ones((H, 8, 4), "f4"); out = []
for r in rows[::-1]:
    r = np.concatenate([r[0], gap, r[1]], 1); out += [r, np.ones((8, r.shape[1], 4), "f4")]
a = np.concatenate(out[:-1], 0); im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "JPEG"; s.quality = 84; im.filepath_raw = N + "contact_sheet.jpg"; im.file_format = "JPEG"; im.save()
