"""Data set: Objective 5 Batch 5B, upper / mid isolated homes C01-C04, E01-E03, F01-F02 + C01 / C02 side annexes + the authorized
CABLE_Pole_P_1 facade reroute at F01, A-STAGEA-B2-01.

Source of truth: plans/stageA_plot_plan_r2.json (origin, axes, W/D, FFL, annex polygons) + the Owner-approved A-STAGEA-PLAN-01 blueprint
(verification/A-STAGEA-PLAN-01/README.md, decisions D-1..D-8 = Option a) + the A-STAGEA-B2-01 brief. Plan corrections live here, not in plans/:
  D-1a  E01 cut out of the Rua do Alto -> landmark corridor (key-view line +/- view_buffer_m): the plan footprint minus the corridor is the
        pentagon of the A-STAGEA-PLAN-01 audit (23.1 of 26.4 m2). It cannot shift (Rua S4 is 0.40 m behind it, Rua S1 0.39 m in front) and
        no axis-aligned or rotated rectangle inside it reaches 24 m2 (max 18.6 m2), so E01 is built with a chamfered front-right corner
        (CHAMFER below): front stub + chamfer facade (door, recess 0.20 m) + right wall remnant. E02 and E03 are capped at 1F + laje terrace.
  D-5a  C03, E03 and the C02 annex are trimmed until every part (plinth, porao course) stands >= 0.25 m (2D) from
        WALL_District_Retaining_Rails (R5 measured on a 0.02 m grid; precheck G8 re-measures the built meshes).
  D-6a  CABLE_Pole_P_1 (pole (47.47, 7.00) -> pole (57.49, 8.54), sagging through F01's 3rd storey at z 6.72-6.86) is rerouted: pole ->
        bracket on F01's front slab band -> along the floor-1/2 slab band round the front-left corner -> bracket on the left slab band ->
        pole. Same curve object / data / bevel / material; only its spline points change (the single authorized non-5B edit).
  D-8   recessed entrances C03 0.40 m and E01 / E02 / E03 0.20 m: the alcoves are shallower than (n - 1) x 0.30 m, so the risers start at the
        recessed door and run outward (unit.py opt-in steps="outward"); F01 2 risers (rule result, rise 0.19 m); F02 0.45 m rear cut ->
        rear drain + blank back wall; deep plinths C02 1.01 / E03 0.97 / C03 0.85 m -> stepped porao course + vent grilles (PORAO).
Unit specs come from families.* ; Batch 5B changes are data patches on those specs (families.py unchanged). Deterministic.
"""
import json
import math
from pathlib import Path

from .. import families as F
from ..annex import sub, dot, norm
from ..core import OPEN
from ..unit import M

ROOT = Path(__file__).resolve().parents[3]
PLAN = json.loads((ROOT / "plans" / "stageA_plot_plan_r2.json").read_text(encoding="utf-8"))
IDS = ("C01", "C02", "C03", "C04", "E01", "E02", "E03", "F01", "F02")
P = {p["id"]: p for p in PLAN["plots"] if p["id"] in IDS}
PREFIX = "S5B_"
COLLECTION = "NEW_STAGEA_5B"
T = 0.15
CLUSTERS = {i: (i,) for i in IDS}                       # every 5B home is isolated (plan cluster_kind "isolated house")
PARTY_PAIRS = []
KEY_VIEWS = {k[0]: (tuple(k[1]), tuple(k[2])) for k in PLAN["rules"]["key_views"]}
BUF = PLAN["rules"]["view_buffer_m"]
KV_GATE = {"Plaza -> landmark": 0.85, "Rua do Alto -> landmark": 0.78}      # upper-half visible fraction (h >= 9 m of the 18 m proxy)
WALL_CLEAR = 0.25                                                             # D-5a


def W(pid, lx, ly, origin=None):
    """plot-local metres -> world xy (plan frame: x along the front, y toward the back)"""
    p = P[pid]
    o = origin or p["origin"]
    X, Y = p["x_axis"], p["y_axis"]
    return (o[0] + lx * X[0] + ly * Y[0], o[1] + lx * X[1] + ly * Y[1])


def LOC(pid, q):
    p = P[pid]
    d = sub(q, p["origin"])
    return dot(d, p["x_axis"]), dot(d, p["y_axis"])


def _base(pid, spec, shift_x=0.0):
    p = P[pid]
    spec.update(origin=W(pid, shift_x, 0.0), theta=p["angle_deg"], plan_ffl=p["ffl_m"], plot=pid, plan_origin=tuple(p["origin"]),
                shift_x=shift_x)
    return spec


def _mid_door(Wd, key="door"):
    return round(Wd / 2 - OPEN[key]["w"] / 2, 2)


def _iso(u):
    """isolated home: no party sides, steps from the plinth face, meter on a free front spot"""
    u["steps_clear_plinth"] = True
    u["extras"]["meter"] = F._free_spot(u["W"], u["floors"][0]["ops"]["front"])
    return u


# ------------------------------------------------------------------------------------------------ C zone (upper west)
def _c01():
    u = F.d_sheet("C01", 6.6, 5.0, party=(), tower_side=None, k=3)            # k=3 -> Door_Metal_Green ground floor style kept
    f0, f1 = u["floors"]
    f0["mats"] = M("PlasterInc_Blue", "PlasterInc_Blue", "PlasterInc_Blue", "Brick")
    f0["ops"]["front"] = [(0.6, "win"), (_mid_door(6.6), "door"), (4.6, "win_s")]
    f0["ops"]["left"] = [(0.6, "win_s")]                                    # the side-left annex covers y 2.0-5.0 of the left wall
    f0["ops"]["back"] = [(1.6, "win_hi")]                                   # rear cut 0.31 m: high window only
    u["rear_drain"] = dict(width=0.08)                                       # 0.31 m cut; Rua S8 is 0.26 m behind / right
    return _base("C01", _iso(u))


def _c02():
    u = F.d_row("C02", 6.6, 5.2, storeys=3, party=(), k=1)
    f0, f1, f2 = u["floors"]
    f0["mats"] = M("PlasterOld_Ochre", "PlasterOld_Ochre", "PlasterOld_Ochre", "Brick")
    f0["ops"]["front"] = [(0.45, "win"), (_mid_door(6.6), "door"), (4.7, "win_s")]
    f0["ops"]["left"] = [(0.3, "win_xs")]                                   # side-left annex from y 1.0
    f1["ops"]["left"] = [(0.5, "win_xs"), (2.2, "win_s")]                   # sills 1.25 / 1.10 above floor 1, over the annex roof
    f2["rect"] = (0.0, 1.5, 6.6, 5.2)                                        # covered varanda 1.5 m on the top floor
    f2["slab_rect"] = (0.0, 0.0, 6.6, 5.2)
    f2["ops"] = dict(front=[(0.6, "door80"), (2.2, "win"), (4.4, "win_s")], back=f2["ops"]["back"],
                     left=[(0.9, "win_xs")], right=[(1.2, "win_xs")])
    u["terrace"] = dict(kind="rail", h=1.0)
    u["roof"]["hatch"] = (5.7, 3.2)
    u["porao"] = dict(sides=("back",), outset=0.08, rise=0.45, vents=[("back", 1.3), ("back", 4.6)])
    return _base("C02", _iso(u))


C03_SHIFT, C03_W, C03_D = 0.35, 6.25, 4.34                                   # D-5a trim (plan 6.6 x 4.8): 0.26 m clear of the wall


def _c03():
    u = F.old_plastered("C03", C03_W, C03_D, party=(), k=1)
    f0, f1 = u["floors"]
    f0["mats"] = M("PlasterOld_Coral", "PlasterOld_Coral", "PlasterOld_Coral", "PlasterOld_Coral")
    f1["mats"] = M("PlasterOld_Coral", "PlasterOld_Coral", "PlasterOld_Coral", "Brick")
    du = _mid_door(C03_W)
    f0["ops"]["front"] = [(0.45, "win"), (du, "door"), (4.3, "win_s")]
    f0["ops"]["back"] = [(1.2, "win_s"), (4.0, "win_hi")]
    u["roof"]["parapet"] = ("PlasterOld_Coral", 1.0, True)
    u["roof"]["stairhouse"]["mat"] = "PlasterOld_Coral"
    u["balcony"]["depth"] = 0.6
    u["entrance_recess"] = [dict(u=du, depth=0.40, steps="outward")]       # D-8: 3 risers, Rua S8 0.58 m in front
    u["porao"] = dict(sides=("right",), outset=0.08, rise=0.45, vents=[("right", 1.2), ("right", 3.0)])
    return _base("C03", _iso(u), shift_x=C03_SHIFT)


def _c04():
    u = F.d_row("C04", 6.6, 5.8, storeys=3, party=(), k=6)                   # k=6 -> PlasterInc_Grey ground floor
    f0, f1, f2 = u["floors"]
    f0["ops"]["front"] = [(0.45, "win"), (_mid_door(6.6), "door"), (4.7, "win_s")]
    f2.update(rect=(0.0, 2.3, 6.6, 5.8), frame=True, style=dict(frame="Frame_Alu", door="Door_Metal_Grey", lintel=True))
    f2["ops"] = dict(front=[(0.8, "door80"), (2.6, "win"), (4.6, "win_s")], back=[(1.0, "win_s"), (3.4, "win_xs")],
                     left=[(0.6, "win_s")], right=[(0.6, "win_s")])        # C_expand-like rear frame upper floor
    u["terrace"] = dict(kind="brick", h=0.9, rough=True)
    u["roof"]["hatch"] = (5.6, 4.0)
    u["roof"]["tank_stand"] = (1.1, 4.5, 1.0)
    u["roof"].pop("laundry", None)
    u["extras"]["downpipe"] = "left"                                         # keep the right-front corner clear toward connection C6
    u["roof"]["laundry_level"] = (2, 0.6, 0.5, 4.0, 1.6)                    # lines on the floor-2 terrace
    return _base("C04", _iso(u))


# ------------------------------------------------------------------------------------------------ E zone (upper east, key views)
def _e01():
    u = F.d_row("E01", 6.0, 4.4, storeys=2, party=(), k=4)                   # k=4 -> PlasterInc_Turq ground floor
    f0, f1 = u["floors"]
    for f in (f0, f1):
        f["ops"]["front"] = []                                               # front wall reduced to a stub: the chamfer facade carries them
    f0["ops"]["right"] = [(2.2, "win_s")]                                    # right wall remnant starts at the chamfer (y ~1.3)
    f1["ops"]["right"] = [(2.4, "win_xs")]
    u["roof"]["hatch"] = (4.0, 3.0)
    u["roof"].pop("laundry", None)
    u["rear_drain"] = dict(width=0.15)                                       # 0.18 m cut; Rua S4 0.40 m behind
    u["steps_clear_plinth"] = True
    u["extras"].update(meter=None, downpipe="left", awning=False)
    return _base("E01", u)


def _e02():
    u = F.d_row("E02", 6.6, 5.2, storeys=1, party=(), k=2)
    f0 = u["floors"][0]
    f0["mats"] = M("PlasterOld_Turq", "PlasterOld_Turq", "PlasterOld_Turq", "Brick")
    du = _mid_door(6.6)
    f0["ops"]["front"] = [(0.45, "win"), (du, "door"), (4.7, "win_s")]
    u["entrance_recess"] = [dict(u=du, depth=0.20, steps="outward")]       # D-8: Rua S10 0.44 m in front
    u["roof"]["hatch"] = (5.7, 3.4)
    u["roof"]["tank_stand"] = (1.0, 4.0, 1.0)
    u["roof"]["laundry"] = (1.9, 0.8, 4.6, 2.8)                             # laje terrace (D-1a: 1F)
    u["rear_drain"] = dict(width=0.30)
    return _base("E02", _iso(u))


E03_W, E03_D = 6.28, 4.60                                                    # D-5a trim (plan 6.6 x 5.0): 0.27 m clear of the wall


def _e03():
    u = F.d_row("E03", E03_W, E03_D, storeys=1, party=(), k=0)               # k=0 -> PlasterInc_Sage ground floor
    f0 = u["floors"][0]
    du = _mid_door(E03_W)
    f0["ops"]["front"] = [(0.45, "win"), (du, "door"), (4.45, "win_s")]
    u["entrance_recess"] = [dict(u=du, depth=0.20, steps="outward")]       # D-8: Rua S10 0.45 m in front
    u["roof"]["hatch"] = (5.4, 3.0)
    u["roof"]["tank_stand"] = (1.0, 3.4, 1.0)
    u["roof"]["laundry"] = (2.2, 0.8, 4.6, 2.6)
    u["porao"] = dict(sides=("left",), outset=0.08, rise=0.45, vents=[("back", 1.4), ("back", 3.6), ("left", 3.2)])
    return _base("E03", _iso(u))


# ------------------------------------------------------------------------------------------------ F zone (east / south-east)
def _f01():
    u = F.d_row("F01", 6.6, 5.0, storeys=3, party=(), k=2)                   # k=2 -> PlasterInc_Coral ground floor
    f0 = u["floors"][0]
    f0["ops"]["front"] = [(0.54, "door"), (2.0, "win"), (4.0, "win_s")]      # plan door_q 0.15; 2 risers (D-8, rise 0.19 m)
    u["roof"]["hatch"] = (5.7, 2.6)
    return _base("F01", _iso(u))


def _f02():
    u = F.old_plastered("F02", 4.6, 8.0, party=(), k=2)
    f0, f1 = u["floors"]
    f0["mats"] = M("PlasterOld_Blue", "PlasterOld_Blue", "PlasterOld_Blue", "PlasterOld_Blue")
    f1["mats"] = M("PlasterOld_Blue", "PlasterOld_Blue", "PlasterOld_Blue", "Brick")
    du = _mid_door(4.6)
    f0["ops"]["front"] = [(0.4, "win_s"), (du, "door"), (3.25, "win_xs")]
    # measured rise 0.37 m at the door -> 3 risers (0.18 m rule; plan 2): plain outward steps would reach 0.10 m into Rua S6, so the door is
    # set back 0.20 m and its risers run outward from it (same D-8 treatment as E01-E03)
    u["entrance_recess"] = [dict(u=du, depth=0.20, steps="outward")]
    for f in (f0, f1):
        f["ops"]["back"] = []                                               # through-block: blank back wall on the lane behind (Rua S5)
    u["roof"]["parapet"] = ("PlasterOld_Blue", 1.0, True)
    u["roof"]["stairhouse"]["mat"] = "PlasterOld_Blue"
    u["rear_drain"] = dict(width=0.20)                                       # 0.45 m cut; Rua S5 0.42 m behind
    # A-STAGEA-B3-01 Revision 1 (Owner Play Mode): the family's floor-1 door80 (u 0.8) opened onto nothing (W 4.6 < 5.0 -> no family
    # balcony). Cantilevered balcony + steel railing in front of it, C03's 0.60 m depth: the front face is 0.74 m from Rua S6's edge, so the
    # slab stays 0.14 m outside the S6 corridor with ~3.3 m headroom over the street ground.
    u["balcony"] = dict(floor=1, x0=0.45, x1=2.07, depth=0.6)
    return _base("F02", _iso(u))


UNITS = [_c01(), _c02(), _c03(), _c04(), _e01(), _e02(), _e03(), _f01(), _f02()]
U = {u["id"]: u for u in UNITS}


def ULOC(uid, q):
    """world xy -> local frame of the built unit (origin may be shifted from the plan origin)"""
    u = U[uid]
    p = P[uid]
    d = sub(q, u["origin"])
    return dot(d, p["x_axis"]), dot(d, p["y_axis"])


def UW(uid, lx, ly):
    return W(uid, lx, ly, origin=U[uid]["origin"])


# ------------------------------------------------------------------------------------------------ E01 chamfer (D-1a)
def _chamfer():
    a0, a1 = KEY_VIEWS["Rua do Alto -> landmark"]
    d = norm(sub(a1, a0))
    n = (-d[1], d[0])
    o = P["E01"]["origin"]
    if dot(sub(o, a0), n) < 0:
        n = (-n[0], -n[1])
    X, Y = P["E01"]["x_axis"], P["E01"]["y_axis"]
    Wd, Dd = U["E01"]["W"], U["E01"]["D"]

    def line_local(off):
        """local points of n . (p - a0) = BUF + off on y = yy and x = xx"""
        c = BUF + off - dot(sub(o, a0), n)               # n . (lx X + ly Y) = c
        nx, ny = dot(n, X), dot(n, Y)
        return nx, ny, c
    nx, ny, c_wall = line_local(0.06)                    # wall outer face: sills / grilles (<= 0.05 m proud) stay out of the corridor
    B = (c_wall / nx, 0.0)                               # on the front wall line y = 0
    C = (Wd, (c_wall - nx * Wd) / ny)                    # on the right wall line x = W
    _, _, c_pl = line_local(0.04)                        # plinth / slab edge 0.02 m proud of the wall, as on the other sides
    Bp = ((c_pl - ny * -0.02) / nx, -0.02)
    Cp = (Wd + 0.02, (c_pl - nx * (Wd + 0.02)) / ny)
    L = math.dist(B, C)
    ux = ((C[0] - B[0]) / L, (C[1] - B[1]) / L)
    uy = (-ux[1], ux[0])
    assert uy[1] > 0, "chamfer frame y must point into the house"
    full = [(0.0, 0.0), (Wd, 0.0), (Wd, Dd), (0.0, Dd)]
    kept = [(0.0, 0.0), B, C, (Wd, Dd), (0.0, Dd)]
    area = 0.5 * abs(sum(kept[i][0] * kept[(i + 1) % 5][1] - kept[(i + 1) % 5][0] * kept[i][1] for i in range(5)))
    return dict(B=B, C=C, Bp=Bp, Cp=Cp, L=L, ux=ux, uy=uy, theta_off=math.degrees(math.atan2(ux[1], ux[0])), n_world=n,
                plinth_poly=[(-0.02, -0.02), Bp, Cp, (Wd + 0.02, Dd + 0.02), (-0.02, Dd + 0.02)], footprint_m2=round(area, 2),
                plan_m2=round(Wd * Dd, 2), full=full,
                ops=[[(0.45, "win_s"), (2.15, "door"), (3.75, "win")], [(0.6, "win"), (2.35, "win_sq"), (3.95, "win_xs")]],
                door=dict(u=2.15, key="door", recess=0.20), meter_left=(0.30, 0.68),
                mats=[M("PlasterInc_Turq", "PlasterInc_Turq", "PlasterInc_Turq", "PlasterInc_Turq"), M("Brick", "Brick", "Brick", "Brick")])


CHAMFER = _chamfer()

# ------------------------------------------------------------------------------------------------ annexes (C01 / C02 side-left)
ANNEX_SPECS = {
    "C01": dict(floor_z=6.13, y=(2.0, 5.0), w=2.4, ops={"back": [(1.0, "win_s")], "left": [(0.8, "win_xs")]}),
    # D-5a: plan 1.6 x 4.2 (y 1.0-5.2) -> 1.6 x 2.92 (y 1.0-3.92): 0.29 m clear of WALL_District_Retaining_Rails
    "C02": dict(floor_z=4.79, y=(1.0, 3.92), w=1.6, ops={"back": [(1.0, "win_s")], "left": [(0.4, "win_xs")]}),
}


def _annex(host):
    s = ANNEX_SPECS[host]
    y0, y1 = s["y"]
    poly = [UW(host, -s["w"], y0), UW(host, 0.0, y0), UW(host, 0.0, y1), UW(host, -s["w"], y1)]   # host edge = index 1 (left wall)
    ffl = U[host]["plan_ffl"]
    rise = round(s["floor_z"] - ffl, 2)
    n = max(1, int(math.ceil(abs(rise) / 0.18)))
    return dict(id=f"{host}_Annex_sideleft", host=host, kind="side-left", poly=poly, host_edge=1, floor_z=s["floor_z"], wall_mat="Brick",
                ops=s["ops"], style=dict(frame="Frame_Alu", door="Door_Metal_Grey", lintel=True), roof="sheet", h_low=2.25, h_high=2.55,
                drain=None, internal_risers=dict(rise=rise, n=n), door_end=None, plan_y=[a["poly"] for a in P[host]["annexes"]][0])


ANNEXES = [_annex("C01"), _annex("C02")]
INTERNAL_RISERS_NOTE = ("C01 side annex floor 6.13 m sits +0.55 m above the C01 FFL (4 internal risers); C02 side annex floor 4.79 m sits "
                        "0.15 m below the C02 FFL (1 internal step down). House interiors are not modeled in the V2 language, so the risers are "
                        "recorded, not built (CL08 D03 / Batch 5A B02 precedent); the annexes have no street door (windows only).")

# ------------------------------------------------------------------------------------------------ F01 cable reroute (D-6a)
CABLE = "CABLE_Pole_P_1"
CABLE_POLES = ((47.4710, 7.0040, 7.1200), (57.4870, 8.5420, 7.3510))   # R5 spline end points (pole tops)
_F01_SLAB = (1 * 2.95 + 2.80, 2 * 2.95)                                # local z of the floor-1 / floor-2 slab band (5.75-5.90)
CABLE_Z_LOCAL = round(sum(_F01_SLAB) / 2, 3)                          # cable on the slab band: no window of floor 1 / 2 reaches it
CABLE_OFF = 0.07                                                       # cable centre 0.05 m off the slab face (slab face at -0.02)
CABLE_ANCHORS_LOCAL = dict(A=(0.40, -CABLE_OFF), corner=(-CABLE_OFF, -CABLE_OFF), B=(-CABLE_OFF, 4.30))
CABLE_SAG = 0.02                                                       # mid-span sag / span length


def cable_points():
    """world points of the rerouted POLY spline: sagging span pole -> A, facade run A -> corner -> B, sagging span B -> pole"""
    ffl = U["F01"]["plan_ffl"]
    z = ffl + CABLE_Z_LOCAL
    A, Cn, B = (UW("F01", *CABLE_ANCHORS_LOCAL[k]) for k in ("A", "corner", "B"))

    def span(p, q, n):
        L = math.dist(p[:2], q[:2])
        out = []
        for i in range(n + 1):
            t = i / n
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t - 4 * CABLE_SAG * L * t * (1 - t)))
        return out
    pts = span(CABLE_POLES[0], (A[0], A[1], z), 8)
    pts += [(Cn[0], Cn[1], z)]
    pts += span((B[0], B[1], z), CABLE_POLES[1], 4)
    return [tuple(round(v, 4) for v in p) for p in pts]


CABLE_BRACKETS = {k: CABLE_ANCHORS_LOCAL[k] for k in ("A", "B")}       # Metal_Dark wall brackets on F01's slab band (F01 Details)
