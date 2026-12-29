# Contact sheet: every view of the corner beside its approved picture. blender -b --factory-startup --python sheet.py
import bpy, numpy as np, os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = [("stair", "approved_stair"), ("top", "approved_top"), ("road", "approved_road"), ("lane", "approved_lane"), ("back", "approved_back"), ("over2", "approved_from_above_old_ground")]


def load(p, w=960, h=540):
    im = bpy.data.images.load(p); im.scale(w, h); return np.array(im.pixels[:], "f4").reshape(h, w, 4)


def save(a, p):
    im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "JPEG"; s.quality = 88; im.filepath_raw = p; im.file_format = "JPEG"; im.save()


rows = [np.concatenate([load(f"{T}/captures/{a}.jpg"), np.ones((540, 12, 4), "f4"), load(f"{T}/reference/{b}.jpg")], 1) for a, b in P]
gap = np.ones((12, rows[0].shape[1], 4), "f4"); out = []
for r in rows[::-1]:
    out += [r, gap]
save(np.concatenate(out[:-1], 0), f"{T}/captures/contact_sheet.jpg")
for i in range(3) if "--" in sys.argv else ():     # -- OUT_DIR: also three smaller sheets
    save(np.concatenate([rows[2 * i + 1], gap, rows[2 * i]], 0), sys.argv[-1] + f"/pair{i}.jpg")
