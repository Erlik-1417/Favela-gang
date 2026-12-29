# Contact sheet, 3 pictures a row: approved picture | Scene1_LaneUp_R1 | Scene1_LaneUp_R2. A white field where there is no approved picture.
# blender -b --factory-startup --python-exit-code 1 --python sheet.py -- R1_CAPTURES
import bpy, numpy as np, os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = sys.argv[-1]; N = T + "/captures/"; W, H = 560, 315


def load(p):
    if p is None: return np.ones((H, W, 4), "f4")
    im = bpy.data.images.load(p); im.scale(W, H); a = np.array(im.pixels[:], "f4").reshape(H, W, 4); bpy.data.images.remove(im); return a


ROWS = [("yard", "yard"), ("yard_near", "yard_near"), ("iron", "iron"), ("iron", "iron_open"), ("iron_near", "iron_near"), (None, "iron_back"), (None, "iron_back_open"), ("house", "house"), ("step", "step")] + [(None, n) for n in ("door_S1_E2", "door_S1_C4", "door_S1_E1", "door_S1_A2", "door_S1_C1", "door_S1_C3", "notch", "notch_below", "landing", "landing_adult")]
P = [[None if a is None else f"{T}/reference/approved_{a}.jpg", f"{F}/fix_{n}.jpg", f"{N}fix_{n}.jpg"] for a, n in ROWS] + [[f"{T}/../A-SCENE1-LANE-04/reference/approved_turn.jpg", f"{F}/up_turn.jpg", f"{N}up_turn.jpg"]]; gap = np.ones((H, 6, 4), "f4"); out = []
for r in P[::-1]:
    q = [load(p) for p in r]; r = np.concatenate([q[0], gap, q[1], gap, q[2]], 1); out += [r, np.ones((6, r.shape[1], 4), "f4")]
a = np.concatenate(out[:-1], 0); im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "JPEG"; s.quality = 84; im.filepath_raw = N + "contact_sheet.jpg"; im.file_format = "JPEG"; im.save()
