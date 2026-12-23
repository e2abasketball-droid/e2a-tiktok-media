"""E2A Graphics Engine V2 / athletes "A4": basketball kit draped by cloth simulation (Blender venv, headless).

Jersey: a real pattern (front and back panel, flat metres, u = arc length / circumference) meshed in pattern space, wrapped on the
reference body, then simulated: straps on the shoulders, loose tube, hem gathered and tucked in the waistband. Shorts: two one-piece
legs (outer side line in the middle, crotch rise seams), waist gathered on the elastic, legs hanging free.
Output work/drape_ref.npz: fine draped surfaces + pattern coordinates; build_a4.py meshes them again at the game resolution.

  tools/gev2/lock.sh /opt/venv-bpy/bin/python tools/gev2/athletes/drape.py [--frames 70]
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a4lib import *  # noqa
from scipy.spatial import ConvexHull, Delaunay
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument('--ref', default='alero')
ap.add_argument('--frames', type=int, default=70)
ap.add_argument('--h', type=float, default=0.0115)
ap.add_argument('--out', default=os.path.join(WORK, 'drape_ref.npz'))
a = ap.parse_args()

body = Body(a.ref)
V, F, reg = body.V, body.F, body.reg
J = body.J
fr = reg[F[:, 0]]
HIP, KNEE = J['HIPC'][2], J['lowerleg01.L____head'][2]
SH = J['upperarm01.L____head']
print('hip', HIP, 'knee', KNEE, 'shoulder', SH, 'neck', J['neck01____head'], 'spine01', J['spine01____head'])


def bvh(regions):
    f = F[np.isin(fr, regions)]
    return BVHTree.FromPolygons([Vector(p) for p in V[:NBODY].tolist()], f.tolist()), f


BT, Ft = bvh([2, 3])             # torso without neck and arms: the panels bridge the neck hole, never climb it
BP, Fp = bvh([2, 3, 7, 255])     # pelvis, thighs


def section_hull(z, regs, band=0.02, xmax=None):
    m = np.isin(reg[:NBODY], regs) & (np.abs(V[:NBODY, 2] - z) < band)
    P = V[:NBODY][m][:, :2]
    if xmax:
        P = P[np.abs(P[:, 0]) < xmax]
    P = np.concatenate([P, P * [-1, 1]])
    return P[ConvexHull(P).vertices]


def polar(poly, n=360, c=None):
    """radius of a convex polygon seen from c for n angles (0 = front -y, + towards +x)"""
    c = poly.mean(0) if c is None else c
    ang = np.arctan2(poly[:, 0] - c[0], -(poly[:, 1] - c[1]))
    th = np.arange(n) / n * 2 * np.pi - np.pi
    out = np.zeros(n)
    Q = np.roll(poly, -1, 0)
    for i, t in enumerate(th):
        d = np.array([math.sin(t), -math.cos(t)])
        e = Q - poly
        den = d[0] * e[:, 1] - d[1] * e[:, 0]
        w = poly - c
        with np.errstate(divide='ignore', invalid='ignore'):
            r = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / den
            s = (w[:, 0] * d[1] - w[:, 1] * d[0]) / den
        ok = (r > 0) & (s >= -1e-6) & (s <= 1 + 1e-6)
        out[i] = r[ok].max()
    return th, out


def perim(th, r):
    P = np.stack([r * np.sin(th), -r * np.cos(th)], 1)
    return np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum()


def ring_with(z, regs, C, k=1.0, xmax=None, c=None):
    """smooth convex ring round the body section at height z whose perimeter is C (None: hull + 6 mm)"""
    th, r = polar(section_hull(z, regs, xmax=xmax), c=c)
    r = gaussian_filter1d(r, 9, mode='wrap')
    if C is None:
        return th, r + 0.006
    lo, hi = -0.03, 0.2
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if perim(th, r + m) < C else (lo, m)
    return th, r + (lo + hi) / 2


# ================================================================================================ jersey pattern
ZC = 1.555                      # dome centre height = top of the tube (just above the underarm point)
yc = float(V[:NBODY][(reg[:NBODY] == 2) & (np.abs(V[:NBODY, 2] - ZC) < 0.03)][:, 1].mean())
CY = np.array([0.0, yc])
chest = perim(*polar(section_hull(1.52, [2], xmax=0.24), c=CY))
CJ = chest + 0.135              # circumference: chest + 13.5 cm ease
Z_TUCK = HIP + 0.052            # hem ring inside the waistband
EXTRA = 0.030                   # extra length that blouses over the waistband
TUCK_H = 0.046                  # the lowest 4.6 cm are held flat inside the elastic waistband
print('chest hull %.3f m, jersey circumference %.3f m' % (chest, CJ))
th0, rC = ring_with(1.52, [2], CJ, xmax=0.24, c=CY)
# arc length from the front centre along the tube section
fine = np.linspace(-np.pi, np.pi, 2881)
rf = np.interp(fine, np.r_[th0, np.pi], np.r_[rC, rC[0]])
PX, PY = rf * np.sin(fine), yc - rf * np.cos(fine)
ds = np.r_[0, np.cumsum(np.hypot(np.diff(PX), np.diff(PY)))]
s0 = np.interp(0.0, fine, ds)
CJ = ds[-1]
S_of = ds - s0                  # arc length, 0 at the front centre, + towards his left (+x)
_, rT = ring_with(1.54, [2], chest + 0.055, xmax=0.24, c=CY)   # closer to the body at the underarm (no gaping wing)
rtf = np.interp(fine, np.r_[th0, np.pi], np.r_[rT, rT[0]])
TX, TY = rtf * np.sin(fine), yc - rtf * np.cos(fine)


def tube_xy(s, d=0.0):
    """tube section point at arc length s from the front centre (wraps), d metres under the top of the tube"""
    s = (np.asarray(s) + CJ / 2) % CJ - CJ / 2
    w = smo(np.asarray(d) / 0.20)
    return (1 - w) * np.interp(s, S_of, TX) + w * np.interp(s, S_of, PX), (1 - w) * np.interp(s, S_of, TY) + w * np.interp(s, S_of, PY)


# dome: for each column x, the path over the shoulder in the (y, z) plane, seen from (x, yc, ZC): theta 0 front .. 180 back
NT = 91
TH = np.radians(np.linspace(0, 180, NT))
XG = np.linspace(-0.205, 0.205, 83)
RHO = np.zeros((len(XG), NT))
for i, x in enumerate(XG):
    for j, t in enumerate(TH):
        d = Vector((0, -math.cos(t), math.sin(t)))
        o = Vector((float(x), yc, ZC)) + d * 0.6
        hit = BT.ray_cast(o, -d, 0.6)
        RHO[i, j] = 0.6 - hit[3] if hit[0] is not None else np.nan
for i in range(len(XG)):
    m = np.isnan(RHO[i])
    if m.any():
        RHO[i, m] = np.interp(TH[m], TH[~m], RHO[i, ~m])
RHO = 0.5 * (RHO + RHO[::-1])
RHO = np.maximum(gaussian_filter1d(maximum_filter1d(RHO, 13, axis=1, mode='nearest'), 5, axis=1, mode='nearest'), RHO)
RHO = np.maximum(gaussian_filter1d(RHO, 4, axis=0, mode='nearest'), RHO) + 0.010
# blend with the loose tube at the horizontal ends
for side, idx in ((0, 0), (1, NT - 1)):
    s_x = np.interp(XG, TX[(fine > -np.pi / 2) & (fine < np.pi / 2)], S_of[(fine > -np.pi / 2) & (fine < np.pi / 2)]) if side == 0 else None
    yy = tube_xy(s_x)[1] if side == 0 else np.array([np.interp(-abs(x), np.sort(TX[(fine > np.pi / 2)] * -1), TY[(fine > np.pi / 2)][np.argsort(TX[(fine > np.pi / 2)] * -1)]) for x in XG])
    want = (yc - yy) if side == 0 else (yy - yc)
    in_ = 1 - smo((np.abs(XG) - 0.150) / 0.03)
    want = np.maximum(want, RHO[:, idx]) * in_ + want * (1 - in_)
    k = np.clip(np.abs(np.degrees(TH) - (0 if side == 0 else 180)) / 55, 0, 1)
    RHO += (want - RHO[:, idx])[:, None] * (1 - smo(k))[None, :]
DY = yc - RHO * np.cos(TH)[None, :]
DZ = ZC + RHO * np.sin(TH)[None, :]
L = np.concatenate([np.zeros((len(XG), 1)), np.cumsum(np.hypot(np.diff(DY, axis=1), np.diff(DZ, axis=1)), axis=1)], 1)
mid = NT // 2                   # theta = 90 deg: shoulder ridge
Z_HEM0 = Z_TUCK - EXTRA
Y0 = ZC - Z_HEM0                # pattern height of the tube part


def col_s(x, back):
    """arc length of column x (signed from the panel centre)"""
    x = np.asarray(x, float)
    if not back:
        m = (fine > -np.pi / 2) & (fine < np.pi / 2)
        return np.interp(x, TX[m], S_of[m])
    m = fine > np.pi / 2
    o = np.argsort(TX[m])
    v = np.interp(np.abs(x), TX[m][o], CJ / 2 - S_of[m][o])
    return np.sign(x) * v


def panel_map(X, Y, back):
    """pattern (X from the panel centre, + = his left for both panels; Y from the hem up) -> 3-D"""
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    s = X if not back else np.where(X >= 0, CJ / 2 - X, -CJ / 2 - X)
    x, y = tube_xy(s, np.maximum(Y0 - Y, 0))
    P = np.stack([x, y, Z_HEM0 + Y], 1)
    up = Y > Y0
    if up.any():
        SG = col_s(XG, back)
        xi = np.interp(X[up], SG, XG)
        fi = np.clip((xi - XG[0]) / (XG[1] - XG[0]), 0, len(XG) - 1.001)
        i0 = fi.astype(int); t = fi - i0
        yy, zz = np.zeros(up.sum()), np.zeros(up.sum())
        w = Y[up] - Y0
        for k in range(len(w)):
            for ii, wt in ((i0[k], 1 - t[k]), (i0[k] + 1, t[k])):
                if not back:
                    l, dy, dz = L[ii, :mid + 1], DY[ii, :mid + 1], DZ[ii, :mid + 1]
                else:
                    l, dy, dz = (L[ii, -1] - L[ii, mid:])[::-1], DY[ii, mid:][::-1], DZ[ii, mid:][::-1]
                yy[k] += wt * np.interp(w[k], l, dy); zz[k] += wt * np.interp(w[k], l, dz)
        P[up] = np.stack([xi, yy, zz], 1)
    return P


def ridge_Y(x, back):
    lr = L[:, mid] if not back else L[:, -1] - L[:, mid]
    return Y0 + np.interp(x, XG, lr)


XN, XO = 0.106, 0.168           # strap: inner (neck) and outer (armhole) edge on the shoulder ridge
Y_ARM = Y0 - 0.02               # underarm point
NECK = {False: 0.125, True: 0.072}  # neckline depth under the ridge, front / back


def outline(back, h):
    """closed polygon of one panel, sampled at h; tags for the edges"""
    q = CJ / 4
    xn, xo = float(col_s(XN, back)), float(col_s(XO, back))
    yn, yo = float(ridge_Y(XN, back)), float(ridge_Y(XO, back))
    n = lambda l: max(2, int(round(l / h)))
    pts, tag = [], []

    def add(c, t):
        c = np.asarray(c)
        for p in c[:-1]:
            pts.append(p); tag.append(t)
    k = n(2 * q)
    add(np.stack([np.linspace(-q, q, k + 1), np.zeros(k + 1)], 1), 'hem')
    k = n(Y_ARM)
    side = np.stack([np.full(k + 1, q), np.linspace(0, Y_ARM, k + 1)], 1)
    add(side, 'side')

    def arc(cx, cy, ax, ay, p0, p1, pw, k):
        t = np.linspace(p0, p1, 400)
        c, s = np.cos(t), np.sin(t)
        P = np.stack([cx + ax * np.sign(c) * np.abs(c) ** pw, cy + ay * np.sign(s) * np.abs(s) ** pw], 1)
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        u = np.linspace(0, l[-1], k + 1)
        return np.stack([np.interp(u, l, P[:, 0]), np.interp(u, l, P[:, 1])], 1), l[-1]
    a_, b_ = q - xo, yo - Y_ARM
    KA = n(0.31)
    arm, _ = arc(q, yo, a_, b_, 1.5 * np.pi, np.pi, 0.92, KA)     # underarm -> strap
    add(arm, 'arm')
    KS = n(XO - XN)
    rx = np.linspace(XO, XN, KS + 1)
    add(np.stack([col_s(rx, back), ridge_Y(rx, back)], 1), 'ridge')
    d = NECK[back]
    KN = n(0.20 if not back else 0.13)
    # neckline: rounded V in front, shallow scoop at the back (right half, then mirrored)
    t = np.linspace(0, 1, 400)
    pw = 1.75 if not back else 2.2
    X = xn * (1 - t); Y = yn - d * (1 - np.abs(X / xn) ** pw) ** (1 / pw)
    P = np.stack([X, Y], 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.linspace(0, l[-1], KN + 1)
    neck = np.stack([np.interp(u, l, P[:, 0]), np.interp(u, l, P[:, 1])], 1)
    add(neck, 'neck')
    add(neck[::-1] * [-1, 1], 'neck')
    add(np.stack([col_s(rx[::-1], back) * -1, ridge_Y(rx[::-1], back)], 1), 'ridge')
    add(arm[::-1] * [-1, 1], 'arm')
    add(side[::-1] * [-1, 1], 'side')
    return np.array(pts), tag


def mesh_panel(back, h):
    B, tag = outline(back, h)
    x0, x1, y0, y1 = B[:, 0].min(), B[:, 0].max(), B[:, 1].min(), B[:, 1].max()
    g = []
    ny = int((y1 - y0) / (h * 0.866)) + 2
    for j in range(ny):
        y = y0 + j * h * 0.866
        nx = int((x1 - x0) / h / 2) + 2
        off = 0.5 * h if j % 2 else 0.0
        for i in range(-nx, nx + 1):
            g.append((i * h + off, y))
    g = np.array(g)
    from matplotlib.path import Path
    ins = Path(B).contains_points(g)
    g = g[ins]
    d, _ = cKDTree(B).query(g)
    g = g[d > 0.62 * h]
    P = np.concatenate([B, g])
    T = Delaunay(P).simplices
    c = P[T].mean(1)
    ok = Path(B).contains_points(c)
    ar = np.cross(np.c_[P[T[:, 1]] - P[T[:, 0]], np.zeros(len(T))], np.c_[P[T[:, 2]] - P[T[:, 0]], np.zeros(len(T))])[:, 2]
    T = T[ok & (np.abs(ar) > 1e-9)]; ar = ar[ok & (np.abs(ar) > 1e-9)]
    T[ar < 0] = T[ar < 0][:, ::-1]
    return P, T, tag + ['in'] * (len(P) - len(B))


try:
    import matplotlib.path  # noqa
except ImportError:
    class _P:  # even-odd point in polygon
        def __init__(self, B):
            self.B = np.asarray(B)

        def contains_points(self, q):
            q = np.asarray(q); B = self.B; C = np.roll(B, -1, 0)
            c = np.zeros(len(q), bool)
            for (x1, y1), (x2, y2) in zip(B, C):
                m = (y1 > q[:, 1]) != (y2 > q[:, 1])
                with np.errstate(divide='ignore', invalid='ignore'):
                    xi = (x2 - x1) * (q[:, 1] - y1) / (y2 - y1) + x1
                c ^= m & (q[:, 0] < xi)
            return c
    import types
    mod = types.ModuleType('matplotlib'); mod.path = types.ModuleType('matplotlib.path'); mod.path.Path = _P
    sys.modules['matplotlib'] = mod; sys.modules['matplotlib.path'] = mod.path


def jersey_mesh(h):
    """welded jersey: positions, triangles, pattern coordinates per corner-vertex (X, Y, back)"""
    Pf, Tf, gf = mesh_panel(False, h)
    Pb, Tb, gb = mesh_panel(True, h)
    P3 = np.concatenate([panel_map(Pf[:, 0], Pf[:, 1], False), panel_map(Pb[:, 0], Pb[:, 1], True)])
    # outward winding: the front panel seen from outside has x to the right (+X = +x): counter-clockwise = outward (-y) ok
    T = np.concatenate([Tf, Tb[:, ::-1] + len(Pf)])
    pat = np.concatenate([np.c_[Pf, np.zeros(len(Pf))], np.c_[Pb, np.ones(len(Pb))]])
    tag = np.array(gf + gb)
    # weld sides and ridge: same sampling on both panels -> nearest pairs
    A = np.where(np.isin(tag[:len(Pf)], ['side', 'ridge', 'arm', 'hem', 'neck']))[0]
    Bk = np.where(np.isin(tag[len(Pf):], ['side', 'ridge', 'arm', 'hem', 'neck']))[0] + len(Pf)
    dd, ii = cKDTree(P3[Bk]).query(P3[A])
    weld = np.arange(len(P3))
    nw = 0
    for a_, d_, i_ in zip(A, dd, ii):
        if d_ < 0.35 * h:
            weld[Bk[i_]] = a_; nw += 1
    print('jersey mesh h %.4f: %d verts, %d tris, %d welds' % (h, len(P3), len(T), nw))
    return P3, T, pat, tag, weld


# ================================================================================================ shorts pattern (grid)
Z_W = HIP + 0.108               # top of the shorts cloth (under the waistband)
Z_HEM = KNEE + 0.062
Z_CR = float(V[:NBODY][(reg[:NBODY] == 2) | (reg[:NBODY] == 3) | (reg[:NBODY] == 7)][:, 2][np.abs(V[:NBODY][(reg[:NBODY] == 2) | (reg[:NBODY] == 3) | (reg[:NBODY] == 7)][:, 0]) < 0.012].min()) - 0.035
print('crotch z', Z_CR, 'waist', Z_W, 'hem', Z_HEM)


_zq = np.linspace(Z_HEM - 0.02, Z_CR - 0.02, 14)
_bx = []
for _z in _zq:
    _q = V[:NBODY][(reg[:NBODY] == 7) & (V[:NBODY, 0] > 0) & (np.abs(V[:NBODY, 2] - _z) < 0.03)]
    _bx.append([(_q[:, 0].min() + _q[:, 0].max()) / 2, (_q[:, 1].min() + _q[:, 1].max()) / 2, np.ptp(_q[:, 0]) / 2, np.ptp(_q[:, 1]) / 2])
_leg = [np.polyfit(_zq, np.array(_bx)[:, k], 2) for k in range(4)]  # smooth thigh sections (no steps from the mesh rows)


def leg_section(z):
    """superellipse (cx, cy, ax, ay) of the left leg piece at height z"""
    leg = np.array([np.polyval(c, min(z, Z_CR - 0.02)) for c in _leg])
    u = np.clip((Z_CR - z) / (Z_CR - Z_HEM), 0, 1)
    ea = 0.020 + 0.022 * u
    leg = np.array([leg[0] + 0.004 + 0.008 * u, leg[1], leg[2] + ea, leg[3] + ea + 0.004])
    if leg[0] - leg[2] < 0.006:  # inner side never crosses the middle below the crotch
        d = 0.006 - (leg[0] - leg[2]); leg[0] += d / 2; leg[2] -= d / 2
    P = section_hull(float(np.clip(z, Z_CR + 0.09, HIP - 0.01)), [2, 3, 7], band=0.03)
    pel = np.array([0.0, (P[:, 1].min() + P[:, 1].max()) / 2, P[:, 0].max() + 0.032, (P[:, 1].max() - P[:, 1].min()) / 2 + 0.030])
    w = float(smo((z - Z_CR) / 0.135))
    s = leg * (1 - w) + pel * w
    if z >= Z_CR and w < 1:      # crotch: the section reaches the middle plane exactly at Z_CR
        s[2] = max(s[2], s[0] + 1e-4)
    return s


NCOL, NROW = 60, 50


def leg_grid(nc=NCOL, nr=NROW):
    Z = np.linspace(Z_W, Z_HEM, nr + 1)
    G = np.zeros((nr + 1, nc + 1, 3)); W = np.zeros((nr + 1, 2))
    kc = None
    for i, z in enumerate(Z):
        cx, cy, ax, ay = leg_section(z)
        phi0 = math.acos(np.clip(cx / ax, -1, 1)) if cx < ax else 0.0
        if phi0 == 0.0 and kc is None:
            kc = i
        ph = np.linspace(phi0, 2 * np.pi - phi0, 720)
        pw = 0.93
        c, s = np.cos(ph), np.sin(ph)
        X = cx - ax * np.sign(c) * np.abs(c) ** pw; Y = cy - ay * np.sign(s) * np.abs(s) ** pw
        if phi0 > 0:
            X[0] = X[-1] = 0.0
        l = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]
        iout = int(np.argmax(X))
        # equal arc length on the front and on the back half: the outer side line stays on column nc / 2
        u = np.r_[np.linspace(0, l[iout], nc // 2 + 1), np.linspace(l[iout], l[-1], nc // 2 + 1)[1:]]
        G[i] = np.stack([np.interp(u, l, X), np.interp(u, l, Y), np.full(nc + 1, z)], 1)
        W[i] = l[iout], l[-1] - l[iout]
    return G, W, kc, Z


def shorts_mesh():
    G, W, kc, Z = leg_grid()
    nr, nc = G.shape[0] - 1, G.shape[1] - 1
    n = (nr + 1) * (nc + 1)
    GR = G * np.array([-1, 1, 1])
    P = np.concatenate([G.reshape(-1, 3), GR.reshape(-1, 3)])
    q = []
    for i in range(nr):
        for j in range(nc):
            a0, b0, c0, d0 = i * (nc + 1) + j, i * (nc + 1) + j + 1, (i + 1) * (nc + 1) + j + 1, (i + 1) * (nc + 1) + j
            q.append((a0, d0, c0, b0)); q.append((a0 + n, b0 + n, c0 + n, d0 + n))
    weld = np.arange(2 * n)
    for i in range(nr + 1):
        f, b = i * (nc + 1), i * (nc + 1) + nc
        if i < kc:
            weld[f + n] = f; weld[b + n] = b
        elif i == kc:
            weld[b] = f; weld[f + n] = f; weld[b + n] = f
        else:
            weld[b] = f; weld[b + n] = f + n
    # pattern coordinates: row, column (u: front centre .25, his left side .5, back .75, his right side 1 / 0)
    row = np.repeat(np.arange(nr + 1), nc + 1); col = np.tile(np.arange(nc + 1), nr + 1)
    v = (Z[0] - Z[row]) / (Z[0] - Z[-1])
    uL = 0.25 + 0.5 * col / nc
    uR = 0.25 - 0.5 * col / nc
    pat = np.concatenate([np.stack([uL, v], 1), np.stack([uR, v], 1)])
    print('shorts mesh %d verts, crotch row %d of %d, leg width waist %.3f crotch %.3f hem %.3f m' % (len(P), kc, nr, W[0].sum(), W[kc].sum(), W[-1].sum()))
    return P, np.array(q), pat, weld, G, W, kc


# ================================================================================================ simulation
def make_obj(name, P, faces, weld):
    used, inv = np.unique(weld, return_inverse=True)
    me = bpy.data.meshes.new(name)
    fl = [[int(inv[k]) for k in f] for f in faces]
    fl = [f for f in fl if len(set(f)) >= 3]
    fl = [list(dict.fromkeys(f)) for f in fl]
    me.from_pydata(P[used].tolist(), [], fl)
    me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    return ob, used, inv


def cloth(ob, pin_target, pinned, mass=0.12, tension=12, bend=0.25, shear=6, close=22, thickness=0.004):
    n = len(ob.data.vertices)
    ob.shape_key_add(name='Basis', from_mix=False)
    kb = ob.shape_key_add(name='tuck', from_mix=False)
    co = np.zeros(n * 3); ob.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    co[pinned] = pin_target
    kb.data.foreach_set('co', co.ravel())
    kb.value = 0; kb.keyframe_insert('value', frame=1)
    kb.value = 1; kb.keyframe_insert('value', frame=close)
    vg = ob.vertex_groups.new(name='pin'); vg.add([int(i) for i in pinned], 1.0, 'REPLACE')
    m = ob.modifiers.new('Cloth', 'CLOTH')
    s = m.settings
    s.quality = 7; s.mass = mass; s.air_damping = 1.5
    s.tension_stiffness = tension; s.compression_stiffness = tension * 0.8; s.shear_stiffness = shear; s.bending_stiffness = bend
    s.tension_damping = 5; s.compression_damping = 5; s.shear_damping = 5; s.bending_damping = 0.5
    s.vertex_group_mass = 'pin'
    m.collision_settings.use_collision = True; m.collision_settings.distance_min = thickness; m.collision_settings.collision_quality = 3
    m.collision_settings.use_self_collision = False
    m.point_cache.frame_start = 1; m.point_cache.frame_end = a.frames
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.gravity = (0, 0, -9.81); sc.frame_start = 1; sc.frame_end = a.frames; sc.render.fps = 30
# collision body
cc = V[F].mean(1)
cf = F[np.isin(fr, [1, 2, 3, 7, 255]) | ((fr == 4) & (np.linalg.norm(cc - np.where(cc[:, :1] > 0, 1, -1) * [1, 0, 0] * SH[0] - [0, SH[1], SH[2]], axis=1) < 0.075))]
cf = cf[V[cf].mean(1)[:, 2] > KNEE - 0.1]
used = np.unique(cf); rm = -np.ones(len(V), int); rm[used] = np.arange(len(used))
me = bpy.data.meshes.new('body'); me.from_pydata(V[used].tolist(), [], rm[cf].tolist()); me.update()
obb = bpy.data.objects.new('body', me); bpy.context.collection.objects.link(obb)
obb.modifiers.new('Collision', 'COLLISION')
obb.collision.thickness_outer = 0.006; obb.collision.thickness_inner = 0.05; obb.collision.damping = 0.6; obb.collision.cloth_friction = 2.5
obb.collision.use_culling = True

P3, TJ, patJ, tagJ, weldJ = jersey_mesh(a.h)
ob_j, usedJ, invJ = make_obj('jersey', P3, TJ.tolist(), weldJ)
hemJ = np.where(patJ[usedJ, 1] < TUCK_H)[0]
thw, rw = ring_with(Z_TUCK, [2, 3], None, c=CY)
ang = np.arctan2(P3[usedJ][hemJ, 0], -(P3[usedJ][hemJ, 1] - yc))
# gather by arc length so the pleats spread evenly
fw = np.linspace(-np.pi, np.pi, 1441); rr = np.interp(fw, np.r_[thw, np.pi], np.r_[rw, rw[0]])
WX, WY = rr * np.sin(fw), yc - rr * np.cos(fw)
lw = np.r_[0, np.cumsum(np.hypot(np.diff(WX), np.diff(WY)))]
sfull = np.interp(ang, np.unwrap(np.arctan2(PX, -(PY - yc))), ds) / CJ
tj = np.stack([np.interp(sfull * lw[-1], lw, WX), np.interp(sfull * lw[-1], lw, WY), Z_TUCK + patJ[usedJ][hemJ, 1]], 1)
cloth(ob_j, tj, hemJ)

PS, QS, patS, weldS, GS, WS, kc = shorts_mesh()
ob_s, usedS, invS = make_obj('shorts', PS, QS.tolist(), weldS)
topS = np.where(patS[usedS, 1] < 0.035)[0]
thw, rw = ring_with(Z_W - 0.01, [2, 3], None, c=CY)
rw = rw + 0.004
rr = np.interp(fw, np.r_[thw, np.pi], np.r_[rw, rw[0]])
ang = np.arctan2(PS[usedS][topS, 0], -(PS[usedS][topS, 1] - yc))
rt = np.interp(ang, fw, rr)
ts = np.stack([rt * np.sin(ang), yc - rt * np.cos(ang), PS[usedS][topS, 2]], 1)
cloth(ob_s, ts, topS, mass=0.20, tension=18, bend=0.35, shear=8)

t = time.time()
for f in range(1, a.frames + 1):
    sc.frame_set(f)
    if f % 10 == 0:
        dg = bpy.context.evaluated_depsgraph_get()
        z = [np.array([v.co.z for v in o.evaluated_get(dg).data.vertices]) for o in (ob_j, ob_s)]
        print('frame', f, '%.1fs' % (time.time() - t), 'jersey z', z[0].min().round(3), z[0].max().round(3), 'shorts z', z[1].min().round(3), z[1].max().round(3), flush=True)
dg = bpy.context.evaluated_depsgraph_get()


def final(ob, inv):
    d = ob.evaluated_get(dg).data
    c = np.zeros(len(d.vertices) * 3); d.vertices.foreach_get('co', c)
    return c.reshape(-1, 3)[inv]


FJ, FS = final(ob_j, invJ), final(ob_s, invS)
LOD = {}
for k_, h_ in (('0', 0.0205), ('1', 0.047)):   # game resolution pattern meshes (positions are sampled from the drape in build_a4.py)
    _, t_, p_, g_, w_ = jersey_mesh(h_)
    LOD.update({f'G{k_}_tri': t_, f'G{k_}_pat': p_, f'G{k_}_tag': g_, f'G{k_}_weld': w_})
np.savez_compressed(a.out, J_pos=FJ, J_init=P3, J_tri=TJ, J_pat=patJ, J_tag=tagJ, J_weld=weldJ, S_pos=FS, S_init=PS, S_quad=QS, S_pat=patS, S_weld=weldS, CJ=CJ, YTOP=max(ridge_Y(XN, False), ridge_Y(XN, True)),
                    Y0=Y0, Z_TUCK=Z_TUCK, Z_W=Z_W, Z_HEM=Z_HEM, Z_CR=Z_CR, yc=yc, **LOD, NCOL=NCOL, NROW=NROW, kc=kc, WS=WS, ref=a.ref)
print('saved', a.out, 'max jersey displacement', np.abs(FJ - P3).max().round(3), 'shorts', np.abs(FS - PS).max().round(3))
