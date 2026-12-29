# A-SCENE1-LOT-01, scope item 1: turns the pairs found by check_flicker.py on the last delivery into data/flicker_fix.json, the list of points that S1Lot.cs moves in mesh copies of the test scene.
# python make_flicker_fix.py DUMP PAIRS.npz OUT.json     One part of each pair comes forward: 3 cm for beam and rail ends, 5 mm for sills, slabs, and trims.
import sys, csv, json, collections, numpy as np
D, PAIRS, OUT = sys.argv[1:4]
ORDER = ["M_B2_Wood", "M_B2_Metal_Dark", "M_B2_ConcreteSill", "M_S1_White_Trim_Low", "M_B2_PVC", "M_Fabric_Red", "M_Plastic_OffWhite", "Iron_Rust", "Cement_Grey", "M_S1_Concrete", "M_B2_Plinth", "M_B2_Concrete", "M_Concrete_Cast", "M_B2_Corrugated"]      # the first one of the two moves
FAR = {"M_B2_Wood": .03, "M_B2_Metal_Dark": .03}; NEAR = .005; LESS = {("S1_LaneLow_R1/S1_D1_Structure", "M_S1_Concrete"): .003, ("S1_EdgeTop_05", "Iron_Rust"): .0075, ("NEW_S2_Structure", "M_B2_Concrete"): .0075}      # its trim stood 1 mm in front of it and moves 5 mm: both may not end in one plane. The last two would come within 1 mm of the next part
T = np.fromfile(D + "/tris.bin", "<f4").reshape(-1, 3, 3).astype("f8"); part = {}
for r in csv.reader(open(D + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE):
    if r[1] == "1" and r[8] == "1" and int(r[4]):
        o = int(r[3])
        for s in r[6].split(";"):
            if s: n, m = s.split(":"); part.setdefault((r[0], m), []).append(T[o:o + int(n)]); o += int(n)
z = np.load(PAIRS); move = collections.defaultdict(lambda: collections.defaultdict(list)); key = lambda p: tuple(np.round(p, 3)); done = {}
for tri, nrm, obj, mat in zip(z["tri"], z["normal"], z["obj"], z["mat"]):
    k = min((0, 1), key=lambda i: ORDER.index(mat[i]) if mat[i] in ORDER else 99); assert mat[k] in ORDER, mat; K = (str(obj[k]), str(mat[k]))
    if K not in done:                                            # points that hang together through triangles
        t = np.concatenate(part[K]); up = {}
        def root(a):
            while up.setdefault(a, a) != a: a = up[a]
            return a
        for q in t:
            a, b, c = (root(key(p)) for p in q); up[b] = a; up[root(c)] = root(a)
        g = collections.defaultdict(set)
        for q in t:
            for p in q: g[root(key(p))].add(key(p))
        done[K] = (root, g)
    root, g = done[K]; n = nrm[k]
    for p in g[root(key(tri[k][0]))]:
        if abs((np.array(p) - tri[k][0]) @ n) < .0012 and not any(n @ m > .999 for m in move[K][p]): move[K][p].append(n)
out = []
for (o, m), pts in sorted(move.items()):
    d = LESS.get((o, m), LESS.get((o.split("/")[-1], m), FAR.get(m, NEAR))); out.append(dict(obj=o, material=m, metres=d, points=[dict(p=[round(float(c), 4) for c in p], d=[round(float(c), 5) for c in np.linalg.lstsq(np.array(v), np.full(len(v), d), rcond=.2)[0]]) for p, v in sorted(pts.items())]))
for q in out:                                                    # the underside of this pillar lay 1 mm above that of the bricks beside it
    if q["obj"].endswith("S1_Pillar_1"):
        for k in q["points"]: k["d"][2] += .002 if abs(k["p"][2] - 2.401) < 1e-3 else 0
json.dump(dict(note="Blender metres. Points of old parts that lay in the plane of their neighbour, and how far they come forward in the mesh copy of the test scene.", parts=out), open(OUT, "w", encoding="utf8", newline="\n"), indent=None, separators=(",", ":"))
for q in out: print(q["obj"].split("/")[-1], q["material"], len(q["points"]), "points,", q["metres"], "m, farthest", max(float(np.linalg.norm(p["d"])) for p in q["points"]))
