"""E2A Padel Studio / grip system: how a hand holds a padel racket, a ball or the throat of the racket.

The grip is solved, not drawn. The handle is a cylinder that crosses the palm from the heel of the hand to the first joint of the index
(continental grip); every finger closes joint by joint until its skin lies on the handle, the thumb goes round the other side. The same
numbers give the ONE constant transform between the bone `hand.R` and the racket (paddle_frame): the body solver, the renderer and the
quality control all read it from the rig file, so the racket can neither float nor slide in the hand.

    shapes(b, V, fingers, sc) -> relaxed rest hand + morph deltas {name: (NBODY, 3)}, paddle frame, ball point, throat point
Rig space: play metres of the 2.10 m rig (real metres / sc).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'gev2', 'athletes'))
from a4lib import *  # noqa
import a4hands as AH
from a4hands import HandRig, POSES, rod, unit
from scipy.optimize import minimize

R_HANDLE = 0.0168          # m, handle with overgrip (about 10.5 cm round)
R_BALL = 0.0325
PHI = 36.0                 # deg, how much the handle leans from the line of the knuckles towards the fingers
ROLL = 32.0                # deg, continental: the palm lies between "behind" and "on top of" the handle
BUTT = -0.069              # racket frame: y of the end of the handle (y = 0 is the grip centre, the face centre is at 0.215)
MORPHS = ('pala.R', 'bola.L', 'cuello.L', 'libre.L', 'puno.L', 'libre.R', 'puno.R')

LIBRE = dict(abd={2: -1.0, 3: 0.0, 4: -1.5, 5: -3.0}, flex={2: (4, 12, 7), 3: (9, 17, 9), 4: (13, 21, 11), 5: (15, 24, 13)}, cmc=(8, -4, 2), tflex=(2, 8), wrist=0)
CUELLO = dict(abd={2: -2.0, 3: -1.0, 4: -4.0, 5: -7.0}, flex={2: (34, 26, 14), 3: (40, 30, 16), 4: (44, 34, 18), 5: (46, 36, 20)}, cmc=(26, 6, 14), tflex=(8, 18), wrist=0)
PUNO = dict(abd={2: -6.0, 3: -1.0, 4: -7.0, 5: -12.0}, flex={2: (46, 58, 34), 3: (50, 64, 36), 4: (54, 66, 36), 5: (56, 66, 36)}, cmc=(36, -20, 14), tflex=(20, 34), wrist=0)


class Handle:
    """the handle in the space of the rest hand: a point C on its axis (racket y = 0), axis A (handle -> head), face normal N"""

    def __init__(self, H, sc, r=R_HANDLE, gap=0.0006):
        self.r = r / sc
        K2, K5, W = H.P[2][0], H.P[5][0], H.wrist
        pal = lambda p: np.array([(p - W) @ H.side, (p - W) @ H.fwd])
        k2, k5 = pal(K2), pal(K5)
        a = math.radians(PHI)
        self.A = unit(H.side * math.cos(a) + H.fwd * math.sin(a))
        # the axis passes under the root of the index (just in front of the knuckle)
        p = K2 + unit(H.P[2][1] - K2) * 0.16 * np.linalg.norm(H.P[2][1] - K2)
        self.n = H.pn - self.A * (H.pn @ self.A)
        self.n = unit(self.n)
        self.p0 = p
        b = math.radians(ROLL)
        self.N = unit(math.cos(b) * self.n + math.sin(b) * np.cross(self.A, self.n))
        self.C = None

    def seat(self, V, ids, soft):
        """push the handle from outside onto the palm: the axis ends r above the skin (soft = how deep the pads give way)"""
        Q = V[ids]
        t = (Q - self.p0) @ self.A
        q = Q - self.p0 - t[:, None] * self.A
        x, h = q @ np.cross(self.n, self.A), q @ self.n
        near = np.abs(x) < self.r * 0.98
        top = h[near] + np.sqrt(self.r ** 2 - x[near] ** 2)              # height of an axis that just touches this vertex
        self.p0 = self.p0 + self.n * (np.sort(top)[-12:].mean() - soft)
        return self

    def dist(self, P):
        t = (P - self.p0) @ self.A
        return np.linalg.norm(P - self.p0 - t[..., None] * self.A, axis=-1) - self.r


def _links(H, V, pose, rows):
    M = H.chains(pose)
    out = []
    for ii in rows:
        X = np.einsum('nk,kij->nij', H.W[ii], M)
        out.append(np.einsum('nij,nj->ni', X[:, :3, :3], V[H.ids[ii]]) + X[:, :3, 3])
    return out


def _wrap(H, V, f, dist, prior, others=None, w_prior=0.0018, abd0=0.0, soft=0.0007, last=1.0):
    """one finger round a shape: spread and three joints so that every bone lies on it, close to a natural curl (prior)"""
    base = 1 + 3 * (f - 1)
    rows = [np.where(H.W[:, base + j] > 0.55)[0] for j in range(3)]
    tree = cKDTree(others) if others is not None else None

    def loss(x):
        p = dict(abd={**{k: 0.0 for k in range(2, 6)}, f: x[0]}, flex={**{k: (0, 0, 0) for k in range(2, 6)}, f: tuple(x[1:])}, cmc=(0, 0, 0), tflex=(0, 0), wrist=0)
        L = _links(H, V, p, rows)
        e = 0
        for j, w in ((0, 0.5), (1, 1.0), (2, last)):
            d = np.sort(dist(L[j]))[:4].mean() * 1000
            e += w * (d + soft * 1000) ** 2 * (5 if d < -soft * 1000 else 1)
        if tree is not None:
            c = tree.query(np.concatenate(L[1:]))[0].min() * 1000             # the roots share the web of the hand: only the free bones may not touch
            e += 3 * min(0, c - 1.5) ** 2
        e += w_prior * ((np.array(x[1:]) - prior) ** 2).sum() + 0.06 * (x[0] - abd0) ** 2
        e += (np.maximum(0, -np.array(x[1:])) ** 2).sum() * 0.5
        return e
    x0 = np.array([abd0, *prior], float)
    best = None
    grid = [(loss((abd0 + a, p, m, e)), (abd0 + a, p, m, e)) for a in (-10, 0, 10) for p in range(-5, 86, 13) for m in range(5, 106, 14) for e in (8, 35, 62)]
    grid.sort(key=lambda g: g[0])
    for q0 in [np.array(g[1], float) for g in grid[:3]] + [x0]:
        r = minimize(loss, q0, method='Nelder-Mead', options=dict(maxiter=500, xatol=0.1, fatol=0.005, initial_simplex=np.array([q0] + [q0 + 12 * np.eye(4)[i] for i in range(4)])))
        if best is None or r.fun < best.fun:
            best = r
    x = best.x
    p = dict(abd={**{k: 0.0 for k in range(2, 6)}, f: x[0]}, flex={**{k: (0, 0, 0) for k in range(2, 6)}, f: tuple(x[1:])}, cmc=(0, 0, 0), tflex=(0, 0), wrist=0)
    return float(x[0]), tuple(float(v) for v in x[1:]), np.concatenate(_links(H, V, p, rows)[1:]), float(best.fun)


def hold_handle(H, V, sc, log=None):
    """pose of the right hand round the handle, and the handle"""
    near = np.linalg.norm(V[H.ids] - H.P[2][0], axis=1) < 0.034                  # the root of the index carries the handle too
    palm = H.ids[((H.W[:, 0] > 0.75) & (((V[H.ids] - H.wrist) @ H.fwd) > 0.02)) | ((H.W[:, 0] + H.W[:, 4] > 0.8) & near)]
    hd = Handle(H, sc).seat(V, palm, 0.0045)
    pose = dict(abd={}, flex={}, cmc=(0, 0, 0), tflex=(0, 0), wrist=0)
    prev, fit = None, []
    for f, pr, ab in ((3, (52, 78, 44), 0.0), (2, (40, 62, 34), 7.0), (4, (60, 80, 46), -3.0), (5, (64, 76, 46), -8.0)):
        pose['abd'][f], pose['flex'][f], pts, e = _wrap(H, V, f, hd.dist, np.array(pr, float), prev, abd0=ab)
        prev = pts if prev is None else np.concatenate([prev, pts])
        fit.append(round(e, 2))
    # thumb: three turns of its root and two joints; skin on the handle, tip towards the middle finger, never through a finger
    M0 = H.chains(pose)
    P0 = H.apply(V, M0)
    F = P0[H.ids[H.W[:, 4:16].sum(1) > 0.6]]
    tree = cKDTree(F)
    links = [H.ids[H.W[:, 1 + j] > 0.55] for j in range(3)]
    rows = [np.where(H.W[:, 1 + j] > 0.55)[0] for j in range(3)]
    pad_goal = P0[H.ids[H.W[:, 1 + 3 * 2 + 1] > 0.6]].mean(0)                   # first joint of the middle finger, seen over the handle

    def thumb(x):
        p = dict(pose, cmc=tuple(x[:3]), tflex=(x[3], x[4]))
        M = H.chains(p)
        out = []
        for ii in rows:
            X = np.einsum('nk,kij->nij', H.W[ii], M)
            out.append(np.einsum('nij,nj->ni', X[:, :3, :3], V[H.ids[ii]]) + X[:, :3, 3])
        return out

    def loss(x):
        L = thumb(x)
        e = 0
        for j, w in ((1, 1.0), (2, 1.6)):
            d = np.sort(hd.dist(L[j]))[:4].mean() * 1000
            e += w * (d + 0.6) ** 2 * (4 if d < -0.6 else 1)
        d0 = np.sort(hd.dist(L[0]))[:4].mean() * 1000
        e += 4 * min(0, d0 + 2.5) ** 2
        c = tree.query(np.concatenate(L[1:]))[0].min() * 1000
        e += 6 * min(0, c - 1.2) ** 2
        tip = L[2].mean(0)
        t = (tip - hd.p0) @ hd.A
        tm = (pad_goal - hd.p0) @ hd.A
        e += (((t - tm) * 1000 - 14) / 6) ** 2                                  # beside the middle finger, on the side of the head
        up = tip - hd.p0 - t * hd.A
        e += 5 * (1 - unit(up) @ unit(hd.n * 0.85 + np.cross(hd.n, hd.A) * -0.5 * np.sign(np.cross(hd.n, hd.A) @ H.fwd))) ** 2
        e += 0.0022 * (x[0] ** 2 + x[1] ** 2 + x[2] ** 2) + 0.004 * ((x[3] - 18) ** 2 + (x[4] - 26) ** 2)
        e += 0.5 * (max(0, -x[3] - 5) + max(0, x[3] - 55) + max(0, -x[4] - 5) + max(0, x[4] - 65)) ** 2
        return e
    best = None
    for x0 in ((20, -10, 10, 15, 25), (45, -20, 10, 15, 25), (60, 0, 20, 10, 20), (30, 25, 30, 15, 30), (-20, 10, 20, 15, 25), (50, -45, 0, 20, 30)):
        r = minimize(loss, x0, method='Nelder-Mead', options=dict(maxiter=900, xatol=0.1, fatol=0.01, initial_simplex=np.array([x0] + [np.array(x0, float) + 16 * np.eye(5)[k] for k in range(5)])))
        if best is None or r.fun < best.fun:
            best = r
    pose['cmc'], pose['tflex'] = tuple(best.x[:3]), tuple(best.x[3:])
    if log:
        log('pala', H.s, 'flex', {k: [round(float(x)) for x in v] for k, v in pose['flex'].items()}, 'thumb', np.round(best.x).tolist(), 'loss %.2f' % best.fun, 'fingers', fit, 'abd', {k: round(v) for k, v in pose['abd'].items()})
    return pose, hd


def off(V, ids, hd, eps=0.0003):
    """pads give way: what is still inside the handle ends on its surface"""
    V = V.copy(); P = V[ids]
    t = (P - hd.p0) @ hd.A; c = hd.p0 + t[:, None] * hd.A; d = P - c; L = np.linalg.norm(d, axis=1)
    m = L < hd.r + eps
    P[m] = c[m] + d[m] / np.maximum(L[m], 1e-6)[:, None] * (hd.r + eps)
    V[ids] = P
    return V, float(np.maximum(0, hd.r - L).max())


def hold_ball(H, V, sc, log=None):
    """three fingers and the thumb round a padel ball, ready to let it drop"""
    r = R_BALL / sc
    c = H.wrist + H.fwd * (np.linalg.norm(H.P[3][0] - H.wrist) * 1.10) + H.side * 0.006
    palm = H.ids[(H.W[:, 0] > 0.5) | (H.W[:, [4, 7, 10]].sum(1) > 0.5)]
    q = V[palm] - c
    lat = np.linalg.norm(q - (q @ H.pn)[:, None] * H.pn, axis=1)
    m = lat < r
    c = c + H.pn * ((q[m] @ H.pn + np.sqrt(r ** 2 - lat[m] ** 2)).max() + 0.001)
    dist = lambda P: np.linalg.norm(P - c, axis=-1) - r
    pose = dict(abd={2: 4.0, 3: 0.0, 4: 2.0, 5: 5.0}, flex={}, cmc=(0, 0, 0), tflex=(0, 0), wrist=0)
    prev = None
    for f, pr, ab in ((3, (30, 38, 24), 0.0), (2, (22, 34, 22), 3.0), (4, (40, 46, 28), -1.0), (5, (50, 52, 30), 0.0)):
        pose['abd'][f], pose['flex'][f], pts, e = _wrap(H, V, f, dist, np.array(pr, float), prev, abd0=ab, soft=-0.0002, w_prior=0.012)
        prev = pts if prev is None else np.concatenate([prev, pts])
    rows = [np.where(H.W[:, 1 + j] > 0.55)[0] for j in range(3)]

    def loss(x):
        M = H.chains(dict(pose, cmc=tuple(x[:3]), tflex=(x[3], x[4])))
        e = 0
        for j, w in ((1, 0.6), (2, 1.6)):
            X = np.einsum('nk,kij->nij', H.W[rows[j]], M)
            P = np.einsum('nij,nj->ni', X[:, :3, :3], V[H.ids[rows[j]]]) + X[:, :3, 3]
            d = np.sort(dist(P))[:4].mean() * 1000
            e += w * (d - 0.2) ** 2 * (4 if d < 0 else 1)
        return e + 0.003 * (x[:3] ** 2).sum() + 0.004 * ((x[3] - 8) ** 2 + (x[4] - 14) ** 2)
    x0 = np.array([20, 0, 10, 8, 14.0])
    b = minimize(loss, x0, method='Nelder-Mead', options=dict(maxiter=700, initial_simplex=np.array([x0] + [x0 + 16 * np.eye(5)[k] for k in range(5)])))
    pose['cmc'], pose['tflex'] = tuple(b.x[:3]), tuple(b.x[3:])
    if log:
        log('bola', H.s, {k: [round(float(x)) for x in v] for k, v in pose['flex'].items()}, np.round(b.x).tolist(), 'loss %.2f' % b.fun)
    return pose, c


def shapes(b, V, fingers, sc, log=None):
    """V = (NBODY, 3) MakeHuman rest. Returns rest with relaxed hands, morph deltas, and the constants of the grip"""
    H = {s: HandRig(b, s, fingers) for s in 'LR'}
    rest = V
    for s in 'LR':
        rest = H[s].apply(rest, H[s].chains(POSES['relaxed']))
    out, info = {}, {}
    pose, hd = hold_handle(H['R'], V, sc, log)
    P = H['R'].apply(V, H['R'].chains(pose))
    P, deep = off(P, H['R'].ids, hd)
    # grip centre (racket y = 0): the middle of what the hand covers
    cov = H['R'].ids[(H['R'].W[:, 4:16].sum(1) > 0.6) & (hd.dist(P[H['R'].ids]) < 0.004)]
    t = (P[cov] - hd.p0) @ hd.A
    lo, hi = np.percentile(t, 1), np.percentile(t, 99)
    # 14 mm of the handle stay visible under the little finger
    C = hd.p0 + hd.A * (lo - 0.012 / sc - BUTT / sc)
    info['paddle'] = {'bone': 'hand.R', 'C': C, 'A': hd.A, 'N': hd.N, 'r': R_HANDLE, 'covered': [float(lo * sc), float(hi * sc)]}
    out['pala.R'] = P
    pb, c = hold_ball(H['L'], V, sc, log)
    out['bola.L'] = H['L'].apply(V, H['L'].chains(pb)); info['ball'] = {'bone': 'hand.L', 'C': c}
    for nm, po in (('cuello', CUELLO), ('libre', LIBRE), ('puno', PUNO)):
        for s in 'LR':
            if f'{nm}.{s}' in MORPHS:
                out[f'{nm}.{s}'] = H[s].apply(V, H[s].chains(po))
    # the throat lies between thumb and fingers of the left hand
    hl = H['L']; Pc = out['cuello.L']
    ti = [Pc[hl.ids[hl.W[:, k] > 0.7]].mean(0) for k in (3, 6, 9)]
    info['throat'] = {'bone': 'hand.L', 'C': 0.5 * ti[0] + 0.25 * (ti[1] + ti[2])}
    # the relaxed left hand rests on the face of the racket with the pads of index, middle and ring finger
    Pl, pn = out['libre.L'], unit(np.array(fingers['L']['palmN'], float))
    pads = []
    for k in (6, 9, 12):
        q = Pl[hl.ids[hl.W[:, k] > 0.7]]
        h = q @ pn
        pads.append(q[h > h.max() - 0.0025].mean(0))
    info['pads'] = {'bone': 'hand.L', 'C': np.mean(pads, 0)}
    if log:
        log('handle: deepest skin before the pads give way %.1f mm, covered %.0f mm' % (deep * 1000 * sc, (hi - lo) * sc * 1000))
    D = {}
    for k, P in out.items():
        d = P - rest; m = np.zeros(len(V), bool); m[H[k[-1]].ids] = True; d[~m] = 0
        D[k] = d
    return rest, D, info
