# Contact sheets, 4 pictures a row in two pairs: approved picture | Scene1_Lot_R1; then the views without an approved picture. A white field where there is none.
# blender -b --factory-startup --python-exit-code 1 --python sheet.py
import bpy, numpy as np, os
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); N = T + "/captures/"; W, H = 432, 243


def load(p):
    if p is None: return np.ones((H, W, 4), "f4")
    im = bpy.data.images.load(p); im.scale(W, H); a = np.array(im.pixels[:], "f4").reshape(H, W, 4); bpy.data.images.remove(im); return a


PAIRS = [("arrive", "arrive"), ("market", "market"), ("window", "window"), ("kick", "kick"), ("north", "north"), ("east", "east"), ("shop", "shop"), ("goal_plan", "plan"), ("paint_edge", "edge")]; done = {b for _, b in PAIRS}
P = [q for a, b in PAIRS for q in (f"{T}/reference/approved_{a}.jpg", f"{N}lot_{b}.jpg")]; P += [None] * (-len(P) % 4) + sorted(N + f for f in os.listdir(N) if f.startswith("lot_") and f[4:-4] not in done); P += [None] * (-len(P) % 4); gap = np.ones((H, 6, 4), "f4"); out = []; assert len(P) >= 40
for i in range(len(P) - 4, -1, -4): q = [load(p) for p in P[i:i + 4]]; r = np.concatenate([q[0], gap, q[1], gap, gap, q[2], gap, q[3]], 1); out += [r, np.ones((6, r.shape[1], 4), "f4")]
a = np.concatenate(out[:-1], 0); im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "JPEG"; s.quality = 68; im.filepath_raw = N + "contact_sheet.jpg"; im.file_format = "JPEG"; im.save()
