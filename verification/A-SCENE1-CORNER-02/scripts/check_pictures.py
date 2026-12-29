# Criteria 7 to 9: average colours in the captures. blender -b --factory-startup --python check_pictures.py -- FIRST_CAPTURES NOW_CAPTURES APPROVED_TOP
# Regions in pixels of the 1440 x 810 picture, origin top left. Wall regions of criterion 7: plain paint without window, meter or door.
import bpy, sys, numpy as np
F, N, T = sys.argv[sys.argv.index("--") + 1:]
def avg(p, x0, x1, y0, y1): i = bpy.data.images.load(p, check_existing=True); w, h = i.size; a = np.array(i.pixels[:], "f4").reshape(h, w, 4)[::-1][round(y0 * h / 810):round(y1 * h / 810), round(x0 * w / 1440):round(x1 * w / 1440), :3]; return a.mean((0, 1)) * 255
def say(ok, t): print("CHK", "PASS" if ok else "FAIL", t)
for n, r in (("turquoise wall, upper paint", (200, 420, 40, 440)), ("turquoise wall, whole", (0, 420, 20, 440)), ("white wall", (1140, 1300, 180, 470))): a, b = avg(F + "/lane.jpg", *r), avg(N + "/lane.jpg", *r); say(np.abs(a - b).max() <= 8, f"7 {n} {r}: first {a.round(1)}, now {b.round(1)}, largest difference {np.abs(a - b).max():.1f}")
a, b, c = (avg(p, 280, 400, 330, 560) for p in (F + "/top.jpg", N + "/top.jpg", T)); q = b / b[0]; say(.75 <= q[1] <= .86 and .45 <= q[2] <= .60, f"8 slanted house: now {b.round(1)}, G/R {q[1]:.3f}, B/R {q[2]:.3f}; first {a[1] / a[0]:.3f}, {a[2] / a[0]:.3f}; approved {c[1] / c[0]:.3f}, {c[2] / c[0]:.3f}")
a, b, c = (avg(p, 735, 790, 560, 590).mean() for p in (F + "/top.jpg", N + "/top.jpg", T)); say(b >= 45, f"9 wedge: now {b:.1f}, first {a:.1f}, approved {c:.1f}")
