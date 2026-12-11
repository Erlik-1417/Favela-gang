"""Data set: Objective 5 Batch 5C (Final Stage A), street kiosks A04 + A05 + the authorized CABLE_S4_Service facade reroute at A04 + the
Stage A Street Edge R2 local rollout, A-STAGEA-B3-01.

Revision 1 (Owner Play Mode, 2026-12-12): kiosks A01, A02 and A03 removed (opens the Plaza square and the west Rua Principal slope); the
counter14 opening used only by A01 is gone with it. Only A04 and A05 remain.

Source of truth: plans/stageA_plot_plan_r2.json (origin, axes, W/D, FFL) + the Owner-approved A-STAGEA-PLAN-01 decisions (D-2a, D-6a, D-7,
D-8) + the A-STAGEA-B3-01 brief. Plan corrections live here, not in plans/ (protected). Footprints were fitted on the R6 meshes with
verification/A-STAGEA-B3-01/scripts/fit_kiosks_5c.py (data/fit_kiosks_5c.json):
  D-7   A04 shifted 0.30 m east (local -x) and trimmed to 3.4 x 3.2 m (V2 S4 window side 0.39 -> 0.73 m).
  D-6a  CABLE_S4_Service (pole P_1 top -> V2 S4 service bracket) rerouted: pole -> bracket A on A04's front parapet -> along the parapet face
        -> bracket B at the west end -> S4 bracket. Same curve object / data / bevel / material; only its spline points change (the single
        authorized non-5C edit besides the Revision 1 S5B_F02 rebuild).
  D-2a / D-8  A05 relocated +1.0 m along its front (north) and +0.9 m back (west) and shrunk to 3.0 x 2.8 m: >= 0.80 m from the
        to_roof_stair_foot route segment (53.6, 12.6)-(53.9, 16.0) and >= 0.60 m from the Mercadinho shell. Its front (toward Rua S1 and the
        route) is a counter; the staff door is on the south side wall with outward side steps (no step toward S1). Route self-test untouched.
FFL: max(plan FFL, favela_res.site.unit_ffl rule on the built footprint) rounded up to 1 cm (deterministic).
Unit specs come from families.d_low; Batch 5C changes are data patches (families.py / unit.py unchanged). Deterministic.
"""
import json
import math
from pathlib import Path

from .. import families as F
from ..annex import sub, dot
from ..core import OPEN, H, CLEAR
from ..site import unit_ffl
from ..unit import M

ROOT = Path(__file__).resolve().parents[3]
PLAN = json.loads((ROOT / "plans" / "stageA_plot_plan_r2.json").read_text(encoding="utf-8"))
IDS = ("A04", "A05")                       # Revision 1: A01-A03 removed (Owner Play Mode)
P = {p["id"]: p for p in PLAN["plots"] if p["id"] in IDS}
PREFIX = "S5C_"
COLLECTION = "NEW_STAGEA_5C"
T = 0.15
CLUSTERS = {i: (i,) for i in IDS}
KEY_VIEWS = {k[0]: (tuple(k[1]), tuple(k[2])) for k in PLAN["rules"]["key_views"]}
KV_GATE = {"Plaza -> landmark": 0.85, "Rua do Alto -> landmark": 0.78}
ROUTE = [(25.45, 19.2), (27.6, 16.3), (28.5, 16.3), (23.4, 16.3), (22.6, 16.3), (21.45, 16.0), (21.45, 13.5), (21.5, 10.6),
         (34.0, 10.4), (39.5, 10.6), (42.9, 10.6), (42.9, 12.15), (42.9, 13.4), (41.6, 13.9), (42.9, 12.4), (42.9, 10.5),
         (47.2, 10.9), (48.5, 11.0), (53.6, 12.6), (53.9, 16.0), (53.9, 18.2), (52.0, 18.2), (49.6, 18.2), (48.0, 18.2)]
ROUTE_SRC = "unity/FavelaURPTest/Assets/Favela/Scripts/PlayableSelfTestCompV2R1.cs (Steer/Visit waypoints, Blender x,y; 39 checks)"
ROUTE_GATE = dict(A05=0.80)                # D-2a (>= 0.8-1.0 m)

# kiosk-only openings (front counter hatch: open, no glass; filled by the make script's counter fill, never a "door" kind -> no steps)
OPEN["counter16"] = dict(w=1.60, sill=0.95, head=2.15, kind="counter")


def W(pid, lx, ly, origin=None):
    """plot-local metres -> world xy (plan frame: x along the front, y toward the back)"""
    p = P[pid]
    o = origin or p["origin"]
    X, Y = p["x_axis"], p["y_axis"]
    return (o[0] + lx * X[0] + ly * Y[0], o[1] + lx * X[1] + ly * Y[1])


def _base(pid, spec, shift_x=0.0, shift_y=0.0):
    p = P[pid]
    spec.update(origin=W(pid, shift_x, shift_y), theta=p["angle_deg"], plot=pid, plan_origin=tuple(p["origin"]), shift_x=shift_x,
                shift_y=shift_y, plan_ffl_r2=p["ffl_m"])
    rule = unit_ffl(spec)
    spec["ffl_rule"] = rule
    spec["plan_ffl"] = round(max(p["ffl_m"], math.ceil(rule * 100 - 1e-6) / 100), 2)
    spec["use"] = "shop"
    spec["steps_clear_plinth"] = True
    return spec


def _kiosk(uid, Wd, Dd, front, back, left, right, k):
    u = F.d_low(uid, Wd, Dd, party=(), shop=True, sign=None, k=k)
    f0 = u["floors"][0]
    f0["ops"] = dict(front=front, back=back, left=left, right=right)
    u["extras"] = dict(meter=None, downpipe=None, awning=False)
    u["roof"].pop("laundry", None)
    return u, f0


# ------------------------------------------------------------------------------------------------ A04 (D-6a, D-7)
A04_SX, A04_W, A04_D = -0.30, 3.4, 3.2


def _a04():
    u, f0 = _kiosk("A04", A04_W, A04_D, front=[(0.15, "roll"), (2.45, "door80")], back=[], left=[(1.1, "win_s")], right=[], k=0)
    f0["mats"] = M("PlasterInc_Sage", "PlasterInc_Sage", "PlasterInc_Sage", "Brick")
    f0["style"] = dict(frame="Frame_Alu", door="Door_Metal_Green", grille=True)
    u["roof"].update(parapet=("Brick", 0.55, False), rough=True, rebar=True, rebar_cols=True)
    u["roof"].pop("tank", None)
    u["kiosk"] = dict()
    return _base("A04", u, shift_x=A04_SX)


# ------------------------------------------------------------------------------------------------ A05 (D-2a, D-8)
A05_SX, A05_SY, A05_W, A05_D = 1.0, 0.9, 3.0, 2.8


def _a05():
    u, f0 = _kiosk("A05", A05_W, A05_D, front=[(0.70, "counter16")], back=[], left=[(0.35, "win_xs"), (1.70, "door80")], right=[(1.10, "win_xs")], k=2)
    f0["mats"] = M("PlasterOld_Coral", "PlasterOld_Coral", "PlasterOld_Coral", "Brick")
    f0["style"] = dict(frame="Frame_Wood", door="Door_Metal_Grey", grille=True)
    u["roof"].update(parapet=("PlasterOld_Coral", 0.6, True), rough=False, rebar=False, rebar_cols=False, tank=(1.0, 1.6))
    # staff door on the SOUTH side wall (toward the route / Rua Principal side), outward steps; the north wall faces the flank of
    # STAIR_District_Platforms 0.8 m away (Unity probe run 2: a north door left a 0.17 m landing), so it only gets a small window
    u["side_door_steps"] = True
    u["kiosk"] = dict(counter=dict(u=0.70, key="counter16", shelf_out=0.18, shelf_in=0.30, mat="Wood"),
                      awning=dict(x0=0.45, x1=2.55, depth=0.55, z_wall=2.62, z_front=2.50))
    return _base("A05", u, shift_x=A05_SX, shift_y=A05_SY)


UNITS = [_a04(), _a05()]
U = {u["id"]: u for u in UNITS}


def ULOC(uid, q):
    u = U[uid]
    p = P[uid]
    d = sub(q, u["origin"])
    return dot(d, p["x_axis"]), dot(d, p["y_axis"])


def UW(uid, lx, ly):
    return W(uid, lx, ly, origin=U[uid]["origin"])


# ------------------------------------------------------------------------------------------------ A04 cable reroute (D-6a)
CABLE = "CABLE_S4_Service"
CABLE_ENDS = ((47.4710, 7.0040, 6.8700), (36.6600, 6.9600, 3.4180))   # R6 spline end points (pole P_1 top, V2 S4 service bracket)
CABLE_Z_LOCAL = round(H + 0.11, 3)                                     # on the front parapet face, 0.11 m above the roof slab top
CABLE_OFF = 0.06                                                       # cable centre 0.06 m in front of the parapet face (y = 0)
CABLE_ANCHORS_LOCAL = dict(A=(1.40, -CABLE_OFF), B=(A04_W - 0.25, -CABLE_OFF))
CABLE_SAG = 0.02
CABLE_APPROACH = 0.90                                                  # last span reaches the S4 bracket from the street side (A04 -y)


def cable_points():
    """world points of the rerouted POLY spline: pole top -> A (sagging span), A -> B along A04's parapet face, B -> a point CABLE_APPROACH m
    in front of the S4 service bracket (sagging span, clear of S4's slab corner), -> S4 bracket"""
    z = U["A04"]["plan_ffl"] + CABLE_Z_LOCAL
    A, B = (UW("A04", *CABLE_ANCHORS_LOCAL[k]) for k in ("A", "B"))

    def span(p, q, n):
        L = math.dist(p[:2], q[:2])
        return [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n,
                 p[2] + (q[2] - p[2]) * i / n - 4 * CABLE_SAG * L * (i / n) * (1 - i / n)) for i in range(n + 1)]
    pts = span(CABLE_ENDS[0], (A[0], A[1], z), 4)
    e = CABLE_ENDS[1]
    Y = P["A04"]["y_axis"]
    q = (e[0] - Y[0] * CABLE_APPROACH, e[1] - Y[1] * CABLE_APPROACH, e[2] + 0.02)
    pts += span((B[0], B[1], z), q, 8)
    pts += [e]
    return [tuple(round(v, 4) for v in p) for p in pts]


CABLE_BRACKETS = dict(CABLE_ANCHORS_LOCAL)

# ------------------------------------------------------------------------------------------------ Street Edge R2 local rollout
# Approved reference blend/approved/favela_street_edge_prototype_r2.blend (read-only): its "street edge" is a clean, grounded street boundary
# (smooth street/ground transition, stair treads and retaining-wall feet meeting the street with 0 gaps). The local rollout adds a low
# concrete plinth-to-street curb in front of every new Stage A frontage (CL08, Batch 5A, 5B, 5C): stepped panels following the street
# ground, 5 cm above its highest point, with a 6 mm gap to the plinth face; no panel at door steps, inside a carriageway, near the route or
# touching any existing mesh (the make script drops those, deterministically).
EDGE = dict(width=0.16, gap=0.006, rise=0.05, below=0.12, panel=0.90, min_panel=0.30, door_clear=0.14, route_clear=0.50,
            street_clear=0.01, top_below_ffl=0.05, mat="Concrete")
EDGE_BATCHES = ("CL08", "5A", "5B", "5C")
