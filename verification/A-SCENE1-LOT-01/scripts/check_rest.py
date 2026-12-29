# A-SCENE1-LOT-01, criterion 11: everything not named in the brief equals A-SCENE1-LANE-05. Three parts, each alone.
# blender -b --factory-startup --python-exit-code 1 --python check_rest.py -- files|images|dump LAST_WORKTREE THIS_WORKTREE LAST_DUMP THIS_DUMP THIS_UNITY_COPY
import bpy, collections, csv, filecmp, json, os, re, sys, numpy as np
MODE, T, N, D0, D1, COPY = sys.argv[sys.argv.index("--") + 1:]; A = "/unity/FavelaURPTest/Assets/Favela/"; ok = True


def say(t, good=None):
    global ok; ok = ok and (good is None or bool(good)); print("CHK", "    " if good is None else "PASS" if good else "FAIL", t, flush=True)


def listing(root): return {os.path.relpath(os.path.join(a, f), root).replace("\\", "/") for a, _, c in os.walk(root) for f in c}


MAY = ("Models/Scene1LaneLowR1/", "Models/Scene1LaneUpR1/", "Textures/Scene1/T_S1_LaneUp_E_"); NEW = ("Models/Scene1LotR1", "Models/Scene1MarketR1", "Textures/Scene1/T_S1_Lot_", "Textures/Scene1/T_S1_Market_", "Materials/Scene1/M_S1_")


def files():
    a, b = listing(T + A), listing(N + A); assert len(a) > 300; diff = sorted(f for f in a & b if not filecmp.cmp(T + A + f, N + A + f, False)); say(f"11 Assets/Favela: {len(a)} files in A-SCENE1-LANE-05, {len(a & b) - len(diff)} equal here, different {diff}, missing {sorted(a - b)}", all(f.startswith(MAY) and not f.endswith(".meta") for f in diff) and not a - b)
    new = sorted(b - a); say(f"11 {len(new)} new files, all under the new names: {dict(collections.Counter(next((p for p in NEW if f.startswith(p)), f) for f in new))}", new and all(f.startswith(NEW) for f in new)); nometa = [f for f in new if not f.endswith(".meta") and f + ".meta" not in b]; say(f"11 new files without a .meta: {nometa}", not nometa)
    c = COPY + "/Assets/Favela/"; mine = [f for f in new + diff]; bad = [f for f in mine if not os.path.exists(c + f) or not filecmp.cmp(N + A + f, c + f, False)]; say(f"11 {len(mine)} new or changed files equal those of the Unity copy that was tested, except {bad}", mine and not bad)
    here = listing(c + "Models") | set(); lost = sorted(f for d in ("Materials/Scene1", "Textures/Scene1", "Models/Scene1LotR1", "Models/Scene1MarketR1") for f in listing(c + d) if not os.path.exists(N + A + d + "/" + f)); say(f"11 files of the Unity copy that were not copied back: {lost}", here and not lost)


def pixels(p): i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color"; w, h = i.size; a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)


def images():
    r = next(q["uv_rect"] for q in json.load(open(N + A + "Models/Scene1LaneUpR1/favela_scene1_lane_up_r1.json", encoding="utf8"))["lane_pieces"] if q["name"] == "E"); t = "Textures/Scene1/"; n = 0
    for f in sorted(os.listdir(T + A + t)):
        if f.endswith(".meta") or filecmp.cmp(T + A + t + f, N + A + t + f, False): n += not f.endswith(".meta"); continue
        a, b = pixels(T + A + t + f), pixels(N + A + t + f); d = np.abs(a - b).max(2) > .5 / 255; x = r[0] + np.where(d.any(0))[0] / a.shape[1] * (r[2] - r[0]); say(f"11 {f}: {d.mean() * 100:.1f} % of the pixels differ, x {x.min():.2f} to {x.max():.2f}, so at most {31.4 - x.min():.2f} m from the joint", f.startswith("T_S1_LaneUp_E_") and x.min() > 30.2)
    say(f"11 {n} images of Textures/Scene1 with the same bytes as before", n > 30)


as_set = lambda w: {tuple(np.round(t, 4).ravel()) for t in w.astype(float)}


family = lambda s: re.sub("(_(StreetEdge|TrenchFill|TrenchEdge|StepBedEdge|LaneEdge|LaneLowEdge|LaneUpEdge|LotEdge))+$", "", s); seen_ = {}      # a cut piece goes to a neighbour object with another ending, so all pieces of one old ground are compared together


def outside(old, new):
    """Heights of a cut piece of old ground on a 0.2 m grid, away from the two areas of the brief: (points, points with another height)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    X = new; tree = lambda t: BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t) * 3).reshape(-1, 3).tolist()); u, v = tree(old), tree(X); n = bad = 0; where = []
    for x in np.arange(old[..., 0].min() + .07, old[..., 0].max(), .2):
        for y in np.arange(old[..., 1].min() + .07, old[..., 1].max(), .2):
            if x > 29.5 and y > 24.5 and x < 56 and y < 46 or 11.5 < x < 16 and 29.5 < y < 33.2: continue
            f, g = (w.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))[0] for w in (u, v))
            if f is not None or g is not None: n += 1; o = f is None or g is None or abs(f.z - g.z) > .002; bad += o; o and where.append((round(x, 2), round(y, 2)))
    return n, bad, where


def dump():
    def load(d):
        X = np.fromfile(d + "/tris.bin", "<f4").reshape(-1, 3, 3)[:, ::-1]; o = collections.defaultdict(list)
        for r in csv.reader(open(d + "/objects.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE): o[r[0]].append((r[1], r[8], r[5].split("(")[0], sorted({q.split(":")[1] for q in r[6].split(";") if q}), X[int(r[3]):int(r[3]) + int(r[4])], r[2]))
        return o
    a, b = load(D0), load(D1); short = lambda n: n.split("/")[-1]; gone, new = sorted(short(n) for n in set(a) - set(b)), [n for n in set(b) - set(a)]; odd = sorted(n for n in new if not n.startswith(("S1_Lot_R1", "S1_Market_R1")))
    say(f"11 {len(a)} objects before, {len(set(a) & set(b))} still there, gone {gone}, new {len(new)}; new outside the two new groups {[short(n) for n in odd]}", not gone and all("LotEdge" in n for n in odd)); why = collections.defaultdict(list); same = 0
    fix = {p["obj"] for p in json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/../data/flicker_fix.json", encoding="utf8"))["parts"]}; house = ("S1_F1", "S1_F23", "S1_F4", "S1_F5", "S1_F6", "S1_F7", "S1_A4", "S1_N2", "S1_G1", "S1_G2"); hide = {*house, *(h + "_Openings" for h in house), "S1_mkt", "S1_mkt_shopfront", "S1_mkt_window_to_lot", "S1_Joint_N2_BLD004", "S1_Closure_h_Bars", "S1_LotSurface"}; paint = {"S1_Closure_e", "S1_YardWall", "S1_ClimbingAlley", "S1_ClimbingAlley_SideFill", "BLD_Residential_004_Brick_Red", "BLD_Residential_004_Concrete_Gray"}
    for n in sorted(set(a) & set(b)):
        for p, q in zip(a[n], b[n]):
            d = [w for w, x, y in zip(("active", "renderer", "collider", "materials", "", "parts"), p, q) if w and x != y] + ([] if p[4].shape == q[4].shape and np.array_equal(p[4], q[4]) else ["mesh"]); s = short(n)
            if not d: same += 1; continue
            if s in hide: ok_ = set(d) <= {"renderer", "collider", "parts"} and q[1] == "0" and (q[2] == p[2] or s == "S1_mkt"); k = "renderer off"
            elif s in paint and n not in fix: ok_ = d == ["materials"]; k = "material of the brief"
            elif n in fix or s in ("CL08_D02_Walls", "CL08_D04_Walls"): m = np.abs(p[4] - q[4]).max() if p[4].shape == q[4].shape and not (s.startswith("CL08_D0") and s.endswith("_Walls")) else 0 if as_set(p[4]) == as_set(q[4]) else 9; ok_ = set(d) <= {"mesh", "materials"} and m < .05; k = "stands forward or paint edge"
            elif s.startswith("TERRAIN"): f = family(s); far = seen_[f] if f in seen_ else seen_.setdefault(f, outside(*(np.concatenate([r[4] for w in m_ if short(w).startswith("TERRAIN") and family(short(w)) == f for r in m_[w]]) for m_ in (a, b)))); ok_ = "materials" not in d and far[1] == 0; k = "old ground cut in the lot or beside S1_E1, elsewhere the same height"; s = f"{s} ({far[0]} points, {far[1]} differ {far[2][:12]})"
            elif s in ("S1_LaneUp", "S1_LaneUp_Walk"): u, v = ({tuple(np.round(t, 4).ravel()) for t in w.astype(float)} for w in (p[4], q[4])); c = np.array(list(u ^ v)).reshape(-1, 3); ok_ = c[:, 0].min() > 30.0; k = f"lane edge from x {c[:, 0].min():.2f}"
            elif s in ("S1_LaneLow", "S1_LaneLow_Walk"): u, v = ({tuple(np.round(t, 4).ravel()) for t in w.astype(float)} for w in (p[4], q[4])); c = np.array(list(u ^ v)).reshape(-1, 3); ok_ = True; k = f"lower lane x {c[:, 0].min():.2f} to {c[:, 0].max():.2f} y {c[:, 1].min():.2f} to {c[:, 1].max():.2f}"
            else: ok_ = False; k = "NOT NAMED IN THE BRIEF"
            why[k, ok_].append((s, d))
    say(f"11 {same} objects exactly equal: mesh, material, collider, renderer", same > 800)
    for (k, g), v in sorted(why.items()): say(f"11 {k}: {len(v)} {v if not g or len(v) < 8 else [x[0] for x in v]}", g)


{"files": files, "images": images, "dump": dump}[MODE](); print("CHK_OK" if ok else "CHK_FAIL")
