"""Walks for criterion 10 of A-SCENE1-LOT-01, made from the cells a player can reach (safety_net.txt, 0.1 m). Every walk visits the outermost cells of a region one after the other; the way between two of them is searched on the cells."""
import collections, heapq, math
N8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]


def make(cells, layout):
    def inner(C):                                                 # one cell inside, so that the short straight pieces do not cut corners
        return {k for k in C if all((k[0] + a, k[1] + b) in C and abs(C[k[0] + a, k[1] + b] - C[k]) < .20 for a, b in N8)}

    def way(C, a, b):
        q, best, prev = [(0, a)], {a: 0}, {}
        while q:
            _, k = heapq.heappop(q)
            if k == b: break
            for n in N8:
                m = (k[0] + n[0], k[1] + n[1])
                if m not in C or (n[0] and n[1] and ((k[0] + n[0], k[1]) not in C or (k[0], k[1] + n[1]) not in C)): continue
                c = best[k] + math.hypot(*n)
                if c < best.get(m, 1e9): best[m] = c; prev[m] = k; heapq.heappush(q, (c + math.dist(m, b), m))
        if b not in prev and a != b: return None
        out = [b]
        while out[-1] != a: out.append(prev[out[-1]])
        return out[::-1]

    def tour(C, stops):
        out = [stops[0]]
        for b in stops[1:]:
            w = way(C, out[-1], b)
            if w: out += w[1:]
        keep = [out[0]]                                           # corners, and one point every 0.4 m
        for i in range(1, len(out) - 1):
            if (out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1]) != (out[i + 1][0] - out[i][0], out[i + 1][1] - out[i][1]) or math.dist(out[i], keep[-1]) >= 4: keep.append(out[i])
        return keep + [out[-1]]

    def around(C, start):
        """The outermost cells, visited by going on to the nearest one that is left."""
        edge = {k for k in C if any((k[0] + a, k[1] + b) not in C for a, b in N8)}; k = min(edge, key=lambda q: math.dist(q, start)); out = [k]; edge = {q for q in edge if math.dist(q, k) > 2.5}
        while edge: k = min(edge, key=lambda q: math.dist(q, k)); out.append(k); edge = {q for q in edge if math.dist(q, k) > 2.5}
        return out
    near = lambda C, x, y: min(C, key=lambda k: math.dist(k, (x * 10, y * 10))); pts = lambda Q: [(a * .1, b * .1, cells[a, b]) for a, b in Q]; out = []
    lot = {k: z for k, z in cells.items() if 309 <= k[0] <= 468 and 262 <= k[1] <= 436 and not (k[0] < 327 and k[1] < 292)}; seed = near(lot, 36, 36); seen = {seed}; q = collections.deque([seed])
    while q:
        k = q.popleft()
        for a, b in N8:
            m = (k[0] + a, k[1] + b)
            if m in lot and m not in seen: seen.add(m); q.append(m)
    I = inner({k: lot[k] for k in seen}); out.append(("walls", pts(tour(I, around(I, (330, 360))))))
    g = [near(I, x, y) for x, y in ((38.5, 31.2), (36.0, 30.8), (34.4, 30.8), (32.9, 30.8))]; out.append(("goal", pts(tour(I, g))))
    shop = {k: z for k, z in cells.items() if 212 <= k[0] <= 308 and 317 <= k[1] <= 385}; room = inner({k: z for k, z in shop.items() if k[1] < 367}); S = inner(shop); door = near(S, 28.6, 38.0)
    assert room and max(k[1] for k in room) > 360, "the shop cannot be reached"; out.append(("shop", pts(tour(S | room, [door] + around(room, (286, 362)) + [door]))))
    lane = inner({k: z for k, z in cells.items() if 215 <= k[0] <= 330 and 368 <= k[1] <= 392}); south = around(lane, (225, 370)); out.append(("front", pts(tour(lane, south))))
    for h in layout["houses"]:
        for w in h["walls"]:
            a, b = w["wall_from"], w["wall_to"]; l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = (d[1], -d[0])
            for i, o in enumerate(w["openings"]):
                if o.get("k") != "door" or o["z0"] > 6: continue
                m = (o["s0"] + o["s1"]) / 2; at = lambda s, t: (a[0] + d[0] * s + n[0] * t, a[1] + d[1] * s + n[1] * t); p = at(m, .30); k = near(cells, *p)
                if math.dist(k, (p[0] * 10, p[1] * 10)) > 3: continue      # behind the father's line
                Q = [near(cells, *at(m, 1.3)), near(cells, *at(m, .33)), near(cells, *at(o["s0"], .33)), near(cells, *at(o["s0"] - .5, .45)), near(cells, *at(o["s1"], .33)), near(cells, *at(o["s1"] + .5, .45)), near(cells, *at(m, .33)), near(cells, *at(m, 1.3))]; T = [Q[0]]
                for b_ in Q[1:]: T += (way(cells, T[-1], b_) or [T[-1]])[1:]
                out.append((f"step_{h['id']}_{int(o['s0'] * 10)}", pts(T[::2] + [T[-1]])))
    return out
