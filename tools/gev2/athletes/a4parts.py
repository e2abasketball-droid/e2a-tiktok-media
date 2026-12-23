"""E2A Graphics Engine V2 / athletes "A4": the parts that are modelled in code (trims, waistband, socks, basketball shoes, eyes, hair,
accessories) and the glTF materials. Our own shapes: no brand, no logo, no copied shoe design."""
import os
from a4lib import *  # noqa
import bpy  # noqa (registers mathutils)
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from a4parts_np import DEFAULT, CHAR6, CHARS, HL, poly_sd, hair_sd, noise3  # noqa


# ------------------------------------------------------------------------------------------------ small geometry helpers
def boundary_loops(T, n):
    e = {}
    for t in T:
        for k in range(3):
            a, b = int(t[k]), int(t[(k + 1) % 3])
            e[(a, b)] = 1
    nx = {}
    for (a, b) in e:
        if (b, a) not in e:
            nx[a] = b
    loops, seen = [], set()
    for s in list(nx):
        if s in seen:
            continue
        l, c = [], s
        while c in nx and c not in seen:
            seen.add(c); l.append(c); c = nx[c]
        if len(l) > 3:
            loops.append(l)
    return loops


def ribbon(loop, V, N, inn, prof, closed=True, F=None):
    """sweep a cross-section along a loop. prof: [(along the fabric (inn), along the normal)] metres. Returns V (m*k,3), T, u, k-index"""
    P = V[loop]; Nl = N[loop]; I = inn
    for _ in range(3):
        Nl = Nl + 0.5 * (np.roll(Nl, 1, 0) + np.roll(Nl, -1, 0)); Nl /= np.linalg.norm(Nl, axis=1, keepdims=True)
        I = I + 0.5 * (np.roll(I, 1, 0) + np.roll(I, -1, 0)); I /= np.linalg.norm(I, axis=1, keepdims=True)
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    I = I - (I * t).sum(1, keepdims=True) * t; I /= np.linalg.norm(I, axis=1, keepdims=True)
    Nl = Nl - (Nl * t).sum(1, keepdims=True) * t - (Nl * I).sum(1, keepdims=True) * I; Nl /= np.linalg.norm(Nl, axis=1, keepdims=True)
    m, k = len(P), len(prof)
    Q, S = [], []
    on = sp.csr_matrix((np.ones(m), (np.arange(m), np.asarray(loop))), shape=(m, len(V)))
    bt = BVHTree.FromPolygons([Vector(p) for p in V.tolist()], F.tolist()) if F is not None else None
    for a, b in prof:                                          # points inside the edge lie ON the garment surface and move with it
        q = P + I * a
        if bt is None or a < 0.004:
            Q.append(q + Nl * b); S.append(on); continue
        ri, ci, va = [], [], []
        for i in range(m):
            loc, nn, fi, _ = bt.find_nearest(Vector(q[i]))
            q[i] = loc; t = F[fi]
            v0, v1, v2_ = V[t[1]] - V[t[0]], V[t[2]] - V[t[0]], q[i] - V[t[0]]
            d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2_ @ v0, v2_ @ v1; den = max(d00 * d11 - d01 * d01, 1e-18)
            w1, w2 = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
            w = np.clip([1 - w1 - w2, w1, w2], 0, 1); w /= w.sum()
            ri += [i] * 3; ci += list(t); va += list(w)
            n_ = w @ N[t]; Nk = n_ / np.linalg.norm(n_)
            q[i] = q[i] + Nk * b
        Q.append(q); S.append(sp.csr_matrix((va, (ri, ci)), shape=(m, len(V))))
    Q = np.concatenate(Q); S = sp.vstack(S).tocsr()             # k blocks of m
    l = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]
    T = []
    flip = np.einsum('ij,ij->i', np.cross(t, I), Nl).mean() > 0
    for j in range(k - 1):
        for i in range(m if closed else m - 1):
            a, b = j * m + i, j * m + (i + 1) % m
            c, d = a + m, b + m
            T += [(a, c, b), (b, c, d)] if flip else [(a, b, c), (b, d, c)]
    T = np.array(T)
    j0 = int(np.argmax([prof[i][1] + prof[i + 1][1] for i in range(k - 1)]))     # the outermost strip must face outwards
    seg = T[j0 * len(T) // (k - 1):(j0 + 1) * len(T) // (k - 1)]
    fn = np.cross(Q[seg[:, 1]] - Q[seg[:, 0]], Q[seg[:, 2]] - Q[seg[:, 0]])
    if (fn * Nl[seg[:, 0] % m]).sum() < 0:
        T = T[:, ::-1]
    pl = np.r_[0, np.cumsum([math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]) for i in range(k - 1)])]
    UV = np.stack([np.tile(l[:-1], k), np.repeat(pl, m)], 1) / 0.05   # 1 uv unit = 5 cm of rib
    return Q, np.array(T), UV, S


def interior_dir(loop, T, V):
    """in-surface direction from the edge into the fabric for every loop vertex"""
    ls = set(loop); acc = {i: [] for i in loop}
    for t in T:
        inn = [v for v in t if int(v) not in ls]
        for v in t:
            if int(v) in ls:
                for w in inn:
                    acc[int(v)].append(V[w])
    D = np.zeros((len(loop), 3))
    for k, i in enumerate(loop):
        if acc[i]:
            D[k] = np.mean(acc[i], 0) - V[i]
    for k in range(len(loop)):
        if not D[k].any():
            D[k] = D[k - 1] if D[k - 1].any() else D[(k + 1) % len(loop)]
    return D / np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9)


def every(loop, k):
    return loop if k <= 1 else loop[::k]


def follow(name, mat, p, w_rep, Q, T, UV, src):
    """part whose vertices ride on the vertices src (welded ids) of the garment part p"""
    return Part(name, mat, Q, T, UV, src @ p.W[w_rep], {k: src @ v[w_rep] for k, v in p.morph.items()}, {k: src @ v[w_rep] for k, v in p.attr.items()}, weld=np.arange(len(Q)))


def merge(name, mat, parts):
    V, T, UV, W, o, wl, ow = [], [], [], [], 0, [], 0
    mo = {k: [] for k in parts[0].morph}; at = {k: [] for k in parts[0].attr}
    for p in parts:
        V.append(p.V); T.append(p.T + o); UV.append(p.UV); W.append(p.W); wl.append(p.weld + ow); o += len(p.V); ow += p.weld.max() + 1
        for k in mo:
            mo[k].append(p.morph[k])
        for k in at:
            at[k].append(p.attr[k])
    return Part(name, mat, np.concatenate(V), np.concatenate(T), np.concatenate(UV), np.concatenate(W), {k: np.concatenate(v) for k, v in mo.items()}, {k: np.concatenate(v) for k, v in at.items()}, weld=np.concatenate(wl))


# ------------------------------------------------------------------------------------------------ jersey and shorts trims
def jersey_trims(p, G, lod):
    w = p.weld; rep = np.zeros(w.max() + 1, int); rep[w] = np.arange(len(w))
    V, T = p.V[rep], w[p.T]
    N = vnormals(V, T)
    out = []
    for lp in boundary_loops(T, len(V)):
        z = V[lp][:, 2]
        if z.max() < 1.33:
            continue                                        # hem: inside the waistband
        neck = abs(V[lp][:, 0].mean()) < 0.05
        # smooth the edge itself
        wd = 0.017 if neck else 0.0125
        prof = [(wd, 0.0008), (wd - 0.0010, 0.0034), (wd * 0.5, 0.0040), (0.0010, 0.0036), (-0.0014, 0.0006), (0.0008, -0.0022)]
        if lod == '1':
            prof = [(wd, 0.0010), (0.0, 0.0044), (0.0005, -0.002)]
        I = interior_dir(lp, T, V)
        for _ in range(5 if lod == '0' else 1):
            I = 0.5 * I + 0.25 * (np.roll(I, 1, 0) + np.roll(I, -1, 0))
        I /= np.linalg.norm(I, axis=1, keepdims=True)
        Q, Tq, UV, src = ribbon(lp, V, N, I, prof, F=T)
        out.append(follow('x', 'E2A_trim', p, rep, Q, Tq, UV, src))
    return [merge('E2A_JerseyTrim', 'E2A_trim', out)] if out else []


def shorts_trims(p, H, b, lod):
    w = p.weld; rep = np.zeros(w.max() + 1, int); rep[w] = np.arange(len(w))
    V, T = p.V[rep], w[p.T]
    N = vnormals(V, T)
    out, band = [], []
    for lp in boundary_loops(T, len(V)):
        z = V[lp][:, 2].mean()
        I = interior_dir(lp, T, V)
        if z > 1.2:                                          # elastic waistband: 4.4 cm, 4 mm proud and flat with a small round edge (not a tube), closes over the jersey tuck
            c = V[lp].mean(0); R = V[lp] - c; R[:, 2] = 0; R /= np.linalg.norm(R, axis=1, keepdims=True)
            q = V[lp].copy()
            for _ in range(4):
                q = 0.5 * q + 0.25 * (np.roll(q, 1, 0) + np.roll(q, -1, 0))
            V2 = V.copy(); V2[lp] = q
            down = np.tile([0, 0, -1.0], (len(lp), 1)); NR = N.copy(); NR[lp] = R
            pr = [(-0.002, -0.004), (-0.0032, 0.0022), (-0.0016, 0.0038), (0.0014, 0.0042), (0.0376, 0.0040), (0.0402, 0.0033), (0.0414, 0.0008)]
            if lod == '1':
                pr = [(-0.004, 0.001), (0.0, 0.0042), (0.039, 0.0040), (0.0414, 0.0008)]
            Q, Tq, UV, src = ribbon(lp, V2, NR, down, pr, F=T)
            x = follow('x', 'E2A_trim_waist', p, rep, Q, Tq, UV, src)
            W = np.zeros_like(x.W); W[:, BI['hips']] = 1; x.W = W
            x.morph = {k: v * 0 for k, v in x.morph.items()}
            band.append(x)
        else:
            wd = 0.020
            pr = [(wd, 0.0006), (wd - 0.0012, 0.0020), (0.0016, 0.0024), (0.0002, 0.0018), (-0.0010, 0.0002), (0.0005, -0.0018), (wd, -0.0026)]
            if lod == '1':
                pr = [(wd, 0.0008), (0.0, 0.0022), (0.001, -0.002)]
            Q, Tq, UV, src = ribbon(lp, V, N, I, pr, F=T)
            out.append(follow('x', 'E2A_trim', p, rep, Q, Tq, UV, src))
    r = []
    if out:
        r.append(merge('E2A_ShortsTrim', 'E2A_trim', out))
    if band:
        r.append(merge('E2A_Waistband', 'E2A_trim_waist', band))
    return r


# ------------------------------------------------------------------------------------------------ tubes on limbs (socks, bands, sleeves)
def limb_tube(V, F, ids_ok, p0, p1, nring, nseg, off, W, corr=None, cuff=0.004, cap=True, uvr=1.0):
    """tube round a limb from p0 to p1: rays towards the axis, radius + off; rolled cuffs. Returns arrays V, T, UV, W, morphs"""
    ax = p1 - p0; L = np.linalg.norm(ax); ax = ax / L
    r0 = np.array([0, -1.0, 0]); r0 -= ax * (r0 @ ax); r0 /= np.linalg.norm(r0); r1 = np.cross(ax, r0)
    fk = F[np.isin(F, ids_ok).all(1)]
    bt = BVHTree.FromPolygons([Vector(q) for q in V.tolist()], fk.tolist())
    R = np.zeros((nring, nseg)); C = np.zeros((nring, 3))
    for i in range(nring):
        c = p0 + ax * L * i / (nring - 1)
        # recentre on the section
        for _ in range(2):
            rr = []
            for j in range(nseg):
                a = 2 * math.pi * j / nseg
                d = math.cos(a) * r0 + math.sin(a) * r1
                h = bt.ray_cast(Vector(c + d * 0.16), Vector(-d), 0.16)
                rr.append(0.16 - h[3] if h[0] is not None else np.nan)
            rr = np.array(rr)
            if np.isnan(rr).all():
                rr[:] = 0.04
            m = np.isnan(rr); rr[m] = np.interp(np.where(m)[0], np.where(~m)[0], rr[~m])
            D = np.cos(2 * np.pi * np.arange(nseg) / nseg)[:, None] * r0 + np.sin(2 * np.pi * np.arange(nseg) / nseg)[:, None] * r1
            sh = (D * rr[:, None]).mean(0) * 1.0
            c = c + sh
        for j in range(nseg):
            d = D[j]
            h = bt.ray_cast(Vector(c + d * 0.16), Vector(-d), 0.16)
            rr[j] = 0.16 - h[3] if h[0] is not None else rr[j]
        R[i], C[i] = rr, c
    R = np.maximum(R, 0.5 * R + 0.25 * (np.roll(R, 1, 1) + np.roll(R, -1, 1)))
    rows = []  # (centre, radius, v)
    lens = np.linspace(0, L, nring)
    if cap:
        rows.append((C[0] + ax * 0.004, R[0] - 0.002, 0.0)); rows.append((C[0] - ax * 0.001, R[0] + off * 0.6, 0.0))
    for i in range(nring):
        rows.append((C[i], R[i] + off, lens[i]))
    if cap:
        rows.append((C[-1] + ax * 0.0025, R[-1] + off * 0.6, L)); rows.append((C[-1] - ax * 0.004, R[-1] - 0.002, L))
    m = len(rows)
    P = np.zeros((m, nseg + 1, 3)); UV = np.zeros((m, nseg + 1, 2))
    circ = 2 * np.pi * R.mean()
    for i, (c, r, v) in enumerate(rows):
        P[i, :nseg] = c + D * r[:, None]; P[i, nseg] = P[i, 0]
        UV[i, :, 0] = np.arange(nseg + 1) / nseg * np.round(circ / 0.05) * uvr; UV[i, :, 1] = v / 0.05 * uvr
    T = []
    k = nseg + 1
    for i in range(m - 1):
        for j in range(nseg):
            a, b_, c, d = i * k + j, i * k + j + 1, (i + 1) * k + j, (i + 1) * k + j + 1
            T += [(a, b_, d), (a, d, c)]
    P = P.reshape(-1, 3); UV = UV.reshape(-1, 2); T = np.array(T)
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); mid = P[T].mean(1)
    cc = p0 + np.outer((mid - p0) @ ax, ax)
    if ((mid - cc) * n).sum() < 0:
        T = T[:, ::-1]
    ids = np.asarray(ids_ok)
    d, i = cKDTree(V[ids]).query(P, k=6)
    w = 1 / np.maximum(d, 1e-3) ** 2; w /= w.sum(1, keepdims=True)
    S = sp.csr_matrix((w.ravel(), (np.repeat(np.arange(len(P)), 6), ids[i].ravel())), shape=(len(P), len(V)))
    return P, T, UV, S @ W, {nm: S @ dl for nm, dl in (corr or {}).items()}


def limb_part(name, mat, res, optional=False):
    P, T, UV, W, mo = res
    return Part(name, mat, P, T, UV, W / W.sum(1, keepdims=True), {k: v for k, v in mo.items() if np.abs(v).max() > 2e-4}, optional=optional)


def region_ids(b, regs, side=None, zmin=-1, zmax=9):
    r = b.reg[:NBODY]; V = b.V[:NBODY]
    m = np.isin(r, regs) & (V[:, 2] > zmin) & (V[:, 2] < zmax)
    if side:
        m &= (V[:, 0] > 0) if side == 'L' else (V[:, 0] < 0)
    return np.where(m)[0]


def socks(b, t, V, Nb, W, corr, lod):
    out = []
    for s_ in 'LR':
        k, an = b.J[f'lowerleg01.{s_}____head'], b.J[f'foot.{s_}____head']
        d = (k - an) / (k - an)[2]
        p0, p1 = an + d * (0.092 - an[2]), an + d * (0.292 - an[2])
        ids = region_ids(b, [8, 9, 255, 7], s_, 0.05, 0.40)
        res = limb_tube(V, b.F, ids, p0, p1, 7 if lod == '0' else 4, 18 if lod == '0' else 9, 0.0042, W)
        P = res[0]; c = an + np.outer(P[:, 2] - an[2], d); k_ = 0.66 + 0.34 * smo((P[:, 2] - 0.112) / 0.034)      # below the collar it goes INTO the shoe, it does not bulge through the upper
        P[:] = c + (P - c) * k_[:, None]
        out.append(limb_part('E2A_Sock.' + s_, 'E2A_sock', res))
    return [merge('E2A_Socks', 'E2A_sock', out)]


# ------------------------------------------------------------------------------------------------ basketball shoe (mid-top, own design)
def _ell(p, c, r):
    q = (p - np.array(c)) / np.array(r); k = np.linalg.norm(q, axis=-1); g = np.linalg.norm(q / np.array(r), axis=-1)
    return k * (k - 1) / np.maximum(g, 1e-6)


def _cone(p, a, b, ra, rb, sw=1.0):
    a, b = np.array(a, float), np.array(b, float)
    p = p * [1, sw, 1]; a = a * [1, sw, 1]; b = b * [1, sw, 1]
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - (a + t[..., None] * (b - a)), axis=-1) - (ra + (rb - ra) * t)


def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def shoe_sdf(p):
    """upper of the left shoe, cm: s forward from the heel, w lateral, h up"""
    d = _ell(p, (27.6, -0.7, 3.6), (5.9, 4.7, 2.9))                                   # toe box
    d = _smin(d, _ell(p, (22.0, 0.0, 3.9), (7.4, 5.5, 3.9)), 1.6)                     # ball of the foot
    d = _smin(d, _cone(p, (20.0, -0.2, 5.0), (12.6, -0.1, 9.4), 2.9, 3.9), 2.2)       # instep / eyestay
    d = _smin(d, _ell(p, (14.5, 0.2, 3.6), (9.0, 4.5, 4.6)), 1.8)                     # midfoot
    d = _smin(d, _ell(p, (6.1, 0.0, 4.4), (5.7, 4.25, 6.2)), 1.8)                     # heel
    q = (p - np.array([8.4, 0.0, 0.0])) / np.array([6.35, 4.55, 1.0])                  # shaft round the ankle
    r = np.linalg.norm(q[..., :2], axis=-1)
    shaft = np.maximum((r - 1) * 4.9, np.maximum(6.0 - p[..., 2], p[..., 2] - 22.0))
    return _smin(d, shaft, 2.4)


def hm(s):      # top of the midsole wall
    return 3.0 - 0.75 * smo((s - 6) / 13) + 0.85 * smo((s - 27.5) / 5.5)


def hb(s):      # bottom of the outsole: toe spring, rolled heel
    return 1.7 * smo((s - 24.5) / 9.2) ** 1.3 + 0.7 * smo((2.6 - s) / 2.6)


def ray_out(c, d, it=60, rmax=30):
    r = np.zeros(len(c)) + 0.2
    for _ in range(it):
        v = shoe_sdf(c + d * r[:, None])
        r = np.minimum(r + np.clip(-v, -1, 3) * 0.7, rmax)
    return r


def shoe_local(lod):
    """one left shoe in cm: list of (kind, V, T, UV)"""
    nr1, nr2, ns = (10, 12, 24) if lod == '0' else (5, 6, 12)
    S = np.linspace(33.0, 15.5, nr1) if lod == '1' else 33.05 - 17.5 * (np.linspace(0, 1, nr1) ** 0.8)
    rings = []
    for s in S:
        rings.append((np.array([s, -0.5 * smo((s - 20) / 9), 4.3 + 0.9 * smo((24 - s) / 9)]), np.array([0, 0, 1.0])))
    for f in np.linspace(0, 1, nr2 + 1)[1:]:
        a = math.radians(90) * f
        c0, c1 = np.array([15.5, 0, 5.2]), np.array([8.4, 0, 14.6])
        c = np.array([c0[0] + (c1[0] - c0[0]) * math.sin(a), 0, c0[2] + (c1[2] - c0[2]) * (1 - math.cos(a))])
        rings.append((c, np.array([math.sin(a), 0, math.cos(a)])))
    psi = np.linspace(0, 2 * np.pi, ns + 1)
    P = []
    for c, e in rings:
        d = np.cos(psi)[:, None] * e + np.sin(psi)[:, None] * np.array([0, 1.0, 0])
        r = ray_out(np.tile(c, (ns + 1, 1)), d)
        P.append(c + d * r[:, None])
    P = np.array(P)
    # collar line: heel tab high, dips under the ankle bones, up to the tongue
    top = P[-1]
    k = np.cos(psi)
    top[:, 2] = 14.3 + 1.3 * np.clip(-k, 0, 1) ** 2 + 0.7 * np.clip(k, 0, 1) - 1.0 * np.sin(psi) ** 2
    P[-1] = top
    P[-2, :, 2] = np.minimum(P[-2, :, 2], top[:, 2] - 0.8)
    P[..., 2] = np.maximum(P[..., 2], hm(P[..., 0]) - 0.35)
    n = P.shape[0]; m = ns + 1
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, ns // 4], axis=0), axis=1))]
    UV = np.stack([np.repeat(l / l[-1], m), np.tile(psi / (2 * np.pi), n)], 1)
    T = []
    for i in range(n - 1):
        for j in range(ns):
            a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j, (i + 1) * m + j + 1
            T += [(a, b, d), (a, d, c)]
    V = P.reshape(-1, 3)
    cap = len(V)
    V = np.vstack([V, P[0].mean(0) + [0.35, 0, 0]]); UV = np.vstack([UV, [0, 0.5]])
    T += [(j + 1, j, cap) for j in range(ns)]
    T = np.array(T)
    # drop what is inside the midsole (flat bottom)
    c = V[T].mean(1)
    T = T[c[:, 2] > hm(c[:, 0]) - 0.30]
    out = [('E2A_shoe', V, T, UV)]
    # padded collar: outward roll, then down into the shoe (lining)
    cc = top[:ns].mean(0); rad = top - cc; rad[:, 2] = 0; rad /= np.linalg.norm(rad, axis=1, keepdims=True)
    lv = [(0.0, 0.0), (0.45, 0.40), (0.15, 0.95), (-0.60, 0.65), (-0.85, -1.6)] if lod == '0' else [(0, 0), (0.1, 0.8), (-0.8, -0.8)]
    Vc = np.concatenate([top + rad * a + [0, 0, z] for a, z in lv]); Tc = []
    for i in range(len(lv) - 1):
        for j in range(ns):
            a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j, (i + 1) * m + j + 1
            Tc += [(a, b, d), (a, d, c)]
    UVc = np.stack([np.tile(psi * 6 / 5, len(lv)), np.repeat(np.arange(len(lv)) * 0.12, m)], 1)
    out.append(('E2A_shoe_lining', Vc, np.array(Tc), UVc))
    # tongue: padded plate over the instep, above the collar at the front
    if lod == '0':
        rows = []
        idx = list(range(nr1 + 1, n))
        for q, i in enumerate(idx):
            c, e = rings[i]
            a = np.radians(np.linspace(-34, 34, 7))
            d = np.cos(a)[:, None] * e + np.sin(a)[:, None] * np.array([0, 1.0, 0])
            r = ray_out(np.tile(c, (7, 1)), d)
            lift = 0.10 + 0.30 * smo((q - 1) / 4)
            rows.append(c + d * (r + lift - 0.42 * np.abs(np.linspace(-1, 1, 7)) ** 3)[:, None])
        last = rows[-1]
        for up, back in ((1.2, 0.1), (2.3, 0.35), (2.7, 0.0)):
            rows.append(last + np.array([back * 0.6 + 0.25, 0, up]) * 1.0 - np.array([0, 0, 0.35]) * (np.abs(np.linspace(-1, 1, 7)) ** 2)[:, None])
        rows.append(rows[-1] + [-0.9, 0, -0.1]); rows.append(rows[-1] + [-0.4, 0, -3.4])
        R = np.array(rows); k_ = R.shape[1]
        Tt = []
        for i in range(len(R) - 1):
            for j in range(k_ - 1):
                a, b, c, d = i * k_ + j, i * k_ + j + 1, (i + 1) * k_ + j, (i + 1) * k_ + j + 1
                Tt += [(a, b, d), (a, d, c)]
        out.append(('E2A_shoe_tongue', R.reshape(-1, 3), np.array(Tt), np.stack([np.tile(np.linspace(0, 1, k_), len(R)), np.repeat(np.linspace(0, 2, len(R)), k_)], 1)))
        # laces: flat bars across the tongue
        Vl, Tl, Ul = [], [], []
        for q, f in enumerate(np.linspace(0.10, 0.86, 7)):
            x = nr1 - 1 + f * nr2
            i0 = int(x); t = x - i0
            c = rings[i0][0] * (1 - t) + rings[min(i0 + 1, n - 1)][0] * t; e = rings[i0][1] * (1 - t) + rings[min(i0 + 1, n - 1)][1] * t; e /= np.linalg.norm(e)
            fwd = np.array([e[2], 0, -e[0]])
            a = np.radians(np.linspace(-31, 31, 6)) + 0
            sl = np.linspace(-0.35, 0.35, 6) * (1 if q % 2 else -1)
            d = np.cos(a)[:, None] * e + np.sin(a)[:, None] * np.array([0, 1.0, 0])
            r = ray_out(np.tile(c, (6, 1)), d)
            mid = c + d * (r + 0.55 - 0.25 * np.abs(np.linspace(-1, 1, 6)) ** 4)[:, None] + fwd * sl[:, None]
            o = sum(len(v) for v in Vl)
            sec = [(-0.42, -0.25), (-0.36, 0.10), (0.36, 0.10), (0.42, -0.25)]
            Vl.append(np.concatenate([mid + fwd * a_ + d * b_ for a_, b_ in sec]))
            for i in range(3):
                for j in range(5):
                    a_, b_, c_, d_ = o + i * 6 + j, o + i * 6 + j + 1, o + (i + 1) * 6 + j, o + (i + 1) * 6 + j + 1
                    Tl += [(a_, c_, b_), (b_, c_, d_)]
            Ul.append(np.stack([np.tile(np.linspace(0, 1, 6), 4), np.repeat(np.linspace(0, 0.2, 4), 6)], 1))
        out.append(('E2A_shoe_lace', np.concatenate(Vl), np.array(Tl), np.concatenate(Ul)))
    # sole: outline of the upper at the wall height, midsole wall with a sculpted line, outsole
    na = 40 if lod == '0' else 18
    an = np.linspace(0, 2 * np.pi, na, endpoint=False)
    d = np.stack([np.cos(an), 0.30 * np.sin(an), np.zeros(na)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True)
    c = np.tile([16.6, 0.0, 3.4], (na, 1))
    O = c + d * ray_out(c, d)[:, None]
    for _ in range(2):
        O = 0.5 * O + 0.25 * (np.roll(O, 1, 0) + np.roll(O, -1, 0))
    tg = np.roll(O, -1, 0) - np.roll(O, 1, 0); nn = np.stack([tg[:, 1], -tg[:, 0], np.zeros(na)], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    if ((O - c) * nn).sum() < 0:
        nn = -nn
    s = O[:, 0]; zb, zt = hb(s), hm(s)
    kick = 0.35 * smo((5 - s) / 5) + 0.15 * smo((s - 27) / 5)
    mid = zt - zb
    lv = [(zb + 0.62, 0.42), (zb + 0.62 + 0.18 * mid, 0.62 + kick), (zb + 0.62 + 0.42 * (mid - 0.62), 0.50 + kick * 0.6), (zt - 0.30, 0.52), (zt + 0.18, 0.34), (zt + 0.20, 0.0)]
    if lod == '1':
        lv = [(zb + 0.5, 0.45), (zt + 0.18, 0.4), (zt + 0.2, 0.0)]

    def wall(levels, bottom):
        V = np.concatenate([np.c_[(O + nn * np.broadcast_to(o, (na,))[:, None])[:, :2], np.broadcast_to(z, (na,))] for z, o in levels]); T = []
        for i in range(len(levels) - 1):
            for j in range(na):
                a, b, c_, d_ = i * na + j, i * na + (j + 1) % na, (i + 1) * na + j, (i + 1) * na + (j + 1) % na
                T += [(a, b, d_), (a, d_, c_)]
        seg = np.linalg.norm(np.roll(O, -1, 0) - O, axis=1); l_ = np.r_[0, np.cumsum(seg)][:-1]
        UV = np.stack([np.tile(l_ / 5, len(levels)), np.repeat(np.arange(len(levels)) * 0.2, na)], 1)
        if bottom:
            # flat bottom: strip of ribs between mirrored outline points
            q = np.argsort(O[:, 0]); lat = [i for i in range(na) if nn[i, 1] >= 0]; med = [i for i in range(na) if nn[i, 1] < 0]
            cen = len(V); ss = np.linspace(O[:, 0].min() + 0.6, O[:, 0].max() - 0.6, 9)
            V = np.vstack([V, np.c_[ss, np.zeros(9), hb(ss)]]); UV = np.vstack([UV, np.c_[ss / 5, np.zeros(9)]])
            near = np.abs(O[:, 0][:, None] - ss[None]).argmin(1)
            for j in range(na):
                b = (j + 1) % na
                T.append((b, j, cen + near[j]))
                if near[j] != near[b]:
                    T.append((b, cen + near[j], cen + near[b]))
        return V, np.array(T), UV
    V, T, UV = wall(lv, False); out.append(('E2A_sole_mid', V, T, UV))
    V, T, UV = wall([(zb, 0.10), (zb + 0.10, 0.36), (zb + 0.55, 0.50), (zb + 0.68, 0.40)] if lod == '0' else [(zb, 0.2), (zb + 0.55, 0.45)], True); out.append(('E2A_sole', V, T, UV))
    fix = []
    for nm, V, T, UV in out:                                  # outward winding (checked against the shoe axis)
        n_ = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); c = V[T].mean(1)
        ax = np.stack([np.clip(c[:, 0], 6, 28), np.zeros(len(c)), np.where(c[:, 0] < 14, np.clip(c[:, 2], 3, 13), 3.6)], 1)
        if nm in ('E2A_shoe', 'E2A_sole_mid', 'E2A_sole', 'E2A_shoe_tongue', 'E2A_shoe_lace') and ((c - ax) * n_).sum() < 0:
            T = T[:, ::-1]
        fix.append((nm, V, T, UV))
    return fix


_shoe = {}


def shoes(b, V, lod):
    if lod not in _shoe:
        _shoe[lod] = shoe_local(lod)
    out = []
    r = b.reg[:NBODY]
    by = {}
    for s_, sg in (('L', 1), ('R', -1)):
        f = V[(r == 9) & (np.sign(V[:, 0]) == sg)]
        an = b.J[f'foot.{s_}____head']
        yh = f[:, 1].max() + 0.010; L = yh - (f[:, 1].min() - 0.013)
        k = L / 0.337
        xc = an[0]
        yb = b.J[f'toe3-1.{s_}____head'][1]
        for nm, P, T, UV in _shoe[lod]:
            Q = np.stack([xc + sg * P[:, 1] / 100 * k, yh - P[:, 0] / 100 * k, P[:, 2] / 100 * (0.5 + 0.5 * k)], 1)
            T = T if sg > 0 else T[:, ::-1]
            # local frame (s forward = -y, w lateral = +x for L, h up) keeps the orientation for the left shoe
            W = np.zeros((len(Q), 27))
            toe = smo((yb + 0.022 - Q[:, 1]) / 0.045)
            sh = 0.55 * smo((Q[:, 2] - 0.095) / 0.06)
            W[:, BI['toe.' + s_]] = toe * (1 - sh); W[:, BI['foot.' + s_]] = (1 - toe) * (1 - sh); W[:, BI['shin.' + s_]] = sh
            by.setdefault(nm, []).append(Part('x', nm, Q, T, UV, W))
    names = {'E2A_shoe': 'E2A_Shoes', 'E2A_shoe_lining': 'E2A_ShoeLining', 'E2A_shoe_tongue': 'E2A_ShoeTongue', 'E2A_shoe_lace': 'E2A_ShoeLaces', 'E2A_sole_mid': 'E2A_Midsole', 'E2A_sole': 'E2A_Outsole'}
    for nm, pp in by.items():
        out.append(merge(names[nm], nm, pp))
    return out


# ------------------------------------------------------------------------------------------------ eyes (MakeHuman low-poly eyes, CC0)
def fit_proxy(name, V):
    P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)
    r = M.proxy(os.path.join(ASSETS, 'proxies', name + '.pack'), P)
    r['V'] = np.stack([r['V'][:, 0], -r['V'][:, 2], r['V'][:, 1]], 1)
    return r


def lid_shade(z):
    """upper lid shadow on the eyeball (vertex colour): a wide white eye stares"""
    c = 0.5 * (z.min() + z.max()); r = 0.5 * (z.max() - z.min())
    return 0.40 + 0.48 * smo((c + 0.32 * r - z) / (0.42 * r))


def eyes(b, V_all, faces, lod):
    r = fit_proxy('eyes_low-poly', V_all)
    q = [(v, u) for fv, fu in zip(r['faces'], r['fuv']) for v, u in zip(fv, fu)]
    uq = sorted(set(q)); ix = {k: i for i, k in enumerate(uq)}
    T = np.array([(ix[(f[0], u[0])], ix[(f[k], u[k])], ix[(f[k + 1], u[k + 1])]) for f, u in zip(r['faces'], r['fuv']) for k in range(1, len(f) - 1)])
    v = np.array([k[0] for k in uq]); u = np.array([k[1] for k in uq])
    W = np.zeros((len(v), 27)); W[:, BI['head']] = 1
    mo = {}
    for nm, d in faces.items():
        mo[nm] = (fit_proxy('eyes_low-poly', V_all + d)['V'] - r['V'])[v]
    return [Part('E2A_Eyes', 'E2A_eye', r['V'][v], T, np.stack([r['uv'][u][:, 0], 1 - r['uv'][u][:, 1]], 1), W, mo, weld=np.unique(v, return_inverse=True)[1])]


# ------------------------------------------------------------------------------------------------ hair
HAIR = {'buzz': None, 'fade': None, 'curls': dict(T=0.010, d=0.0165, z0=2.010, z1=0.008, e=0.024, p=0.8), 'afro': dict(T=0.031, d=0.0190, z0=1.990, z1=-0.018, e=0.055, p=0.75), 'twists': dict(T=0.0, n=120),
        'shaved': None, 'cornrows': None,                      # painted only
        # short straight crop: thin cap, flat tufts that lie forward; high top: low sides, flat box on top; bun: pulled back, knot behind the crown
        'crop': dict(T=0.0055, d=0.0135, z0=2.004, z1=0.006, e=0.020, p=0.8, lean=(0, -0.9, 0.15), lift=1.35), 'hightop': dict(T=0.004, d=0.0170, z0=2.020, z1=0.010, e=0.020, p=0.8, box=0.040),
        'bun': dict(T=0.0050, d=9.0, z0=2.000, z1=0.004, e=0.022, p=0.7, bun=((0.0, 0.034, 2.088), 0.031))}
STYLES = ('twists', 'curls', 'afro', 'crop', 'hightop', 'bun')   # styles with volume


def hair(style, b, ref, t, V, Nb, faces, lod):
    h = HAIR[style]
    if h is None:
        return []
    R = ref.V[:NBODY]
    sd = hair_sd(R); sd[b.reg[:NBODY] != 0] = -1
    W1 = lambda n: np.eye(27)[np.full(n, BI['head'])]
    if style != 'twists':
        # a smooth low shell (never seen as an edge: it sinks into the painted scalp) + rounded curls on top of it: irregular silhouette
        F = b.F
        lo_ = h['z0'] + h['z1'] * smo((R[:, 1] + 0.05) / 0.10)
        k = np.minimum(sd - h.get('in', 0.004), (R[:, 2] - lo_) * 0.9)
        fk = F[(k[F] > -0.004).all(1) & (b.reg[F] == 0).all(1)]
        used = np.unique(fk); rm = -np.ones(NBODY, int); rm[used] = np.arange(len(used))
        T = tris_of(rm[fk]); A = adjacency(T, len(used))
        P = smooth(A, V[used], 3, 0.5); N = smooth(A, Nb[used], 8, 0.5); N /= np.linalg.norm(N, axis=1, keepdims=True)
        K, RR = k[used], R[used]
        prof_ = lambda q: np.clip((q + 0.001) / h['e'], 0, 1) ** h['p']                                    # rises from the scalp: no visor
        th = h['T'] * prof_(K)
        shell = P + N * (th - 0.0045 * (1 - smo(K / 0.010)))[:, None]
        if 'box' in h:                                         # rises straight up to a flat top, slightly higher in front
            top_ = V[used][:, 2].max(); k_ = smo((K - 0.004) / 0.020) * smo((RR[:, 2] - 2.028) / 0.026)
            lid_ = top_ + h['box'] - 0.09 * (P[:, 1] - P[:, 1].mean())
            shell[:, 2] += k_ * np.maximum(0, (lid_ - shell[:, 2]) * 0.86)
        mo = {nm: d[used] for nm, d in faces.items()}
        uvf = lambda q: np.stack([q[:, 0] + 0.6 * q[:, 1], q[:, 2] + 0.8 * q[:, 1]], 1) / 0.055
        PV, TV, NV, UVV = [shell], [T], [vnormals(shell, T)], [uvf(RR)]
        mo2 = {nm: [d] for nm, d in mo.items()}
        # curls: half ellipsoids (5 or 4 sides, 2 rings + tip) on a poisson set of the shell
        rng = np.random.default_rng(5)
        ar = np.linalg.norm(np.cross(shell[T[:, 1]] - shell[T[:, 0]], shell[T[:, 2]] - shell[T[:, 0]]), axis=1)
        pick = rng.choice(len(T), 9000, p=ar / ar.sum()); bc = rng.dirichlet([1, 1, 1], 9000)
        Q = np.einsum('nk,nkj->nj', bc, shell[T[pick]]); KQ = np.einsum('nk,nk->n', bc, K[T[pick]])
        dmin = h['d'] if lod == '0' else h['d'] * 1.7
        ch = []
        for i in range(len(Q) if dmin < 1 else 0):
            if KQ[i] > 0.001 and all(((Q[i] - Q[j]) ** 2).sum() > dmin ** 2 for j in ch):
                ch.append(i)
        ns = 5 if lod == '0' else 4
        o = len(shell)
        Ns = vnormals(shell, T)
        for i in ch:
            f, w = T[pick[i]], bc[i]
            n = w @ Ns[f] + rng.normal(0, 0.16, 3); n /= np.linalg.norm(n)
            g = smo(KQ[i] / (h['e'] * 0.8))
            r = dmin * (0.70 + 0.22 * rng.random()) * (0.55 + 0.45 * g); hgt = r * (0.75 + 0.55 * rng.random()) * (0.35 + 0.65 * g) * h.get('lift', 1.0)
            if 'lean' in h:
                n = n + np.array(h['lean']) * (0.8 + 0.4 * rng.random()); n /= np.linalg.norm(n)
            x = np.cross(n, [0.3, 0.9, 0.1]); x /= np.linalg.norm(x); y = np.cross(n, x); a0 = rng.random() * 6.28
            pts, nn = [], []
            for rr, hh, cz in ((1.0, -0.25, 0.0), (0.72, 0.68, 0.7)):
                for j in range(ns):
                    a = a0 + 2 * math.pi * j / ns + (math.pi / ns if hh > 0 else 0)
                    d_ = math.cos(a) * x + math.sin(a) * y
                    pts.append(Q[i] + d_ * r * rr + n * hgt * hh); q_ = d_ * (1 - cz * 0.55) + n * (0.35 + cz); nn.append(q_ / np.linalg.norm(q_))
            pts.append(Q[i] + n * hgt); nn.append(n)
            t_ = []
            for j in range(ns):
                j2 = (j + 1) % ns
                t_ += [(o + j, o + j2, o + ns + j), (o + j2, o + ns + j2, o + ns + j), (o + ns + j, o + ns + j2, o + 2 * ns)]
            pts = np.array(pts)
            PV.append(pts); NV.append(np.array(nn)); TV.append(np.array(t_)); UVV.append(uvf(pts - (Q[i] - w @ RR[f])) + rng.random(2)); o += len(pts)
            for nm, d in mo.items():
                mo2[nm].append(np.repeat((w @ d[f])[None], len(pts), 0))
        if 'bun' in h:
            c_, r_ = np.array(h['bun'][0]) + (V[used][:, :].max(0) - RR.max(0)) * [0, 1, 1], h['bun'][1]; nu, nv = (14, 9) if lod == '0' else (8, 6)
            a = np.repeat(np.linspace(0, np.pi, nv), nu); q = np.tile(np.arange(nu) * 2 * np.pi / nu, nv)
            d_ = np.stack([np.sin(a) * np.cos(q), np.sin(a) * np.sin(q), np.cos(a)], 1); wv = 1 + 0.05 * np.sin(5 * q + 4 * a)
            pts = c_ + d_ * (r_ * wv)[:, None] * [1.0, 0.9, 0.92]; t_ = []
            for i in range(nv - 1):
                for j in range(nu):
                    j2 = (j + 1) % nu; t_ += [(o + i * nu + j, o + (i + 1) * nu + j, o + (i + 1) * nu + j2), (o + i * nu + j, o + (i + 1) * nu + j2, o + i * nu + j2)]
            PV.append(pts); NV.append(d_); TV.append(np.array(t_)); UVV.append(np.stack([q / 0.9, a / 0.45], 1)); o += len(pts)
            top_ = RR[:, 2] > 2.06
            for nm, d in mo.items():
                mo2[nm].append(np.repeat(d[top_].mean(0)[None], len(pts), 0))
        P, T, UV = np.concatenate(PV), np.concatenate(TV), np.concatenate(UVV)
        part = Part('E2A_Hair', 'E2A_hair', P, T, UV, W1(len(P)), {nm: np.concatenate(v) for nm, v in mo2.items()})
        part.N = np.concatenate(NV)
        return [part]
    # ---- short twists: tapered, slightly drooping locks on a jittered grid of roots
    ids = np.where((sd > 0.006) & (R[:, 2] > 2.030 + 0.02 * smo((R[:, 1] + 0.05) / 0.1)))[0]
    rng = np.random.default_rng(11)
    # candidates on faces
    F = tris_of(b.F[(b.reg[b.F] == 0).all(1)]); F = F[np.isin(F, ids).all(1)]
    ar = np.linalg.norm(np.cross(R[F[:, 1]] - R[F[:, 0]], R[F[:, 2]] - R[F[:, 0]]), axis=1)
    pick = rng.choice(len(F), 6000, p=ar / ar.sum()); bc = rng.dirichlet([1, 1, 1], 6000)
    Q = np.einsum('nk,nkj->nj', bc, R[F[pick]])
    chosen = []
    dmin = 0.0148 if lod == '0' else 0.022
    for i in range(len(Q)):
        if all(np.linalg.norm(Q[i] - Q[j]) > dmin for j in chosen):
            chosen.append(i)
    PV, TV, UVV, SF = [], [], [], []
    ns = 4 if lod == '0' else 3
    nl = 3 if lod == '0' else 2
    cen = ref.J['head____head'] + np.array([0, 0.018, 0.075])
    for c in chosen:
        f, w = F[pick[c]], bc[c]
        p = w @ V[f]; n = w @ Nb[f]; n /= np.linalg.norm(n)
        out_ = p - (cen + V[f].mean(0) - R[f].mean(0)); out_[2] *= 0.35; out_ /= np.linalg.norm(out_) + 1e-9
        ln = (0.030 + 0.010 * rng.random()) * (0.75 + 0.35 * smo((Q[c][2] - 2.03) / 0.05))
        d = n * 0.95 + out_ * 0.35 + rng.normal(0, 0.16, 3); d /= np.linalg.norm(d)
        pts = [p - n * 0.003]; q = p.copy(); dd = d.copy()
        for k in range(nl):
            q = q + dd * ln / nl; pts.append(q.copy()); dd = dd + out_ * 0.22 + np.array([0, 0, -0.30]) * (0.5 + 0.5 * k / nl); dd /= np.linalg.norm(dd)
        rad = [0.0058, 0.0064, 0.0058, 0.0034] if lod == '0' else [0.008, 0.008, 0.004]
        o = len(PV)
        for k, (q, r) in enumerate(zip(pts, rad)):
            t_ = pts[min(k + 1, nl)] - pts[max(k - 1, 0)]; t_ /= np.linalg.norm(t_)
            x = np.cross(t_, [0.3, 0.9, 0.1]); x /= np.linalg.norm(x); y = np.cross(t_, x)
            for j in range(ns):
                a = 2 * math.pi * j / ns + 0.9 * k
                PV.append(q + r * (math.cos(a) * x + math.sin(a) * y)); UVV.append((j / ns * 0.6, k * 0.45)); SF.append((f, w))
        for k in range(nl):
            for j in range(ns):
                a, b_, c_, d_ = o + k * ns + j, o + k * ns + (j + 1) % ns, o + (k + 1) * ns + j, o + (k + 1) * ns + (j + 1) % ns
                TV += [(a, b_, d_), (a, d_, c_)]
        PV.append(pts[-1] + dd * 0.0015); UVV.append((0.3, 2.0)); SF.append((f, w))
        for j in range(ns):
            TV.append((o + nl * ns + j, o + nl * ns + (j + 1) % ns, len(PV) - 1))
    mo = {nm: np.array([w @ d[f] for f, w in SF]) for nm, d in faces.items()}
    P, T = np.array(PV), np.array(TV)
    n_ = np.cross(P[T[0, 1]] - P[T[0, 0]], P[T[0, 2]] - P[T[0, 0]])
    if n_ @ (P[T[0]].mean(0) - np.mean(P[:ns], 0)) < 0:
        T = T[:, ::-1]
    return [Part('E2A_Hair', 'E2A_hair', P, T, np.array(UVV), W1(len(P)), mo)]


# ------------------------------------------------------------------------------------------------ optional meshes
def clip_tris(T, n, s):
    """cut a triangle list along s = 0, keep s > 0; returns the new triangles and the interpolation matrix rows (i, j, t)"""
    rows, cut, out = [(i, i, 0.0) for i in range(n)], {}, []

    def mid(i, j):
        k = (min(i, j), max(i, j))
        if k not in cut:
            cut[k] = len(rows); rows.append((k[0], k[1], s[k[0]] / (s[k[0]] - s[k[1]])))
        return cut[k]
    for t in T.tolist():
        poly = []
        for q in range(3):
            i, j = t[q], t[(q + 1) % 3]
            if s[i] > 0: poly.append(i)
            if (s[i] > 0) != (s[j] > 0): poly.append(mid(i, j))
        out += [[poly[0], poly[q], poly[q + 1]] for q in range(1, len(poly) - 1)]
    r = np.array(rows); m = len(r); ix = np.arange(m)
    S = sp.csr_matrix((np.r_[1 - r[:, 2], r[:, 2]], (np.r_[ix, ix], np.r_[r[:, 0], r[:, 1]].astype(int))), (m, n))
    return np.array(out), S


def skin_layer(name, b, V, Nb, W, corr, mask, cuts, off, bump=None):
    """compression sleeve: the skin itself, a few mm out, same weights and correctives, so it fits in every pose;
    `cuts` = scalar fields, the piece ends in a clean line where one of them is 0"""
    F = b.F[mask[b.F].all(1)]
    used = np.unique(F); mp = -np.ones(NBODY, int); mp[used] = np.arange(len(used)); T = tris_of(mp[F])
    S = sp.identity(len(used), format='csr')
    for c in cuts:
        T, S1 = clip_tris(T, S.shape[0], S @ c[used]); S = S1 @ S
    keep = np.unique(T); mp = -np.ones(S.shape[0], int); mp[keep] = np.arange(len(keep)); T = mp[T]; S = S[keep]
    o = np.full(len(keep), off)
    for lp in boundary_loops(T, len(keep)):
        o[lp] = 0.0006                                         # the edge closes on the skin
    if bump is not None:                                       # padding: extra thickness per skin vertex
        o = o + S @ bump[used]
    P = S @ V[used] + (S @ Nb[used]) * o[:, None]
    C = {k: S @ d[used] for k, d in corr.items()}
    return Part(name, 'E2A_accessory', P, T, np.tile([0.5 / 14, 0.0], (len(P), 1)), S @ W[used], {k: d for k, d in C.items() if np.abs(d).max() > 2e-4}, optional=True)


BAND = dict(n=(0, 0.13, 1.0), c=(0, -0.035, 2.0225), half=0.019)


def headband(b, ref, V, faces):
    dz = b.J['head____head'] - ref.J['head____head']
    n = np.array(BAND['n']); n = n / np.linalg.norm(n); c = np.array(BAND['c']) + dz
    H = np.zeros((NBODY, 27)); H[:, BI['head']] = 1
    return limb_part('E2A_Headband', 'E2A_accessory', limb_tube(V, b.F, region_ids(b, [0]), c - n * BAND['half'], c + n * BAND['half'], 5, 28, 0.0050, H, faces), True), n, c


def under_band(p, b, ref, V, faces):
    """morph `band` of a hair volume: the band holds the hair down (it bulges above and below), nothing comes through"""
    hb, n, c = headband(b, ref, V, faces)
    x = np.array([1.0, 0, 0]); y = np.cross(n, x)
    pol = lambda P: ((P - c) @ n, np.arctan2((P - c) @ y, (P - c) @ x), np.hypot((P - c) @ y, (P - c) @ x))
    h, a, r = pol(p.V); d_ = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y
    bt = BVHTree.FromPolygons([Vector(q) for q in hb.V.tolist()], hb.T.tolist()); E = BAND['half'] - 0.003
    lim = np.full(len(r), 1.0)                                 # radius of the band itself at this height and angle (never a mean: the temple is not round)
    for i in np.where(h < BAND['half'] + 0.020)[0]:
        for hh in (np.clip(h[i], -E, E), np.clip(h[i] - 0.004, -E, E), np.clip(h[i] + 0.004, -E, E)):
            q = bt.ray_cast(Vector(c + n * hh), Vector(d_[i]), 0.2)
            if q[0] is not None:
                lim[i] = min(lim[i], q[3] - 0.0065)
    w = 1 - smo((h - BAND['half'] - 0.005) / 0.014)            # in and below the band everything lies flat, above it the volume comes back
    d = np.minimum(0, lim - r) * w
    p.morph['band'] = d_ * d[:, None]
    return p


def glasses(b, ref, V, faces, V_all=None):
    """protective sports glasses: two wrap-round frames with clear lenses, bridge, arms and an elastic strap round the head"""
    dz = b.J['head____head'] - ref.J['head____head']
    scz = 1.0
    PF, TF, PL, TL = [], [], [], []

    def tube(line, a, h_, closed):
        """flat tube along a line: a = half thickness (outwards), h_ = half height"""
        L = np.asarray(line, float); m = len(L); o = sum(len(q) for q in PF)
        t = (np.roll(L, -1, 0) - np.roll(L, 1, 0)) if closed else np.gradient(L, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
        fr = np.array([0, -1.0, 0]) + np.array([1.0, 0, 0]) * np.sign(L[:, :1]) * np.clip((np.abs(L[:, :1]) - 0.03) / 0.05, 0, 1); fr -= (fr * t).sum(1, keepdims=True) * t; fr /= np.linalg.norm(fr, axis=1, keepdims=True)
        sd = np.cross(t, fr)
        PF.append(np.concatenate([L + fr * i * a + sd * j * h_ for i, j in ((-1, -1), (1, -0.8), (1, 0.8), (-1, 1))]))
        for i in range(m if closed else m - 1):
            for k in range(4):
                p0, p1 = o + k * m + i, o + k * m + (i + 1) % m; q0, q1 = o + ((k + 1) % 4) * m + i, o + ((k + 1) % 4) * m + (i + 1) % m
                TF.extend([(p0, p1, q1), (p0, q1, q0)])
    yf = lambda x: -0.1775 + 5.4 * x ** 2
    for sg in (1, -1):
        a = np.arange(26) * 2 * np.pi / 26; ce, se = np.cos(a), np.sin(a)
        X = sg * (0.0345 + 0.0275 * np.sign(ce) * np.abs(ce) ** 0.72); Z = 1.9765 + 0.0195 * np.sign(se) * np.abs(se) ** 0.72 - 0.004 * (np.abs(X) - 0.034) / 0.027 * (se < 0)
        ring = np.stack([X, yf(X), Z], 1) + dz
        tube(ring, 0.0022, 0.0021, True)
        o = sum(len(q) for q in PL); mid = np.array([sg * 0.0345, yf(0.0345), 1.9765]) + dz
        PL.append(np.vstack([ring, mid])); TL += [(o + i, o + (i + 1) % 26, o + 26) if sg > 0 else (o + (i + 1) % 26, o + i, o + 26) for i in range(26)]
        tube(np.array([[sg * 0.0615, yf(0.0615) + 0.001, 1.979], [sg * 0.0705, -0.142, 1.981], [sg * 0.0765, -0.120, 1.985], [sg * 0.0815, -0.095, 1.990]]) + dz, 0.0016, 0.0050, False)
    tube(np.array([[x, yf(x) - 0.0006, 1.9815 + 0.002 * (1 - (x / 0.0085) ** 2)] for x in (-0.0085, -0.004, 0, 0.004, 0.0085)]) + dz, 0.0020, 0.0024, False)
    H = np.zeros((NBODY, 27)); H[:, BI['head']] = 1
    n = np.array([0, -0.25, 1.0]); n /= np.linalg.norm(n); c = np.array([0, -0.05, 2.002]) + dz
    P, T, UV, W, mo = limb_tube(V, b.F, region_ids(b, [0]), c - n * 0.0065, c + n * 0.0065, 3, 28, 0.0038, H, faces)
    T = T[P[T].mean(1)[:, 1] > -0.108 + dz[1]]
    P1, T1 = np.concatenate(PF), np.array(TF); P2, T2 = np.concatenate(PL), np.array(TL)
    # rigid on the face: every face recipe moves the frame as one piece
    near = (np.abs(V[:, 2] - 1.985 - dz[2]) < 0.035) & (V[:, 1] < -0.12 + dz[1]) & (b.reg[:NBODY] == 0)
    mf = {k: np.repeat(d[near].mean(0)[None], len(P1), 0) for k, d in faces.items()}; ml = {k: np.repeat(d[near].mean(0)[None], len(P2), 0) for k, d in faces.items()}
    h1 = np.eye(27)[np.full(len(P1), BI['head'])]; h2 = np.eye(27)[np.full(len(P2), BI['head'])]
    fr = Part('x', 'E2A_frame', P1, T1, np.zeros((len(P1), 2)), h1, mf); st = Part('x', 'E2A_frame', P, T, UV * 0, W / W.sum(1, keepdims=True), {k: v for k, v in mo.items()})
    g = merge('E2A_Glasses', 'E2A_frame', [fr, st]); g.optional = True
    le = Part('E2A_GlassesLens', 'E2A_lens', P2, T2, np.zeros((len(P2), 2)), h2, ml, optional=True)
    return [g.compact(), le]


def extras(prof, b, ref, t, V, Nb, W, corr, faces):
    J = b.J; out = []
    out.append(headband(b, ref, V, faces)[0])
    out += glasses(b, ref, V, faces)
    for s_ in 'LR':
        w, e = J[f'wrist.{s_}____head'], J[f'lowerarm01.{s_}____head']; d = (e - w) / np.linalg.norm(e - w)
        ids = region_ids(b, [5, 6, 4], s_)
        out.append(limb_part(f'E2A_Wristband_{s_}', 'E2A_accessory', limb_tube(V, b.F, ids, w + d * 0.028, w + d * 0.098, 5, 16, 0.0050, W, {k: v for k, v in corr.items() if k.endswith('.' + s_) and k.split('.')[0] in ('grip', 'open', 'flick', 'fist')}), True))
    fr = lambda a, c: ((V - a) @ (c - a)) / ((c - a) @ (c - a))
    r = b.reg[:NBODY]
    for s_ in 'LR':
        mine = (V[:, 0] > 0) if s_ == 'L' else (V[:, 0] < 0)
        w, e, sh = J[f'wrist.{s_}____head'], J[f'lowerarm01.{s_}____head'], J[f'upperarm01.{s_}____head']
        out.append(skin_layer(f'E2A_ArmSleeve_{s_}', b, V, Nb, W, corr, mine & np.isin(r, [4, 5, 255]) & (V[:, 2] > 0.9) & (fr(w, e) > -0.15) & (fr(e, sh) < 0.70), [fr(w, e) - 0.10, 0.46 - fr(e, sh)], 0.0030))
        k, hp, an = J[f'lowerleg01.{s_}____head'], J[f'upperleg01.{s_}____head'], J[f'foot.{s_}____head']
        leg = mine & np.isin(r, [7, 8, 255]) & (V[:, 2] < 0.9) & (fr(k, an) < 0.45) & (fr(k, hp) < 0.45)
        out.append(skin_layer(f'E2A_KneeSleeve_{s_}', b, V, Nb, W, corr, leg, [0.24 - fr(k, an), 0.24 - fr(k, hp)], 0.0034))
        # padded knee: a cushion of three ribs over the kneecap
        q = V - k; q = q - np.outer(q @ (hp - k), hp - k) / ((hp - k) @ (hp - k)); a_ = np.arctan2(np.abs(q[:, 0]), -q[:, 1]); h_ = (V[:, 2] - k[2] - 0.012) / 0.072
        cush = smo((1 - np.abs(h_) ** 3 - (a_ / 1.05) ** 4) / 0.35) * (0.0105 + 0.0022 * np.cos(h_ * 3 * np.pi))
        out.append(skin_layer(f'E2A_KneePad_{s_}', b, V, Nb, W, corr, leg, [0.21 - fr(k, an), 0.20 - fr(k, hp)], 0.0036, cush))
    for st in STYLES:
        if st != DEFAULT[prof]['hair']:
            p = hair(st, b, ref, t, V, Nb, faces, '0')[0]
            p.name = 'E2A_HairAlt_' + st; p.optional = True; out.append(under_band(p, b, ref, V, faces))
    for p in out:
        p.color = np.ones(len(p.V))
    return out


# ------------------------------------------------------------------------------------------------ glTF materials (default look; materials.json is the full spec)
def gltf_materials(prof):
    from a4look import gltf
    return gltf(DEFAULT[prof])
