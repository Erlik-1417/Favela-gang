"""Data set: Objective 5 Batch 5A, attached residential clusters CL01 (B01-B02), CL03 (B03-B04), CL10 (D05-D06), A-STAGEA-B1-01.

Source of truth: plans/stageA_plot_plan_r2.json (origin, axes, W/D, FFL, annex polygon) + the Owner-approved A-STAGEA-PLAN-01 blueprint
(verification/A-STAGEA-PLAN-01/README.md, decisions D-1..D-8 = Option a) + the A-STAGEA-B1-01 brief:
  CL01  B01 Old_plastered 2F (PlasterOld_Coral ground, raw Brick upper, parapet + stairhouse, 0.22 m rear cut -> rear_drain),
        B02 D_row 3F narrow through-block (PlasterInc_Sage ground, Brick upper, laje + tank + laundry, blank back wall on S11, 0.36 m rear
        cut -> rear_drain) + its R2 side-right 1F corrugated annex at floor 1.72.
  CL03  B03 D_low 1F shop/kiosk front (PlasterOld_Turq + Shutter_Steel roll, rough parapet + starter rebar),
        B04 D_row 2F (PlasterInc_Ochre ground, front laje terrace, Tank_Blue on a stand, blank empena above B03, stepped base course);
        D-7: the 0.77 m sliver between B03 and the V2 S2 external stair is closed as a gated drainage gap (front gate + rear wall).
  CL10  D05 Old_plastered 2F (PlasterOld_White, Blue trims: parapet / stair house / doors; 3 risers), D06 D_row 2F narrow (PlasterInc_Pink).
        D-3 (a): the sub-0.9 m slivers between D05 and the as-built CL08 cluster are closed with CL08 tools:
          * masonry infill of the 0.85-1.1 m corridor between D05's back wall and the CL08 D02 / D01 back walls (top 5.80 m, kept below
            the lowest CL08 rear-window frame at 5.94 m, 0.03 m clear of every CL08 face);
          * quintal wall + gate between D05's left wall and the CL08 D03 side annex, enclosing the yard in front of the D03 rear annex,
            with a ground-floor D05 yard door (door80 + outward steps) opening into it (CL08 D04 lesson);
          * the remaining pocket behind the yard pinch (D05 left wall / D02 back wall / D03 rear annex drain) is the as-built back yard of
            the CL08 D03 rear annex, reached by that annex's existing back door80; the infill closes its sliver link to the D06 beco.
          No lean-to is built: every lean-to footprint here would cover the CL08 D03 rear-annex back door / window or the CL08 D01 / D02
          rear windows (A-STAGEA-B1-01 report, closure note).
        D06 keeps the 1.49 m beco to the CL08 D01 side annex open.
Unit specs come from families.* ; Batch 5A changes are data patches on those specs (families.py unchanged). Deterministic.
"""
import json
import math
from pathlib import Path

from .. import families as F
from ..annex import project, sub, add, mul, norm, dot, Frame
from ..core import OPEN
from ..unit import M

ROOT = Path(__file__).resolve().parents[3]
PLAN = json.loads((ROOT / "plans" / "stageA_plot_plan_r2.json").read_text(encoding="utf-8"))
IDS = ("B01", "B02", "B03", "B04", "D05", "D06")
P = {p["id"]: p for p in PLAN["plots"] if p["id"] in IDS}
CL08P = {p["id"]: p for p in PLAN["plots"] if p["id"] in ("D01", "D02", "D03")}
PREFIX = "S5A_"
COLLECTION = "NEW_STAGEA_5A"
T = 0.15
CLUSTERS = dict(CL01=("B01", "B02"), CL03=("B03", "B04"), CL10=("D05", "D06"))
PARTY_PAIRS = [("B01", "B02"), ("B03", "B04"), ("D05", "D06")]


def _base(pid, spec):
    p = P[pid]
    spec.update(origin=tuple(p["origin"]), theta=p["angle_deg"], plan_ffl=p["ffl_m"], plot=pid)
    return spec


def W(pid, lx, ly):
    """plot-local metres -> world xy (plan frame: x along the front, y toward the back)"""
    p = P[pid]
    o, X, Y = p["origin"], p["x_axis"], p["y_axis"]
    return (o[0] + lx * X[0] + ly * Y[0], o[1] + lx * X[1] + ly * Y[1])


def LOC(pid, q):
    p = P[pid]
    d = sub(q, p["origin"])
    return dot(d, p["x_axis"]), dot(d, p["y_axis"])


def _door_u(pid, key="door"):
    """front door u from the Plot Plan R2 door_q (door centre at door_q * W)"""
    return round(P[pid]["door_q"] * P[pid]["bld_W"] - OPEN[key]["w"] / 2, 2)


# ------------------------------------------------------------------------------------------------ CL01 / Rua S12
def _b01():
    u = F.old_plastered("B01", 5.4, 5.0, party=("right",), k=1)               # k=1 -> PlasterOld_Coral ground floor
    f0, f1 = u["floors"]
    f0["ops"]["front"] = [(0.45, "win"), (1.95, "win_s"), (_door_u("B01"), "door")]   # door at door_q 0.70
    f0["ops"]["back"] = [(1.2, "win_s"), (3.2, "win_hi")]                    # no back door: terrain 0.22 m above FFL at the back
    f1["mats"] = M("Brick", "Brick", "Brick", "Brick")                       # raw brick upper floor
    u["roof"]["parapet"] = ("Brick", 1.0, True)
    u["roof"]["stairhouse"]["mat"] = "Brick"
    u["rear_drain"] = dict(width=0.32)                                       # 0.22 m rear cut: upstand + channel (0.32: clear of Rua S11)
    u["steps_clear_plinth"] = True
    u["extras"]["meter"] = F._free_spot(5.4, f0["ops"]["front"])
    return _base("B01", u)


def _b02():
    u = F.d_row("B02", 4.6, 7.6, storeys=3, party=("left",), k=0)             # k=0 -> PlasterInc_Sage ground floor
    f0, f1, f2 = u["floors"]
    f0["ops"]["front"] = [(0.3, "win_s"), (_door_u("B02"), "door"), (3.35, "win_hi")]   # one street door to the stair (2 flats)
    for f in (f0, f1, f2):
        f["ops"]["back"] = []                                                # through-block: blank back wall on Rua S11
    f0["ops"]["right"] = []                                                  # the side-right annex covers y 1.0-7.6
    u["roof"]["tank"] = (1.1, 6.35)
    u["roof"]["laundry"] = (0.6, 0.8, 3.6, 2.6)
    u["rear_drain"] = dict(width=0.40)                                       # 0.36 m rear cut toward S11
    u["steps_clear_plinth"] = True
    u["extras"]["meter"] = F._free_spot(4.6, f0["ops"]["front"])
    return _base("B02", u)


# ------------------------------------------------------------------------------------------------ CL03 / Rua Principal
def _b03():
    u = F.d_low("B03", 5.0, 5.8, party=("right",), shop=True, sign=None, k=0)   # k=0 -> PlasterOld_Turq front, roll = Shutter_Steel
    f0 = u["floors"][0]
    f0["ops"]["front"] = [(0.4, "roll"), (3.2, "door")]
    u["steps_clear_plinth"] = True
    u["extras"]["meter"] = F._free_spot(5.0, f0["ops"]["front"])
    return _base("B03", u)


def _b04():
    u = F.d_row("B04", 6.6, 5.8, storeys=2, party=("left",), k=1)             # k=1 -> PlasterInc_Ochre ground floor
    f0, f1 = u["floors"]
    f0["ops"]["front"] = [(0.45, "win"), (_door_u("B04"), "door"), (4.6, "win")]
    f1["rect"] = (0.0, 1.8, 6.6, 5.8)                                        # front laje terrace 1.8 m
    f1["ops"] = dict(front=[(0.6, "door80"), (2.0, "win"), (4.3, "win_xs")], back=f1["ops"]["back"],
                     right=F._side_ops(4.0 - 2 * T, ["win_xs"]))
    u["terrace"] = dict(kind="brick", h=0.95, rough=True)
    u["roof"].pop("laundry", None)
    u["roof"]["laundry_level"] = (1, 0.6, 0.4, 4.0, 1.4)                    # lines on the terrace
    u["steps_clear_plinth"] = True
    u["extras"]["meter"] = F._free_spot(6.6, f0["ops"]["front"])
    u["stepped_base"] = dict(sides=("back", "right"), outset=0.08, rise=0.30)  # builder: lower plinth course where the plinth is 0.68 m
    return _base("B04", u)


# ------------------------------------------------------------------------------------------------ CL10 / Rua S4
D05_YARD_DOOR_U = 0.75


def _d05():
    u = F.old_plastered("D05", 6.6, 6.2, party=("right",), k=2)               # k=2 -> PlasterInc_Blue trims (parapet, stair house)
    f0, f1 = u["floors"]
    f0["mats"] = M("PlasterOld_White", "PlasterOld_White", "Brick", "PlasterOld_White")
    f1["mats"] = M("PlasterOld_White", "PlasterOld_White", "Brick", "Brick")
    f0["style"]["door"] = "Door_Metal_Blue"
    f1["style"]["door"] = "Door_Metal_Blue"
    f0["ops"]["front"] = [(0.55, "door80"), (1.75, "door"), (3.3, "win"), (5.0, "win_s")]   # stair door + flat door (2 flats)
    # the stair door80 sits where the street ground falls 0.7 m below FFL: outward steps (4 x 0.30 m) would stand 0.12 m inside Rua S4,
    # so it is set back in a 0.90 m alcove with its risers inside (CL08 D02 / D04 entrance_recess)
    u["entrance_recess"] = [dict(u=0.55, depth=0.90)]
    # yard door into the gated quintal (CL08 D04 lesson) + a high window over the CL08 D03 back yard; outward steps on the left
    f0["ops"]["left"] = [(D05_YARD_DOOR_U, "door80"), (4.2, "win_hi")]
    f0["ops"]["back"] = [(1.2, "win_hi"), (4.2, "win_hi")]                  # frames start at 5.94 m, above the 5.80 m infill
    u["side_door_steps"] = True
    u["steps_clear_plinth"] = True
    u["extras"]["meter"] = F._free_spot(6.6, f0["ops"]["front"])
    return _base("D05", u)


def _d06():
    u = F.d_row("D06", 4.6, 5.6, storeys=2, party=("left",), k=5)             # k=5 -> PlasterInc_Pink ground floor
    f0 = u["floors"][0]
    f0["ops"]["front"] = [(0.4, "win"), (2.0, "win_hi"), (3.3, "door")]     # door centre at 0.815 W (door_q 0.85; 0.13 m off the downpipe)
    u["roof"]["tank"] = (1.1, 4.4)
    u["steps_clear_plinth"] = True
    u["extras"]["meter"] = F._free_spot(4.6, f0["ops"]["front"])
    return _base("D06", u)


UNITS = [_b01(), _b02(), _b03(), _b04(), _d05(), _d06()]
U = {u["id"]: u for u in UNITS}


# ------------------------------------------------------------------------------------------------ B02 side-right annex (R2 polygon)
def _host_edge(poly, pid):
    bld = [tuple(v) for v in P[pid]["bld"]]
    best = None
    for i in range(4):
        a, b = poly[i], poly[(i + 1) % 4]
        d = max(min(math.dist(q, project(q, bld[j], bld[(j + 1) % 4])) for j in range(4)) for q in (a, b))
        if best is None or d < best[0]:
            best = (d, i)
    assert best[0] < 0.01, (pid, best)
    return best[1]


def _b02_annex():
    an = next(a for a in P["B02"]["annexes"] if a["kind"] == "side-right")
    poly = [tuple(v) for v in an["poly"]]
    he = _host_edge(poly, "B02")
    a, b = poly[he], poly[(he + 1) % 4]                       # build_annex frame: x = 0 at `a` unless flipped
    fr = Frame(a, sub(b, a), 0.0)
    if fr.loc(poly[(he + 2) % 4])[1] < 0:
        a, b = b, a
    s11_end = "left" if a[1] > b[1] else "right"              # the end toward Rua S11 (north, ground 1.62-1.70 = floor 1.72 - 0.10)
    s12_end = "right" if s11_end == "left" else "left"
    ops = {"back": [(1.0, "win_s"), (4.0, "win_xs")], s11_end: [(0.45, "door80")], s12_end: [(0.5, "win_xs")]}
    return dict(id="B02_Annex_sideright", host="B02", kind="side-right", poly=poly, host_edge=he, floor_z=1.72, wall_mat="Brick",
                ops=ops, style=dict(frame="Frame_Alu", door="Door_Metal_Grey", lintel=True), roof="sheet", h_low=2.25, h_high=2.55,
                drain=None, internal_risers=dict(rise=round(1.72 - P["B02"]["ffl_m"], 2), n=3), door_end=s11_end)


ANNEXES = [_b02_annex()]

# ------------------------------------------------------------------------------------------------ CL03: B03 / V2 S2 gated drainage gap
# V2 NEW_S2 external stair face at B03 local x = -0.77 (R4 measured, ly -1.48 .. 5.06); B03 plinth face at x = -0.02.
B03_GAP_GATE = dict(id="Gap_B03_S2_Gate", a=W("B03", -0.75, 0.02), b=W("B03", -0.025, 0.02), height=1.60,
                    gate=dict(u=0.10, w=0.52), mat="Brick")             # posts 0.0-0.1 / 0.62-0.72, gate leaf 0.52 m
B03_GAP_BACK = dict(id="Gap_B03_S2_RearWall", poly=[W("B03", -0.75, 5.12), W("B03", -0.03, 5.12), W("B03", -0.03, 5.27), W("B03", -0.75, 5.27)],
                    top_above_ground=1.60)

# ------------------------------------------------------------------------------------------------ CL10: D05 / CL08 closures (D-3 a)
def _line(p, d):
    return (p, norm(d))


def _off(line, n, s):
    (p, d) = line
    return (add(p, mul(n, s)), d)


def _x(l1, l2):
    (p, d), (q, e) = l1, l2
    den = d[0] * e[1] - d[1] * e[0]
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return add(p, mul(d, t))


_D05 = P["D05"]
_X5, _Y5 = tuple(_D05["x_axis"]), tuple(_D05["y_axis"])
_d02, _d01 = CL08P["D02"], CL08P["D01"]
_b02_ = [tuple(v) for v in _d02["bld"]]
_b01_ = [tuple(v) for v in _d01["bld"]]
L_E = _line(W("D05", 0.0, 6.22), _X5)                                     # D05 back plinth face
L_S = _line(W("D05", -0.02, 0.0), _Y5)                                    # D05 left plinth face
L_N = _line(W("D05", 6.60, 0.0), _Y5)                                     # D05 / D06 party line
L_D02 = _off(_line(_b02_[2], sub(_b02_[3], _b02_[2])), tuple(_d02["y_axis"]), 0.03)   # D02 back wall face + plinth 0.02 + 0.01
L_D01 = _off(_line(_b01_[2], sub(_b01_[3], _b01_[2])), tuple(_d01["y_axis"]), 0.03)   # D01 back wall face + 0.03
L_STEP = _off(_line(_b02_[3], sub(_b02_[0], _b02_[3])), mul(tuple(_d02["x_axis"]), -1), 0.03)  # D02 left (party) face where it passes D01
INFILL_POLY = [_x(L_S, L_E), _x(L_E, L_N), _x(L_N, L_D01), _x(L_D01, L_STEP), _x(L_STEP, L_D02), _x(L_D02, L_S)]
INFILL = dict(id="Wedge_D05_CL08_Infill", poly=INFILL_POLY, top_z=5.80)
INFILL_NOTE = ("corridor 0.85-1.13 m between D05's back wall and the CL08 D02 / D01 back walls (the D05/D01 0.84 m and D05/D02 0.875 m "
               "slivers): solid brick infill 0.03 m clear of every CL08 face, top 5.80 m (lowest CL08 rear-window frame 5.94 m)")

# quintal wall: perpendicular to D05's left wall at local y 0.05 (thickness toward the yard, y 0.05-0.20), from the CL08 D03 side-annex
# north end (0.04-0.12 m off its face / plinth) to D05's left plinth face (x = -0.02); 1.0 m gate in the middle
_QA, _QB = W("D05", -2.635, 0.05), W("D05", -0.02, 0.05)
_QL = math.dist(_QA, _QB)
QUINTAL_WALL = dict(id="Quintal_D05_Wall", a=_QA, b=_QB, height=1.20, gate=dict(u=round(_QL / 2 - 0.5, 2), w=1.0), mat="Brick")
YARD_NOTE = ("yard between D05's left wall, the CL08 D03 side-annex north end and rear-annex east wall; D05 ground-floor door80 at "
             f"u {D05_YARD_DOOR_U} m on the left wall with outward steps into the yard; the pinch at the CL08 D03 rear-annex drain upstand "
             "(0.09 m to D05) closes the yard toward the D03 back yard")

INTERNAL_RISERS_NOTE = ("B02 side annex floor 1.72 m sits +0.38 m above the B02 FFL (3 internal risers of 0.127 m behind the internal doorway); "
                        "house interiors are not modeled in the V2 language, so the risers are recorded, not built (CL08 D03 precedent).")

# ------------------------------------------------------------------------------------------------ views (world)
KEY_VIEWS = {k[0]: (tuple(k[1]), tuple(k[2])) for k in PLAN["rules"]["key_views"]}
