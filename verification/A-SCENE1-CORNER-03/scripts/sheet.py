# Contact sheet. Scene rows: second delivery, now, approved, difference of the first two x 8. Puddle rows: second delivery and now going up, second delivery and now going down.
# blender -b --factory-startup --python-exit-code 1 --python sheet.py -- SECOND_CAPTURES   (pictures of the second delivery from the same cameras)
import bpy, numpy as np, os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = sys.argv[-1]; A1 = T + "/../A-SCENE1-CORNER-01/reference/approved_"; A2 = T + "/../A-SCENE1-CORNER-02/reference/"; N = T + "/captures/"; W, H = 640, 360
P = [("house", A2 + "approved_house.jpg"), ("lane", A2 + "approved_lane.jpg"), ("top", A1 + "top.jpg"), ("road", A1 + "road.jpg"), ("stair", A1 + "stair.jpg"), ("back", A1 + "back.jpg"), ("over2", A1 + "from_above_old_ground.jpg"), ("close_broken_edge_S1_E3", A2 + "compare_2_fallen_plaster.jpg"), ("close_puddle", None), ("close_turquoise_S1_E3", None), ("close_plaster_S5B_C02", None), ("eye_puddle", None), ("eye_puddle_2", None), ("eye_wedge", None), ("eye_wedge_child", None)]


def load(p):
    if p is None: return np.full((H, W, 4), .9, "f4")
    im = bpy.data.images.load(p); im.scale(W, H); a = np.array(im.pixels[:], "f4").reshape(H, W, 4); bpy.data.images.remove(im); return a


def diff(a, b):
    d = np.clip(np.abs(a - b) * 8, 0, 1); d[..., 3] = 1; return d


rows = []
for n, a in P:
    p, q = load(f"{F}/{n}.jpg"), load(N + n + ".jpg"); rows.append((p, q, load(a), diff(p, q)))
for i in range(1, 5):
    for eye in ("child", "adult"): rows.append([load(f"{d}/puddle_{i}_{way}_{eye}.jpg") for way in ("up", "down") for d in (F, N)])
gap = np.ones((H, 8, 4), "f4"); out = []
for r in rows[::-1]:
    r = np.concatenate([r[0], gap, r[1], gap, r[2], gap, r[3]], 1); out += [r, np.ones((8, r.shape[1], 4), "f4")]
a = np.concatenate(out[:-1], 0); im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "JPEG"; s.quality = 84; im.filepath_raw = N + "contact_sheet.jpg"; im.file_format = "JPEG"; im.save()
