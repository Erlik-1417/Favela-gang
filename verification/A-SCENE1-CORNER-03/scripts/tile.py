# Puts parts of pictures side by side. blender -b --factory-startup --python tile.py -- OUT.jpg SCALE  ROW ROW ...    ROW = x0,x1,y0,y1:file|file|file   (pixels of 1440 x 810, origin top left; smaller files are scaled up)
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; S = float(A[1]); rows = []
for q in A[2:]:
    r, f = q.split(":", 1); x0, x1, y0, y1 = map(int, r.split(",")); out = []
    for p in f.split("|"):
        i = bpy.data.images.load(p); w, h = i.size
        if (w, h) != (1440, 810): i.scale(1440, 810)
        a = np.empty(1440 * 810 * 4, "f4"); i.pixels.foreach_get(a); a = a.reshape(810, 1440, 4)[::-1][y0:y1, x0:x1]; n = bpy.data.images.new("c", x1 - x0, y1 - y0); n.pixels.foreach_set(a[::-1].ravel()); n.scale(int((x1 - x0) * S), int((y1 - y0) * S)); b = np.empty(n.size[0] * n.size[1] * 4, "f4"); n.pixels.foreach_get(b); out += [b.reshape(n.size[1], n.size[0], 4)[::-1], np.ones((n.size[1], 8, 4), "f4")]
    rows.append(np.concatenate(out[:-1], 1))
W = max(r.shape[1] for r in rows); rows = [np.concatenate([np.pad(r, ((0, 0), (0, W - r.shape[1]), (0, 0)), constant_values=1), np.ones((8, W, 4), "f4")]) for r in rows]; a = np.concatenate(rows)[:-8][::-1]
im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "JPEG"; s.quality = 88; im.filepath_raw = A[0]; im.file_format = "JPEG"; im.save()
