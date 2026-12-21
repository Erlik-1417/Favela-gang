"""A-STAGEB-TERRAIN-01: matched R9 | R10 overview contact sheet from captures/C*__R9.jpg / __R10.jpg (Blender 5.3 bundled numpy, background).
    blender -b --factory-startup --python contact_sheet_b3.py -- <captures dir> <out.jpg>"""
import sys
from pathlib import Path
import bpy, numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
src, out = Path(a[0]), Path(a[1])
W, H = 480, 270
rows = []
for r9 in sorted(src.glob("C*__R9.jpg")):
    r10 = r9.with_name(r9.name.replace("__R9", "__R10"))
    if not r10.exists():
        continue
    pair = []
    for p in (r9, r10):
        im = bpy.data.images.load(str(p))
        w, h = im.size
        px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        acc = np.zeros((H, W, 4), np.float32)
        for oy in (-1 / 3, 0.0, 1 / 3):
            for ox in (-1 / 3, 0.0, 1 / 3):
                ys = np.clip(((np.arange(H) + 0.5 + oy) * h / H).astype(int), 0, h - 1)
                xs = np.clip(((np.arange(W) + 0.5 + ox) * w / W).astype(int), 0, w - 1)
                acc += px[ys][:, xs]
        pair.append(acc / 9.0)
    gap = np.ones((H, 6, 4), np.float32)
    rows.append(np.concatenate([pair[0], gap, pair[1]], axis=1))
    rows.append(np.ones((4, rows[-1].shape[1], 4), np.float32))
if not rows:
    raise SystemExit(f"no C*__R9.jpg / __R10.jpg pairs found in {src}")
sheet = np.concatenate(rows[::-1], axis=0)   # Blender pixel rows start at bottom: first pair on top
img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0])
img.pixels.foreach_set(sheet.ravel())
img.filepath_raw = str(out)
img.file_format = "JPEG"
bpy.context.scene.render.image_settings.quality = 82
img.save()
print("SHEET", out, sheet.shape, "pairs=", len(rows) // 2)
