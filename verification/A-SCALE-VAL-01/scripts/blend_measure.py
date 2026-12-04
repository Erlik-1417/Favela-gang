# A-SCALE-VAL-01: deterministic human-scale measurements on the R2 Blender source (read-only; never saves).
#   blender -b blend/active/favela_neighborhood_composition_v2_integrated_r2.blend --python-exit-code 1 \
#       --python verification/A-SCALE-VAL-01/scripts/blend_measure.py -- <probes.json> <out.json>
# Rays use scene.ray_cast on the evaluated render geometry. Always skipped: FX_* (preview haze volume), FIG_* (1.75 m reference
# figures). Per-probe 'exclude' tokens skip door leaves. Also derives window sills, Mercadinho fixtures and fixture clashes
# from loose mesh parts.
import bpy, bmesh, json, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
probes = json.load(open(argv[0]))
out_path = argv[1]
scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
ALWAYS = ("FX_", "FIG_")
HEIGHTS = (0.3, 1.0, 1.675)
AX = {"x": Vector((1, 0, 0)), "y": Vector((0, 1, 0))}


def r4(v):
    return None if v is None else round(v, 4)


def cast(o, d, dist, excl=()):
    """First hit along d within dist, skipping excluded objects. Returns (distance, name, location) or None."""
    o = Vector(o); d = Vector(d).normalized(); trav = 0.0
    for _ in range(64):
        if trav >= dist:
            return None
        hit, loc, nrm, idx, ob, mat = scene.ray_cast(dg, o, d, distance=dist - trav)
        if not hit:
            return None
        t = (loc - o).length
        n = ob.name
        if n.startswith(ALWAYS) or any(tok and tok in n for tok in excl):
            o = loc + d * 1e-4; trav += t + 1e-4; continue
        return trav + t, n, loc
    return None


def floor_at(x, y, zg, excl=()):
    h = cast((x, y, zg + 1.2), (0, 0, -1), 3.5, excl)
    return (None, None) if h is None else (h[2].z, h[1])


def width_at(x, y, z, axis, excl=(), maxd=40.0):
    a = AX[axis]
    p = cast((x, y, z), a, maxd, excl); n = cast((x, y, z), -a, maxd, excl)
    w = (p[0] + n[0]) if (p and n) else None
    return {"width": r4(w), "plus": r4(p[0]) if p else None, "plus_hit": p[1] if p else None,
            "minus": r4(n[0]) if n else None, "minus_hit": n[1] if n else None}


def up_at(x, y, z, excl=()):
    h = cast((x, y, z + 0.02), (0, 0, 1), 15.0, excl)
    return (None, None) if h is None else (h[0] + 0.02, h[1])


def m_width(pr):
    x, y = pr["p"]; ex = pr.get("exclude", [])
    fz, fn = floor_at(x, y, pr["z"], ex)
    r = {"floor_z": r4(fz), "floor_hit": fn}
    if fz is None:
        return r
    r["widths"] = {str(h): width_at(x, y, fz + h, pr["axis"], ex) for h in HEIGHTS}
    ws = [v["width"] for v in r["widths"].values() if v["width"] is not None]
    r["min_width"] = r4(min(ws)) if ws else None
    ch, cn = up_at(x, y, fz, ex)
    r["clear_height"] = r4(ch); r["ceiling_hit"] = cn
    return r


STEP = 0.05          # walk sample spacing
STEP_OFFSET = 0.30   # CharacterController.stepOffset: larger level changes end the walkable corridor


def walk_dir(x, y, fz, d, maxd=30.0):
    """Walk from (x, y) along d on the floor until a wall (hit at 0.35 or 1.0 m above the floor within one step), a step up or
    drop above STEP_OFFSET, or no floor. Returns (distance, edge description)."""
    p = Vector((x, y, 0)); zp = fz; dist = 0.0
    while dist < maxd:
        for hh in (0.35, 1.0):
            h = cast((p.x, p.y, zp + hh), d, STEP)
            if h is not None:
                return dist + h[0], "wall: " + h[1]
        q = p + d * STEP
        z, nm = floor_at(q.x, q.y, zp)
        if z is None:
            return dist, "no floor"
        if z - zp > STEP_OFFSET:
            return dist, "step up %.2f m: %s" % (z - zp, nm)
        if zp - z > STEP_OFFSET:
            return dist, "drop %.2f m to %s" % (zp - z, nm)
        p = q; zp = z; dist += STEP
    return dist, "open (>= %.0f m)" % maxd


def m_walk(pr):
    r = m_width(pr)
    if r.get("floor_z") is None:
        return r
    x, y = pr["p"]; a = AX[pr["axis"]]
    dp, ep = walk_dir(x, y, r["floor_z"], a); dn, en = walk_dir(x, y, r["floor_z"], -a)
    r["walk"] = {"plus": r4(dp), "plus_edge": ep, "minus": r4(dn), "minus_edge": en, "width": r4(dp + dn),
                 "capsule_centre_corridor": r4(dp + dn - 0.60)}
    return r


def m_stair(pr):
    a = Vector((pr["a"][0], pr["a"][1], 0)); b = Vector((pr["b"][0], pr["b"][1], 0))
    L = (b - a).length; n = int(L / 0.01)
    samples = []
    for i in range(n + 1):
        t = i / n; p = a.lerp(b, t)
        zs = pr["za"] + (pr["zb"] - pr["za"]) * t + 1.6
        h = cast((p.x, p.y, zs), (0, 0, -1), 4.0)
        samples.append((round(t * L, 3), None if h is None else h[2].z, None if h is None else h[1]))
    # plateaus: consecutive samples within 0.012 m of the running level
    pl = []
    for s, z, nm in samples:
        if z is None:
            continue
        if pl and abs(z - pl[-1]["z"]) < 0.012:
            pl[-1]["s1"] = s; pl[-1]["n"] += 1
        else:
            pl.append({"s0": s, "s1": s, "z": z, "n": 1, "hit": nm})
    pl = [p for p in pl if p["n"] >= 3]
    treads, risers, head, widths = [], [], [], []
    for i, p in enumerate(pl):
        p["len"] = p["s1"] - p["s0"] + 0.01
        if i > 0:
            risers.append(abs(p["z"] - pl[i - 1]["z"]))
        if 0 < i < len(pl) - 1:
            treads.append(p["len"])
        c = a.lerp(b, ((p["s0"] + p["s1"]) / 2) / L)
        hh, hn = up_at(c.x, c.y, p["z"])
        p["headroom"] = r4(hh); p["head_hit"] = hn
        if 0 < i < len(pl) - 1 and hh is not None:
            head.append(hh)
        w = [width_at(c.x, c.y, p["z"] + h, pr["waxis"])["width"] for h in (0.3, 1.0)]
        w = [v for v in w if v is not None]
        if w and 0 < i < len(pl) - 1:
            widths.append(min(w))
        p["width"] = r4(min(w)) if w else None
    stat = lambda v: {"n": len(v), "min": r4(min(v)), "max": r4(max(v)), "mean": r4(sum(v) / len(v))} if v else None
    return {"plateaus": [{k: (r4(v) if isinstance(v, float) else v) for k, v in p.items()} for p in pl],
            "risers": stat(risers), "treads": stat(treads), "headroom": stat(head), "width": stat(widths),
            "total_rise": r4(pl[-1]["z"] - pl[0]["z"]) if len(pl) > 1 else None,
            "riser_list": [r4(v) for v in risers], "tread_list": [r4(v) for v in treads]}


def m_rail(pr):
    if "p" in pr:
        x, y = pr["p"]
        top = cast((x, y, pr["z"] + 4.0), (0, 0, -1), 8.0)
        fz, fn = floor_at(pr["fp"][0], pr["fp"][1], pr["z"])
        return {"top_z": r4(top[2].z) if top else None, "top_hit": top[1] if top else None, "floor_z": r4(fz), "floor_hit": fn,
                "height": r4(top[2].z - fz) if (top and fz is not None) else None}
    x, y = pr["scan"]; d = Vector((pr["dir"][0], pr["dir"][1], 0)).normalized()
    fz, fn = floor_at(x, y, pr["z"])
    if fz is None:
        return {"error": "no floor"}
    h = cast((x, y, fz + 0.3), d, 30.0)
    if h is None:
        return {"floor_z": r4(fz), "error": "no barrier within 30 m"}
    hp = h[2] + d * 0.03
    top = cast((hp.x, hp.y, fz + 4.0), (0, 0, -1), 8.0)
    near = h[2] - d * 0.25
    nz, nn = floor_at(near.x, near.y, fz)
    return {"scan_floor_z": r4(fz), "barrier_dist": r4(h[0]), "barrier_hit": h[1], "barrier_at": [r4(hp.x), r4(hp.y)],
            "top_z": r4(top[2].z) if top else None, "top_hit": top[1] if top else None,
            "floor_z_at_barrier": r4(nz), "height": r4(top[2].z - nz) if (top and nz is not None) else None}


def m_levels(pr):
    pts = []
    for nm, x, y, zg in pr["pts"]:
        z, h = floor_at(x, y, zg)
        pts.append({"name": nm, "p": [x, y], "z": r4(z), "hit": h})
    steps = [{"from": pts[i - 1]["name"], "to": pts[i]["name"],
              "delta": r4(pts[i]["z"] - pts[i - 1]["z"]) if (pts[i]["z"] is not None and pts[i - 1]["z"] is not None) else None}
             for i in range(1, len(pts))]
    return {"points": pts, "steps": steps}


def parts(name):
    ob = bpy.data.objects[name]; ev = ob.evaluated_get(dg); me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(ev.matrix_world); bm.verts.ensure_lookup_table()
    seen = set(); res = []
    for v in bm.verts:
        if v.index in seen:
            continue
        st = [v]; seen.add(v.index); cs = []
        while st:
            c = st.pop(); cs.append(c.co.copy())
            for e in c.link_edges:
                o = e.other_vert(c)
                if o.index not in seen:
                    seen.add(o.index); st.append(o)
        res.append(([min(p[i] for p in cs) for i in range(3)], [max(p[i] for p in cs) for i in range(3)]))
    bm.free(); ev.to_mesh_clear()
    return res


def windows():
    rows = []
    for mn, mx in parts("BLD_Residential_001_Glass_Dark"):
        zc = (mn[2] + mx[2]) / 2
        fl, lvl = (2.42, "ground") if zc < 5.4 else ((5.50, "upper") if zc < 8.3 else (8.50, "third (inaccessible)"))
        sill, head = mn[2] - fl, mx[2] - fl
        rows.append({"level": lvl, "x": [r4(mn[0]), r4(mx[0])], "y": [r4(mn[1]), r4(mx[1])],
                     "glass_w": r4(max(mx[0] - mn[0], mx[1] - mn[1])), "glass_h": r4(mx[2] - mn[2]),
                     "sill": r4(sill), "head": r4(head), "eye_in_glass": sill <= 1.675 <= head,
                     "eye_minus_head": r4(1.675 - head)})
    return rows


def mercadinho():
    ps = parts("BLD_M1_Mercadinho_Shell")
    floor = 1.05
    # fixture tops: horizontal faces whose top lies 0.5-2.2 m above the shop floor, inside the room
    fx = []
    for mn, mx in ps:
        if abs(mx[2] - mn[2]) < 1e-3 and 1.5 < mn[2] < 3.3 and (mx[0] - mn[0]) > 0.05 and (mx[1] - mn[1]) > 0.05:
            fx.append({"top_z": r4(mn[2]), "height": r4(mn[2] - floor), "x": [r4(mn[0]), r4(mx[0])], "y": [r4(mn[1]), r4(mx[1])],
                       "w": r4(mx[0] - mn[0]), "d": r4(mx[1] - mn[1])})
    def kind(f):
        h = f["height"]
        if f["w"] < 0.1 or f["d"] < 0.1: return "flat panel (door leaf / decal)"
        if abs(h - 1.0) < 0.05: return "counter"
        if abs(h - 1.8) < 0.05: return "shelf run"
        if abs(h - 1.9) < 0.05: return "cooler"
        if abs(h - 2.1) < 0.05: return "door leaf"
        return "other"
    for f in fx:
        f["kind"] = kind(f)
    walls = [{"name": "partition (front room / stockroom)", "x": [39.80, 48.70], "y": [17.50, 17.70]},
             {"name": "east wall inner face", "x": [48.70, 49.00], "y": [12.70, 19.70]}]
    clashes = []
    items = [(f["kind"] + " @x%.2f-%.2f y%.2f-%.2f" % (f["x"][0], f["x"][1], f["y"][0], f["y"][1]), f["x"], f["y"]) for f in fx if f["kind"] in ("counter", "shelf run", "cooler")]
    items += [(w["name"], w["x"], w["y"]) for w in walls]
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            ox = min(a[1][1], b[1][1]) - max(a[1][0], b[1][0]); oy = min(a[2][1], b[2][1]) - max(a[2][0], b[2][0])
            if ox > 0.005 and oy > 0.005 and not ("wall" in a[0] and "wall" in b[0]):
                clashes.append({"a": a[0], "b": b[0], "overlap_x": r4(ox), "overlap_y": r4(oy)})
    return {"floor_z": floor, "fixtures": fx, "clashes": clashes}


def leaves():
    res = {}
    for n in ("BLD_Residential_001_Door_Front", "BLD_Residential_001_Door_East", "BLD_Residential_001_Gate_Balcony", "BLD_Residential_004_Steel_Door_Blue"):
        ob = bpy.data.objects[n]; ev = ob.evaluated_get(dg); me = ev.to_mesh()
        ws = [ev.matrix_world @ v.co for v in me.vertices]
        mn = [min(p[i] for p in ws) for i in range(3)]; mx = [max(p[i] for p in ws) for i in range(3)]
        res[n] = {"w": r4(max(mx[0] - mn[0], mx[1] - mn[1])), "h": r4(mx[2] - mn[2]), "bottom_z": r4(mn[2]), "top_z": r4(mx[2])}
        ev.to_mesh_clear()
    return res


out = {"source": bpy.data.filepath, "blender": bpy.app.version_string, "always_skipped": list(ALWAYS), "heights": HEIGHTS, "probes": {}}
for pr in probes["probes"]:
    t = pr["type"]
    r = (m_width(pr) if t in ("width", "opening") else m_walk(pr) if t == "walk" else m_stair(pr) if t == "stair"
         else m_rail(pr) if t == "rail" else m_levels(pr))
    out["probes"][pr["id"]] = {"label": pr["label"], "cat": pr["cat"], "type": t, **r}
out["windows_home"] = windows()
out["mercadinho_fixtures"] = mercadinho()
out["door_leaves"] = leaves()
json.dump(out, open(out_path, "w"), indent=1)
print("MEASURE_DONE", len(out["probes"]))
