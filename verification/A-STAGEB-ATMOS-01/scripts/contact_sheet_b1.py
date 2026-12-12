"""A-STAGEB-ATMOS-01: matched R7 | R8 overview contact sheet from captures/C0*__R7.jpg / __R8.jpg (Blender 5.3 bundled numpy, background).
    blender -b --factory-startup --python contact_sheet_b1.py -- <captures dir> <out.jpg>"""
import sys
from pathlib import Path
import bpy, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
src, out = Path(a[0]), Path(a[1])
W, H = 480, 270
rows = []
for r7 in sorted(src.glob("C0*__R7.jpg")):
    pair = []
    for p in (r7, r7.with_name(r7.name.replace("__R7", "__R8"))):
        im = bpy.data.images.load(str(p)); w, h = im.size
        px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        ys = (np.arange(H) * h / H).astype(int); xs = (np.arange(W) * w / W).astype(int)
        pair.append(px[ys][:, xs])
    gap = np.ones((H, 6, 4), np.float32)
    rows.append(np.concatenate([pair[0], gap, pair[1]], axis=1))
sheet = np.concatenate(rows[::-1], axis=0)   # Blender pixel rows start at the bottom: first pair on top
img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0])
img.pixels.foreach_set(sheet.ravel())
img.filepath_raw = str(out); img.file_format = "JPEG"
bpy.context.scene.render.image_settings.quality = 80
img.save()
print("SHEET", out, sheet.shape)
