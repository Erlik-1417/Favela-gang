# Contact sheet. First the five new views beside the approved pictures, then the six old corner views beside the fourth delivery with the difference x 8, then the close views of this task.
# blender -b --factory-startup --python-exit-code 1 --python sheet.py -- FOURTH_CAPTURES
import bpy, numpy as np, os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = sys.argv[-1]; N = T + "/captures/"; W, H = 640, 360


def load(p):
    im = bpy.data.images.load(p); im.scale(W, H); a = np.array(im.pixels[:], "f4").reshape(H, W, 4); bpy.data.images.remove(im); return a


white = np.ones((H, W, 4), "f4"); rows = [[load(N + "low_over.jpg"), white, white]]
for n in ("start", "lane", "back", "end"): rows.insert(len(rows) - 1, [load(f"{T}/reference/approved_{n}.jpg"), load(f"{N}low_{n}.jpg"), white])
for n in "road stair top lane back over2".split():
    p, q = load(f"{F}/{n}.jpg"), load(N + n + ".jpg"); d = np.clip(np.abs(p - q) * 8, 0, 1); d[..., 3] = 1; rows.append([p, q, d])
close = [load(N + n + ".jpg") for n in "joint_south_adult joint_south_child joint_east_adult joint_east_child steps_1_child close_cracks_NEW_W1 close_edge_S1_D1".split()]; close += [white] * (-len(close) % 3); rows += [close[i:i + 3] for i in range(0, len(close), 3)]
gap = np.ones((H, 8, 4), "f4"); out = []
for r in rows[::-1]:
    r = np.concatenate([r[0], gap, r[1], gap, r[2]], 1); out += [r, np.ones((8, r.shape[1], 4), "f4")]
a = np.concatenate(out[:-1], 0); im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "JPEG"; s.quality = 84; im.filepath_raw = N + "contact_sheet.jpg"; im.file_format = "JPEG"; im.save()
