# Criteria 2 to 4 and the sixteen puddle views. blender -b --factory-startup --python check_pictures.py -- SECOND_CAPTURES NOW_CAPTURES
# Pixels of the 1440 x 810 picture, origin top left. Values 0 to 255 as stored in the JPG.
import bpy, sys, os, numpy as np
S, N = sys.argv[sys.argv.index("--") + 1:]
def pic(p): i = bpy.data.images.load(p); w, h = i.size; a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); return a.reshape(h, w, 4)[::-1, :, :3] * 255
def say(ok, t): print("CHK", "    " if ok is None else "PASS" if ok else "FAIL", t)
A = "/../../A-SCENE1-CORNER-01/reference/approved_road.jpg"; H = os.path.dirname(os.path.abspath(__file__))
n = pic(N + "/road.jpg")[610:670, 470:770]; o = pic(S + "/road.jpg")[610:670, 470:770]; say(35 <= n.mean() <= 60, f"2 near puddle from the road: average {n.mean():.1f} (second delivery {o.mean():.1f}), RGB {n.mean((0, 1)).round(1)}")
n = pic(N + "/house.jpg")[754:765, 610:670].mean((0, 1)); o = pic(S + "/house.jpg")[754:765, 610:670].mean((0, 1)); say(n[0] / n[1] <= 1.25 and n.mean() >= 28, f"3 near puddle from the stair: R/G {n[0] / n[1]:.2f} (second delivery {o[0] / o[1]:.2f}), average {n.mean():.1f}, RGB {n.round(1)}")
for v in ("lane", "top", "house", "road", "stair", "back", "over2", "eye_wedge", "eye_wedge_child", "close_turquoise_S1_E3", "close_plaster_S5B_C02", "close_broken_edge_S1_E3"):
    if not os.path.exists(f"{N}/{v}.jpg"): continue
    a, b = pic(f"{S}/{v}.jpg"), pic(f"{N}/{v}.jpg"); d = np.abs(a - b).mean(2); k = d.reshape(9, 90, 16, 90).mean((1, 3)); y, x = np.unravel_index(k.argmax(), k.shape)
    say(d.mean() <= 2 if v in ("lane", "top", "house") else None, f"4 {v}: average difference {d.mean():.2f} over the whole picture, puddles included; average RGB change {(b - a).mean((0, 1)).round(2)}; worst 90 px square {k.max():.1f} at x {x * 90}, y {y * 90}")
# an average over the picture hides a small object that changed: list every connected group of 30 px squares that differs by more than 8
for v in ("lane", "top", "house", "road", "stair", "back", "over2", "eye_puddle", "eye_puddle_2", "eye_wedge", "eye_wedge_child", "close_turquoise_S1_E3", "close_plaster_S5B_C02", "close_broken_edge_S1_E3"):
    if not os.path.exists(f"{N}/{v}.jpg"): continue
    k = np.abs(pic(f"{S}/{v}.jpg") - pic(f"{N}/{v}.jpg")).mean(2).reshape(27, 30, 48, 30).mean((1, 3)); todo = {tuple(q) for q in np.argwhere(k > 8)}; out = []
    while todo:
        g = [todo.pop()]
        for y, x in g:
            for q in [(y + a, x + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]:
                if q in todo: todo.remove(q); g.append(q)
        ys, xs = zip(*g); out.append(f"x {min(xs) * 30}-{max(xs) * 30 + 30} y {min(ys) * 30}-{max(ys) * 30 + 30} (up to {max(k[q] for q in g):.0f})")
    say(None, f"places that changed, {v}: {'; '.join(sorted(out)) or 'none'}")
# puddle views: the strongest red and the darkest place inside the water. Water = pixels of the lane that changed clearly between the two deliveries, in the middle of the picture
for i in range(1, 5):
    for w in ("up", "down"):
        for e in ("child", "adult"):
            f = f"puddle_{i}_{w}_{e}.jpg"
            if not (os.path.exists(f"{N}/{f}") and os.path.exists(f"{S}/{f}")): continue
            a, b = pic(f"{S}/{f}"), pic(f"{N}/{f}"); m = np.zeros(b.shape[:2], bool); m[250:620, 330:1110] = True; m &= np.abs(a - b).mean(2) > 6
            if m.sum() < 500: say(None, f"{f}: too few changed pixels"); continue
            q = np.where(m[..., None], b, 0); t = lambda z: z[:810, :1440].reshape(81, 10, 144, 10, -1).mean((1, 3)); c = t(m.astype("f4"))[..., 0]; g = t(q)[c > .9] / c[c > .9][:, None]; L = g.mean(1); r = g[:, 0] / g[:, 1]
            say(L.min() >= 20 and r.max() <= 1.35, f"{f}: water average {b[m].mean():.0f}, darkest 10 px square {L.min():.0f}, strongest R/G {r.max():.2f} (second delivery: average {a[m].mean():.0f}, R/G {(a[m][:, 0].mean() / a[m][:, 1].mean()):.2f})")
