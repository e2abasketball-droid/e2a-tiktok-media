"""E2A Graphics Engine V2 / athletes "A4": the E2A shoe. Geometry, texture layout and what is painted where (numpy only: used by the mesh
builder a4parts.py in the Blender venv and by the painter textures.py).

Own design. The idea: a quarter of a basketball grows out of the heel (gold, with its seams), everything else is one quiet knitted upper. No side
stripes, no swoosh, no letter N, no wave, no star, no jumping figure: nothing on the side of this shoe may ever become a repeated line or a tick
(real sports brands own those). `E2A` stands on the tongue label and on the heel.

Space: one LEFT shoe in centimetres, s forward from the heel, w lateral (outside), h up. The right shoe is its mirror image with v -> 1 - v in
the texture (a4parts.shoes), so lettering reads correctly on both shoes; therefore everything but the lettering must be painted symmetrically
about v = 0.5. Texture: u from the toes (0) to the collar (1), v round the foot (0 top, 0.25 outside, 0.5 sole and heel, 0.75 inside). The part
of the picture that would lie inside the midsole (v about 0.5, u below 0.76) carries the tongue, the collar and the pull tab."""
import math

import numpy as np

smo = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))


def _ell(p, c, r):
    q = (p - np.array(c)) / np.array(r); k = np.linalg.norm(q, axis=-1); g = np.linalg.norm(q / np.array(r), axis=-1)
    return k * (k - 1) / np.maximum(g, 1e-6)


def _cone(p, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - (a + t[..., None] * (b - a)), axis=-1) - (ra + (rb - ra) * t)


def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def sdf(p):
    """distance to the upper"""
    d = _ell(p, (28.1, -1.0, 3.5), (5.35, 4.55, 2.95))                                # toe box: blunt and round, the big toe side longer
    d = _smin(d, _ell(p, (22.0, 0.0, 3.9), (7.6, 5.55, 3.9)), 1.6)                    # ball of the foot
    d = _smin(d, _cone(p, (20.0, -0.2, 5.0), (12.6, -0.1, 9.4), 2.9, 3.9), 2.2)       # instep
    d = _smin(d, _ell(p, (14.5, 0.2, 3.6), (9.0, 4.5, 4.6)), 1.8)                     # midfoot
    d = _smin(d, _ell(p, (6.1, 0.0, 4.6), (5.7, 4.35, 6.3)), 1.8)                     # heel cup
    q = (p - np.array([8.4, 0.0, 0.0])) / np.array([6.35, 4.55, 1.0])                 # shaft round the ankle
    r = np.linalg.norm(q[..., :2], axis=-1)
    shaft = np.maximum((r - 1) * 4.9, np.maximum(6.0 - p[..., 2], p[..., 2] - 22.0))
    return _smin(d, shaft, 2.4)


def ray_out(c, d, it=60, rmax=30):
    c, d = np.broadcast_arrays(np.asarray(c, float), np.asarray(d, float)); r = np.zeros(len(c)) + 0.2
    for _ in range(it):
        r = np.minimum(r + np.clip(-sdf(c + d * r[:, None]), -1, 3) * 0.7, rmax)
    return r


def hm(s):      # top of the midsole wall: a wedge under the heel, low under the ball, up again in front of the toes
    return 3.55 - 1.15 * smo((s - 5) / 14) + 0.95 * smo((s - 27.0) / 6.0)


def hb(s):      # bottom of the outsole: toe spring, rolled heel
    return 1.7 * smo((s - 24.5) / 9.2) ** 1.3 + 0.7 * smo((2.6 - s) / 2.6)


THROAT = 28.5                                                                         # half angle of the opening for the tongue, degrees
PSI = {'0': [0, 13, 25.5, 31.5, 43, 57, 72, 89, 107, 126, 144, 162], '1': [0, 30, 60, 90, 120, 150]}


def grid(lod='0'):
    """rings round the foot from the toes to the collar: P (n, m, 3), UV (n, m, 2), psi (m) in degrees"""
    half = PSI[lod]; psi = np.radians(np.array(half + [180] + [360 - x for x in half[:0:-1]] + [360], float)); m = len(psi)
    tip = 28.1 + 5.35 - 0.02; k = [84, 66, 47, 28, 8] if lod == '0' else [70, 30]
    S = np.r_[27.4 + (tip - 27.4) * np.sin(np.radians(k)), np.linspace(25.9, 15.5, 7 if lod == '0' else 3)]
    R = []
    for s in S:
        R.append((np.array([s, -0.95 * smo((s - 20) / 8), 3.55 + 1.65 * smo((27 - s) / 11.5)]), np.array([0, 0, 1.0])))
    n2 = 12 if lod == '0' else 6
    for f in np.linspace(0, 1, n2 + 1)[1:]:
        a = math.radians(90) * f; c0, c1 = np.array([15.5, 0, 5.2]), np.array([8.4, 0, 14.6])
        R.append((np.array([c0[0] + (c1[0] - c0[0]) * math.sin(a), 0, c0[2] + (c1[2] - c0[2]) * (1 - math.cos(a))]), np.array([math.sin(a), 0, math.cos(a)])))
    P = []
    for c, e in R:
        d = np.cos(psi)[:, None] * e + np.sin(psi)[:, None] * np.array([0, 1.0, 0]); r = ray_out(np.tile(c, (m, 1)), d); P.append(c + d * r[:, None])
    P = np.array(P); q = np.cos(psi)
    # collar: heel tab high, a dip under the ankle bones, up to the tongue
    top = P[-1]; top[:, 2] = 13.2 + 2.7 * np.clip(-q, 0, 1) ** 2 + 1.7 * np.clip(q, 0, 1) ** 2
    top[:, 0] -= 0.35 * np.clip(-q, 0, 1) ** 3                                        # the heel tab leans back a little
    P[-2, :, 2] = np.minimum(P[-2, :, 2], top[:, 2] - 0.8)
    P[..., 2] = np.maximum(P[..., 2], hm(P[..., 0]) - 0.35)
    j = int(np.argmin(np.abs(np.degrees(psi) - 90))); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, j], axis=0), axis=1))] + 0.6
    UV = np.stack([np.repeat((l / l[-1])[:, None], m, 1), np.tile(psi / (2 * np.pi), (len(P), 1))], -1)
    return P, UV, np.degrees(psi), R


def topline():
    """centre line of the instep from the bottom of the lace row to the collar: points, outward normals, arc length from the bottom of the opening"""
    s = np.linspace(24.6, 15.4, 60); c = np.stack([s, 0 * s, 3.6 + 1.6 * smo((27 - s) / 11.5)], 1); A = c + np.array([0, 0, 1.0]) * ray_out(c, np.tile([0, 0, 1.0], (60, 1)))[:, None]
    h = np.linspace(A[-1, 2] + 0.1, 15.2, 24); c = np.stack([8.4 + 0 * h, 0 * h, h], 1); B = c + np.array([1.0, 0, 0]) * ray_out(c, np.tile([1.0, 0, 0], (24, 1)))[:, None]
    L = np.vstack([A, B[B[:, 0] < A[-1, 0] - 0.02]])
    for _ in range(6):
        L[1:-1] = 0.25 * L[:-2] + 0.5 * L[1:-1] + 0.25 * L[2:]
    t = np.gradient(L, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([t[:, 2], 0 * s[0] + 0 * t[:, 0], -t[:, 0]], 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    return L, n, t, l


_top = []


def over(l, deg, lift=0.0):
    """point on the surface over the instep: l = way from the bottom of the lace row (cm), deg = angle round the instep, lift = cm above the leather"""
    if not _top:
        _top.append(topline())
    L, n, t, q = _top[0]; l, deg = np.broadcast_arrays(np.asarray(l, float), np.asarray(deg, float)); i = np.stack([np.interp(l, q, L[:, k]) for k in range(3)], -1); e = np.stack([np.interp(l, q, n[:, k]) for k in range(3)], -1); e /= np.linalg.norm(e, axis=-1, keepdims=True)
    a = np.radians(deg)[..., None]; d = np.cos(a) * e + np.sin(a) * np.array([0, 1.0, 0]); c = i - e * 3.7; f = c.reshape(-1, 3); g = d.reshape(-1, 3)
    out = extra = np.clip(l - q[-1], 0, None)[..., None]                               # above the collar the tongue goes straight on
    return (f + g * ray_out(f, g)[:, None]).reshape(c.shape) + d * np.asarray(lift, float)[..., None] + out * np.array([t[-1, 0], 0, t[-1, 2]])


ROWS = [0.9, 2.45, 4.0, 5.55, 7.1, 8.65, 10.2]                                       # lace rows, cm along the instep
EYE = 38.0                                                                            # angle of the eyelets
TOP = 15.4                                                                            # upper end of the tongue
BOX = {'tongue': (0.02, 0.42, 0.395, 0.605), 'collar': (0.45, 0.53, 0.40, 0.60), 'tab': (0.56, 0.72, 0.44, 0.56)}      # u0, u1, v0, v1 in the free part of the picture


def _quads(n, m, o=0, wrap=False, sym=False):
    """sym: diagonals mirrored about the middle. Needed where the right shoe reads the picture with 1 - v: the paint follows the triangles"""
    T = []
    for i in range(n - 1):
        for j in range(m if wrap else m - 1):
            a, b, c, d = o + i * m + j, o + i * m + (j + 1) % m, o + (i + 1) * m + j, o + (i + 1) * m + (j + 1) % m
            T += [(a, b, c), (b, d, c)] if sym and j >= (m - 1) // 2 else [(a, b, d), (a, d, c)]
    return T


def upper_tris(n, m):
    return np.array(_quads(n, m, sym=True))


def tongue_grid():
    """padded plate from the bottom of the opening to above the collar"""
    l = np.r_[-0.2, np.linspace(1.2, 10.8, 7), 13.0, TOP - 0.5, TOP]; q = np.linspace(-1, 1, 7); hw = 27.5 + 3.5 * smo((l - 10.6) / 2.6)
    lift = 0.06 + 0.20 * smo((l - 0.2) / 3) + 0.70 * smo((l - 10.0) / 2.5)
    P = over(l[:, None], hw[:, None] * q[None], lift[:, None] - 0.42 * np.abs(q[None]) ** 3)
    P[-1] += (P[-2] - P[-1]) * 0.35 * (np.abs(q) ** 4)[:, None]                        # rounded corners
    e = np.array([-1.0, 0, 0.0]) * (1 - np.abs(q) ** 4)[:, None]; P = np.concatenate([P, P[-1:] + e * 0.55 + [0, 0, 0.02], P[6:7] * 0 + P[-3:-2] + e * 0.75])        # over the edge and down inside, closed at the sides
    u0, u1, v0, v1 = BOX['tongue']; lu = np.r_[l, TOP + 0.6, TOP + 1.4]; U = u0 + (u1 - u0) * (lu + 0.2) / (TOP + 1.6)
    return P, np.stack([np.repeat(U[:, None], 7, 1), np.tile(v0 + (v1 - v0) * (q + 1) / 2, (len(P), 1))], -1)


def local(lod='0'):
    """one left shoe in cm: list of (material, mesh name, V, T, UV)"""
    P, UV, deg, R = grid(lod); n, m = P.shape[:2]; ns = m - 1
    # the opening for the tongue lies deeper than its frame
    if lod == '0':
        s0 = 24.4; inside = (np.minimum(deg, 360 - deg) < THROAT)[None] & (P[..., 0] < s0); C = np.array([r[0] for r in R])[:, None]; d = P - C; d /= np.linalg.norm(d, axis=-1, keepdims=True); P = P - d * (inside * 0.38)[..., None]
    V, T = P.reshape(-1, 3), upper_tris(n, m).tolist(); cap = len(V); V = np.vstack([V, [27.4 + 6.05, -0.95, 3.5]]); U = np.vstack([UV.reshape(-1, 2), [0, 0.5]])
    T = np.array(T + [(j + 1, j, cap) for j in range(ns)]); c = V[T].mean(1); T = T[c[:, 2] > hm(c[:, 0]) - 0.30]             # nothing inside the midsole
    out = [('E2A_shoe', 'E2A_Shoes', V, T, U)]
    # padded collar: rolls outwards in the colour of the shoe, then dark lining into the shoe
    top = P[-1]; cc = top[:ns].mean(0); rad = top - cc; rad[:, 2] = 0; rad /= np.linalg.norm(rad, axis=1, keepdims=True)
    lv = [(-0.02, -0.12), (0.34, 0.12), (0.42, 0.55), (0.16, 0.95), (-0.32, 1.04)] if lod == '0' else [(0, 0), (0.25, 0.55), (-0.3, 0.9)]
    Vc = np.concatenate([top + rad * a + [0, 0, z] for a, z in lv]); u0, u1, v0, v1 = BOX['collar']
    out.append(('E2A_shoe', 'E2A_Shoes', Vc, np.array(_quads(len(lv), m)), np.stack([np.repeat(np.linspace(u0, u1, len(lv)), m), np.tile(v0 + (v1 - v0) * deg / 360, len(lv))], 1)))
    ln = [(-0.32, 1.04), (-0.78, 0.72), (-0.95, -1.8)] if lod == '0' else [(-0.3, 0.9), (-0.85, -1.0)]
    Vi = np.concatenate([top + rad * a + [0, 0, z] for a, z in ln]); out.append(('E2A_shoe_lining', 'E2A_ShoeLining', Vi, np.array(_quads(len(ln), m)), np.stack([np.tile(deg / 60, len(ln)), np.repeat(np.arange(len(ln)) * 0.12, m)], 1)))
    if lod == '0':
        Pt, Ut = tongue_grid(); out.append(('E2A_shoe', 'E2A_ShoeTongue', Pt.reshape(-1, 3), np.array(_quads(*Pt.shape[:2])), Ut.reshape(-1, 2)))
        # laces: flat bars over the tongue from eyelet to eyelet, every second one leans the other way
        Vl, Tl, Ul = [], [], []
        sec = [(-0.40, -0.16), (-0.33, 0.09), (0.33, 0.09), (0.40, -0.16)]

        def ribbon(mid, side, nrm, closed=False):
            o = sum(len(x) for x in Vl); k = len(mid); Vl.append(np.concatenate([mid + side * a + nrm * b for a, b in sec])); Ul.append(np.stack([np.tile(np.linspace(0, 1, k), 4), np.repeat(np.linspace(0, 0.2, 4), k)], 1))
            flip = (np.cross(np.gradient(mid, axis=0), side) * nrm).sum() < 0
            for i in range(4 if closed else 3):
                for j in range(k - 1):
                    a, b, c_, d_ = o + i * k + j, o + i * k + j + 1, o + (i + 1) % 4 * k + j, o + (i + 1) % 4 * k + j + 1; Tl.extend([(a, c_, b), (b, c_, d_)] if flip else [(a, b, c_), (b, d_, c_)])
        a = np.linspace(-1, 1, 7)
        for i, l in enumerate(ROWS):
            lean = 0.32 * a * (1 if i % 2 else -1); lift = 0.52 - 0.50 * np.abs(a) ** 3
            mid = over(l + lean, a * EYE, lift); up = over(l + lean + 0.05, a * EYE, lift) - mid; up /= np.linalg.norm(up, axis=1, keepdims=True); tg = np.gradient(mid, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
            nr = np.cross(tg, up); nr /= np.linalg.norm(nr, axis=1, keepdims=True); nr *= np.sign((nr * (mid - [16, 0, 5])).sum(1, keepdims=True)); ribbon(mid, up, nr)
        # bow over the last row: two loops, two ends, the knot (flat laces in the plane of the tongue)
        K = over(ROWS[-1] + 1.15, 0.0, 0.62); fw = over(ROWS[-1] + 1.15, 0.0, 1.62) - K; y = np.array([0, 1.0, 0]); up = np.cross(fw, y); up *= np.sign(up[2])
        for sg in (1, -1):
            loop = np.array([(0.15, 0.0, 0.0), (1.1, 0.60, 0.30), (2.1, 0.52, 0.42), (2.65, -0.15, 0.30), (2.35, -0.95, 0.10), (1.2, -0.80, 0.16), (0.15, -0.12, 0.10)]); end = np.array([(0.1, -0.1, 0.18), (0.75, -1.1, 0.34), (1.15, -2.2, 0.24), (1.35, -3.2, 0.02)])
            for path, wd in ((loop, 0.50), (end, 0.50)):
                Q = K + path[:, :1] * sg * y + path[:, 1:2] * up + path[:, 2:] * fw; tg = np.gradient(Q, axis=0); sd = np.cross(tg, fw); sd /= np.linalg.norm(sd, axis=1, keepdims=True); ribbon(Q, sd * wd, np.tile(fw, (len(Q), 1)), True)
        Q = K + np.outer([-0.5, 0.0, 0.5], y) + np.outer([0.12, 0.34, 0.12], fw); ribbon(Q, np.tile(up, (3, 1)) * 1.05, np.tile(fw, (3, 1)), True)
        out.append(('E2A_shoe_lace', 'E2A_ShoeLaces', np.concatenate(Vl), np.array(Tl), np.concatenate(Ul)))
        # pull tab: a folded strap on the heel
        b = P[-1][int(np.argmin(np.abs(deg - 180)))]; line = np.array([(b[0] - 0.10, b[2] - 3.1), (b[0] - 0.42, b[2] - 1.6), (b[0] - 0.62, b[2] + 0.2), (b[0] - 0.62, b[2] + 1.35), (b[0] - 0.28, b[2] + 1.80), (b[0] + 0.10, b[2] + 1.45), (b[0] + 0.12, b[2] + 0.7)])
        ww = np.array([-1.0, -0.92, 0.92, 1.0]) * 0.95; Pb = np.array([[(s - (0 if abs(x) < 0.9 else -0.10), x, h) for x in ww] for s, h in line]); u0, u1, v0, v1 = BOX['tab']
        Tb = np.array(_quads(*Pb.shape[:2])); Vb = Pb.reshape(-1, 3); g = np.cross(Vb[Tb[:, 1]] - Vb[Tb[:, 0]], Vb[Tb[:, 2]] - Vb[Tb[:, 0]]); Tb = Tb if g[:6, 0].sum() < 0 else Tb[:, ::-1]      # the first strips look to the back
        g = np.gradient(line, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); inn = np.repeat(np.stack([g[:, 1], 0 * g[:, 0], -g[:, 0]], 1), 4, 0) * 0.16                               # inner side of the strap
        Ub = np.stack([np.repeat(np.linspace(u0, u1, len(line)), 4), np.tile(v0 + (v1 - v0) * (0.5 - ww / 1.9), len(line))], 1); tab = ('E2A_shoe', 'E2A_ShoeTongue', np.vstack([Vb, Vb + inn]), np.vstack([Tb, Tb[:, ::-1] + len(Vb)]), np.vstack([Ub, Ub]))
    # sole: outline of the upper at the height of the wall, sculpted midsole wall with one groove, outsole
    na = 44 if lod == '0' else 18; an = np.linspace(0, 2 * np.pi, na, endpoint=False); d = np.stack([np.cos(an), 0.30 * np.sin(an), np.zeros(na)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); c = np.tile([16.6, -0.25, 3.4], (na, 1)); O = c + d * ray_out(c, d)[:, None]
    for _ in range(2):
        O = 0.5 * O + 0.25 * (np.roll(O, 1, 0) + np.roll(O, -1, 0))
    tg = np.roll(O, -1, 0) - np.roll(O, 1, 0); nn = np.stack([tg[:, 1], -tg[:, 0], np.zeros(na)], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); nn = nn if ((O - c) * nn).sum() > 0 else -nn
    s = O[:, 0]; zb, zt = hb(s), hm(s); heel, toe = smo((8 - s) / 8), smo((s - 27) / 5); low = zb + 0.62; H = zt - low
    if lod == '0':
        lv = [(low, 0.42), (low + 0.12 * H, 0.66 + 0.40 * heel), (low + 0.34 * H, 0.60 + 0.42 * heel), (low + 0.42 * H, 0.40 + 0.34 * heel), (low + 0.50 * H, 0.58 + 0.30 * heel), (zt - 0.22, 0.52 + 0.08 * toe), (zt + 0.14, 0.34), (zt + 0.12, -0.9)]
    else:
        lv = [(low, 0.55), (zt + 0.18, 0.42), (zt + 0.14, -0.8)]

    def wall(levels, bottom):
        V = np.concatenate([np.c_[(O + nn * np.broadcast_to(o, (na,))[:, None])[:, :2], np.broadcast_to(z, (na,))] for z, o in levels]); T = _quads(len(levels), na, wrap=True)
        l_ = np.r_[0, np.cumsum(np.linalg.norm(np.roll(O, -1, 0) - O, axis=1))][:-1]; UV = np.stack([np.tile(l_ / 5, len(levels)), np.repeat(np.arange(len(levels)) * 0.2, na)], 1)
        if bottom:                                                                    # flat bottom: strip between the outline and the middle line
            cen = len(V); ss = np.linspace(O[:, 0].min() + 0.6, O[:, 0].max() - 0.6, 9); V = np.vstack([V, np.c_[ss, np.zeros(9), hb(ss)]]); UV = np.vstack([UV, np.c_[ss / 5, np.zeros(9)]]); near = np.abs(O[:, 0][:, None] - ss[None]).argmin(1)
            for j in range(na):
                b = (j + 1) % na; T.append((b, j, cen + near[j]))
                if near[j] != near[b]:
                    T.append((b, cen + near[j], cen + near[b]))
        return V, np.array(T), UV
    V, T, UV = wall(lv, False); out.append(('E2A_sole_mid', 'E2A_Midsole', V, T, UV))
    V, T, UV = wall([(zb, 0.10), (zb + 0.10, 0.36), (zb + 0.55, 0.52), (zb + 0.68, 0.40)] if lod == '0' else [(zb, 0.2), (zb + 0.62, 0.5)], True); out.append(('E2A_sole', 'E2A_Outsole', V, T, UV))
    fix = []
    for mat, nm, V, T, UV in out:                                                     # outward winding (checked against the axis of the shoe)
        n_ = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); c = V[T].mean(1); ax = np.stack([np.clip(c[:, 0], 6, 28), np.zeros(len(c)), np.where(c[:, 0] < 14, np.clip(c[:, 2], 3, 13), 3.6)], 1)
        if nm == 'E2A_ShoeLining':
            ax = np.stack([0 * c[:, 0] + 8.4, 0 * c[:, 0], c[:, 2]], 1); T = T if ((ax - c) * n_).sum() > 0 else T[:, ::-1]
        elif nm != 'E2A_ShoeLaces' and ((c - ax) * n_).sum() < 0:
            T = T[:, ::-1]
        fix.append((mat, nm, V, T, UV))
    return fix + ([tab] if lod == '0' else [])
