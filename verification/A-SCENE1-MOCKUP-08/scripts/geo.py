"""A-SCENE1-MOCKUP-08: ray queries on an S1Dump folder (Blender frame). Run with Blender's python + numpy."""
import csv, os, numpy as np
class Geo:
    def __init__(s, d, box=(-2, 5, 62, 62), skip=('StageB3_Foliage', 'StageB1_Backdrop'), colliders_only=False, active_only=True, hide=(), later=False):
        T = np.fromfile(os.path.join(d, 'tris.bin'), dtype='<f4').reshape(-1, 3, 3)
        s.obj = []; keep = []; own = []
        for r in csv.reader(open(os.path.join(d, 'objects.tsv'), encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE):
            path, act, comps, off, n, col, subs = r[0], r[1] == '1', r[2], int(r[3]), int(r[4]), r[5], r[6]
            if '/S1_Age3/' in path: act = not later
            if '/S1_Later/' in path: act = later
            i = len(s.obj); s.obj.append(dict(path=path, name=path.split('/')[-1], active=act, comps=comps, off=off, n=n, col=col, subs=subs))
            if not n or (active_only and not act) or any(k in path for k in skip) or (colliders_only and not col): continue
            if path.split('/')[-1] in hide: continue
            keep.append(T[off:off+n]); own.append(np.full(n, i))
        s.all = T; s.T = np.concatenate(keep); s.own = np.concatenate(own)
        lo, hi = s.T.min(1), s.T.max(1)
        m = (hi[:, 0] > box[0]) & (lo[:, 0] < box[2]) & (hi[:, 1] > box[1]) & (lo[:, 1] < box[3])
        s.T, s.own = s.T[m], s.own[m]; s.lo, s.hi = s.T.min(1), s.T.max(1)
    def name(s, i): return s.obj[i]['name']
    def ray(s, o, d, far=100., many=False):
        o = np.asarray(o, float); d = np.asarray(d, float); d = d/np.linalg.norm(d); e = o+d*far
        a, b = np.minimum(o, e)-1e-4, np.maximum(o, e)+1e-4
        if d[0] == 0 and d[1] == 0:
            q = (int(np.floor(o[0])), int(np.floor(o[1]))); s.tile = getattr(s, 'tile', {}); c = s.tile.get(q)
            if c is None: c = s.tile[q] = np.where((s.hi[:, 0] >= q[0]-.01) & (s.lo[:, 0] <= q[0]+1.01) & (s.hi[:, 1] >= q[1]-.01) & (s.lo[:, 1] <= q[1]+1.01))[0]
            k = c[((s.hi[c] >= a) & (s.lo[c] <= b)).all(1)]
        else: k = np.where(((s.hi >= a) & (s.lo <= b)).all(1))[0]
        if not len(k): return [] if many else None
        t = s.T[k].astype(float); e1, e2 = t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]; p = np.cross(d, e2); det = (e1*p).sum(1)
        ok = abs(det) > 1e-12; inv = np.where(ok, 1/np.where(ok, det, 1), 0); q = o-t[:, 0]; u = (q*p).sum(1)*inv
        r = np.cross(q, e1); v = (r@d)*inv; w = (e2*r).sum(1)*inv
        h = ok & (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (w > 1e-4) & (w < far)
        res = sorted((float(w[j]), s.name(s.own[k[j]])) for j in np.where(h)[0])
        return res if many else (res[0] if res else None)
    def down(s, x, y, z=60., far=80.):
        """all surfaces under (x,y,z): [(height, object)] top first"""
        return [(round(z-t, 3), n) for t, n in s.ray((x, y, z), (0, 0, -1), far, True)]
