"""Coplanar z-fighting resolver for newly generated favela_res meshes (favela_res 1.1, A-CL08-PILOT-01B; opt-in, used by the CL08 build).

The residential kit builds closed solids as a box soup. Where two solids meet flush (frame jamb / head, sill / wall top, railing post /
top rail, plinth pieces...) two faces of the same orientation share one plane and overlap: z-fighting in the engine.
resolve(objects) finds every such pair (|n1.n2| > 0.9999, plane distance < 0.1 mm, overlap > 1e-6 m2, same facing) among `objects`
(and against `context` objects, which are never edited) and moves the smaller face of each pair `step` metres inward along its normal,
so its own solid shrinks behind the other face. MB solids own their vertices (8-vertex boxes, prisms), so only that solid changes.
Repeats until no pair is left. Deterministic (sorted iteration, no randomness). Opposite-facing contacts are hidden and left alone.
"""
import math

from mathutils import Vector

STEP = 0.002


def _area2(p):
    return 0.5 * sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))


def _clip(subject, a, b):
    def inside(p): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12

    def inter(p, q):
        x1, y1, x2, y2, x3, y3, x4, y4 = *p, *q, *a, *b
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-15:
            return q
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    out = []
    for i in range(len(subject)):
        cur, prev = subject[i], subject[i - 1]
        if inside(cur):
            if not inside(prev):
                out.append(inter(prev, cur))
            out.append(cur)
        elif inside(prev):
            out.append(inter(prev, cur))
    return out


def _tri_overlap(t1, t2, ax):
    k = [i for i in range(3) if i != ax]
    p = [(v[k[0]], v[k[1]]) for v in t1]
    q = [(v[k[0]], v[k[1]]) for v in t2]
    if _area2(p) < 0:
        p = p[::-1]
    if _area2(q) < 0:
        q = q[::-1]
    poly = p
    for i in range(3):
        poly = _clip(poly, q[i], q[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    return abs(_area2(poly))


def _tris(ob):
    me = ob.data
    me.calc_loop_triangles()
    mw = ob.matrix_world
    out = []
    for t in me.loop_triangles:
        pts = [mw @ me.vertices[i].co for i in t.vertices]
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if n.length < 1e-12:
            continue
        out.append((ob.name, t.polygon_index, [tuple(p) for p in pts], tuple(n.normalized())))
    return out


def same_facing_pairs(objects, context=()):
    tris = [t for o in list(objects) + list(context) for t in _tris(o)]
    edit = {o.name for o in objects}
    buckets = {}
    for k, (on, pi, pts, n) in enumerate(tris):
        cn = n
        for c in n:
            if abs(c) > 1e-6:
                cn = n if c > 0 else tuple(-x for x in n)
                break
        d = sum(cn[i] * pts[0][i] for i in range(3))
        buckets.setdefault((round(cn[0], 3), round(cn[1], 3), round(cn[2], 3), round(d, 3)), []).append((k, cn, d))
    pairs = {}
    for key in sorted(buckets):
        cand = list(buckets[key])
        for dd in (-0.001, 0.001):
            nk = (key[0], key[1], key[2], round(key[3] + dd, 3))
            if nk in buckets and nk > key:
                cand += buckets[nk]
        for i in range(len(cand)):
            for j in range(i + 1, len(cand)):
                ki, ni, di = cand[i]
                kj, nj, dj = cand[j]
                if abs(di - dj) > 1e-4 or abs(sum(ni[a] * nj[a] for a in range(3))) < 0.9999:
                    continue
                A, B = tris[ki], tris[kj]
                if (A[0], A[1]) == (B[0], B[1]):
                    continue
                if A[0] not in edit and B[0] not in edit:
                    continue
                if sum(A[3][a] * B[3][a] for a in range(3)) <= 0:
                    continue
                ax = max(range(3), key=lambda a: abs(ni[a]))
                ov = _tri_overlap(A[2], B[2], ax)
                if ov <= 1e-6:
                    continue
                pk = tuple(sorted([(A[0], A[1]), (B[0], B[1])]))
                pairs[pk] = pairs.get(pk, 0.0) + ov
    return {k: v for k, v in pairs.items() if v > 1e-6}


def _poly_area(ob, pi):
    return ob.data.polygons[pi].area


def resolve(objects, context=(), step=STEP, max_iter=8):
    """Edit `objects` in place; returns a log [{iteration, pairs, moved}] and asserts that no same-facing pair is left."""
    import bpy
    objects = sorted(objects, key=lambda o: o.name)
    edit = {o.name for o in objects}
    log = []
    for it in range(max_iter):
        bpy.context.view_layer.update()
        pairs = same_facing_pairs(objects, context)
        if not pairs:
            log.append(dict(iteration=it, pairs=0, moved=0))
            return log
        move = set()
        for (fa, fb) in sorted(pairs):
            cands = [f for f in (fa, fb) if f[0] in edit]
            if len(cands) == 2:
                cands.sort(key=lambda f: (round(_poly_area(bpy.data.objects[f[0]], f[1]), 6), f[0], f[1]))
            move.add(cands[0])
        by_obj = {}
        for on, pi in sorted(move):
            by_obj.setdefault(on, []).append(pi)
        for on, pis in by_obj.items():
            me = bpy.data.objects[on].data
            delta = {}
            for pi in pis:
                p = me.polygons[pi]
                n = Vector(p.normal)
                for vi in p.vertices:
                    delta[vi] = delta.get(vi, Vector()) - n * step
            for vi, dv in delta.items():
                me.vertices[vi].co += dv
            me.update()
        log.append(dict(iteration=it, pairs=len(pairs), moved=len(move)))
    raise AssertionError(f"z-fight resolver did not converge: {log}")


_ = math
