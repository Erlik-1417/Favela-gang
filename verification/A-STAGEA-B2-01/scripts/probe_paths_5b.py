"""A-STAGEA-B2-01: derive the Unity probe paths (Blender x, y) for S5BProbe.cs from the layout (read-only, via _safe_layout) and the 5B data.
Street centre lines S2/S8/S3 (C01-C04), S5/S10 (E01-E03), A4/S6 (F01-F02) clipped to the stretch within REACH m of the batch homes, resampled
every ~2 m; entrance spurs (far -2.6, foot -1.4, at the door -0.35 m; recessed doors up to recess - 0.35 m) per home.
    blender -b --factory-startup --python-exit-code 1 --python probe_paths_5b.py -- --out verification/A-STAGEA-B2-01/data/probe_paths_5b.json"""
import json, math, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _safe_layout  # noqa: E402
L = _safe_layout.install(REPO)
from favela_res.core import OPEN  # noqa: E402
from favela_res.data import stagea_5b as D  # noqa: E402

out = Path(sys.argv[sys.argv.index("--out") + 1])
REACH = 9.0
STREETS = {"S2": ("C01", "C02"), "S8": ("C03",), "S3": ("C04",), "S5": ("E01",), "S10": ("E02", "E03"), "A4": ("F01",), "S6": ("F02",)}


def centre(uid):
    u = D.U[uid]
    return D.UW(uid, u["W"] / 2, u["D"] / 2)


def resample(pts, step=2.0):
    o = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / step))
        o += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return o


res = {"streets": {}, "doors": {}}
for st in L.STREETS:
    if st.id not in STREETS:
        continue
    cs = [centre(h) for h in STREETS[st.id]]
    pts = [tuple(map(float, p)) for p in st.pts]
    keep = [i for i, p in enumerate(pts) if min(math.dist(p, c) for c in cs) <= REACH]
    seg = pts[min(keep):max(keep) + 1]
    res["streets"][st.id] = [(round(x, 2), round(y, 2)) for x, y in resample(seg)]

for uid in D.IDS:
    u = D.U[uid]
    if uid == "E01":
        ch = D.CHAMFER
        w = OPEN["door"]["w"]
        dc = (ch["B"][0] + ch["ux"][0] * (ch["door"]["u"] + w / 2), ch["B"][1] + ch["ux"][1] * (ch["door"]["u"] + w / 2))
        rec = ch["door"]["recess"]
        pts = [(dc[0] + ch["uy"][0] * t, dc[1] + ch["uy"][1] * t) for t in (-2.6, -1.4, -0.35, rec - 0.35)]
    else:
        ops = u["floors"][0]["ops"]["front"]
        k = next(i for i, (uu, key) in enumerate(ops) if key == "door")
        uu, key = ops[k]
        x = uu + OPEN[key]["w"] / 2
        rec = {round(r["u"], 3): r["depth"] for r in u.get("entrance_recess", [])}.get(round(uu, 3))
        ys = (-2.6, -1.4, -0.35) + ((rec - 0.35,) if rec else ())
        pts = [(x, y) for y in ys]
    res["doors"][uid] = [tuple(round(c, 2) for c in D.UW(uid, *p)) for p in pts]
# far point: 0.5 m beyond the street centre line along the entrance axis (max 2.6 m), so it never lands on a home across a narrow street
HOME_STREET = {h: sid for sid, hs in STREETS.items() for h in hs}


def seg_cross(p, q, a, b):
    d1, d2 = (q[0] - p[0], q[1] - p[1]), (b[0] - a[0], b[1] - a[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-9:
        return None
    t = ((a[0] - p[0]) * d2[1] - (a[1] - p[1]) * d2[0]) / den
    u = ((a[0] - p[0]) * d1[1] - (a[1] - p[1]) * d1[0]) / den
    return t if 0 <= t <= 1 and 0 <= u <= 1 else None


res["far_rule"] = {}
for h, pts in res["doors"].items():
    door, far = pts[2], pts[0]                                      # -0.35 and -2.6
    L0 = math.dist(door, far)
    st = res["streets"][HOME_STREET[h]]
    ts = [t for a_, b_ in zip(st, st[1:]) for t in [seg_cross(door, far, a_, b_)] if t is not None]
    if ts:
        reach = min(L0, min(ts) * L0 + 0.5)
        k = reach / L0
        nf = (round(door[0] + (far[0] - door[0]) * k, 2), round(door[1] + (far[1] - door[1]) * k, 2))
        if reach + 0.35 < 2.6 - 1e-6:
            rest = pts[1:] if math.dist(door, pts[1]) < reach - 0.2 else pts[2:]
            res["doors"][h] = [nf] + rest
            res["far_rule"][h] = round(reach + 0.35, 2)

# side of each street the homes stand on (+1 = right of the walking direction, as S5BProbe.Offset)
res["sides"] = {}
for sid, homes in STREETS.items():
    pts = res["streets"][sid]
    sides = set()
    for h in homes:
        f = res["doors"][h][1]
        i = min(range(len(pts) - 1), key=lambda j: math.dist(pts[j], f))
        dx, dy = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
        sides.add(1 if (f[0] - pts[i][0]) * dy - (f[1] - pts[i][1]) * dx > 0 else -1)
    res["sides"][sid] = sorted(sides)


def stand(sid, h, k):
    """street point k samples (~2 m each) from the one nearest h's entrance foot, heading to the entrance foot (mannequin in frame)"""
    pts = res["streets"][sid]
    f = res["doors"][h][1]
    i = min(range(len(pts)), key=lambda j: math.dist(pts[j], f))
    q = pts[max(0, min(len(pts) - 1, i + k))]
    return [q[0], q[1], round(f[0] - q[0], 2), round(f[1] - q[1], 2)]


a0, a1 = D.KEY_VIEWS["Rua do Alto -> landmark"]
res["shots"] = {"P01_S2_C01_C02": stand("S2", "C01", -3), "P02_S8_C03": stand("S8", "C03", 2), "P03_S3_C04": stand("S3", "C04", -2),
                "P04_RuaDoAlto_E01_landmark_sightline": [round(a0[0], 2), round(a0[1], 2), round(a1[0] - a0[0], 2), round(a1[1] - a0[1], 2)],
                "P05_S10_E02_E03": stand("S10", "E02", 4), "P06_A4_F01_rerouted_cable": stand("A4", "F01", 3),
                "P07_S6_F02": stand("S6", "F02", -2), "P08_skyline_S10_E02_E03_landmark": [49.12, 53.86, 8.88, 4.14]}
out.write_text(json.dumps(res, indent=1), encoding="utf-8")
_safe_layout.check(REPO)
print("PROBE_PATHS", json.dumps(res))
