"""E2A Padel Studio / clothes: a real T-shirt with sleeves and padel shorts, cut from the body of each player.

The body surface is smoothed (cloth does not follow every muscle), opened at neck, sleeves and hems along clean curves, and given ease.
The result is a closed pattern in the rest pose; cloth.py then lets it hang and move on the animated body.

    make(pid) -> dict(shirt=Garment, shorts=Garment); Garment: V (n,3) rig space, T, W (n,27) start weights, zone distances for the shader
"""
import json
import os
import sys

HERE_ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE_, '..', '..', 'gev2', 'athletes'))
from a4lib import *  # noqa

PUB = os.path.join(ROOT, 'template', 'public', 'padel', 'athletes')
BAND = {'shirt': ('collar', 'sleeve', 'hem'), 'shorts': ('waist', 'leg', '')}


def subdivide(F, V, W):
    """quads -> four quads, new points in the middle"""
    ek = {}
    P, Wn = [v for v in V], [w for w in W]

    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in ek:
            ek[k] = len(P); P.append(0.5 * (V[a] + V[b])); Wn.append(0.5 * (W[a] + W[b]))
        return ek[k]
    out = []
    for f in F:
        c = len(P); P.append(V[f].mean(0)); Wn.append(W[f].mean(0))
        m = [mid(f[k], f[(k + 1) % 4]) for k in range(4)]
        for k in range(4):
            out.append((f[k], m[k], c, m[k - 1]))
    return np.array(out), np.array(P), np.array(Wn)


def clip(T, cols, d):
    """keep what lies on the positive side of the field d; new points exactly on the line d = 0. cols = arrays carried along"""
    keep, ek, add = [], {}, [[] for _ in cols]
    n = len(d)

    def cut(a, b):
        k = (min(a, b), max(a, b))
        if k not in ek:
            u = d[a] / (d[a] - d[b])
            ek[k] = n + len(add[0])
            for j, c in enumerate(cols):
                add[j].append(c[a] * (1 - u) + c[b] * u)
        return ek[k]
    for t in T:
        s = [d[i] > 0 for i in t]
        if all(s):
            keep.append(tuple(t))
        elif any(s):
            p = []
            for k in range(3):
                a, b = t[k], t[(k + 1) % 3]
                if d[a] > 0:
                    p.append(a)
                if (d[a] > 0) != (d[b] > 0):
                    p.append(cut(a, b))
            for k in range(1, len(p) - 1):
                keep.append((p[0], p[k], p[k + 1]))
    cols = [np.concatenate([c, np.array(a).reshape(-1, *c.shape[1:])]) if len(a) else c for c, a in zip(cols, add)]
    T = np.array(keep)
    used = np.unique(T); m = -np.ones(len(cols[0]), int); m[used] = np.arange(len(used))
    return m[T], [c[used] for c in cols]


def tidy(V, T, cols, eps):
    """points closer than eps to a neighbour melt together (slivers along the cuts would shake in the simulation)"""
    e = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
    on = np.zeros(len(V), bool); on[boundary(T)] = True
    L = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1)
    rep = np.arange(len(V))
    for i in np.argsort(L):
        if L[i] > eps:
            break
        a, b = e[i]
        if rep[a] != a or rep[b] != b:
            continue
        if on[b] and not on[a]:
            a, b = b, a
        rep[b] = a
    T = rep[T]
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    used = np.unique(T); m = -np.ones(len(V), int); m[used] = np.arange(len(used))
    return V[used], m[T], [c[used] for c in cols]


def tidy_safe(V, T, cols, eps):
    """tidy, one edge after the other, and only where the surface stays a surface (link condition, no triangle turns over)"""
    tri = {i: list(map(int, t)) for i, t in enumerate(T)}
    at = [set() for _ in V]
    for i, t in tri.items():
        for v in t:
            at[v].add(i)
    on = np.zeros(len(V), bool); on[boundary(T)] = True
    area = lambda t: np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])
    for _ in range(3):
        e = np.array(sorted({(min(a, b), max(a, b)) for t in tri.values() for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}))
        L = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); done = 0
        for i in np.argsort(L):
            if L[i] > eps:
                break
            a, b = map(int, e[i])
            both = at[a] & at[b]
            if not both or (on[a] and on[b] and len(both) != 1):
                continue
            if on[b] and not on[a]:
                a, b = b, a
            na, nb = ({v for k in at[q] for v in tri[k]} for q in (a, b))
            if len((na & nb) - {a, b}) != len(both):
                continue
            move = at[b] - both
            new = {k: [a if v == b else v for v in tri[k]] for k in move}
            if any(area(t) @ area(tri[k]) <= 0.2 * np.linalg.norm(area(t)) * np.linalg.norm(area(tri[k])) for k, t in new.items()):
                continue
            for k in both:
                for v in tri[k]:
                    at[v].discard(k)
                del tri[k]
            for k, t in new.items():
                tri[k] = t; at[a].add(k)
            at[b] = set(); done += 1
        if not done:
            break
    T = np.array(list(tri.values())); used = np.unique(T); m = -np.ones(len(V), int); m[used] = np.arange(len(used))
    return V[used], m[T], [c[used] for c in cols]


def seam_distance(P, T, d, cap=0.06):
    """d (one column per opening) near its opening = true distance from the edge line, so that hems and collar run even"""
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); e, c = np.unique(e, axis=0, return_counts=True); e = e[c == 1]
    d = d.copy(); own = d[e].mean(1).argmin(1)
    for k in range(d.shape[1]):
        q = e[own == k]
        if len(q):
            pts = np.concatenate([P[q[:, 0]] * (1 - u) + P[q[:, 1]] * u for u in np.linspace(0, 1, 9)])
            x = cKDTree(pts).query(P)[0]; w = np.clip((d[:, k] - 0.5 * cap) / (0.5 * cap), 0, 1)
            d[:, k] = x * (1 - w) + d[:, k] * w
    return d


def hang(P, arm, z0, z1, cy=-0.03):
    """below z0 the cloth hangs round the trunk: never inside the convex outline of its slice, and it falls in only slowly from the widest part above.
    Returns the function that puts points there"""
    from scipy.spatial import ConvexHull
    n = 96; th = np.linspace(-np.pi, np.pi, n, endpoint=False); D = np.stack([np.cos(th), np.sin(th)], 1); zs = np.arange(z0, z1 - 0.01, -0.01); R = []
    for z in zs:
        q = P[(np.abs(P[:, 2] - z) < 0.013) & (arm < 0.3)][:, :2] - [0, cy]
        if len(q) < 12:
            R.append(R[-1]); continue
        h = ConvexHull(q).equations; c = D @ h[:, :2].T
        r = np.where(c > 1e-6, -h[:, 2] / np.where(c > 1e-6, c, 1), 9).min(1)
        R.append(np.maximum(r, R[-1] - 0.0035) if R else r)
    R = np.array(R)
    return lambda P: _hang(P, arm, R, z0, len(zs), n, cy)


def _hang(P, arm, R, z0, m, n, cy):
    a = np.arctan2(P[:, 1] - cy, P[:, 0]); f = (a + np.pi) / (2 * np.pi) * n; i = np.floor(f).astype(int); u = f - i
    g = np.clip((z0 - P[:, 2]) / 0.01, 0, m - 1.001); j = g.astype(int); v = g - j
    t = (R[j, i % n] * (1 - u) + R[j, (i + 1) % n] * u) * (1 - v) + (R[j + 1, i % n] * (1 - u) + R[j + 1, (i + 1) % n] * u) * v
    r = np.hypot(P[:, 0], P[:, 1] - cy); k = 1 + np.maximum(0, t / np.maximum(r, 1e-4) - 1) * smo((z0 - P[:, 2]) / 0.06) * (arm < 0.3)
    return np.stack([P[:, 0] * k, cy + (P[:, 1] - cy) * k, P[:, 2]], 1)


def settle(P, T, n=5):
    A = adjacency(T, len(P)); fix = np.ones(len(P)); fix[boundary(T)] = 0
    return smooth(A, P, n, 0.5, fix, mu=-0.52)


def clear(P, V, N, eps):
    """out of the body, softly"""
    d, i = cKDTree(V).query(P, k=4)
    w = 1 / np.maximum(d, 1e-4) ** 2; w /= w.sum(1, keepdims=True)
    q = (V[i] * w[..., None]).sum(1); n = (N[i] * w[..., None]).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    s = ((P - q) * n).sum(1)
    return P + n * np.where((d[:, 0] < 0.06) & (s < eps), eps - s, 0)[:, None]


def biggest(T, cols):
    import scipy.sparse.csgraph as cg
    n = len(cols[0]); e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]])
    c = cg.connected_components(sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)[1]
    k = np.bincount(c[T[:, 0]]).argmax(); T = T[c[T[:, 0]] == k]
    used = np.unique(T); m = -np.ones(n, int); m[used] = np.arange(len(used))
    return m[T], [x[used] for x in cols]


def boundary(T):
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    u, c = np.unique(e, axis=0, return_counts=True)
    return np.unique(u[c == 1])


def load(pid):
    d = np.load(os.path.join(PUB, f'body_{pid}.npz'))
    return d, {k[2:]: d[k] for k in d.files if k.startswith('J_')}


def shirt(pid, sleeve=0.60, hem=0.055, ease=(0.007, 0.026, 0.008, 0.016), loose_sides=False):
    """sleeve = where it ends (shoulder 0 .. elbow 1), hem = m below the hip joint, ease = shoulders, + belly, arm hole, + cuff (m); loose_sides = the belly
    ease also at the sides of the trunk (without it they lie close, as sports shirts do)"""
    d, J = load(pid)
    V, F, W, reg = d['V'], d['F'], d['W'], d['reg']
    hz = J['upperleg01.L____head'][2]
    z_hem = z_cut = hz - hem
    use = (np.isin(reg, [1, 2, 3, 4, 5, 7, 255]) | ((reg == 0) & (V[:, 2] < J['head____head'][2] + 0.03))) & (V[:, 2] > z_hem - 0.10)
    Fk = F[use[F].all(1)]
    used = np.unique(Fk); m = -np.ones(len(V), int); m[used] = np.arange(len(used))
    P, Wp = V[used].copy(), W[used].copy(); Fq = m[Fk]
    # one step finer, then smooth: the cloth spans the hollows of chest and back
    Fq, P, Wp = subdivide(Fq, P, Wp)
    T = tris_of(Fq); A = adjacency(T, len(P))
    fix = np.ones(len(P)); fix[boundary(T)] = 0
    P0 = smooth(A, P, 5, 0.5, fix); P = smooth(A, P, 16, 0.5, fix)
    Wp = smooth(A, Wp, 10, 0.5)
    N = vnormals(P, T)
    P = P + N * smooth(A, np.maximum(0, ((P0 - P) * N).sum(1)), 6, 0.5)[:, None]
    P = smooth(A, P, 4, 0.5, fix); N = vnormals(P, T)
    if loose_sides:                                         # cut above the crotch, where a slice is one ring; the ring is let down to the hem below
        z_cut = max(z_hem, P[(np.abs(P[:, 0]) < 0.004) & (P[:, 2] > hz - 0.20), 2].min() + 0.115)
    # cuts: neck (a tilted plane), two sleeves, hem
    nb, nh = J['neck01____head'] if 'neck01____head' in J else J['head____head'] - [0, 0, 0.12], J['head____head']
    sh = {s: J[f'upperarm01.{s}____head'] for s in 'LR'}; el = {s: J[f'lowerarm01.{s}____head'] for s in 'LR'}
    top = 0.5 * (sh['L'] + sh['R'])
    front, back = top + [0, -0.075, 0.028], top + [0, 0.085, 0.082]
    ax = back - front; nn = np.cross(ax, [1.0, 0, 0]); nn /= np.linalg.norm(nn); nn *= np.sign(nn[2])
    c0 = 0.5 * (front + back)
    # collar line: outside of a cone round the neck
    r = P - c0; h = r @ nn; rad = np.linalg.norm(r - h[:, None] * nn, axis=1)
    a_, b_ = -h, rad - 0.084
    d_col = np.where(np.abs(P[:, 0]) < 0.19, 0.5 * (a_ + b_ + np.sqrt((a_ - b_) ** 2 + 0.030 ** 2)) - 0.004, 0.3)      # smooth union: below the plane or away from the neck
    u = {s: ((P - sh[s]) @ (el[s] - sh[s])) / ((el[s] - sh[s]) @ (el[s] - sh[s])) for s in 'LR'}
    Lu = np.linalg.norm(el['L'] - sh['L'])
    side = np.where(P[:, 0] > 0, 'L', 'R')
    us = np.where(P[:, 0] > 0, u['L'], u['R'])
    off = np.where(P[:, 0] > 0, *[np.linalg.norm(np.cross(P - sh[s], (el[s] - sh[s]) / Lu), axis=1) for s in 'LR'])
    armw = Wp[:, [BI[f'{b}.{s}'] for b in ('upperarm', 'forearm') for s in 'LR']].sum(1)
    d_slv = np.where(((off < 0.10) & (armw > 0.35)) | (armw > 0.93), (sleeve - us) * Lu, 0.4)
    d_hem = P[:, 2] - z_cut - 0.012 * np.cos(np.arctan2(P[:, 0], -P[:, 1])) ** 2 * np.where(P[:, 1] < 0, 1, -0.4)
    f = np.minimum(np.minimum(d_col, d_slv), d_hem)
    T, C = biggest(*clip(T, [P, Wp, N, d_col, d_slv, d_hem], f))
    P, Wp, N, d_col, d_slv, d_hem = C
    # ease: close on the shoulders, loose round the belly and in the sleeves
    x = np.abs(P[:, 0]); zz = P[:, 2]; ztop = top[2]
    low = smo((ztop - 0.10 - zz) / 0.30)
    e = ease[0] + ease[1] * low
    arm = smo((us_ := np.where(P[:, 0] > 0, ((P - sh['L']) @ (el['L'] - sh['L'])), ((P - sh['R']) @ (el['R'] - sh['R']))) / Lu) / 0.10) * (x > 0.13)
    if loose_sides:
        arm = arm * smo((Wp[:, [BI[f'{q}.{s}'] for q in ('upperarm', 'forearm') for s in 'LR']].sum(1) - 0.25) / 0.45)
    under = smo((-N[:, 2] - 0.1) / 0.6)
    e = e * (1 - arm) + arm * (ease[2] + ease[3] * smo(us_ / (sleeve * Lu)) + 0.012 * under)
    e = np.where(d_col < 0.03, 0.004, e)
    A = adjacency(T, len(P)); e = smooth(A, e, 6, 0.5)
    P = P + N * e[:, None]
    if loose_sides:
        aw = Wp[:, [BI[f'{q}.{s}'] for q in ('upperarm', 'forearm') for s in 'LR']].sum(1); zw = z_cut + 0.26; k = (zw - z_hem) / (zw - z_cut)
        rim = np.zeros(len(P), bool); rim[boundary(T)] = True; rim &= d_hem < 0.02
        e = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
        e = np.concatenate([e, e[:, ::-1]]); e = e[~rim[e[:, 0]] | rim[e[:, 1]]]; deg = np.bincount(e[:, 0], minlength=len(P))
        g = np.where(aw < 0.3, smo((z_cut + 0.20 - P[:, 2]) / 0.12), 0)[:, None]
        fall = hang(P, aw, z_cut + 0.36, P[:, 2].min())
        for _ in range(90):                                 # the cleft of the body is gone from the cloth: points spread evenly, on the surface and along the hem
            P = fall(P)
            for x in (P, Wp):
                x += 0.5 * g * (np.stack([np.bincount(e[:, 0], x[e[:, 1], c], len(P)) for c in range(x.shape[1])], 1) / np.maximum(deg, 1)[:, None] - x) * (deg > 0)[:, None]
        P = fall(P); low = (P[:, 2] < zw) & (aw < 0.3)
        P[low, 2] = zw - (zw - P[low, 2]) * k; d_hem = np.where(d_hem < 0.1, d_hem * k, d_hem)
        P, T, (Wp, d_col, d_slv, d_hem) = tidy_safe(P, T, [Wp, d_col, d_slv, d_hem], 0.0080)
        P = clear(settle(P, T), V, d['N'], 0.0045)
        d_col, d_slv, d_hem = seam_distance(P, T, np.stack([d_col, d_slv, d_hem], 1)).T
    else:
        P, T, (Wp, d_col, d_slv, d_hem) = tidy(P, T, [Wp, d_col, d_slv, d_hem], 0.0085)
        P = clear(settle(P, T), V, d['N'], 0.0045)
    return dict(V=P, T=T, W=Wp / Wp.sum(1, keepdims=True), d=np.stack([d_col, d_slv, d_hem], 1), chest=[float(top[0]), float(top[1]), float(top[2])], z_hem=float(z_hem))


def shorts(pid, leg_end=0.40, ease=0.024, safe=False):
    """leg_end = hem between knee (0) and hip joint (1), ease = air round the leg at the hem (m)"""
    d, J = load(pid)
    V, F, W, reg = d['V'], d['F'], d['W'], d['reg']
    hz = J['upperleg01.L____head'][2]; kz = J['lowerleg01.L____head'][2]
    z_top, z_hem = hz + 0.105, kz + leg_end * (hz - kz)
    use = np.isin(reg, [2, 3, 7, 8, 255]) & (V[:, 2] > z_hem - 0.10) & (V[:, 2] < z_top + 0.10)
    Fk = F[use[F].all(1)]
    used = np.unique(Fk); m = -np.ones(len(V), int); m[used] = np.arange(len(used))
    P, Wp = V[used].copy(), W[used].copy(); Fq = m[Fk]
    Fq, P, Wp = subdivide(Fq, P, Wp)
    T = tris_of(Fq); A = adjacency(T, len(P)); fix = np.ones(len(P)); fix[boundary(T)] = 0
    P0 = P.copy(); P = smooth(A, P, 16, 0.5, fix); Wp = smooth(A, Wp, 10, 0.5); N = vnormals(P, T)
    P = P + N * np.maximum(0, ((P0 - P) * N).sum(1))[:, None]; P = smooth(A, P, 3, 0.5, fix); N = vnormals(P, T)
    d_w = z_top + 0.010 * np.where(P[:, 1] > 0, 1, -0.6) - P[:, 2]
    d_l = P[:, 2] - z_hem - 0.18 * (np.abs(P[:, 0]) - 0.11)                     # the leg rises a little towards the outside
    T, C = clip(T, [P, Wp, N, d_w, d_l], np.minimum(d_w, d_l)); P, Wp, N, d_w, d_l = C
    leg = smo((hz - 0.02 - P[:, 2]) / 0.22)
    inner = smo((0.055 - np.abs(P[:, 0])) / 0.05)                               # nothing grows into the other leg
    e = 0.004 + 0.008 * smo((z_top - 0.02 - P[:, 2]) / 0.08) + ease * leg * (1 - 0.8 * inner)
    A = adjacency(T, len(P)); e = smooth(A, e, 6, 0.5)
    P = P + N * e[:, None]
    P, T, (Wp, d_w, d_l) = (tidy_safe if safe else tidy)(P, T, [Wp, d_w, d_l], 0.0085)
    P = clear(settle(P, T, 2), V, d['N'], 0.004)
    # the crotch hangs lower than the body
    k = np.exp(-(P[:, 0] / 0.05) ** 2) * smo((hz - 0.04 - P[:, 2]) / 0.06)
    P[:, 2] -= 0.014 * k
    return dict(V=P, T=T, W=Wp / Wp.sum(1, keepdims=True), d=np.stack([d_w, d_l, d_l * 0 + 1], 1), z_top=float(z_top), z_hem=float(z_hem))


def make(pid):
    return {'shirt': shirt(pid), 'shorts': shorts(pid)}


if __name__ == '__main__':
    for pid in sys.argv[1:] or ['S1', 'S2', 'R1', 'R2']:
        g = make(pid)
        for k, q in g.items():
            e = np.concatenate([q['T'][:, [0, 1]], q['T'][:, [1, 2]]]); L = np.linalg.norm(q['V'][e[:, 0]] - q['V'][e[:, 1]], axis=1)
            nb = boundary(q['T'])
            print(pid, k, len(q['V']), 'verts', len(q['T']), 'tris, edge mm p1/50/99', np.round(np.percentile(L, [1, 50, 99]) * 1000, 1), 'rim', len(nb))
        np.savez_compressed(os.path.join(PUB, f'garment_{pid}.npz'), **{f'{k}_{a}': v for k, q in g.items() for a, v in q.items()})
