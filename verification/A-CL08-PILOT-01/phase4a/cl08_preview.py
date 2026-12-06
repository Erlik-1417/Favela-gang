"""A-CL08-PILOT-01A - CL08 composition massing preview, landmark visibility test, void/sliver analysis, renders.

READ-ONLY on production data. Temporary massing is created in memory on the opened R3 scene; the file is NEVER saved.
  blender -b blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend \
          --python verification/A-CL08-PILOT-01/phase4a/cl08_preview.py [-- norender]
Inputs : plans/stageA_plot_plan_r2.json, phase4a/cl08_site_audit.json (from cl08_site_audit.py)
Outputs: phase4a/cl08_preview_metrics.json, phase4a/captures/*.png
"""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector

ROOT = Path(bpy.path.abspath("//")).resolve().parents[1]
OUT = ROOT / "verification" / "A-CL08-PILOT-01" / "phase4a"
CAP = OUT / "captures"
NORENDER = "norender" in sys.argv
IDS = ["D01", "D02", "D03", "D04"]
H, PAR, EYE = 2.95, 0.95, 1.675
plan = json.loads((ROOT / "plans" / "stageA_plot_plan_r2.json").read_text(encoding="utf-8"))
P = {p["id"]: p for p in plan["plots"]}
A = json.loads((OUT / "cl08_site_audit.json").read_text(encoding="utf-8"))
src = (ROOT / "src" / "neighborhood_layout_v3.py").read_text(encoding="utf-8")
LV = {}
exec(compile(src[: src.index("\nPLAZA = ")], "neighborhood_layout_v3_head", "exec"), LV)
PLAZA = [(26.0, 30.4), (30.5, 30.0), (34.6, 31.0), (35.0, 33.4), (30.8, 34.2), (26.8, 33.6)]

sc = bpy.context.scene
for n in ("FX_Haze_PreviewOnly",):
    if n in bpy.data.objects:
        bpy.data.objects[n].hide_viewport = True
        bpy.data.objects[n].hide_render = True
tmp = bpy.data.collections.new("TMP_CL08_MASSING_UNSAVED")
sc.collection.children.link(tmp)

# ---------------------------------------------------------------- helpers
_mats = {}
def mat(name, rgba):
    if name not in _mats:
        m = bpy.data.materials.new("TMP_" + name)
        m.diffuse_color = rgba
        _mats[name] = m
    return _mats[name]
COL = dict(plinth=(0.42, 0.42, 0.40, 1), ochre=(0.78, 0.60, 0.34, 1), sage=(0.60, 0.68, 0.55, 1), turq=(0.36, 0.66, 0.64, 1),
           white=(0.86, 0.84, 0.78, 1), brick=(0.66, 0.34, 0.24, 1), slab=(0.70, 0.70, 0.68, 1), sheet=(0.55, 0.60, 0.66, 1),
           steel=(0.25, 0.25, 0.27, 1), tank=(0.18, 0.30, 0.55, 1), annex=(0.80, 0.72, 0.60, 1), figure=(0.85, 0.12, 0.10, 1),
           landmark=(0.25, 0.45, 0.85, 1), red=(0.90, 0.05, 0.05, 1), mag=(0.85, 0.10, 0.80, 1), orange=(1.0, 0.55, 0.05, 1),
           yellow=(1.0, 0.85, 0.05, 1), black=(0.02, 0.02, 0.02, 1), wht=(1, 1, 1, 1), step=(0.60, 0.60, 0.58, 1), green=(0.10, 0.60, 0.20, 1))

def prism(name, poly, z0, z1, col, coll=tmp):
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in poly]
    hi = [bm.verts.new((x, y, z1)) for x, y in poly]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    n = len(poly)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat(col, COL[col]))
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    return ob

def sloped(name, poly, zf, zb, t, col):
    """thin roof sheet: front edge (poly[0],poly[1]) at zf, back edge at zb"""
    zs = [zf, zf, zb, zb]
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z)) for (x, y), z in zip(poly, zs)]
    hi = [bm.verts.new((x, y, z + t)) for (x, y), z in zip(poly, zs)]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(4):
        bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat(col, COL[col]))
    ob = bpy.data.objects.new(name, me); tmp.objects.link(ob)
    return ob

def cyl(name, x, y, z0, h, r_, col):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r_, radius2=r_, depth=h)
    bm.to_mesh(me); bm.free()
    me.materials.append(mat(col, COL[col]))
    ob = bpy.data.objects.new(name, me); ob.location = (x, y, z0 + h / 2); tmp.objects.link(ob)
    return ob

def frame(pid):
    p = P[pid]; o, ax, ay = p["origin"], p["x_axis"], p["y_axis"]
    return lambda lx, ly: (o[0] + ax[0] * lx + ay[0] * ly, o[1] + ax[1] * lx + ay[1] * ly)

def rect(pid, x0, y0, x1, y1):
    tw = frame(pid)
    return [tw(x0, y0), tw(x1, y0), tw(x1, y1), tw(x0, y1)]

def walls(pid, name, x0, y0, x1, y1, z0, h, col, sides=("front", "left", "right", "back"), t=0.12):
    segs = dict(front=(x0, y0, x1, y0 + t), back=(x0, y1 - t, x1, y1), left=(x0, y0, x0 + t, y1), right=(x1 - t, y0, x1, y1))
    return [prism(f"{name}_{s}", rect(pid, *segs[s]), z0, z0 + h, col) for s in sides]

def rail(pid, name, x0, y0, x1, y1, z0, sides=("front",), h=1.0):
    segs = dict(front=((x0, y0), (x1, y0)), back=((x0, y1), (x1, y1)), left=((x0, y0), (x0, y1)), right=((x1, y0), (x1, y1)))
    for s in sides:
        (ax_, ay_), (bx_, by_) = segs[s]
        L = math.hypot(bx_ - ax_, by_ - ay_); n = max(1, int(L / 1.2))
        for i in range(n + 1):
            x = ax_ + (bx_ - ax_) * i / n; y = ay_ + (by_ - ay_) * i / n
            prism(f"{name}_{s}_post{i}", rect(pid, x - 0.03, y - 0.03, x + 0.03, y + 0.03), z0, z0 + h, "steel")
        prism(f"{name}_{s}_bar", rect(pid, min(ax_, bx_) - 0.03, min(ay_, by_) - 0.03, max(ax_, bx_) + 0.03, max(ay_, by_) + 0.03), z0 + h - 0.05, z0 + h, "steel")


def steps(pid, n, zg, ffl):
    """entrance risers in front of the door (local y < 0), 1.0 m wide, 0.28 m treads"""
    if n <= 0: return
    p = P[pid]; dx = p["bld_W"] * p["door_q"]
    rh = (ffl - zg) / n
    for i in range(n):
        y1 = -0.28 * (n - 1 - i) if i < n - 1 else 0.0
        prism(f"{pid}_step{i+1}", rect(pid, dx - 0.5, -0.28 * (n - 1 - i) - 0.28 if i < n - 1 else -0.28, dx + 0.5, 0.0), zg - 0.05, zg + rh * (i + 1), "step")

def figure(name, x, y):
    zg = gz(x, y)
    cyl(name, x, y, zg, 1.75, 0.22, "figure")

dg = bpy.context.evaluated_depsgraph_get()
def gz(x, y):
    return LV["ground_z"](x, y)

# ---------------------------------------------------------------- composition massing (proposal, see README Phase 4A section)
def build_cl08(d03_variant="rear_set"):
    made = []
    for pid in IDS:
        p, a = P[pid], A["plots"][pid]
        W, D, F = p["bld_W"], p["bld_D"], p["ffl_m"]
        base = a["terrain_min"] - 0.05
        prism(f"{pid}_plinth", rect(pid, 0, 0, W, D), base, F, "plinth")
        steps(pid, a["risers_required"], a["door_access_ground"], F)
        if pid == "D01":      # 3F: plaster GF, brick F1, F2 rear room + front terrace with starter bars, tank
            prism("D01_GF", rect(pid, 0, 0, W, D), F, F + H, "ochre")
            prism("D01_F1", rect(pid, 0, 0, W, D), F + H, F + 2 * H, "brick")
            prism("D01_F2", rect(pid, 0, 2.6, W, D), F + 2 * H, F + 3 * H, "brick")
            walls(pid, "D01_terr", 0, 0, W, 2.6, F + 2 * H, 0.95, "brick", ("front", "left"))
            for i, (x, y) in enumerate(((0.1, 0.1), (W - 0.25, 0.1))):
                prism(f"D01_starter{i}", rect(pid, x, y, x + 0.15, y + 0.15), F + 2 * H, F + 2 * H + 1.1, "steel")
            walls(pid, "D01_par", 0, 2.6, W, D, F + 3 * H, PAR, "brick", ("front", "left", "back"))
            tx, ty = frame(pid)(1.0, D - 1.1); cyl("D01_tank", tx, ty, F + 3 * H, 1.0, 0.55, "tank")
            for an in p["annexes"]:
                ga = A["plots"][pid]["annexes"][0]
                prism("D01_annex", an["poly"], ga["z_min"] - 0.05, ga["suggested_floor_z"] + 2.5, "annex")
        elif pid == "D02":    # 2F: plaster GF, F1 set back 1.0 m behind a covered front balcony, waiting columns
            prism("D02_GF", rect(pid, 0, 0, W, D), F, F + H, "sage")
            prism("D02_balc", rect(pid, 0, 0, W, 1.0), F + H - 0.15, F + H, "slab")
            rail(pid, "D02_rail", 0, 0.03, W, 1.0, F + H, ("front",))
            prism("D02_F1", rect(pid, 0, 1.0, W, D), F + H, F + 2 * H, "brick")
            prism("D02_balcroof", rect(pid, 0, 0, W, 1.0), F + 2 * H - 0.15, F + 2 * H, "slab")
            walls(pid, "D02_par", 0, 0, W, D, F + 2 * H, PAR, "brick", ("front", "back", "right"))
            for i, x in enumerate((0.1, 2.4)):
                prism(f"D02_starter{i}", rect(pid, x, 0.1, x + 0.2, 0.3), F + 2 * H, F + 2 * H + 1.3, "steel")
            tx, ty = frame(pid)(W - 1.2, D - 1.2); prism("D02_tankstand", rect(pid, W - 1.7, D - 1.7, W - 0.7, D - 0.7), F + 2 * H, F + 2 * H + 1.0, "steel")
            cyl("D02_tank", tx, ty, F + 2 * H + 1.0, 0.9, 0.5, "tank")
        elif pid == "D03":    # 2F capped: plaster GF; F1 variant; annexes 1F under corrugated sheet
            prism("D03_GF", rect(pid, 0, 0, W, D), F, F + H, "turq")
            if d03_variant == "full":
                prism("D03_F1", rect(pid, 0, 0, W, D), F + H, F + 2 * H, "brick")
                walls(pid, "D03_par", 0, 0, W, D, F + 2 * H, PAR, "brick")
            elif d03_variant == "rear_set":
                prism("D03_F1", rect(pid, 0, 1.8, W, D), F + H, F + 2 * H, "brick")
                rail(pid, "D03_terr", 0.03, 0.03, W - 0.03, 1.8, F + H, ("front", "left", "right"))
                walls(pid, "D03_par", 0, 1.8, W, D, F + 2 * H, 0.5, "brick", ("front", "left", "right", "back"))
            else:  # one_storey: GF + laje terrace only
                walls(pid, "D03_par", 0, 0, W, D, F + H, PAR, "brick")
            for an, ga in zip(p["annexes"], a["annexes"]):
                pl = [tuple(v) for v in an["poly"]]
                fz = ga["suggested_floor_z"]
                prism(f"D03_annex_{an['kind']}", pl, ga["z_min"] - 0.05, fz + 2.35, "annex")
                sloped(f"D03_annex_{an['kind']}_sheet", pl, fz + 2.45, fz + 2.25, 0.05, "sheet")
        elif pid == "D04":    # D_sheet: old plaster GF, newest F1 under corrugated sheet, tank on steel tower in the D02 wedge
            prism("D04_GF", rect(pid, 0, 0, W, D), F, F + H, "white")
            prism("D04_F1", rect(pid, 0, 0, W, D), F + H, F + H + 2.25, "brick")
            sloped("D04_sheet", rect(pid, -0.2, -0.25, W + 0.2, D + 0.1), F + H + 2.6, F + H + 2.3, 0.05, "sheet")
            tx, ty = frame(pid)(-0.95, D - 1.0)
            for i, (dx, dy) in enumerate(((-0.4, -0.4), (0.4, -0.4), (0.4, 0.4), (-0.4, 0.4))):
                cyl(f"D04_tower{i}", tx + dx, ty + dy, gz(tx, ty), F + 3.6 - gz(tx, ty), 0.04, "steel")
            prism("D04_towerdeck", [(tx - 0.5, ty - 0.5), (tx + 0.5, ty - 0.5), (tx + 0.5, ty + 0.5), (tx - 0.5, ty + 0.5)], F + 3.5, F + 3.6, "steel")
            cyl("D04_tank", tx, ty, F + 3.6, 1.0, 0.55, "tank")
        made.append(pid)
    # scale figures at each door access point
    for pid in IDS:
        x, y = P[pid]["door_access"]
        tw = frame(pid)
        figure(f"FIG_{pid}", x + P[pid]["x_axis"][0] * 1.2, y + P[pid]["x_axis"][1] * 1.2)

def clear_tmp():
    for ob in list(tmp.objects):
        bpy.data.objects.remove(ob, do_unlink=True)

# ---------------------------------------------------------------- landmark visibility (scene ray cast, terrain + walls + massing)
KV0, KV1 = plan["rules"]["key_views"][0][1], plan["rules"]["key_views"][0][2]
LM_G = gz(*KV1)
LM_H = 18.0     # 6 levels x 3.0 m upper bound of the future landmark (ART_DIRECTION: 4-6 levels)
def visible_frac(eye_xy, hmax=LM_H, n=37):
    dg = bpy.context.evaluated_depsgraph_get()
    e = Vector((eye_xy[0], eye_xy[1], gz(*eye_xy) + EYE))
    vis, lowest = 0, None
    for i in range(n):
        h = hmax * i / (n - 1)
        t = Vector((KV1[0], KV1[1], LM_G + h))
        d = t - e
        hit, loc, nor, idx, ob, mw = sc.ray_cast(dg, e, d.normalized(), distance=d.length - 0.3)
        if not hit:
            vis += 1
            lowest = h if lowest is None else lowest
    return round(vis / n, 3), lowest

def plaza_grid(step=1.0):
    xs = [v[0] for v in PLAZA]; ys = [v[1] for v in PLAZA]
    pts = []
    x = math.floor(min(xs)) + 0.5
    while x < max(xs):
        y = math.floor(min(ys)) + 0.5
        while y < max(ys):
            if LV["pip"](x, y, PLAZA): pts.append((x, y))
            y += step
        x += step
    return pts

metrics = dict(landmark=dict(target=KV1, ground_z=round(LM_G, 3), proxy_height_m=LM_H, eye=KV0, eye_height_m=EYE), variants={})
grid_pts = plaza_grid(1.0)
for variant in ("none", "full", "rear_set", "one_storey"):
    clear_tmp()
    if variant != "none":
        build_cl08(variant)
    bpy.context.view_layer.update()
    f, low = visible_frac(KV0)
    g = [visible_frac(pt)[0] for pt in grid_pts]
    metrics["variants"][variant] = dict(key_eye_visible_frac=f, key_eye_lowest_visible_m=low,
                                        plaza_points=len(g), plaza_points_with_ge_50pct=sum(1 for v in g if v >= 0.5),
                                        plaza_points_with_any=sum(1 for v in g if v > 0), plaza_mean_visible=round(sum(g) / len(g), 3),
                                        best_plaza_point=list(grid_pts[int(np.argmax(g))]), best_visible=max(g))

# ---------------------------------------------------------------- free-space pockets / slivers between CL08 solids (0.1 m raster)
solids_by = {pid: P[pid]["bld"] for pid in IDS}
solids_by.update({f"{pid}:{an['kind']}": an["poly"] for pid in IDS for an in P[pid]["annexes"]})
solids = [[tuple(v) for v in P[pid]["bld"]] for pid in IDS] + [[tuple(v) for v in an["poly"]] for pid in IDS for an in P[pid]["annexes"]]
x0, y0, x1, y1 = 20.0, 34.0, 44.0, 63.0
st = 0.1
X, Y = np.meshgrid(np.arange(x0, x1, st) + st / 2, np.arange(y0, y1, st) + st / 2, indexing="ij")
inside = np.zeros(X.shape, bool)
dist = np.full(X.shape, 99.0)
for poly in solids:
    pa = np.array(poly)
    ins = np.ones(X.shape, bool)
    for i in range(len(pa)):
        a, b = pa[i], pa[(i + 1) % len(pa)]
        ins &= ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) <= 0  # polygons are clockwise
        ab = b - a; L2 = ab @ ab
        t = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / L2, 0, 1)
        dist = np.minimum(dist, np.hypot(X - (a[0] + t * ab[0]), Y - (a[1] + t * ab[1])))
    if ins.sum() == 0:  # orientation guard
        ins = np.ones(X.shape, bool)
        for i in range(len(pa)):
            a, b = pa[i], pa[(i + 1) % len(pa)]
            ins &= ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) >= 0
    inside |= ins
free = ~inside
street = np.zeros(X.shape, bool)
for s_ in LV["STREETS"]:
    for k in range(len(s_.pts) - 1):
        a, b = np.array(s_.pts[k]), np.array(s_.pts[k + 1]); ab = b - a; L2 = ab @ ab
        if L2 == 0: continue
        t = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / L2, 0, 1)
        street |= np.hypot(X - (a[0] + t * ab[0]), Y - (a[1] + t * ab[1])) <= s_.hw(s_.cum[k])

def flood(passable, seed_mask):
    from collections import deque
    seen = np.zeros(passable.shape, bool)
    q = deque(zip(*np.nonzero(seed_mask & passable)))
    for i, j in q: seen[i, j] = True
    while q:
        i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < passable.shape[0] and 0 <= b < passable.shape[1] and passable[a, b] and not seen[a, b]:
                seen[a, b] = True; q.append((a, b))
    return seen

# area of interest = free cells within 2.5 m of at least two different solids (the junction zone)
near = np.zeros(X.shape, int)
for poly in solids:
    pa = np.array(poly); dd = np.full(X.shape, 99.0)
    for i in range(len(pa)):
        a, b = pa[i], pa[(i + 1) % len(pa)]; ab = b - a; L2 = ab @ ab
        t = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / L2, 0, 1)
        dd = np.minimum(dd, np.hypot(X - (a[0] + t * ab[0]), Y - (a[1] + t * ab[1])))
    near += (dd < 2.5).astype(int)
zone = free & (near >= 2)
pockets = {}
for w in (0.0, 0.6, 0.9):
    passable = free & (dist >= w / 2)
    reach = flood(passable, street)
    unreachable = zone & passable & ~reach          # a person-disc of diameter w fits here but cannot get here from a street
    pockets[f"passage_{w}m"] = dict(unreachable_m2=round(float(unreachable.sum()) * st * st, 1),
                                    junction_free_m2=round(float(zone.sum()) * st * st, 1),
                                    junction_reachable_standable_m2=round(float((zone & reach).sum()) * st * st, 1))
    if w == 0.6:
        from collections import deque
        lab = np.zeros(X.shape, int); n = 0; comps = []
        for i, j in zip(*np.nonzero(unreachable)):
            if lab[i, j]: continue
            n += 1; q = deque([(i, j)]); lab[i, j] = n; cells = []
            while q:
                a, b = q.popleft(); cells.append((a, b))
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    c, d = a + di, b + dj
                    if 0 <= c < X.shape[0] and 0 <= d < X.shape[1] and unreachable[c, d] and not lab[c, d]:
                        lab[c, d] = n; q.append((c, d))
            if len(cells) * st * st >= 0.5:
                cx = float(np.mean([X[a, b] for a, b in cells])); cy = float(np.mean([Y[a, b] for a, b in cells]))
                comps.append(dict(m2=round(len(cells) * st * st, 1), centre=[round(cx, 2), round(cy, 2)],
                                  max_inner_width_m=round(float(max(dist[a, b] for a, b in cells)) * 2, 2)))
        pockets["pockets_unreachable_at_0.6m"] = sorted(comps, key=lambda c: -c["m2"])
metrics["junction_pockets"] = pockets

# ---------------------------------------------------------------- renders
def setup_workbench(flat=False):
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "FLAT" if flat else "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_shadows = not flat
    sh.show_cavity = not flat
    sh.show_object_outline = True
    sh.object_outline_color = (0.05, 0.05, 0.05)
    sc.display.shadow_focus = 0.2
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 95
    sc.render.film_transparent = False
    sc.render.resolution_percentage = 100
    sh.background_type = "VIEWPORT"
    sh.background_color = (0.70, 0.78, 0.86)

def cam(name, loc, look, lens=24, ortho=None):
    cd = bpy.data.cameras.new(name)
    cd.clip_start, cd.clip_end = 0.1, 400
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    else:
        cd.lens = lens
    co = bpy.data.objects.new(name, cd); tmp.objects.link(co)
    co.location = loc
    d = Vector(look) - Vector(loc)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return co

def text(body, x, y, z, size, col, coll=tmp, rot=0.0, face=None):
    cu = bpy.data.curves.new("T_" + body[:8], "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.materials.append(mat(col, COL[col]))
    ob = bpy.data.objects.new("T_" + body[:8], cu); ob.location = (x, y, z); ob.rotation_euler = (0, 0, rot); coll.objects.link(ob)
    if face is not None:
        c = ob.constraints.new("TRACK_TO"); c.target = face; c.track_axis = "TRACK_Z"; c.up_axis = "UP_Y"
    return ob

def strip(name, a, b, w, z, col):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); nx, ny = -dy / L * w / 2, dx / L * w / 2
    return prism(name, [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], z, z + 0.05, col)

renders = []
if not NORENDER:
    CAP.mkdir(parents=True, exist_ok=True)
    clear_tmp(); build_cl08("rear_set")
    lm = prism("LANDMARK_PROXY_18m", [(KV1[0] - 3, KV1[1] - 3), (KV1[0] + 3, KV1[1] - 3), (KV1[0] + 3, KV1[1] + 3), (KV1[0] - 3, KV1[1] + 3)], LM_G - 0.5, LM_G + LM_H, "landmark")
    # --- 01 top-down site & elevation plan
    setup_workbench(flat=True)
    sc.render.resolution_x, sc.render.resolution_y = 1500, 1500
    ZT = 22.0
    lab = []
    for pid in IDS:
        p, a = P[pid], A["plots"][pid]
        c = p["centre"]
        lab.append(text(f"{pid}  {p['storeys']}F  {p['units']}u", c[0], c[1] + 0.35, ZT, 0.55, "black"))
        lab.append(text(f"FFL {p['ffl_m']:.2f}", c[0], c[1] - 0.35, ZT, 0.42, "black"))
        lab.append(text(f"plinth {a['plinth_depth_max_m']:.2f}", c[0], c[1] - 0.95, ZT, 0.34, "black"))
        for n_, cv in a["corners"].items():
            x, y = cv["xy"]; dx, dy = c[0] - x, c[1] - y; L = math.hypot(dx, dy)
            lab.append(text(f"{cv['z']:.2f}", x + dx / L * 0.75, y + dy / L * 0.75, ZT, 0.3, "wht"))
        dxy = p["door_access"]; fx, fy = a["door_facade_xy"]
        strip(f"ARROW_{pid}", dxy, (fx, fy), 0.22, ZT - 1, "green")
        lab.append(text(f"{a['risers_required']}R {a['entrance_rise_m']:.2f}", dxy[0] - p["y_axis"][0] * 0.9, dxy[1] - p["y_axis"][1] * 0.9, ZT, 0.32, "green"))
        sv = list(a["street_clear"].items())[0]
        for an in a["annexes"]:
            ax_ = np.mean([q["xy"][0] for q in an["corners"]]); ay_ = np.mean([q["xy"][1] for q in an["corners"]])
            lab.append(text(f"annex 1F fl {an['suggested_floor_z']:.2f}", ax_, ay_, ZT, 0.28, "black"))
    for sm in A["seams"]:
        if sm["kind"] == "shared_wall" and sm["seam_ends"] and ":" not in sm["b"]:
            a_, b_ = sm["seam_ends"]
            strip(f"SEAM_{sm['a']}_{sm['b']}", a_[:2], b_[:2], 0.3, ZT - 1, "red")
            mx, my = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2
            lab.append(text(f"shared {sm['shared_len_m']}m  dFFL {sm['ffl_step_m']}", mx + 1.2, my + 1.0, ZT, 0.3, "red"))
    for pc in metrics["junction_pockets"]["pockets_unreachable_at_0.6m"]:
        cx, cy = pc["centre"]
        cyl(f"POCKET_{cx}", cx, cy, ZT - 1.2, 0.05, 0.35, "mag")
        lab.append(text(f"trapped {pc['m2']}m2", cx, cy - 0.6, ZT, 0.3, "mag"))
    for sm in A["seams"]:
        if sm["kind"] in ("point_contact", "gap") and not (sm["a"].split(":")[0] == sm["b"].split(":")[0]):
            pa_ = [tuple(v) for v in solids_by[sm["a"]]]; pb_ = [tuple(v) for v in solids_by[sm["b"]]]
            best = min([(LV["seg_dist_pt"](v[0], v[1], *pb_[i], *pb_[(i + 1) % 4]), v) for v in pa_ for i in range(4)] +
                       [(LV["seg_dist_pt"](v[0], v[1], *pa_[i], *pa_[(i + 1) % 4]), v) for v in pb_ for i in range(4)])
            vx, vy = best[1]
            cyl(f"WEDGE_{sm['a']}_{sm['b']}", vx, vy, ZT - 1.2, 0.05, 0.3, "orange")
            lab.append(text(f"{sm['a'].replace(':', ' ')} / {sm['b'].replace(':', ' ')}: {sm['kind'].replace('_', ' ')} {sm['min_gap_m']:.2f}m, {sm['edge_angle_deg']:.0f}deg wedge", vx + 0.2, vy + 0.5, ZT, 0.27, "black"))
    strip("KEYVIEW", KV0, KV1, 0.12, ZT - 1, "yellow")
    for s_ in (-1, 1):
        dx, dy = KV1[0] - KV0[0], KV1[1] - KV0[1]; L = math.hypot(dx, dy); nx, ny = -dy / L * 1.2 * s_, dx / L * 1.2 * s_
        strip(f"KEYBUF{s_}", (KV0[0] + nx, KV0[1] + ny), (KV1[0] + nx, KV1[1] + ny), 0.05, ZT - 1, "yellow")
    lab.append(text("Plaza -> landmark key view (+/-1.2 m)", 36.6, 36.6, ZT, 0.32, "yellow", rot=math.atan2(KV1[1] - KV0[1], KV1[0] - KV0[0])))
    for sid, lx, ly, rr in (("Rua S3 (Beco da Caixa)", 22.6, 50.0, 1.35), ("Rua S1 (Rua da Volta)", 38.6, 34.6, -0.2), ("Rua S4", 42.4, 41.0, 1.2)):
        lab.append(text(sid, lx, ly, ZT, 0.4, "black", rot=rr))
    strip("SCALE5", (21.0, 35.2), (26.0, 35.2), 0.2, ZT - 1, "black"); lab.append(text("5 m", 23.5, 35.8, ZT, 0.35, "black"))
    strip("NORTH", (43.0, 59.0), (43.0, 61.0), 0.2, ZT - 1, "black"); lab.append(text("N", 43.0, 61.6, ZT, 0.5, "black"))
    co = cam("CAM_top", (32.0, 48.2, 60.0), (32.0, 48.2, 0.0), ortho=29.0)
    sc.camera = co
    sc.render.filepath = str(CAP / "cl08_01_topdown_site_elevation_plan.png")
    bpy.ops.render.render(write_still=True); renders.append(sc.render.filepath)
    for ob in lab:
        bpy.data.objects.remove(ob, do_unlink=True)
    for ob in list(tmp.objects):
        if ob.name.startswith(("ARROW_", "SEAM_", "POCKET_", "WEDGE_", "KEY", "SCALE5", "NORTH")):
            bpy.data.objects.remove(ob, do_unlink=True)
    # --- eye-level views (1.675 m above R3 terrain)
    setup_workbench(flat=False)
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    views = [("cl08_02_eye_RuaS3_bend_looking_southeast.png", (22.3, 49.6), (27.5, 41.0, 6.6), 18),
             ("cl08_03_eye_RuaS1_looking_west.png", (46.0, 32.0), (30.5, 41.0, 6.0), 24),
             ("cl08_04_eye_Plaza_to_landmark_keyview.png", tuple(KV0), (KV1[0], KV1[1], LM_G + 8.0), 28)]
    for fname, (ex, ey), look, lens in views:
        co = cam("CAM_" + fname[:8], (ex, ey, gz(ex, ey) + EYE), look, lens=lens)
        sc.camera = co
        ids = []
        for pid in IDS:
            c = P[pid]["centre"]
            ids.append(text(pid, c[0], c[1], A["plots"][pid]["parapet_top_z"] + 0.9, 0.5, "black", face=co))
        sc.render.filepath = str(CAP / fname)
        bpy.ops.render.render(write_still=True); renders.append(sc.render.filepath)
        for ob in ids:
            bpy.data.objects.remove(ob, do_unlink=True)
metrics["renders"] = [str(Path(r_).relative_to(ROOT)).replace("\\", "/") for r_ in renders]
(OUT / "cl08_preview_metrics.json").write_text(json.dumps(metrics, indent=1), encoding="utf-8")
print("CL08_PREVIEW_OK", json.dumps(metrics)[:2000])
# NOTE: no bpy.ops.wm.save_* call anywhere in this script.
