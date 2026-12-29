"""Hand-painted block letters for signs in Scene 1 (A-SCENE1-LOT-01). Own outlines, drawn here as strokes; no font file is read.

    line(text, style, seed) -> (list of letters, width)      every letter a little off: tilt, height, width
    paint(U, V, letters, cap) -> coverage                     how much of each pixel the brush covers, 0 to 1

A letter is a set of strokes in units of the cap height: polylines with their own width for upright and level parts, cut square at their ends and clipped at the base line and the cap line.
Styles: "wide" (heavy, as on MERCADINHO) and "tall" (narrow and heavy). Letters: M E R C A D I N H O Z F J P G S L T U and the accents tilde, acute, cedilla.
"""
import math

import numpy as np

from . import worn_lane as W

STYLE = {"wide": dict(t=.285, b=.215, k=2.7, w=dict(M=1.10, E=.74, R=.86, C=.86, A=.98, D=.88, I=.285, N=.90, H=.90, O=.92, Z=.78, F=.70, J=.62, P=.82, G=.90, S=.80, L=.70, T=.80, U=.88)),
         "tall": dict(t=.215, b=.170, k=3.6, w=dict(M=.80, E=.43, R=.56, C=.54, A=.62, D=.55, I=.215, N=.57, H=.57, O=.55, Z=.47, F=.42, J=.46, P=.53, G=.55, S=.54, L=.41, T=.51, U=.55))}
ACCENT = {"Ú": ("U", "acute"), "Ã": ("A", "tilde"), "Á": ("A", "acute"), "É": ("E", "acute"), "Ó": ("O", "acute"), "Ç": ("C", "cedilla")}


def arc(cx, cy, rx, ry, a, b, k, n=26):
    """Part of a rounded box from angle a to b, degrees, counter-clockwise."""
    q = np.radians(np.linspace(a, b, n)); c, s = np.cos(q), np.sin(q); return [(cx + rx * np.sign(u) * abs(u) ** (2 / k), cy + ry * np.sign(v) * abs(v) ** (2 / k)) for u, v in zip(c, s)]


def strokes(ch, S):
    """[(points, open at start, open at end)] of one letter, x from 0 to its width, y from 0 to 1."""
    w, t, b, k = S["w"][ch], S["t"], S["b"], S["k"]; l, r, u, d = t / 2, w - t / 2, 1 - b / 2, b / 2; far = .3; m = w / 2
    up = lambda x: ([(x, -far), (x, 1 + far)], 1, 1); bar = lambda y, x0=0, x1=w: ([(x0, y), (x1, y)], 1, 1); ring = lambda a, e, cx=m, cy=.5, rx=m - t / 2, ry=.5 - b / 2: (arc(cx, cy, rx, ry, a, e, k), 1, 1)
    lean = lambda x0, y0, x1, y1: ([(x0 - (x1 - x0) * far, y0 - (y1 - y0) * far), (x1 + (x1 - x0) * far, y1 + (y1 - y0) * far)], 1, 1)
    if ch == "I": return [up(m)]
    if ch == "L": return [up(l), bar(d)]
    if ch == "T": return [up(m), bar(u)]
    if ch == "F": return [up(l), bar(u), bar(.50, 0, w * .90)]
    if ch == "E": return [up(l), bar(u), bar(d), bar(.51, 0, w * .92)]
    if ch == "H": return [up(l), up(r), bar(.50, l, r)]
    if ch == "N": return [up(l), up(r), lean(l * .82, 1, w - l * .82, 0)]
    if ch == "M": return [up(l), up(r), ([(l * .55, 1.25), (m, .06)], 1, 0), ([(m, .06), (w - l * .55, 1.25)], 0, 1)]
    if ch == "A": return [lean(l * .95, 0, m, 1.06), lean(w - l * .95, 0, m, 1.06), bar(.285, w * .24, w * .76)]
    if ch == "Z": return [bar(u), bar(d), lean(l * 1.12, .02, r - t * .06, .98)]
    if ch == "O": return [(arc(m, .5, m - t / 2, .5 - b / 2, 0, 360, k, 60), 0, 0)]
    if ch == "C": return [ring(24, 336)]
    if ch == "G": return [ring(26, 352), ([(r, .02), (r, .50)], 1, 1), bar(.44, m * 1.02, w)]
    if ch == "U": return [([(l, 1.3), (l, .42)] + arc(m, .42, m - t / 2, .42 - b / 2, 180, 360, k) + [(r, .42), (r, 1.3)], 1, 1)]
    if ch == "J": return [([(r, 1.3), (r, .40)] + arc(m * .98, .40, r - m * .98, .40 - b / 2, 360, 196, k), 1, 1)]
    if ch == "D": return [up(l), ([(0, u)] + arc(w * .42, .5, r - w * .42, .5 - b / 2, 90, -90, k) + [(0, d)], 1, 1)]
    if ch in "PR":
        y = .40 if ch == "P" else .43; c = (u + y) / 2; q = [up(l), ([(0, u)] + arc(w * .48, c, r - w * .48, (u - y) / 2, 90, -90, k) + [(0, y)], 1, 1)]; return q + ([([(w - l * .98 + (w * .48 - l) * .75, -.30), (w * .52, .43 - b * .2)], 1, 1)] if ch == "R" else [])
    if ch == "S":
        c = .5; q = arc(m, (u + c) / 2, m - t / 2, (u - c) / 2, 18, 270, k)[:-1]; e = arc(m, (c + d) / 2, m - t / 2, (c - d) / 2, 90, -162, k); return [(q + e, 1, 1)]
    raise ValueError(ch)


def accent(kind, S, w):
    """Strokes above or below a letter, thinner than the letter itself."""
    m = w / 2
    if kind == "acute": return [([(m - .06, 1.10), (m + .13, 1.31)], 1, 1)], .13
    if kind == "tilde": return [([(m + (q - .5) * .50, 1.185 + .052 * math.sin(q * 2 * math.pi)) for q in np.linspace(0, 1, 18)], 1, 1)], .115
    return [([(m + .02, .02), (m + .02, -.085)] + arc(m - .02, -.155, .085, .075, 60, -140, 2.2, 14), 1, 1)], .085


def cover(x, y, pts, t, b, open0, open1, soft):
    """Coverage of one stroke. The half width of a piece goes from b (level) to t (upright)."""
    P = np.array(pts, float); out = np.full(x.shape, -9.0); L = len(P) - 1; far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); u0, u1 = (P[1] - P[0]) / max(far[1], 1e-9), (P[-1] - P[-2]) / max(far[-1] - far[-2], 1e-9)
    for i in range(L):
        a, e = P[i], P[i + 1] - P[i]; n = math.hypot(*e)
        if n < 1e-6: continue
        half = (b + (t - b) * (abs(e[1]) / n) ** 1.5) / 2; q = ((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (n * n); d = half - np.hypot(x - a[0] - np.clip(q, 0, 1) * e[0], y - a[1] - np.clip(q, 0, 1) * e[1])
        if open0 and far[i] < t * .6: d = np.minimum(d, (x - P[0][0]) * u0[0] + (y - P[0][1]) * u0[1])      # square ends
        if open1 and far[-1] - far[i + 1] < t * .6: d = np.minimum(d, (P[-1][0] - x) * u1[0] + (P[-1][1] - y) * u1[1])
        out = np.maximum(out, d)
    return out


def line(text, style, cap, gap, seed, space=.42, jitter=.012):
    """Letters of one line: [(letter, accent, x, dz, tilt, stretch)] with x in metres from the start."""
    r = np.random.default_rng(seed); S = STYLE[style]; x, out = 0.0, []
    for ch in text:
        if ch == " ": x += cap * space; continue
        base, acc = ACCENT.get(ch, (ch, None)); w = S["w"][base]; k = 1 + float(r.normal(0, .02)); out.append((base, acc, x, float(np.clip(r.normal(0, jitter), -.02, .02)) * cap, float(np.clip(r.normal(0, .013), -.022, .022)), k)); x += (w * k + gap) * cap
    return out, x - gap * cap


def paint(U, V, letters, style, cap, seed, soft):
    """Coverage 0 to 1 for points U (metres from the start of the line) and V (metres above its base line). soft: metres over which the edge fades, about one pixel."""
    S = STYLE[style]; out = np.zeros(U.shape, "f4"); n = W.noise
    wx, wy = (n(U, V, .10 * cap / .3, seed) - .5) * .030 + (n(U, V, .022, seed + 1) - .5) * .008 / max(cap / .3, .6), (n(U, V, .12 * cap / .3, seed + 2) - .5) * .026 + (n(U, V, .026, seed + 3) - .5) * .008 / max(cap / .3, .6)
    for base, acc, x0, dz, tilt, k in letters:
        w = S["w"][base]; m = np.where((U > x0 - .3 * cap) & (U < x0 + (w * k + .3) * cap)); m = np.s_[m[0].min():m[0].max() + 1, m[1].min():m[1].max() + 1] if len(m[0]) else None
        if m is None: continue
        x, y = (U[m] - x0) / cap / k, (V[m] - dz) / cap; x, y = x + (y - .5) * tilt + wx[m], y - (x - w / 2) * tilt + wy[m]; d = np.full(x.shape, -9.0)
        for pts, a, b in strokes(base, S): d = np.maximum(d, cover(x, y, pts, S["t"], S["b"], a, b, soft))
        d = np.minimum(d, np.minimum(y, 1 - y)); d = np.minimum(d, np.minimum(x + .012, w + .012 - x))      # base line, cap line, sides
        if acc:
            q, h = accent(acc, S, w)
            for pts, a, b in q: d = np.maximum(d, cover(x, y, pts, h, h, a, b, soft))
        out[m] = np.maximum(out[m], np.clip(d * cap / soft + .5, 0, 1))
    return out


def sound(f, peel, maps, s, z, where):
    """True where the plaster of a wall is still whole, by the same rule as the shader; only looked up where it matters."""
    out = np.ones(s.shape, bool); a, b = s[where].astype("f8"), z[where].astype("f8"); w = W.Wall(f, peel, maps); out[where] = np.concatenate([w.gone(a[i:i + 60000], b[i:i + 60000]) < -.0015 for i in range(0, len(a), 60000)]) if len(a) else True; return out


def brush(ink, colours, u, z, seed, allowed, worn):
    """Brush paint as RGBA bytes: a little paler and darker along the brush, thin places, small worn spots. ink: {colour name: coverage}, later ones lie on top. allowed: where the plaster is still there."""
    a, col = np.zeros(u.shape, "f4"), np.zeros((*u.shape, 3), "f4")
    for k, v in ink.items():
        c = np.array(colours[k], "f4") * (.86, 1.0, 1.12); t = v[..., None]; col = np.where(a[..., None] <= 0, c, col * (1 - t) + c * t).astype("f4"); a = np.maximum(a, v)
    n = W.fbm(u, z, .32, seed, 5); hair = W.fbm(u * .25, z, .012, seed + 7, 3); old = W.fbm(u, z, .11, seed + 11, 6); col = col * (.74 + .62 * n + .30 * (hair - .5))[..., None]; pale = W.smooth(.50, .74, n + .25 * (hair - .5)); col = col * (1 - .38 * pale[..., None]) + np.array((.20, .19, .17), "f4") * .38 * pale[..., None]
    a = a * (1 - W.smooth(.030, .052, old - (1 - .5 * worn) * .78 + .10 * (hair - .5))) * (1 - .22 * W.smooth(.5, .8, hair)); a = np.where(allowed, a, 0); return np.dstack([W.u8(W.srgb(col)), W.u8(a)])
