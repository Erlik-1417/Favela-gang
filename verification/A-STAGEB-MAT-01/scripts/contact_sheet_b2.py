"""A-STAGEB-MAT-01: matched R8 | R9 overview contact sheet from captures/C*__R8.jpg / __R9.jpg (Blender 5.3 bundled numpy, background).
    blender -b --factory-startup --python contact_sheet_b2.py -- <captures dir> <out.jpg>"""
import sys
from pathlib import Path
import bpy, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
src, out = Path(a[0]), Path(a[1])
W, H = 480, 270
rows = []
for r8 in sorted(src.glob("C*__R8.jpg")):
    pair = []
    for p in (r8, r8.with_name(r8.name.replace("__R8", "__R9"))):
        im = bpy.data.images.load(str(p)); w, h = im.size
        px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        # 3 x 3 supersampled lookup (area-ish average) so fine texture detail does not alias in the overview
        acc = np.zeros((H, W, 4), np.float32)
        for oy in (-1 / 3, 0.0, 1 / 3):
            for ox in (-1 / 3, 0.0, 1 / 3):
                ys = np.clip(((np.arange(H) + 0.5 + oy) * h / H).astype(int), 0, h - 1)
                xs = np.clip(((np.arange(W) + 0.5 + ox) * w / W).astype(int), 0, w - 1)
                acc += px[ys][:, xs]
        px = acc / 9.0
        pair.append(px)
    gap = np.ones((H, 6, 4), np.float32)
    rows.append(np.concatenate([pair[0], gap, pair[1]], axis=1))
    rows.append(np.ones((4, rows[-1].shape[1], 4), np.float32))
sheet = np.concatenate(rows[::-1], axis=0)   # Blender pixel rows start at the bottom: first pair on top
img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0])
img.pixels.foreach_set(sheet.ravel())
img.filepath_raw = str(out); img.file_format = "JPEG"
bpy.context.scene.render.image_settings.quality = 82
img.save()
print("SHEET", out, sheet.shape)
