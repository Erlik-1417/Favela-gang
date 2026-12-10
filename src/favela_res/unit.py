"""Unit builder: one data spec (local frame, front at y=0) -> component meshes + info.

Code below the marker is copied verbatim from the frozen src/build_composition_test_v2.py (lines 192-199, 492-681).
"""
import math

from .core import K, MB, CLEAR, SLAB, OPEN, H, COMP  # noqa: F401
from .parts import comps, frame_floor, exposed_edges, edge_guard, stair_room, ext_stair, laundry  # noqa: F401

# ---- verbatim from build_composition_test_v2.py ----
def fl(mats, ops, rect=None, frame=False, style=None):
    return dict(mats=mats, ops=ops, rect=rect, frame=frame, style=style or {})


def M(front, left, right, back):
    return dict(front=front, left=left, right=right, back=back)


def build_unit(u, gz):
    c = comps()
    S, Wm, O, R, Dt = (c[k] for k in COMP)
    W, D = u["W"], u["D"]
    rec = []
    full = (0.0, 0.0, W, D)
    gmin = min(gz(x * W / 6, y * D / 6) for x in range(7) for y in range(7))
    # ---- favela_res 1.1 opt-in extensions (A-CL08-PILOT-01B); a spec without these keys builds exactly as before ----
    #   u["entrance_recess"] = [dict(u=<front door u on floor 0>, depth=<m>)]: door set back in an alcove, risers inside the alcove
    #   u["steps_clear_plinth"] = True: outward door steps start at the plinth face (y = -0.02), no coplanar overlap with the plinth top
    #   floor["slab_rect"]: slab above this floor (and the roof edge when it is the top floor) when larger than the walls (covered varanda);
    #                       a concrete column is added under every slab corner that is not carried by the walls
    recess = {round(r["u"], 3): r["depth"] for r in u.get("entrance_recess", [])}
    #   opt-in (A-STAGEA-B2-01): entrance_recess entry with steps="outward" -> shallow alcove (depth < (n - 1) x 0.30 m): the risers start at
    #   the recessed door sill and continue outward past the facade (narrow treads between the returns, full width in front of the plinth)
    recess_out = {round(r["u"], 3) for r in u.get("entrance_recess", []) if r.get("steps") == "outward"}
    door_w = {round(uu, 3): OPEN[k]["w"] for uu, k in u["floors"][0]["ops"].get("front", []) if OPEN[k]["kind"] == "door"}
    assert all(k in door_w for k in recess), (u["id"], "entrance_recess must name a floor-0 front door", recess, door_w)
    if recess:
        cuts = sorted((uu, uu + door_w[uu], dp) for uu, dp in recess.items())
        x = -0.02
        for a, b, dp in cuts:                      # plinth split around each alcove (no overlapping boxes, no coplanar tops)
            S.box(x, -0.02, gmin - 0.30, a, D + 0.02, 0.0, "Plinth")
            S.box(a, dp, gmin - 0.303, b, D + 0.02, -0.003, "Plinth")   # 3 mm lower: no coplanar top/bottom with its neighbours
            x = b
        S.box(x, -0.02, gmin - 0.30, W + 0.02, D + 0.02, 0.0, "Plinth")
    else:
        S.box(-0.02, -0.02, gmin - 0.30, W + 0.02, D + 0.02, 0.0, "Plinth")
    rects, slabs, info = [], [], dict(floors=len(u["floors"]))
    for i, f in enumerate(u["floors"]):
        z0 = i * H
        rect = f["rect"] or full
        mats = dict(f["mats"])
        on_edge = dict(front=abs(rect[1]) < 1e-6, back=abs(rect[3] - D) < 1e-6, left=abs(rect[0]) < 1e-6, right=abs(rect[2] - W) < 1e-6)
        party_here = [p for p in u["party"] if on_edge[p]]          # a party side only where this floor reaches the lot line
        ops = {k: v for k, v in f["ops"].items() if k not in party_here}
        for p in party_here:
            mats[p] = "Brick"
        if f["frame"]:
            frame_floor(S, Wm, O, rect, z0, ops, f["style"], rec)
        elif i == 0 and recess:
            skip = {round(rect[0] + uu, 3) for uu in recess}
            kfill = K.fill

            def _fill(mo, axis, u0, u1, c0, c1, out, zs, zh, kind, st, _k=kfill):   # the recessed door is filled at the alcove back instead
                if not (axis == "x" and out < 0 and abs(c0 - rect[1]) < 1e-6 and round(u0, 3) in skip):
                    _k(mo, axis, u0, u1, c0, c1, out, zs, zh, kind, st)
            K.fill = _fill
            try:
                rec += K.storey_walls(Wm, O, rect[0], rect[1], rect[2], rect[3], z0, z0 + CLEAR, mats, ops, z0, f["style"])
            finally:
                K.fill = kfill
            T = 0.15
            for uu, dp in recess.items():
                w, hd = door_w[uu], OPEN["door"]["head"]
                for xa, xb in ((uu - 0.12, uu), (uu + w, uu + w + 0.12)):       # alcove returns
                    Wm.box(xa, T, 0.0, xb, dp + T, hd + 0.15, mats["front"])
                Wm.box(uu, T, hd, uu + w, dp + T, hd + 0.15, mats["front"])         # soffit
                K.fill(O, "x", uu, uu + w, dp, dp + T, -1, 0.0, hd, "door", f["style"])
                rec.append(dict(side="front", key="recess", w=w, depth=dp))
        else:
            rec += K.storey_walls(Wm, O, rect[0], rect[1], rect[2], rect[3], z0, z0 + CLEAR, mats, ops, z0, f["style"])
        if f.get("sheet") and i == len(u["floors"]) - 1:
            # light roof: front wall raised 0.40 m, gable fills, corrugated sheet falling to the back on timber purlins
            x0, y0, x1, y1 = rect
            zf, zb = z0 + CLEAR + 0.40, z0 + CLEAR
            Wm.box(x0, y0, z0 + CLEAR, x1, y0 + 0.15, zf, mats["front"])
            for xa, xb in ((x0, x0 + 0.15), (x1 - 0.15, x1)):
                Wm.prism_x(xa, xb, [(y0 + 0.15, zb), (y1, zb), (y0 + 0.15, zf - 0.15 * (zf - zb) / (y1 - y0))], "Brick")
            k_ = (zf - zb) / (y1 - y0)
            zr = lambda y: zf - (y - y0) * k_ + 0.05  # noqa: E731
            for yy in (y0 + 1.2, y0 + 2.6, y0 + 4.0):
                if yy < y1 - 0.3:
                    R.box(x0, yy, zr(yy) - 0.16, x1, yy + 0.08, zr(yy) - 0.04, "Wood")
            R.slope(x0 - 0.12, x1 + 0.12, y0 - 0.30, zr(y0 - 0.30), y1 + 0.25, zr(y1 + 0.25), 0.03, "Corrugated")
            x = x0 - 0.12
            while x < x1 + 0.1:
                R.slope(x, x + 0.05, y0 - 0.30, zr(y0 - 0.30) + 0.025, y1 + 0.25, zr(y1 + 0.25) + 0.025, 0.03, "Corrugated")
                x += 0.15
            rects.append(rect)
            info["sheet_roof"] = True
            continue
        sr = f.get("slab_rect") or rect
        S.box(sr[0] - 0.02, sr[1] - 0.02, z0 + CLEAR, sr[2] + 0.02, sr[3] + 0.02, z0 + H, "Concrete")
        if sr != rect:                             # columns under the slab corners that the walls do not carry
            for cx, cy in ((sr[0], sr[1]), (sr[2] - 0.2, sr[1]), (sr[0], sr[3] - 0.2), (sr[2] - 0.2, sr[3] - 0.2)):
                if not (rect[0] - 1e-6 <= cx and cx + 0.2 <= rect[2] + 1e-6 and rect[1] - 1e-6 <= cy and cy + 0.2 <= rect[3] + 1e-6):
                    S.box(cx, cy, z0, cx + 0.2, cy + 0.2, z0 + CLEAR, "Concrete")
        rects.append(rect)
        slabs.append(sr)
        if i > 0:
            lo = rects[i - 1]
            assert lo[0] <= rect[0] + 1e-6 and lo[1] <= rect[1] + 1e-6 and rect[2] <= lo[2] + 1e-6 and rect[3] <= lo[3] + 1e-6, (u["id"], "floor outside the floor below")
    es = u.get("ext_stair")
    gap = (es["side"], es["y_land"][0] + 0.05, es["y_land"][1] - 0.05, es["to_floor"]) if es else None

    def cut(side, a0, a1, level):
        if gap and gap[0] == side and gap[3] == level:
            return [(s0, s1) for s0, s1 in ((a0, min(a1, gap[1])), (max(a0, gap[2]), a1)) if s1 - s0 > 0.05]
        return [(a0, a1)]
    # terraces on partially covered slabs
    for i in range(len(rects) - 1):
        if rects[i + 1] != rects[i]:
            tk = u.get("terrace", dict(kind="brick", h=0.9))
            for side, a0, a1 in exposed_edges(rects[i], rects[i + 1]):
                for s0, s1 in cut(side, a0, a1, i + 1):
                    edge_guard(R, Dt, rects[i], side, s0, s1, (i + 1) * H, tk["kind"], tk["h"], rough=tk.get("rough", False))
    # top roof
    top = len(rects) * H
    rf = u["roof"]
    rt = slabs[-1] if len(slabs) == len(rects) else rects[-1]
    if rf.get("parapet"):
        mat, h, cap = rf["parapet"]
        for side, a0, a1 in exposed_edges(rt, None):
            for s0, s1 in cut(side, a0, a1, len(rects)):
                edge_guard(R, Dt, rt, side, s0, s1, top, "brick", h, mat=mat, cap=cap and not rf.get("rough"), rough=rf.get("rough", False))
    sh = rf.get("stairhouse")
    tank_z = top
    if sh:
        tank_z = stair_room(c, sh["rect"], top, sh["door"], sh["mat"], rec)
    if rf.get("lean_to"):
        x0, y0, x1, y1 = rf["lean_to"]
        for x, y in ((x0, y0), (x1 - 0.06, y0)):
            Dt.box(x, y, top, x + 0.06, y + 0.06, top + 2.25, "Metal_Dark")
        R.slope(x0 - 0.1, x1, y0 - 0.2, top + 2.32, y1, top + 2.12, 0.03, "Corrugated")
        for k in range(3):
            Dt.box(x0 + 0.1, y0 + 0.6 + 0.5 * k, top + 1.85, x1 - 0.1, y0 + 0.606 + 0.5 * k, top + 1.856, "Metal_Dark")
    if rf.get("tank"):
        if rf["tank"][0] == "stairhouse":
            x0, y0, x1, y1 = sh["rect"]
            K.tank(Dt, (x0 + x1) / 2, (y0 + y1) / 2 + 0.25, tank_z, r=0.55)
        else:
            K.tank(Dt, rf["tank"][0], rf["tank"][1], top, r=0.55)
    if rf.get("rebar"):
        x0, y0, x1, y1 = rt
        pts = [(x0 + 0.1, y0 + 0.1), (x1 - 0.1, y0 + 0.1), (x0 + 0.1, y1 - 0.1), (x1 - 0.1, y1 - 0.1)]
        if rf.get("rebar_cols"):          # exposed column stubs where the next floor will stand
            for x, y in pts:
                S.box(x - 0.1, y - 0.1, top, x + 0.1, y + 0.1, top + 0.35, "Concrete")
            pts_z = top + 0.35
        else:
            pts_z = top
        for x, y in pts:
            K.rebar(Dt, x, y, pts_z, 0.6)
    if rf.get("hatch"):                    # roof hatch over an internal stair: concrete curb + steel lid
        x, y = rf["hatch"]
        S.box(x - 0.45, y - 0.60, top, x + 0.45, y + 0.60, top + 0.22, "Concrete")
        Dt.box(x - 0.47, y - 0.62, top + 0.22, x + 0.47, y + 0.62, top + 0.26, "Metal_Dark")
    if rf.get("tank_stand"):
        x, y, hs = rf["tank_stand"]
        for dx in (-0.55, 0.50):
            for dy in (-0.55, 0.50):
                Dt.box(x + dx, y + dy, top, x + dx + 0.05, y + dy + 0.05, top + hs, "Metal_Dark")
        Dt.box(x - 0.62, y - 0.62, top + hs - 0.06, x + 0.62, y + 0.62, top + hs, "Metal_Dark")
        K.tank(Dt, x, y, top + hs - 0.15, r=0.55)
    if rf.get("laundry"):
        laundry(Dt, *rf["laundry"], top)
    if rf.get("laundry_level"):
        lv, x0, y0, x1, y1 = rf["laundry_level"]
        laundry(Dt, x0, y0, x1, y1, lv * H)
    # balcony
    if u.get("balcony"):
        b = u["balcony"]
        z = b["floor"] * H
        S.box(b["x0"], -b["depth"], z - 0.14, b["x1"], 0.0, z, "Concrete")
        K.railing(Dt, "x", b["x0"], b["x1"], -b["depth"] + 0.025, z, 1.0)
        for x in (b["x0"] + 0.025, b["x1"] - 0.025):
            K.railing(Dt, "y", -b["depth"], -0.02, x, z, 1.0)
    # external stair
    if u.get("ext_stair"):
        es = u["ext_stair"]
        w = es["width"]
        xs0, xs1 = (W + 0.05, W + 0.05 + w) if es["side"] == "right" else (-0.05 - w, -0.05)
        foot, n, r = ext_stair(S, Dt, xs0, xs1, es["y_land"][0], es["y_land"][1], es["to_floor"] * H, es["down_dir"], gz)
        xo = xs1 - 0.025 if es["side"] == "right" else xs0 + 0.025
        K.railing(Dt, "y", es["y_land"][0], es["y_land"][1], xo, es["to_floor"] * H, 0.95)
        yend = es["y_land"][1] - 0.025 if es["down_dir"] < 0 else es["y_land"][0] + 0.025
        K.railing(Dt, "x", xs0, xs1, yend, es["to_floor"] * H, 0.95)
        info["ext_stair"] = dict(side=es["side"], risers=n, riser_m=round(r, 3), tread_m=0.27, width_m=w, foot_y_local=round(foot, 2))
        info["ext_stair_strip"] = (xs0, min(foot, es["y_land"][0]), xs1, max(foot, es["y_land"][1]))
    # front door steps down to the street ground (risers <= 0.18 m)
    steps = []
    for uu, k in u["floors"][0]["ops"].get("front", []):
        if OPEN[k]["kind"] != "door":
            continue
        g = gz(uu + OPEN[k]["w"] / 2, -0.6)
        if round(uu, 3) in recess_out:              # opt-in (A-STAGEA-B2-01): risers start at the recessed door and run outward
            dp, w = recess[round(uu, 3)], OPEN[k]["w"]
            n = max(1, int(math.ceil(-g / 0.18))) if g < -0.04 else 1
            r = -g / n if g < -0.04 else 0.0
            for i in range(n):                      # tread i (0 = door sill) spans y dp - 0.30 (i + 1) .. dp - 0.30 i, top -i r
                ya, yb = dp - 0.30 * (i + 1), dp - 0.30 * i
                zt, zb = -i * r, (g if g < -0.04 else min(g, 0.0)) - 0.15
                if yb > -0.02:                      # inside the alcove (plinth cut away there): between the returns
                    S.box(uu + 0.003, max(ya, -0.02), zb, uu + w - 0.003, yb, zt, "Concrete")
                if ya < -0.02:                      # in front of the plinth face: full step width
                    S.box(uu - 0.1, ya, zb, uu + w + 0.1, min(yb, -0.02), zt, "Concrete")
            steps.append(dict(door=k, risers=n if g < -0.04 else 0, riser_m=round(r, 3), depth_m=round(max(0.0, 0.30 * n - dp), 2),
                              recess_m=dp, mode="outward"))
            continue
        if round(uu, 3) in recess:                  # risers inside the alcove: riser i at y = 0.30 i, the top tread is the door sill
            dp, w = recess[round(uu, 3)], OPEN[k]["w"]
            n = max(1, int(math.ceil(-g / 0.18))) if g < -0.04 else 0
            assert (n - 1) * 0.30 <= dp + 1e-6, (u["id"], "alcove too shallow for its risers", n, dp)
            r = -g / n if n else 0.0
            for i in range(n):
                y0s, y1s = 0.30 * i, (0.30 * (i + 1) if i < n - 1 else dp)
                S.box(uu + 0.003, y0s, g - 0.15, uu + w - 0.003, y1s, g + (i + 1) * r, "Concrete")
            steps.append(dict(door=k, risers=n, riser_m=round(r, 3), depth_m=0.0, recess_m=dp))
            continue
        y_off = -0.02 if u.get("steps_clear_plinth") else 0.0
        if g < -0.04 and y_off:
            n = int(math.ceil(-g / 0.18))
            r = -g / n
            for i in range(n):
                S.box(uu - 0.1, y_off - 0.30 * (i + 1), g - 0.15, uu + OPEN[k]["w"] + 0.1, y_off - 0.30 * i, -i * r, "Concrete")
            steps.append(dict(door=k, risers=n, riser_m=round(r, 3), depth_m=round(0.30 * n, 2)))
        elif g < -0.04:
            n = int(math.ceil(-g / 0.18))
            r = -g / n
            for i in range(n):
                S.box(uu - 0.1, -0.30 * (i + 1), g - 0.15, uu + OPEN[k]["w"] + 0.1, -0.30 * i, -i * r, "Concrete")
            steps.append(dict(door=k, risers=n, riser_m=round(r, 3), depth_m=round(0.30 * n, 2)))
        else:
            S.box(uu - 0.1, y_off - 0.30, min(g, 0) - 0.15, uu + OPEN[k]["w"] + 0.1, y_off, 0.0, "Concrete")
            steps.append(dict(door=k, risers=0, depth_m=0.30))
    # opt-in (A-CL08-PILOT-01 rev.): u["side_door_steps"] = True -> outward steps for floor-0 doors on the left/right walls,
    # starting at the plinth face (x = -0.02 / W + 0.02) like steps_clear_plinth; a spec without the key builds exactly as before
    if u.get("side_door_steps"):
        for side in ("left", "right"):
            for uu, k in u["floors"][0]["ops"].get(side, []):
                if OPEN[k]["kind"] != "door":
                    continue
                w = OPEN[k]["w"]
                sg, xf = (1, W + 0.02) if side == "right" else (-1, -0.02)
                g = gz(xf + sg * 0.6, uu + w / 2)
                n = int(math.ceil(-g / 0.18)) if g < -0.04 else 0
                r = -g / n if n else 0.0
                for i in range(max(n, 1)):
                    xa, xb = xf + sg * 0.30 * i, xf + sg * 0.30 * (i + 1)
                    S.box(min(xa, xb), uu - 0.1, (g if n else min(g, 0)) - 0.15, max(xa, xb), uu + w + 0.1, -i * r, "Concrete")
                steps.append(dict(door=k, side=side, u=uu, risers=n, riser_m=round(r, 3), depth_m=round(0.30 * max(n, 1), 2)))
    info["door_steps"] = steps
    # opt-in (A-STAGEA-B1-01): u["rear_drain"] = dict(width=<m>) -> rear terrain-cut retaining detail along the back wall: concrete
    # channel bed + upstand stepped with the ground in <= 1.1 m panels (the build_annex drain, on a unit); it stops 0.03 m short of a
    # party side so it never enters the neighbour's plinth. A spec without the key builds exactly as before.
    if u.get("rear_drain"):
        w = u["rear_drain"].get("width", 0.45)
        xa = 0.03 if "left" in u["party"] else -0.10
        xb = W - 0.03 if "right" in u["party"] else W + 0.10
        x = xa
        while x < xb - 1e-6:
            x2 = min(xb, x + 1.1)
            gl = max(gz(xx, yy) for xx in (x, x2) for yy in (D + 0.03, D + 0.03 + w))
            S.box(x, D + 0.03, gl - 0.30, x2, D + 0.03 + w, gl - 0.12, "Concrete")          # channel bed
            S.box(x, D + 0.03 + w, gl - 0.30, x2, D + 0.13 + w, gl + 0.15, "Concrete")      # upstand
            x = x2
        info["rear_drain"] = dict(width=w, x=(round(xa, 2), round(xb, 2)))
    # services: meter box + PVC conduit, downpipe, sign
    ex = u.get("extras", {})
    if ex.get("meter") is not None:
        mx = ex["meter"]
        Dt.box(mx, -0.10, 1.10, mx + 0.38, 0.0, 1.60, "Meter")
        Dt.box(mx + 0.17, -0.07, 1.60, mx + 0.21, -0.03, CLEAR - 0.05, "PVC")
        Dt.box(mx + 0.17, -0.07, CLEAR - 0.09, min(W - 0.3, mx + 2.2), -0.03, CLEAR - 0.05, "PVC")
    if ex.get("meter") is not None:
        info["bracket_local"] = (ex["meter"] + 0.19, -0.06, CLEAR + 0.10)
    if ex.get("awning"):                  # corrugated awning on two steel brackets over the main door
        for uu, k in u["floors"][0]["ops"].get("front", []):
            if OPEN[k]["kind"] == "door" and OPEN[k]["w"] < 1.8:
                w = OPEN[k]["w"]
                R.slope(uu - 0.25, uu + w + 0.25, -0.85, 2.58, 0.02, 2.76, 0.025, "Corrugated")
                for xb in (uu - 0.18, uu + w + 0.15):
                    Dt.box(xb, -0.80, 2.50, xb + 0.03, 0.0, 2.55, "Metal_Dark")
                break
    if ex.get("tank_tower"):              # steel tower for the tank where the roof is only corrugated sheet
        x, y, ht = ex["tank_tower"]
        g0 = gz(x, y)
        for dx in (-0.45, 0.40):
            for dy in (-0.45, 0.40):
                Dt.box(x + dx, y + dy, g0 - 0.2, x + dx + 0.06, y + dy + 0.06, ht, "Metal_Dark")
        for zz in (g0 + 1.2, g0 + 2.4):
            Dt.box(x - 0.45, y - 0.45, zz, x + 0.46, y + 0.46, zz + 0.04, "Metal_Dark")
        Dt.box(x - 0.6, y - 0.6, ht - 0.06, x + 0.6, y + 0.6, ht, "Metal_Dark")
        K.tank(Dt, x, y, ht - 0.15, r=0.55)
        info["tank_tower_local"] = (x, y)
    if ex.get("downpipe"):
        xd = 0.12 if ex["downpipe"] == "left" else W - 0.12
        K.downpipe(Dt, xd, -0.06, gz(xd, -0.3), len(u["floors"]) * H + 0.2)
    if u.get("sign"):
        sg = u["sign"]
        Dt.box(sg["x"] - 0.05, -0.08, sg["z"] - 0.05, sg["x"] + 2.25, -0.02, sg["z"] + 0.40, "Sign_Board")
    info["rects"] = rects
    info["openings"] = rec
    info["gmin_local"] = round(gmin, 2)
    return c, info
