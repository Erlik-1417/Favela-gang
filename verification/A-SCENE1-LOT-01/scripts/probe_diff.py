# Item 9: do the upper lane probes matter? blender -b --factory-startup --python probe_diff.py -- WITH_FOLDER WITHOUT_FOLDER view view ...     mean and largest difference of the pictures, 0 to 255
import bpy, sys, numpy as np
A, B, *V = sys.argv[sys.argv.index("--") + 1:]
def px(p): i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color"; a = np.empty(i.size[0] * i.size[1] * 4, "f4"); i.pixels.foreach_get(a); return a.reshape(-1, 4)[:, :3] * 255
for v in V:
    d = np.abs(px(f"{A}/{v}.jpg") - px(f"{B}/{v}.jpg")).max(1); print("CHK     ", f"9 {v}: with against without the probes of the upper lane, mean {d.mean():.2f}, largest {d.max():.0f}, {(d > 16).mean() * 100:.2f} % of the pixels differ by more than 16")
