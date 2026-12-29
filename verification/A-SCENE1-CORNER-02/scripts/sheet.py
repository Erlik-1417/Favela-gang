# Contact sheet: first delivery, now, approved. blender -b --factory-startup --python-exit-code 1 --python sheet.py -- FIRST_CAPTURES   (pictures of the first delivery from the same camera, run_unity.sh window views first)
import bpy, numpy as np, os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = sys.argv[-1]; A1 = T + "/../A-SCENE1-CORNER-01/reference/approved_"; A2 = T + "/reference/"; W, H = 720, 405
P = [("house", A2 + "approved_house.jpg"), ("lane", A2 + "approved_lane.jpg"), ("top", A1 + "top.jpg"), ("road", A1 + "road.jpg"), ("stair", A1 + "stair.jpg"), ("back", A1 + "back.jpg"), ("over2", A1 + "from_above_old_ground.jpg"), ("close_broken_edge_S1_E3", A2 + "compare_2_fallen_plaster.jpg"), ("close_turquoise_S1_E3", A2 + "compare_3_close_up.jpg"), ("close_plaster_S5B_C02", None), ("close_puddle", None), ("eye_puddle_2", None), ("eye_wedge", None)]


def load(p):
    if p is None: return np.full((H, W, 4), .9, "f4")
    im = bpy.data.images.load(p); im.scale(W, H); return np.array(im.pixels[:], "f4").reshape(H, W, 4)


gap = np.ones((H, 8, 4), "f4"); out = []
for n, a in P[::-1]:
    r = np.concatenate([load(f"{F}/{n}.jpg"), gap, load(f"{T}/captures/{n}.jpg"), gap, load(a)], 1); out += [r, np.ones((8, r.shape[1], 4), "f4")]
a = np.concatenate(out[:-1], 0); im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "JPEG"; s.quality = 86; im.filepath_raw = T + "/captures/contact_sheet.jpg"; im.file_format = "JPEG"; im.save()
