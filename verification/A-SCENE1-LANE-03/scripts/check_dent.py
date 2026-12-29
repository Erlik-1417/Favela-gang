# Criteria 4 and 5 on the ground beside the first stair. blender -b --factory-startup --python-exit-code 1 --python check_dent.py -- LAST_DUMP THIS_DUMP
# Heights on a 2 cm grid over x 20.7 to 22.0, y 15.2 to 15.75, visible and walking ground; slits along the south edge of the stair; the ground outside; and the changed ground itself: overlaps and facing.
import bpy, collections, csv, math, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D0, D1 = sys.argv[-2:]; ok = True; LAND = 2.436; FILL = ("TERRAIN_District_Zones_DentFill", "S1_Patch_1_DentFill"); GROUND = ("TERRAIN_", "S1_Patch_1", "S1_Stair1", "S1_LaneLow", "S1_STAIR"); np.set_printoptions(precision=3, suppress=True, linewidth=200)


def say(good, t):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t)


class Dump:
    def __init__(s, d, X=(20.0, 22.8), Y=(14.4, 16.6)):
        T = np.fromfile(d + "/tris.bin", "<f4").reshape(-1, 3, 3).astype(float); s.part = collections.defaultdict(lambda: np.zeros((0, 3, 3))); s.col = {}; s.see = {}
        for r in csv.reader(open(d + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE):
            n = r[0].split("/")[-1]
            if r[1] == "1" and int(r[4]) and n.startswith(GROUND) and not n.endswith(("_Shadow", "_Grass", "_Weeds")):
                t = T[int(r[3]):int(r[3]) + int(r[4])]; lo, hi = t.min(1), t.max(1); t = t[(hi[:, 0] > X[0]) & (lo[:, 0] < X[1]) & (hi[:, 1] > Y[0]) & (lo[:, 1] < Y[1]) & (hi[:, 2] > 1) & (lo[:, 2] < 3)]; s.part[n] = np.concatenate([s.part[n], t]); s.col[n], s.see[n] = bool(r[5]), r[8] == "1"
        s.visible, s.walking = s.tree(lambda n: s.see[n]), s.tree(lambda n: s.col[n])

    def tree(s, want):
        names = [n for n in s.part if want(n) and len(s.part[n])]; t = np.concatenate([s.part[n] for n in names]); who = [n for n in names for _ in range(len(s.part[n]))]; return BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t) * 3).reshape(-1, 3).tolist()), who


def top(tree, x, y, z=2.9):                                       # (height, object) of the first surface below z
    h = tree[0].ray_cast(Vector((x, y, z)), Vector((0, 0, -1)), 3); return (h[0].z, tree[1][h[2]]) if h[0] else (math.nan, "nothing")


old, new = Dump(D0), Dump(D1); assert all(len(new.part[n]) > 100 for n in FILL), "the filled ground is not in the dump"; assert new.see["S1_Stair1"] and new.col["S1_Stair1_Walk"] and not any(n.endswith("_Shadow") for n in new.part)
X, Y = np.arange(20.70, 22.0005, .02), np.arange(15.20, 15.7505, .02); e = .0007                         # a hair beside the round numbers, where the old meshes have their edges
for name, a, b in (("visible", old.visible, new.visible), ("walking", old.walking, new.walking)):
    H = np.array([[top(b, x + e, y + e) for x in X] for y in Y], object); Z, W = H[..., 0].astype(float), H[..., 1]; say(not np.isnan(Z).any(), f"4 {name}: {Z.size} grid points, without ground {np.isnan(Z).sum()}, on top {dict(collections.Counter(W.ravel()))}")
    P = [top(b, x, 15.647)[0] for x in np.arange(21.15 + e, 21.985, .01)]; say(LAND - .020 <= min(P) and max(P) <= LAND + .015, f"4 {name}: along y = 15.65 from x 21.15 to 22.0 {(min(P) - LAND) * 100:+.2f} to {(max(P) - LAND) * 100:+.2f} cm against the landing (2.436), -2.0 to +1.5 allowed; before {(min(top(a, x, 15.647)[0] for x in np.arange(21.15 + e, 21.985, .01)) - LAND) * 100:+.1f}")
    r = np.arange(20.90, 21.1505, .01); R = np.array([top(b, x + e, 15.647)[0] for x in r]); fit = np.interp(r, (20.90, 21.15), (R[0], R[-1])); say(abs(R[0] - 2.31) < .03 and np.abs(R - fit).max() < .01 and (np.diff(R) > 0).all(), f"4 {name}: ramp from {R[0]:.3f} at x 20.90 to {R[-1]:.3f} at x 21.15, off a straight line at most {np.abs(R - fit).max() * 1000:.1f} mm, always rising")
    up = max(np.abs(np.diff(Z, axis=0)).max(), np.abs(np.diff(Z, axis=1)).max(), np.abs(Z[1:, 1:] - Z[:-1, :-1]).max(), np.abs(Z[1:, :-1] - Z[:-1, 1:]).max()); g = Z[Y < 15.645]; say(up <= .18, f"4 {name}: largest rise between neighbouring points {up * 100:.1f} cm (18 allowed), on the ground south of the stair {max(np.abs(np.diff(g, axis=0)).max(), np.abs(np.diff(g, axis=1)).max()) * 100:.1f} cm")
    s = np.array([[top(b, x + e, y)[0] for y in np.arange(15.32, 15.645, .04)] for x in np.arange(20.90, 21.6, .04)]); d2 = np.abs(np.diff(s, 2, axis=1)).max(); say(d2 < .02, f"4 {name}: from the edge to the south, x 20.90 to 21.6, largest bend over 4 cm {d2 * 1000:.1f} mm")
    # slits: 2 mm steps across the edge of the stair; a slit is a run where the top lies more than 2.5 cm below what stands on both sides within 6 cm and below the lowest tread or landing there, so that a worn corner of the stair itself is no slit
    worst = (0, 0); stand = lambda x: min(top(b, x + d, 15.80)[0] for d in (-.03, 0, .03)); ys = np.arange(15.58, 15.72, .002)
    for x in np.arange(20.30, 22.0, .01):
        z = np.array([top(b, x + e, y + .0003)[0] for y in ys]); z = np.where(np.isnan(z), -9, z); low = np.array([z[i] < min(z[max(i - 30, 0):i + 1].max(), z[i:i + 31].max()) - .025 for i in range(len(z))]) & (z < stand(x) - .025); run = m = 0
        for q in low: run = run + 1 if q else 0; m = max(m, run)
        if m * .002 > worst[0]: worst = (m * .002, round(x, 2))
    say(worst[0] <= .010, f"4 {name}: widest slit between ground and stair along y = 15.65, x 20.3 to 22.0: {worst[0] * 1000:.0f} mm {'at x ' + str(worst[1]) if worst[0] else ''}")
    # everything outside x 20.7 to 21.6, y 15.2 to 15.7 as it was
    q = [(x, y) for x in np.arange(20.21, 22.79, .02) for y in np.arange(14.41, 16.59, .02) if not (20.70 <= x <= 21.60 and 15.20 <= y <= 15.70)]; d = [(abs(p[0] - r[0]), k) for k in q for p, r in ((top(a, *k), top(b, *k)),) if not (math.isnan(p[0]) and math.isnan(r[0]))]; w = max(d); say(w[0] < 1e-4 and len(d) > 5000, f"4 {name}: {len(d)} points outside the area, largest change {w[0] * 1000:.3f} mm")
    j = [(abs(top(b, *p)[0] - top(b, *r)[0]), p) for t in np.arange(.004, .9, .004) for p, r in ([((20.70 + t, 15.1995), (20.70 + t, 15.2005))] + ([((20.6995, 15.20 + t), (20.7005, 15.20 + t)), ((21.5995, 15.20 + t), (21.6005, 15.20 + t))] if t < .44 else []))]; w = max(j); say(w[0] < .0015, f"5 {name}: largest step over the open edges of the filled piece, 0.5 mm on both sides: {w[0] * 1000:.2f} mm at {tuple(round(c, 3) for c in w[1])}")
over = lambda m: np.array([top(m.visible, x + e, y + e)[0] - top(m.walking, x + e, y + e)[0] for x in np.arange(20.7, 21.6, .02) for y in np.arange(15.2, 15.64, .02)]); u, v = over(old), over(new); say(v.min() > .005 and v.max() <= u.max(), f"4 visible minus walking on the filled piece {v.min() * 100:.2f} to {v.max() * 100:.2f} cm, before {u.min() * 100:.2f} to {u.max() * 100:.2f}")
# overlaps: triangles of the filled pieces against every visible or walking ground triangle: same plane within 1 mm, same side, common area
fill = [(n, t) for n in FILL for t in new.part[n]]; near = [(n, t) for n in new.part if (new.see[n] or new.col[n]) and not n.endswith("_Walk") for t in new.part[n] if (t.max(0) > (20.68, 15.18, 1.9)).all() and (t.min(0) < (21.62, 15.70, 2.7)).all()]; A = np.array([t for _, t in near]); N = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); L = np.linalg.norm(N, axis=1); N = N / np.maximum(L, 1e-12)[:, None]; pairs = collections.Counter()


def common(a, b):                                                 # area of the intersection of two triangles in a plane
    s = lambda t: t if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) > (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) else t[::-1]; p, b = list(s(a)), s(b)
    for i in range(3):
        u, w = b[i], b[(i + 1) % 3]; o = []; f = lambda q: (w[0] - u[0]) * (q[1] - u[1]) - (w[1] - u[1]) * (q[0] - u[0])
        for k in range(len(p)):
            c, d = p[k], p[(k + 1) % len(p)]; fc, fd = f(c), f(d)
            if fc >= 0: o.append(c)
            if fc * fd < 0: o.append(c + (d - c) * fc / (fc - fd))
        p = o
        if len(p) < 3: return 0
    return abs(sum(p[k][0] * p[(k + 1) % len(p)][1] - p[(k + 1) % len(p)][0] * p[k][1] for k in range(len(p)))) / 2


lo, hi = A.min(1), A.max(1); start = {n: next(i for i, (m, _) in enumerate(near) if m == n) for n in FILL}
for n in FILL:
    for i in range(start[n], start[n] + sum(m == n for m, _ in near)):
        if L[i] < 1e-9: continue
        k = np.nonzero((N @ N[i] > .999) & (lo <= hi[i] + .001).all(1) & (hi >= lo[i] - .001).all(1) & (L > 1e-9))[0]; ax = np.argsort(np.abs(N[i]))[:2]
        for j in k:
            if j == i or (near[j][0] in FILL and j < i): continue
            if max(abs((A[j] - A[i][0]) @ N[i])) < .001 and common(A[i][:, ax], A[j][:, ax]) > 1e-7: pairs[tuple(sorted((n, near[j][0])))] += 1
say(not pairs, f"5 overlapping coplanar pairs (within 1 mm, same side) on the changed ground: {sum(pairs.values())} {dict(pairs)}; {len(fill)} triangles tested against {len(near)}")
# facing: tops look up, the closed edge looks to the stair, and rays from eye height all round meet no back face
F = np.array([t for _, t in fill]); n = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); good = (n[:, 2] < -1e-12) | ((np.abs(n[:, 2]) <= 1e-9) & (n[:, 1] < 0)); alt = (n[:, 2] > 1e-12) | ((np.abs(n[:, 2]) <= 1e-9) & (n[:, 1] > 0)); hand = "Unity" if good.sum() > alt.sum() else "Blender"; good = good if hand == "Unity" else alt; say(good.all(), f"5 wrong-facing triangles {(~good).sum()} of {len(good)}")
r = np.random.default_rng(3); back, hit, sg = [], 0, -1 if hand == "Unity" else 1
for _ in range(60000):
    o = np.array([r.uniform(20.3, 22.4), r.uniform(14.6, 16.9), r.uniform(2.75, 4.0)]); q = np.array([r.uniform(20.7, 21.6), r.uniform(15.2, 15.68), r.uniform(2.2, 2.45)]); h = new.visible[0].ray_cast(Vector(o), Vector(q - o).normalized(), 6)
    if h[0] and new.visible[1][h[2]] in FILL: hit += 1; back += [tuple(round(c, 3) for c in h[0])] if h[1].dot(Vector(q - o)) * sg > 1e-5 else []
say(hit > 5000 and not back, f"5 {hit} rays from eye height that meet the filled ground, on a back face {len(back)} {back[:4]}")
print("CHK_OK" if ok else "CHK_FAIL")
