# Criterion 3: contrast of the treads in the view "close". blender -b --factory-startup --python-exit-code 1 --python contrast.py -- OLD.jpg NEW.jpg [MORE.jpg ...]
# Standard deviation divided by mean of the linear brightness of 5 x 5 pixel blocks, a plane fitted and taken out. The ratios are to OLD.
import bpy, sys, numpy as np
AREAS = ((250, 680, 300, 60), (760, 440, 280, 50), (60, 745, 400, 30), (380, 455, 220, 40)); P = sys.argv[sys.argv.index("--") + 1:]


def contrast(p):
    i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color"; w, h = i.size; assert (w, h) == (1440, 810), (p, w, h); a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3].astype("f8"); a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) @ (.2126, .7152, .0722); out = []
    for x, y, W, H in AREAS:
        b = a[y:y + H, x:x + W]; b = b[:H // 5 * 5, :W // 5 * 5].reshape(H // 5, 5, W // 5, 5).mean((1, 3)); v, u = np.mgrid[:b.shape[0], :b.shape[1]]; M = np.stack([u.ravel(), v.ravel(), np.ones(b.size)], 1); r = b.ravel() - M @ np.linalg.lstsq(M, b.ravel(), rcond=None)[0]; out.append((r.std() / b.mean(), b.mean()))
    return np.array(out)


old = contrast(P[0]); print("CHK      3 old", P[0].replace("\\", "/").split("/")[-1], "contrast", old[:, 0].round(4).tolist(), "mean brightness", old[:, 1].round(4).tolist()); bad = False
for p in P[1:]:
    n = contrast(p); q = n[:, 0] / old[:, 0]; good = q.mean() >= 1.6; bad |= not good; print("CHK", "PASS" if good else "FAIL", "3", p.replace("\\", "/").split("/")[-1], "contrast", n[:, 0].round(4).tolist(), "mean brightness", n[:, 1].round(4).tolist(), "ratio", q.round(2).tolist(), f"average {q.mean():.2f}, at least 1.6 wanted")
print("CHK_FAIL" if bad else "CHK_OK")
