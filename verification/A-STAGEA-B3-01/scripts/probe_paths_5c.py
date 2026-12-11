"""A-STAGEA-B3-01: derive the Unity probe paths (Blender x, y) for S5CProbe.cs from the layout (read-only, via _safe_layout), the 5C data and
data/r7_source_log.json (street-edge panels). Adapted from verification/A-STAGEA-B2-01/scripts/probe_paths_5b.py.
  streets   P (Rua Principal: A01, A04) and S1 (Rua da Volta: A02, A03, A05) clipped to the stretch within REACH m of the kiosks, ~2 m steps
  doors     every 5C door spur (far -2.6 / foot -1.4 / at the door -0.35 m, perpendicular to its wall: front, A01 back, A05 south side)
  counters  standing point 0.6 m in front of each counter hatch (A01, A05) -> 1.6 m back toward the street
  route     the PlayableSelfTestCompV2R1 route stretches passing A01 (x 21.45) and A05 (53.6, 12.6)-(53.9, 16.0)
  curbs     one path 0.476 m in front of every kept street-edge panel run (all 19 host groups), panel ends trimmed 0.10 m; curb_cross: 1.4 m out -> onto that line at the run middle
  shots     capture poses (player x, y, heading dx, dy, pitch)
Revision 1 (Owner Play Mode, 2026-12-12): A01-A03 removed (their street stretches, doors, counter stand and shots P01-P03 go with them;
P08 renamed to the opened west Rua Principal slope); new shot P09 of the rebuilt F02 floor-1 balcony from Rua S6.
    python probe_paths_5c.py --out verification/A-STAGEA-B3-01/data/probe_paths_5c.json"""
import json, math, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _safe_layout  # noqa: E402
L = _safe_layout.install(REPO)
from favela_res.core import OPEN  # noqa: E402
from favela_res.site import to_world  # noqa: E402
from favela_res.data import stagea_5c as D, stagea_5b as D5B, stagea_5a as D5A, cl08_pilot as DCL  # noqa: E402

out = Path(sys.argv[sys.argv.index("--out") + 1])
LOG = json.loads((REPO / "verification" / "A-STAGEA-B3-01" / "data" / "r7_source_log.json").read_text(encoding="utf-8"))
REACH = 9.0
STREETS = {"P": ("A04",), "S1": ("A05",)}
R = lambda p: (round(p[0], 2), round(p[1], 2))  # noqa: E731


def centre(uid):
    u = D.U[uid]
    return D.UW(uid, u["W"] / 2, u["D"] / 2)


def resample(pts, step=2.0):
    o = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / step))
        o += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return o


res = {"streets": {}, "doors": {}, "counters": {}, "route": {}, "curbs": {}, "curb_cross": {}}
for st in L.STREETS:
    if st.id not in STREETS:
        continue
    pts = [tuple(map(float, p)) for p in st.pts]
    for h in STREETS[st.id]:                     # one stretch per kiosk (P covers A01 and A04 40 m apart)
        c = centre(h)
        keep = [i for i, p in enumerate(pts) if math.dist(p, c) <= REACH]
        seg = pts[min(keep):max(keep) + 1]
        res["streets"][f"{st.id}_{h}"] = [R(p) for p in resample(seg)]

for uid in D.IDS:
    u = D.U[uid]
    Wd, Dd = u["W"], u["D"]
    for side, ops in u["floors"][0]["ops"].items():
        for uu, key in ops:
            if OPEN[key]["kind"] != "door":
                continue
            m = uu + OPEN[key]["w"] / 2
            if side == "front":
                loc = [(m, -t) for t in (2.6, 1.4, 0.35)]
            elif side == "back":
                loc = [(m, Dd + t) for t in (2.6, 1.4, 0.35)]
            elif side == "right":
                loc = [(Wd + t, m) for t in (2.6, 1.4, 0.35)]
            else:
                loc = [(-t, m) for t in (2.6, 1.4, 0.35)]
            res["doors"][f"{uid}_{side}_{key}"] = [R(D.UW(uid, *p)) for p in loc]
    for uu, key in u["floors"][0]["ops"].get("front", []):
        if OPEN[key]["kind"] == "counter":
            m = uu + OPEN[key]["w"] / 2
            res["counters"][uid] = [R(D.UW(uid, m, -t)) for t in (1.6, 0.6)]

ROUTE = D.ROUTE
res["route"]["route_A01"] = [R(p) for p in ROUTE[3:9]]           # (23.4,16.3) -> (21.45,16.0) -> (21.45,13.5) -> (21.5,10.6) -> (34.0,10.4)
res["route"]["route_A05"] = [R(p) for p in ROUTE[16:24]]         # (47.2,10.9) -> (53.6,12.6) -> (53.9,16.0) -> (53.9,18.2) -> (48.0,18.2)

HOSTS = {u["id"]: u for u in DCL.UNITS + D5A.UNITS + D5B.UNITS + D.UNITS}
E = D.EDGE
y_c = -(0.02 + E["gap"] + E["width"] + 0.29)                      # = -0.476 m: capsule (r 0.30) side 0.18 m off the plinth face, above the curb
for uid, e in LOG["street_edge"].items():
    if not e["panels"]:
        continue
    u = HOSTS[uid]
    runs, cur = [], None                                            # contiguous runs of kept panels
    for p in sorted(e["panels"], key=lambda r: r["x"][0]):
        if cur and abs(p["x"][0] - cur[1]) < 1e-3:
            cur[1] = p["x"][1]
        else:
            cur = [p["x"][0], p["x"][1]]
            runs.append(cur)
    for k, (a, b) in enumerate(runs):
        a, b = a + 0.10, b - 0.10
        if b - a < 0.2:
            continue
        n = max(1, round((b - a) / 0.5))
        res["curbs"][f"{uid}_run{k}"] = [R(to_world(u, a + (b - a) * i / n, y_c)) for i in range(n + 1)]
        m = (a + b) / 2                                             # step-on walk: 1.4 m out in the street -> onto the curb line
        res["curb_cross"][f"{uid}_run{k}"] = [R(to_world(u, m, -1.4)), R(to_world(u, m, y_c))]


def stand(sid, h, k):
    """street point k samples (~2 m each) from the one nearest h's centre, heading to h's centre"""
    pts = res["streets"][sid]
    c = centre(h)
    i = min(range(len(pts)), key=lambda j: math.dist(pts[j], c))
    q = pts[max(0, min(len(pts) - 1, i + k))]
    return [q[0], q[1], round(c[0] - q[0], 2), round(c[1] - q[1], 2)]


a0, a1 = D.KEY_VIEWS["Plaza -> landmark"]
r0, r1 = D.KEY_VIEWS["Rua do Alto -> landmark"]
c04 = centre("A04")
c05 = centre("A05")
res["shots"] = {
    "P04_A04_rerouted_cable_P": [47.2, 9.5, -1.0, -0.55, -8],
    "P05_A05_route_Mercadinho_stair_foot": [54.5, 10.8, -1.0, 0.95, 4],
    "P06_street_edge_curb_closeup": None,
    "P07_wide_plaza_landmark": [a0[0], a0[1], round(a1[0] - a0[0], 2), round(a1[1] - a0[1], 2), 0],
    "P08_wide_rua_principal_west_slope": [30.5, 10.95, -1.0, 0.25, 2],
}
# curb close-up: the longest curb run in front of a 5C/5B host near a street, looking along it
best = max(((k, v) for k, v in res["curbs"].items()), key=lambda kv: math.dist(kv[1][0], kv[1][-1]))
k, v = best
p0, p1 = v[0], v[-1]
dx, dy = p1[0] - p0[0], p1[1] - p0[1]
ln = math.hypot(dx, dy)
res["shots"]["P06_street_edge_curb_closeup"] = [round(p0[0] - dx / ln * 1.5, 2), round(p0[1] - dy / ln * 1.5, 2), round(dx / ln, 2), round(dy / ln, 2), 18]
res["curb_closeup_run"] = k
# Revision 1: F02 floor-1 balcony from Rua S6 (S6 point ~4 m along the street from the balcony, heading to the balcony centre, looking up)
uf = D5B.U["F02"]
bf = uf["balcony"]
bc = to_world(uf, (bf["x0"] + bf["x1"]) / 2, -bf["depth"] / 2)
s6 = resample([tuple(map(float, p)) for p in next(st for st in L.STREETS if st.id == "S6").pts], 1.0)
i6 = min(range(len(s6)), key=lambda j: math.dist(s6[j], bc))
q6 = s6[max(0, min(len(s6) - 1, i6 + 4))]
res["shots"]["P09_F02_balcony_S6"] = [round(q6[0], 2), round(q6[1], 2), round(bc[0] - q6[0], 2), round(bc[1] - q6[1], 2), -14]
out.write_text(json.dumps(res, indent=1), encoding="utf-8")
_safe_layout.check(REPO)
print("PROBE_PATHS", json.dumps({k: (len(v) if isinstance(v, dict) else v) for k, v in res.items()}))
