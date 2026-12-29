# Contact sheet, 4 pictures a row. Rows 1 to 4: approved picture | capture, for turn, north, down, upst, south, market, stub, and the two views without an approved picture (backn, over). Then the joint, the three new surfaces and the stair from the height of the child, and low_lane, stair, stair1: last delivery | this scene.
# blender -b --factory-startup --python-exit-code 1 --python sheet.py -- R3_CAPTURES
import bpy, numpy as np, os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = sys.argv[-1]; N = T + "/captures/"; W, H = 480, 270


def load(p):
    im = bpy.data.images.load(p); im.scale(W, H); a = np.array(im.pixels[:], "f4").reshape(H, W, 4); bpy.data.images.remove(im); return a


P = [q for n in ("turn", "north", "down", "upst", "south", "market", "stub") for q in (f"{T}/reference/approved_{n}.jpg", f"{N}up_{n}.jpg")] + [f"{N}up_{n}.jpg" for n in ("backn", "over", "joint", "joint_child", "near_tiles", "near_blue", "near_reach", "near_notch", "near_stair", "near_render")] + [q for n in ("low_lane", "stair", "stair1") for q in (f"{F}/{n}.jpg", f"{N}{n}.jpg")]
P = [load(p) for p in P] + [np.ones((H, W, 4), "f4")] * (-len(P) % 4); gap = np.ones((H, 6, 4), "f4"); out = []
for k in range(len(P) - 4, -1, -4):
    r = np.concatenate([P[k], gap, P[k + 1], gap, P[k + 2], gap, P[k + 3]], 1); out += [r, np.ones((6, r.shape[1], 4), "f4")]
a = np.concatenate(out[:-1], 0); im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "JPEG"; s.quality = 84; im.filepath_raw = N + "contact_sheet.jpg"; im.file_format = "JPEG"; im.save()
