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


def shirt(pid):
    d, J = load(pid)
    V, F, W, reg = d['V'], d['F'], d['W'], d['reg']
    hz = J['upperleg01.L____head'][2]
    z_hem = hz - 0.055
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
    d_slv = np.where(((off < 0.10) & (armw > 0.35)) | (armw > 0.93), (0.60 - us) * Lu, 0.4)
    d_hem = P[:, 2] - z_hem - 0.012 * np.cos(np.arctan2(P[:, 0], -P[:, 1])) ** 2 * np.where(P[:, 1] < 0, 1, -0.4)
    f = np.minimum(np.minimum(d_col, d_slv), d_hem)
    T, C = biggest(*clip(T, [P, Wp, N, d_col, d_slv, d_hem], f))
    P, Wp, N, d_col, d_slv, d_hem = C
    # ease: close on the shoulders, loose round the belly and in the sleeves
    x = np.abs(P[:, 0]); zz = P[:, 2]; ztop = top[2]
    low = smo((ztop - 0.10 - zz) / 0.30)
    e = 0.007 + 0.026 * low
    arm = smo((us_ := np.where(P[:, 0] > 0, ((P - sh['L']) @ (el['L'] - sh['L'])), ((P - sh['R']) @ (el['R'] - sh['R']))) / Lu) / 0.10) * (x > 0.13)
    under = smo((-N[:, 2] - 0.1) / 0.6)
    e = e * (1 - arm) + arm * (0.008 + 0.016 * smo(us_ / (0.6 * Lu)) + 0.012 * under)
    e = np.where(d_col < 0.03, 0.004, e)
    A = adjacency(T, len(P)); e = smooth(A, e, 6, 0.5)
    P = P + N * e[:, None]
    P, T, (Wp, d_col, d_slv, d_hem) = tidy(P, T, [Wp, d_col, d_slv, d_hem], 0.0085)
    P = clear(settle(P, T), V, d['N'], 0.0045)
    return dict(V=P, T=T, W=Wp / Wp.sum(1, keepdims=True), d=np.stack([d_col, d_slv, d_hem], 1), chest=[float(top[0]), float(top[1]), float(top[2])], z_hem=float(z_hem))


def shorts(pid):
    d, J = load(pid)
    V, F, W, reg = d['V'], d['F'], d['W'], d['reg']
    hz = J['upperleg01.L____head'][2]; kz = J['lowerleg01.L____head'][2]
    z_top, z_hem = hz + 0.105, kz + 0.40 * (hz - kz)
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
    e = 0.004 + 0.008 * smo((z_top - 0.02 - P[:, 2]) / 0.08) + 0.024 * leg * (1 - 0.8 * inner)
    A = adjacency(T, len(P)); e = smooth(A, e, 6, 0.5)
    P = P + N * e[:, None]
    P, T, (Wp, d_w, d_l) = tidy(P, T, [Wp, d_w, d_l], 0.0085)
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
