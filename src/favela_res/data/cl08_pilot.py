"""Data set: CL08 residential pilot (plots D01-D04 of Plot Plan R2), A-CL08-PILOT-01B.

Source of truth: plans/stageA_plot_plan_r2.json (origin, axes, W/D, FFL, annex polygons) + the Owner-approved Phase 4A decisions
(verification/A-CL08-PILOT-01/README.md, Phase 4A sections C-D, approval 2026-12-05):
  1. D01: 3 entrance risers (rise 0.40 m)                      -> unit.build_unit outward steps (<= 0.18 m), clear of the plinth
  2. D02 / D04: recessed entrances 0.60 / 0.30 m (no step in Rua S3) -> u["entrance_recess"]
  3. D03: rear terrain cut + raised annex floors (+0.37 / +0.49 m) with internal steps + rear drainage channel/upstand
  4. D03: upper floor set back 1.8 m behind an open steel-rail laje terrace (Plaza -> landmark view)
  5. wedge closures (a) D02/D04 lean-to carrying D04's tank tower, (b) D03/D04 quintal wall + gate, (c) masonry infill of the
     0.28 / 0.44 m slivers beside the D03 rear annex.
Unit specs come from families.d_row / d_sheet; Phase 4A changes are data patches on those specs (families.py is unchanged).
Everything is deterministic (no random numbers).
"""
import json
import math
from pathlib import Path

from .. import families as F
from ..annex import project, sub, add, mul, norm, dot
from ..core import OPEN

ROOT = Path(__file__).resolve().parents[3]
PLAN = json.loads((ROOT / "plans" / "stageA_plot_plan_r2.json").read_text(encoding="utf-8"))
P = {p["id"]: p for p in PLAN["plots"] if p["id"] in ("D01", "D02", "D03", "D04")}
PREFIX = "CL08_"
COLLECTION = "NEW_CL08"
T = 0.15


def _base(pid, spec):
    p = P[pid]
    spec.update(origin=tuple(p["origin"]), theta=p["angle_deg"], plan_ffl=p["ffl_m"], plot=pid)
    return spec


def _local(pid, q):
    p = P[pid]
    d = sub(q, p["origin"])
    return dot(d, p["x_axis"]), dot(d, p["y_axis"])


# ------------------------------------------------------------------------------------------------ D01: 3F, 2 flats
def _d01():
    u = F.d_row("D01", 5.0, 6.8, storeys=3, party=("right",), k=1)            # k=1 -> PlasterInc_Ochre ground floor
    f0, f1, f2 = u["floors"]
    f0["ops"]["front"] = [(0.45, "win"), (1.95, "win_hi"), (3.05, "door")]     # door at door_q 0.70 (Plot Plan R2)
    f1["ops"]["front"] = [(0.55, "win_sq"), (2.05, "win"), (3.85, "win_xs")]
    f2["rect"] = (0.0, 2.6, 5.0, 6.8)                                        # newest phase: rear room, front terrace
    f2["ops"] = dict(front=[(0.8, "win"), (2.85, "win_xs")], back=[(1.2, "win_s")], left=F._side_ops(4.2 - 2 * T, ["win_xs"]))
    u["terrace"] = dict(kind="brick", h=0.95, rough=True)
    u["roof"].pop("laundry", None)
    u["roof"]["laundry_level"] = (2, 0.6, 0.5, 3.6, 2.0)                      # lines on the F2 terrace
    u["extras"]["meter"] = F._free_spot(5.0, f0["ops"]["front"])
    u["steps_clear_plinth"] = True
    u["starter_columns"] = dict(level=2, pts=[(0.25, 0.25), (4.65, 0.25)])     # waiting columns at the terrace front corners
    return _base("D01", u)


# ------------------------------------------------------------------------------------------------ D02: 2F, 2 flats, varanda
def _d02():
    u = F.d_row("D02", 6.6, 7.0, storeys=2, party=("left", "right"), k=0)     # k=0 -> PlasterInc_Sage ground floor
    f0, f1 = u["floors"]
    f0["ops"]["front"] = [(0.45, "win"), (2.15, "door"), (3.55, "door80"), (4.95, "win_s")]   # flat door + stair door
    f1["rect"] = (0.0, 1.0, 6.6, 7.0)
    f1["slab_rect"] = (0.0, 0.0, 6.6, 7.0)                                   # covered varanda 1.0 m
    f1["ops"] = dict(front=[(0.7, "door80"), (2.05, "win"), (4.15, "win_sq")], back=f1["ops"]["back"])
    u["terrace"] = dict(kind="rail", h=1.0)
    u["entrance_recess"] = [dict(u=2.15, depth=0.60), dict(u=3.55, depth=0.60)]
    u["roof"]["tank_stand"] = (5.4, 5.6, 1.0)
    u["extras"]["meter"] = F._free_spot(6.6, f0["ops"]["front"])
    u["extras"]["awning"] = False                                           # the varanda slab already covers the doors
    u["starter_columns"] = dict(level=2, pts=[(0.55, 0.55), (3.3, 0.55)])
    return _base("D02", u)


# ------------------------------------------------------------------------------------------------ D03: 2F capped, set back
def _d03():
    u = F.d_row("D03", 6.6, 5.0, storeys=2, party=(), k=4)                   # k=4 -> PlasterInc_Turq ground floor
    f0, f1 = u["floors"]
    f0["ops"]["front"] = [(0.4, "win_l"), (2.85, "door"), (4.55, "win")]
    f0["ops"]["left"] = [(0.55, "win_s"), (2.0, "bath")]                    # quintal side; ends before the infill (y 3.11)
    f0["ops"]["right"] = []                                                  # side annex covers y 1.0-5.0
    f1["rect"] = (0.0, 1.8, 6.6, 5.0)                                        # Phase 4A decision 4: rear-set room
    f1["ops"] = dict(front=[(0.6, "door80"), (1.95, "win"), (4.2, "win_xs")], back=[(1.4, "win_s")],
                     left=F._side_ops(3.2 - 2 * T, ["win_xs"]), right=F._side_ops(3.2 - 2 * T, ["win_s"]))
    u["terrace"] = dict(kind="rail", h=1.0)
    u["roof"] = dict(parapet=("Brick", 0.5, False), rough=True, hatch=(5.7, 3.3), tank=(1.2, 4.05))
    u["roof"]["laundry_level"] = (1, 4.4, 0.35, 6.2, 1.45)
    u["extras"]["meter"] = F._free_spot(6.6, f0["ops"]["front"])
    u["extras"]["downpipe"] = None
    u["steps_clear_plinth"] = True
    return _base("D03", u)


# ------------------------------------------------------------------------------------------------ D04: D_sheet wide-shallow
def _d04():
    u = F.d_sheet("D04", 6.6, 4.4, party=("left",), tower_side=None, k=0)    # tank tower moves to the wedge lean-to (a)
    f0, f1 = u["floors"]
    f0["ops"]["front"] = [(0.5, "win"), (2.85, "door"), (4.55, "win_s")]
    f0["ops"]["back"] = []                                                   # back wall is closed by the infill (c)
    # Owner Play Mode revision: ground-floor yard door into the D03/D04 quintal. In D04 local metres the yard is the triangle
    # (6.6, 0.6) - (6.6, 4.4) - (9.1, 4.2) between this wall, the D03 left wall and the diagonal quintal wall, so it is widest at
    # the back: door80 at y 3.2-4.0 (outward steps to the yard), the original window at y 0.9-1.9 is kept
    f0["ops"]["right"] = [(0.9, "win_s"), (3.2, "door80")]
    u["side_door_steps"] = True
    f1["ops"]["back"] = [(2.4, "win_s")]
    u["entrance_recess"] = [dict(u=2.85, depth=0.30)]
    u["extras"]["meter"] = F._free_spot(6.6, f0["ops"]["front"])
    return _base("D04", u)


UNITS = [_d01(), _d02(), _d03(), _d04()]
U = {u["id"]: u for u in UNITS}

# ------------------------------------------------------------------------------------------------ annexes (R2 polygons)
def _host_edge(poly, pid):
    """index of the annex edge lying on the host building outline"""
    bld = [tuple(v) for v in P[pid]["bld"]]
    best = None
    for i in range(4):
        a, b = poly[i], poly[(i + 1) % 4]
        d = max(min(math.dist(q, project(q, bld[j], bld[(j + 1) % 4])) for j in range(4)) for q in (a, b))
        if best is None or d < best[0]:
            best = (d, i)
    assert best[0] < 0.01, (pid, best)
    return best[1]


def _annex(pid, kind, floor_z, wall_mat, ops, drain=None, internal_risers=None):
    an = next(a for a in P[pid]["annexes"] if a["kind"] == kind)
    poly = [tuple(v) for v in an["poly"]]
    return dict(id=f"{pid}_Annex_{kind.replace('-', '')}", host=pid, kind=kind, poly=poly, host_edge=_host_edge(poly, pid),
                floor_z=floor_z, wall_mat=wall_mat, ops=ops, style=dict(frame="Frame_Alu", door="Door_Metal_Grey", lintel=True),
                roof="sheet", h_low=2.25, h_high=2.55, drain=drain, internal_risers=internal_risers)


ANNEXES = [
    # floors from the Phase 4A audit (suggested_floor_z); internal risers to the host FFL are recorded (house interiors are not modeled)
    _annex("D01", "side-left", 4.79, "Brick", dict(back=[(0.35, "door80")], right=[(0.8, "win_xs")]), internal_risers=dict(rise=-0.07, n=0)),
    _annex("D03", "side-right", 3.76, "Brick", dict(back=[(0.9, "bath")], right=[(0.6, "win_xs")]), internal_risers=dict(rise=0.37, n=3)),
    _annex("D03", "rear", 3.88, "Brick", dict(back=[(0.8, "door80"), (2.9, "win_s")], right=[(0.9, "win_xs")]),
           drain=dict(width=0.45), internal_risers=dict(rise=0.49, n=3)),
]

# ------------------------------------------------------------------------------------------------ wedge closures
D02 = [tuple(v) for v in P["D02"]["bld"]]          # front-left, front-right, back-right, back-left (local x along the front)
D03 = [tuple(v) for v in P["D03"]["bld"]]
D04 = [tuple(v) for v in P["D04"]["bld"]]
_rear = [tuple(v) for v in next(a for a in P["D03"]["annexes"] if a["kind"] == "rear")["poly"]]

# (a) D02 / D04 lean-to: wedge tip C = D04 back-left corner (0.024 m from the D02 right wall); 3.8 m deep along both walls
#     (the 1.2 m tank deck needs the wider part of the 48.7 deg wedge; the mouth stays 0.6 / 1.0 m behind the street corners)
C = D04[3]
C2 = project(C, D02[1], D02[2])                    # D02 right wall (front-right -> back-right)
dir_d02 = norm(sub(D02[1], D02[2]))                # along the D02 right wall toward Rua S3
dir_d04 = norm(sub(D04[0], D04[3]))                # along the D04 left wall toward Rua S3
LEAN_DEPTH = 3.8
P2, P4 = add(C2, mul(dir_d02, LEAN_DEPTH)), add(C, mul(dir_d04, LEAN_DEPTH))
LEAN_POLY = [P2, P4, C, C2]                        # edge 0 = new front wall on the wedge mouth
LEAN_TO = dict(id="Wedge_D02_D04_LeanTo", poly=LEAN_POLY, floor_z=None, wall_mat="PlasterOld_White", h=2.45,
               ops_front=[(0.55, "door80")], style=dict(frame="Frame_Wood", door="Door_Metal_Green", grille=True),
               tower=dict(xy=None, height=3.0))

# (c) sliver infill: D04 back wall <-> D03 left wall / rear annex west edge <-> D02 right wall
_t = project(D04[2], D03[0], D03[3])               # throat point on the D03 left wall (0.064 m from D04's back-right corner)
_a1 = _rear[3]                                     # rear annex outer west corner
_p02 = project(_a1, D02[1], D02[2])                # 0.44 m gap point on the D02 right wall
INFILL_POLY = [D04[2], _t, D03[3], _a1, _p02, C2, C]
INFILL = dict(id="Wedge_D02_D03_D04_Infill", poly=INFILL_POLY, top_z=5.90)

# (b) D03 / D04 quintal: low wall from D04's front-right corner to D03's front-left corner, set 0.6 m back along both hosts
_qa = add(D04[1], mul(norm(sub(D04[2], D04[1])), 0.6))
_qb = add(D03[0], mul(norm(sub(D03[3], D03[0])), 0.6))
QUINTAL_WALL = dict(id="Quintal_D03_D04_Wall", a=_qa, b=_qb, height=1.20, gate=dict(u=round(math.dist(_qa, _qb) / 2 - 0.5, 2), w=1.0), mat="Brick")

INTERNAL_RISERS_NOTE = ("D03 annex floors sit +0.37 m (side) and +0.49 m (rear) above the D03 FFL: 3 + 3 internal risers (0.12 / 0.16 m) "
                        "behind internal doorways; house interiors are not modeled in the V2 language, so the risers are recorded, not built.")

# ------------------------------------------------------------------------------------------------ cameras / probes (world)
KEY_VIEW = dict(eye=(30.5, 32.3), target=(58.0, 58.0), proxy_height=18.0, min_visible=0.65)
