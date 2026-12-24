#!/usr/bin/env python3
"""Last look at a finished animation: hands and forearms stay outside of the clothes of their own body.

    python3 tools/gev2/motion/clearance.py in.anim.json out.anim.json [--report r.json]        (the same file twice = in place)
    python3 tools/gev2/motion/clearance.py --check a.anim.json b.anim.json ...                  measure only

The surface is the real one: jersey, shorts and elastic of the A4 athletes (LOD0) with their correctives and the sway of the hem, against the skin of
the hand (shape weights included) and of the forearm, posed as `Athlete.tsx` does it (`reach` included). Where the skin comes closer than AIR to the
cloth, or is inside of it, the whole arm turns a few degrees about the shoulder: upper arm, elbow and hand move together, the wrist keeps its angle.
The turn grows and fades over about a quarter of a second and is exactly zero where there is no conflict: those frames stay bit for bit.
A hand on the ball never moves: there the ELBOW swings about the line from the shoulder to the wrist until the forearm and the upper arm are out of the clothes; palm, fingers and ball stay.
Untouched: a hand that is put on the own body on purpose (line-up: hands on the hips, arms folded, in front, behind), pelvis, trunk,
legs, ball. An arm never goes out of the cloth into another player: what would touch him is taken back. The crossed arms of a screener stay crossed:
both go together, 8 degrees at most, and the fists may press the cloth.
"""
import argparse
import json
import os
import struct
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..')), os.path.abspath(os.path.join(HERE, '..', 'ball')), os.path.abspath(os.path.join(HERE, '..', '..'))]
from anim import ROOT, Anim, Rig, qconj, qmul, qrot  # noqa: E402
from mx import between, expmap, gauss, matrices, rotvec, smooth01, unit  # noqa: E402

DIR = os.path.join(ROOT, 'template', 'public', 'gev2', 'athletes')
PROFILES = ('base', 'escolta', 'alero', 'ala-pivot', 'pivot')
AIR = 0.014                 # m between skin and cloth after the repair
FLOOR = 0.004               # closer than this = conflict: a hand that lies beside the shorts with more air is left alone
DEEP = 0.12                 # m: a point further than this from the cloth has nothing to do with it
WIDTH, SIGMA = 9, 5.0       # frames: a turn is held this long to both sides, then smoothed
HELDFLOOR, HELDAIR = -0.006, 0.0        # the arm that holds the ball may press the jersey, no more
ROUNDS = 7
MAXTURN = np.radians(24)
FOLD = (0.10, 0.18)         # m between the wrists: closer = arms crossed in front of the body (a screener), further apart = two single hands
FOLDTURN, FOLDAIR = np.radians(8), -0.012        # crossed arms stay crossed: a small turn only, the fists press the cloth
HOLD = 0.133                # palm to ball centre (hands.ts)
SWING = np.radians(np.arange(6, 43, 6))                # an arm that holds the ball: the elbow goes this far to one side or the other, never further
ARMBONES = ('upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb')
CHAIN = ('hips', 'spine', 'chest', 'clavicle', 'upperarm', 'forearm', 'hand')
TYPES = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
SIZE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
GARMENTS = ('E2A_Jersey', 'E2A_Shorts', 'E2A_Waistband')


def play_axes(v):
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


class Suit:
    """one A4 body: vertices of the garments and of the arms with weights, morphs and hem data (rest pose, play axes)"""
    cache = {}

    def __init__(self, profile, folder=DIR):
        with open(os.path.join(folder, f'a4_{profile}.glb'), 'rb') as f:
            b = f.read()
        n = struct.unpack('<I', b[12:16])[0]
        j, raw = json.loads(b[20:20 + n]), b[28 + n:]
        self.rig = Rig.get(os.path.join(folder, f'a4-{profile}.rig.json'))

        def view(k, off, t, w, count):
            v = j['bufferViews'][k]
            return np.ndarray((count, w), t, raw, v.get('byteOffset', 0) + off, (v.get('byteStride') or t.itemsize * w, t.itemsize))

        def acc(i):
            a = j['accessors'][i]
            t, w = np.dtype(TYPES[a['componentType']]), SIZE[a['type']]
            x = view(a['bufferView'], a.get('byteOffset', 0), t, w, a['count']).astype(float) if 'bufferView' in a else np.zeros((a['count'], w))
            if 'sparse' in a:
                s = a['sparse']
                k = view(s['indices']['bufferView'], s['indices'].get('byteOffset', 0), np.dtype(TYPES[s['indices']['componentType']]), 1, s['count'])[:, 0].astype(int)
                x[k] = view(s['values']['bufferView'], s['values'].get('byteOffset', 0), t, w, s['count'])
            return x / (np.iinfo(t).max if a.get('normalized') else 1)
        names = [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
        order = np.array([self.rig.index[x] for x in names])

        def part(m):
            p = m['primitives'][0]
            A = p['attributes']
            v, nn, w = play_axes(acc(A['POSITION'])), play_axes(acc(A['NORMAL'])), acc(A['WEIGHTS_0'])
            nn = unit(nn)
            mo = {k: play_axes(acc(t['POSITION'])) for k, t in zip((m.get('extras') or {}).get('targetNames', []), p.get('targets', []))}
            return dict(v=v, n=nn, j=order[acc(A['JOINTS_0']).astype(int)], w=w / np.maximum(w.sum(1, keepdims=True), 1e-9), mo={k: x for k, x in mo.items() if np.abs(x).max() > 1e-5},
                        hem=acc(A['_E2A_HEM'])[:, 0] if '_E2A_HEM' in A else None, ease=acc(A['_E2A_EASE'])[:, 0] if '_E2A_EASE' in A else None, name=m['name'])
        M = {m['name']: m for m in j['meshes']}
        self.cloth = []
        for g in GARMENTS:
            p = part(M[g])
            _, k = np.unique(np.round(p['v'], 5), axis=0, return_index=True)               # seams of the pattern: one point is enough
            if g == 'E2A_Jersey':
                k = k[p['v'][k, 2] < 1.50]                                                   # above that the upper arm lies on the jersey, as it should
            self.cloth.append(cut(p, np.sort(k)))
        body = part(M['E2A_Body'])
        self.arm, self.few, self.low = {}, {}, {}
        for s in 'LR':
            h, f, u = (self.rig.index[f'{x}.{s}'] for x in ('hand', 'forearm', 'upperarm'))
            at = lambda k: (body['w'] * (body['j'] == k)).sum(1)                                # noqa: E731,B023
            e, w = self.rig.head[f], self.rig.head[h]
            along = (body['v'] - e) @ (w - e) / ((w - e) @ (w - e))
            hand, fore = at(h) > 0.5, (at(f) + at(h) > 0.75) & (along > 0.25)
            k = np.where(hand | fore)[0]
            _, x = np.unique(np.round(body['v'][k], 5), axis=0, return_index=True)
            self.arm[s] = cut(body, np.sort(k[x]))
            self.arm[s]['hand'] = hand[np.sort(k[x])]
            self.few[s] = cut(self.arm[s], spread(self.arm[s]['v'], 96))
            up = (body['v'] - self.rig.head[u]) @ (e - self.rig.head[u]) / ((e - self.rig.head[u]) @ (e - self.rig.head[u]))
            k = np.where((at(u) + at(f) > 0.75) & (at(h) < 0.25) & (up > 0.62))[0]
            low = cut(body, k)
            self.low[s] = cut(low, spread(low['v'], 80))

    @classmethod
    def of(cls, pid, folder=DIR):
        k = PROFILES[max(0, min(4, int(''.join(c for c in pid if c.isdigit()) or 1) - 1))]
        if (k, folder) not in cls.cache:
            cls.cache[k, folder] = cls(k, folder)
        return cls.cache[k, folder]


def cut(p, k):
    return {a: ({m: x[k] for m, x in v.items()} if a == 'mo' else v if v is None or isinstance(v, str) else v[k]) for a, v in p.items()}


def spread(v, k):
    """k points that cover a surface evenly (farthest point first)"""
    out = [int(v[:, 2].argmin())]
    d = np.linalg.norm(v - v[out[0]], axis=1)
    while len(out) < min(k, len(v)):
        out.append(int(d.argmax()))
        d = np.minimum(d, np.linalg.norm(v - v[out[-1]], axis=1))
    return np.array(out)


# ------------------------------------------------------------------------------------------------ the pose of the engine
def arm_offsets(rig, s):
    b = [rig.index[x if x in ('hips', 'spine', 'chest') else f'{x}.{s}'] for x in CHAIN]
    f = rig.fingers[s]
    tip = [rig.head[b[i + 1]] for i in range(6)] + [np.asarray(f['palm'], float) + np.asarray(f['palmN'], float) * HOLD / 0.92]
    return b, np.array([qrot(qconj(rig.R[k]), t - rig.head[k]) for k, t in zip(b, tip)])


def reach(rig, src, q, hips, sc):
    """Athlete.reach(): upper arm and forearm turn until the ball point of the hand lies where the rig of the animation has it"""
    q, n = q.copy(), len(q)
    for s in 'LR':
        b, own = arm_offsets(rig, s)
        diff = arm_offsets(src, s)[1] - own
        at, d = [hips], np.zeros((n, 3))
        for i in range(7):
            if i < 6:
                at.append(at[i] + qrot(q[:, b[i]], np.broadcast_to(own[i] * sc, (n, 3))))
            d = d + qrot(q[:, b[i]], np.broadcast_to(diff[i] * sc, (n, 3)))
        S, E, W = at[4], at[5], at[6]
        L = np.linalg.norm(d, axis=1, keepdims=True)
        T = W + d * np.minimum(1, 0.06 / np.maximum(L, 1e-9))
        a, c = np.linalg.norm(E - S, axis=1, keepdims=True), np.linalg.norm(W - E, axis=1, keepdims=True)
        u = T - S
        l = np.minimum(np.linalg.norm(u, axis=1, keepdims=True), (a + c) * 0.9995)
        u = unit(u)
        k = np.clip((a * a + l * l - c * c) / (2 * a * l), -1, 1)
        side = (E - S) - u * ((E - S) * u).sum(1, keepdims=True)
        ok = np.linalg.norm(side, axis=1) >= 1e-5
        E2 = S + u * a * k + unit(side) * a * np.sqrt(1 - k * k)
        T2 = S + u * l
        q[ok, b[4]] = qmul(between(E - S, E2 - S), q[:, b[4]])[ok]
        q[ok, b[5]] = qmul(between(W - E, T2 - E2), q[:, b[5]])[ok]
    return q


def moving(weights):
    """the shape weights that do something somewhere in the play: asked once for all frames, so that a part of the frames is posed like the whole"""
    return {k: w for k, w in weights.items() if np.abs(w).max() > 1e-4}


def skin(p, rig, q, hips, sc, weights, normals=False):
    """linear blend skinning with morphs for all frames: (n, V, 3). Every vertex gets one blended matrix; weights = `moving(...)`"""
    n, V, B = len(q), len(p['v']), q.shape[1]
    if 'on' not in p:                                                       # the bones that carry this part, and its weights as one table
        full = np.zeros((V, B))
        np.add.at(full, (np.repeat(np.arange(V), 4), p['j'].ravel()), p['w'].ravel())
        p['on'] = np.where(full.max(0) > 0)[0]
        p['table'] = full[:, p['on']]
    on, P = p['on'], rig.fk(q, hips, sc)[:, p['on']]
    M = matrices(qmul(q[:, on], np.broadcast_to(qconj(rig.R[on]), (n, len(on), 4))))
    T = P - np.einsum('nbij,bj->nbi', M, rig.head[on]) * sc
    bones = np.concatenate([M.reshape(n, len(on), 9), T], 2)
    out, nn = np.empty((n, V, 3)), np.empty((n, V, 3)) if normals else None
    for a in range(0, n, 64):
        G = p['table'] @ bones[a:a + 64]
        x = p['v'][None]
        for k, d in p['mo'].items():
            if k in weights:
                x = x + weights[k][a:a + 64, None, None] * d[None]
        for i in range(3):
            out[a:a + 64, :, i] = (G[..., 3 * i] * x[..., 0] + G[..., 3 * i + 1] * x[..., 1] + G[..., 3 * i + 2] * x[..., 2]) * sc + G[..., 9 + i]
            if normals:
                nn[a:a + 64, :, i] = G[..., 3 * i] * p['n'][:, 0] + G[..., 3 * i + 1] * p['n'][:, 1] + G[..., 3 * i + 2] * p['n'][:, 2]
    return (out, unit(nn)) if normals else out


def sway(x, nn, p, cl, hips, sc, panel):
    """CLOTH_VERT of Athlete.tsx in play axes: what the hem spring does to the garment"""
    if p['hem'] is None or not (p['hem'] > 0).any():
        return x
    h, z = p['hem'][None], (x[..., 0] - hips[:, None, 0], x[..., 1] - hips[:, None, 1])
    # three.js: r = (x, z) = (x, -y)
    rx, ry = z[0], -z[1]
    a = cl[:, 3:4] * h
    ca, sa = np.cos(a), np.sin(a)
    s = np.stack([cl[:, 0], cl[:, 2], -cl[:, 1]], 1)[:, None]                                    # P3 of the sway
    d = np.stack([rx * ca + ry * sa - rx, 0 * rx, -rx * sa + ry * ca - ry], -1) + s * h[..., None]
    sl, rl = np.hypot(s[..., 0], s[..., 2]), np.maximum(np.hypot(rx, ry), 1e-6)
    on = sl > 1e-5
    dot = (rx * s[..., 0] + ry * s[..., 2]) / rl / np.maximum(sl, 1e-9)
    k = np.where(on, h * panel * dot * np.minimum(1, sl / 0.03), 0)
    d[..., 0] += s[..., 0] * k
    d[..., 2] += s[..., 2] * k
    N = np.stack([nn[..., 0], nn[..., 2], -nn[..., 1]], -1)
    d += N * (cl[:, 4:5] * h * np.sin(6 * np.arctan2(-ry, rx) + 2 * np.pi * (cl[:, 5:6] % 1)))[..., None]
    dl, lim = np.linalg.norm(d, axis=-1), 0.06 * h
    d *= np.where(dl > lim, lim / np.maximum(dl, 1e-9), 1)[..., None]
    nh = N[..., [0, 2]]
    nh = nh / np.maximum(np.linalg.norm(nh, axis=-1, keepdims=True), 1e-6)
    inward = -(d[..., 0] * nh[..., 0] + d[..., 2] * nh[..., 1])
    ex = np.maximum(inward - 0.85 * p['ease'][None] * sc, 0) * (h > 0)
    d[..., 0] += nh[..., 0] * ex
    d[..., 2] += nh[..., 1] * ex
    return x + np.stack([d[..., 0], -d[..., 2], d[..., 1]], -1)


class Clothes:
    """the posed garments of one player in every frame, as search trees"""

    def __init__(self, A, pid, folder=DIR):
        p = A.players[pid]
        self.S, self.src, self.p = Suit.of(pid, folder), Rig.get(p.rig), p
        w = moving({k: p.morph[i] for i, k in enumerate(p.morph_names)})
        q = reach(self.S.rig, self.src, p.q, p.hips, p.sc)
        X, N = [], []
        for g in self.S.cloth:
            x, n = skin(g, self.S.rig, q, p.hips, p.sc, w, True)
            X.append(sway(x, n, g, p.cloth[:, 0 if g['name'] == 'E2A_Jersey' else 1], p.hips, p.sc, 0.15 if g['name'] == 'E2A_Jersey' else 0.0))
            N.append(n)
        self.X, self.N = np.concatenate(X, 1).astype('f4'), np.concatenate(N, 1).astype('f4')
        self.tree = {}

    def depth(self, f, pts):
        """(signed distance to the cloth, + = outside; normal of the cloth; does it lie over the cloth at all) for points of frame f"""
        if f not in self.tree:
            self.tree[f] = cKDTree(self.X[f], balanced_tree=False, compact_nodes=False)
        d, i = self.tree[f].query(pts, k=3, distance_upper_bound=DEEP + 0.03)
        ok = np.isfinite(d[:, 2])
        i = np.where(ok[:, None], i, 0)
        w = 1 / np.maximum(d, 1e-4) ** 2
        w = np.where(np.isfinite(d), w, 0)
        w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
        Q, N = (self.X[f][i] * w[..., None]).sum(1), unit((self.N[f][i] * w[..., None]).sum(1))
        v = pts - Q
        s = (v * N).sum(1)
        t = np.linalg.norm(v - s[:, None] * N, axis=1)
        return s, N, ok & (t < 0.022 + 0.25 * np.abs(s)) & (np.abs(s) < DEEP)                    # below the hem there is no cloth


def arm_skin(A, pid, C, q, s, few=True, fr=slice(None), low=False):
    p = A.players[pid]
    w = {k: v[fr] for k, v in moving({**{k: p.morph[i] for i, k in enumerate(p.morph_names)}, **(p.hands or {})}).items()}
    qq = reach(C.S.rig, C.src, q[fr], p.hips[fr], p.sc)
    part = (C.S.low if low else C.S.few if few else C.S.arm)[s]
    return skin(part, C.S.rig, qq, p.hips[fr], p.sc, w), C.S.rig.fk(qq, p.hips[fr], p.sc)


def on_purpose(A, pid, s):
    """is this hand put on the own body? (line-up poses)"""
    if not A.play.startswith('gev2-lineup'):
        return False
    from lineup import CAST
    pose, shift = CAST[pid][4], CAST[pid][5]
    if pose == 'hang':
        return False
    if pose == 'hip':
        return s == ('L' if shift > 0 else 'R')
    return not (pose == 'ball' and s == 'L')


def ball_weight(A, pid, n):
    """(n, 2) 1 = this hand is on the ball. The file says which hands touch it (extra.ball.touch); the distance of the finger tips alone misses a hand that lies round the ball"""
    from contacts import on_ball
    w, touch = on_ball(A, pid, n), ((A.extra or {}).get('ball') or {}).get('touch')
    if touch and A.ball.holder_rle:
        at = lambda r, f: next((v for i, v in reversed(r) if i <= f), None)                       # noqa: E731
        edges = sorted({0, n} | {i for r in (touch, A.ball.holder_rle) for i, _ in r if i < n})
        e = np.zeros((n, 2))
        for a, b in zip(edges[:-1], edges[1:]):
            if at(A.ball.holder_rle, a) == pid:
                for k, s in enumerate('LR'):
                    if s in (at(touch, a) or ''):
                        e[max(0, a - 9):b + 9, k] = 1
        w = np.maximum(w, np.clip(gauss(e, 2.5), 0, 1))
    return w


def envelope(x):
    d = x.copy()
    for k in range(1, WIDTH + 1):
        d[k:] = np.maximum(d[k:], x[:-k])
        d[:-k] = np.maximum(d[:-k], x[k:])
    return np.maximum(gauss(d[:, None], SIGMA)[:, 0], 0)


def turned(q, w, s, names):
    """the arm of side s turned about the shoulder by the rotation vectors w (n, 3)"""
    r, q = expmap(w), q.copy()
    for b in ARMBONES:
        k = names.index(f'{b}.{s}')
        q[:, k] = qmul(r, q[:, k])
    return q


def swung(q, a, s, names, S, W):
    """the elbow of side s goes round the line shoulder S - wrist W by the angles a (n,): shoulder, wrist and hand stay where they are"""
    r, q = expmap(unit(W - S) * a[:, None]), q.copy()
    for b in ('upperarm', 'forearm'):
        k = names.index(f'{b}.{s}')
        q[:, k] = qmul(r, q[:, k])
    return q


def held_arm(A, pid, s, C, ball):
    """angles (n,) for `swung`: the elbow of a hand that is on the ball out of the own clothes, smallest swing that does it, one direction per spell, smooth in time"""
    p, names, n = A.players[pid], list(A.bones), A.n
    P = C.src.fk(p.q, p.hips, p.sc)
    S, W = P[:, C.src.index[f'upperarm.{s}']], P[:, C.src.index[f'hand.{s}']]

    def gap(a, fr):
        X, _ = arm_skin(A, pid, C, swung(p.q, np.full(n, a), s, names, S, W), s, True, fr, low=True)
        out = np.empty(len(fr))
        for i, (x, f) in enumerate(zip(X, fr)):
            sd, _, ok = C.depth(f, x)
            out[i] = np.where(ok, sd, 1.0).min()
        return out
    held = np.where(ball >= 0.5)[0]
    if not len(held):
        return np.zeros(n), S, W
    g0 = gap(0.0, held)
    fr, g0 = held[g0 < HELDFLOOR], g0[g0 < HELDFLOOR]
    turn = np.zeros(n)
    if not len(fr):
        return turn, S, W
    G = {d: np.stack([gap(d * a, fr) for a in SWING]) for d in (1, -1)}
    for run in np.split(np.arange(len(fr)), np.where(np.diff(fr) > 12)[0] + 1):
        best = None
        for d, g in G.items():
            x = g[:, run]
            first = np.where((x > HELDAIR).any(0), (x > HELDAIR).argmax(0), (x - 0.0004 * np.arange(len(SWING))[:, None]).argmax(0))      # enough air, or the most there is
            left = np.maximum(0, HELDFLOOR - x[first, np.arange(len(run))])
            cost = float(left.sum() * 100 + 0.02 * SWING[first].sum())
            if best is None or cost < best[0]:
                best = (cost, d * SWING[first])
        if best[0] < float((HELDFLOOR - g0[run]).sum() * 100):
            turn[fr[run]] = best[1]
    turn = np.clip(envelope(np.maximum(turn, 0)), 0, SWING[-1]) - np.clip(envelope(np.maximum(-turn, 0)), 0, SWING[-1])
    turn[np.abs(turn) < 2e-3] = 0
    return turn * ball, S, W


def foes(A, pid):
    """capsules of the other players that come near this one"""
    from gev2.ball.common import capsules
    H = A.players[pid].hips[:, :2]
    return [c for j, o in A.players.items() if j != pid and (np.linalg.norm(o.hips[:, :2] - H, axis=1) < 1.6).any() for c in capsules(A, j)]


def touch(caps, pts):
    """(n,) how deep the arm points (n, K, 3) are inside the capsules of other players"""
    out = np.full(len(pts), -1.0)
    for _, a, b, r in caps:
        d = (b - a)[:, None]
        u = np.clip(((pts - a[:, None]) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-9), 0, 1)
        out = np.maximum(out, (r - np.linalg.norm(pts - a[:, None] - d * u[..., None], axis=-1)).max(1))
    return out


def crossed(A, pid, C, ball):
    """(n,) 0..1: the arms are crossed or the hands lie on each other in front of the body, without the ball, for at least 8 frames"""
    p, rig = A.players[pid], C.S.rig
    P = rig.fk(reach(rig, C.src, p.q, p.hips, p.sc), p.hips, p.sc)
    d = np.linalg.norm(P[:, rig.index['hand.L']] - P[:, rig.index['hand.R']], axis=1) / p.sc
    w = (1 - smooth01((d - FOLD[0]) / (FOLD[1] - FOLD[0]))) * (1 - ball.max(1))
    on = np.concatenate([[0], (w > 0.5).astype(int), [0]])
    a, b = np.where(np.diff(on) > 0)[0], np.where(np.diff(on) < 0)[0]
    keep = np.zeros(A.n)
    for i, j in zip(a, b):
        if j - i >= 8:
            keep[max(0, i - 12):j + 12] = 1
    return np.clip(gauss((w * keep)[:, None], 3)[:, 0], 0, 1)


def share(A, pid, s, C, W, caps, move=None):
    """(n,) how much of the turn W is allowed: never out of the cloth into the next man. move(part) = the pose with that much of it, default: the arm turned about the shoulder"""
    if not caps or np.abs(W).max() <= 0:
        return np.ones(A.n)
    p, names, on, k = A.players[pid], list(A.bones), np.where(np.abs(W).max(1) > 0)[0], np.ones(A.n)
    near = [(name, a[on], b[on], r) for name, a, b, r in caps]
    a, got = touch(near, arm_skin(A, pid, C, p.q, s, True, on, low=move is not None)[0]), np.zeros(len(on))
    for part in (0.33, 0.66, 1.0):
        b = touch(near, arm_skin(A, pid, C, move(part) if move else turned(p.q, part * W, s, names), s, True, on, low=move is not None)[0])
        got = np.where((b <= np.maximum(a, 0.0) + 0.006) & (got >= part - 0.34), part, got)
    k[on] = got
    return 1 - np.clip(1.15 * envelope(1 - k), 0, 1) if (k < 1).any() else k


def clear_arm(A, pid, s, C, ball, fold):
    """rotation vectors (n, 3) of the shoulder that bring hand and forearm of side s out of the clothes"""
    p = A.players[pid]
    n, names = A.n, list(A.bones)
    lim, air, floor = MAXTURN + fold * (FOLDTURN - MAXTURN), AIR + fold * (FOLDAIR - AIR), FLOOR + fold * (FOLDAIR - 0.008 - FLOOR)
    W = np.zeros((n, 3))
    best = (np.inf, W)
    free = ball < 0.5
    todo = np.where(free)[0]
    ub = C.S.rig.index[f'upperarm.{s}']
    need, middle = np.zeros((n, 3)), floor + 0.5 * (air - floor)
    worst, lift, seen = np.full(n, np.inf), np.zeros((n, 3)), None         # of every frame: how close, the turn that would help, the turn it was asked with
    for it in range(ROUNDS + 1):
        ask = todo if seen is None else todo[(W[todo] != seen[todo]).any(1)]
        seen = W
        X, P = arm_skin(A, pid, C, turned(p.q, W, s, names), s, True, ask)
        for x, h, f in zip(X, P[:, ub], ask):
            sd, N, ok = C.depth(f, x)
            sd = np.where(ok, sd, 1.0)
            m = worst[f] = sd.min()
            lift[f] = 0
            if m >= middle[f]:
                continue
            d = np.maximum(air[f] - sd, 0)
            w = d * d
            nn = unit((N * w[:, None]).sum(0)[None])[0]
            c = (x * w[:, None]).sum(0) / w.sum()
            ax = np.cross(c - h, nn)
            lift[f] = ax / max(ax @ ax, 0.02) * min(air[f] - m, 0.07)
        step = np.where((worst < (floor if it == 0 else middle))[:, None], lift, 0)
        left = float(np.maximum(floor - worst, 0)[todo].sum()) if len(todo) else 0.0
        if left < best[0] - 1e-9:
            best = (left, W)
        hit = np.linalg.norm(step, axis=1) > 0
        if not hit.any() or it == ROUNDS:
            break
        need = np.where(hit[:, None], W + step, need)
        L = np.linalg.norm(need, axis=1)
        need *= np.minimum(1, lim / np.maximum(L, 1e-9))[:, None]
        L = np.minimum(L, lim)
        # direction: the need of the neighbours, weighted by its size; it turns slowly
        u = unit(gauss(need, 6) + 1e-12)
        W = u * (np.minimum(envelope(L), lim) * (1 - ball))[:, None]
        W[np.linalg.norm(W, axis=1) < 2e-4] = 0
    return best[1]


def measure(A, who=None, folder=DIR, C=None, tol=0.005, known=None):
    """share of the player frames with skin of a hand or a forearm more than `tol` inside the own clothes, all vertices of LOD0, hands on the ball and
    hands on the own body left out. Returns {player: (n, 2) depth in m}. known = (a result, frames (n,) bool): the other frames are taken from it"""
    out = {}
    for pid in who or A.players:
        c = (C or {}).get(pid) or Clothes(A, pid, folder)
        ball = ball_weight(A, pid, A.n)
        D, ask = np.zeros((A.n, 2)), np.ones(A.n, bool)
        if known:
            D, ask = np.where(known[1][:, None], 0, known[0]), known[1]
        for k, s in enumerate('LR'):
            if on_purpose(A, pid, s):
                continue
            fr = np.where((ball[:, k] < 0.5) & ask)[0]
            X, _ = arm_skin(A, pid, c, A.players[pid].q, s, False, fr)
            for x, f in zip(X, fr):
                sd, _, ok = c.depth(f, x)
                x = np.sort(np.where(ok, sd, 1.0))
                D[f, k] = max(0.0, -x[2])                                  # the third deepest vertex: one lost point is not a hand
        out[pid] = D
    return out


def figures(D, tol=0.005):
    x = np.stack([d.max(1) for d in D.values()], 1)
    return {'player_frames': int(x.size), 'inside_percent': round(100 * float((x > tol).mean()), 2), 'inside_20mm_percent': round(100 * float((x > 0.02).mean()), 2), 'worst_mm': round(1000 * float(x.max()), 1),
            'worst': next(f'{k} {f / 60:.2f} s' for k, d in D.items() for f in [int(d.max(1).argmax())] if d.max() == x.max()) if x.max() > 0 else ''}


def apply(A, folder=DIR, report=None):
    """the arms of all players out of their clothes; returns the same animation with new arm rotations"""
    from gev2.ball.common import refresh_arm_morphs
    rep = report if report is not None else {}
    names, moves, turn, speed, swings = list(A.bones), [], 0.0, 0.0, {}
    before, after, new = {}, {}, {}
    for pid, p in A.players.items():
        C = Clothes(A, pid, folder)
        before.update(measure(A, [pid], folder, {pid: C}))
        ball, q = ball_weight(A, pid, A.n), p.q
        fold, hands = crossed(A, pid, C, ball), [s for s in 'LR' if not on_purpose(A, pid, s)]
        arms = {s: clear_arm(A, pid, s, C, ball[:, 'LR'.index(s)], fold) for s in hands}
        caps = foes(A, pid) if any(np.abs(W).max() > 0 for W in arms.values()) else []
        part = {s: share(A, pid, s, C, W, caps) for s, W in arms.items()}
        both = np.min(list(part.values()), 0) if part else 1.0
        for s in hands:
            W = arms[s] * (part[s] + fold * (both - part[s]))[:, None]                # crossed arms go together
            a = np.degrees(np.linalg.norm(W, axis=1))
            if a.max() <= 0:
                continue
            q = turned(q, W, s, names)
            r = expmap(W)
            turn, speed = max(turn, float(a.max())), max(speed, float(np.degrees(np.linalg.norm(rotvec(qmul(r[1:], qconj(r[:-1]))), axis=1)).max() * A.fps))
            f = 0
            while f < A.n:
                if a[f] > 0:
                    g = f
                    while g < A.n and a[g] > 0:
                        g += 1
                    moves.append({'who': pid, 'hand': s, 't': [round(f / A.fps, 2), round(g / A.fps, 2)], 'turn_deg': round(float(a[f:g].max()), 1)})
                    f = g
                f += 1
        for s in hands:                                                                # an arm that holds the ball: only its elbow moves
            k = 'LR'.index(s)
            if ball[:, k].max() < 0.5:
                continue
            a, S, W = held_arm(A, pid, s, C, ball[:, k])
            if np.abs(a).max() <= 0:
                continue
            a = a * share(A, pid, s, C, a[:, None], foes(A, pid), lambda part: swung(p.q, part * a, s, names, S, W))
            q = swung(q, a, s, names, S, W)
            swings[f'{pid}.{s}'] = round(float(np.degrees(np.abs(a)).max()), 1)
        new[pid] = q
        if q is not p.q:
            old, ch, m0 = p.q, np.abs(q - p.q).reshape(A.n, -1).max(1) > 0, p.morph.copy()
            p.q = q
            refresh_arm_morphs(A, pid)
            p.morph = np.where(ch[None], p.morph, m0)
            ch |= ((ball_weight(A, pid, A.n) < 0.5) != (ball < 0.5)).any(1)              # a palm that moved may have come to the ball or left it
            after.update(measure(A, [pid], folder, {pid: C}, known=(before[pid], ch)))
            p.q = old                                                      # the next player still sees everybody where the file has him
        else:
            after[pid] = before[pid]
    for pid, q in new.items():
        A.players[pid].q = q
    rep.update({'play': A.play, 'before': figures(before), 'after': figures(after), 'largest_turn_deg': round(turn, 1), 'largest_added_speed_deg_s': round(speed, 1), 'elbows_of_held_ball_deg': swings, 'moves': moves})
    return A


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--report')
    ap.add_argument('--athletes', default=DIR, help='folder of the GLB files')
    a = ap.parse_args()
    if a.check:
        for f in a.files:
            A = Anim.load(f)
            print(json.dumps({'play': A.play, **figures(measure(A, folder=a.athletes))}))
        return
    if len(a.files) != 2:
        ap.error('in.anim.json out.anim.json')
    rep = {}
    A = apply(Anim.load(a.files[0]), a.athletes, rep)
    A.save(a.files[1] + '.tmp')
    os.replace(a.files[1] + '.tmp', a.files[1])
    if a.report:
        with open(a.report, 'w') as f:
            json.dump(rep, f, indent=1)
    print('clearance', json.dumps({k: v for k, v in rep.items() if k != 'moves'}), f"{len(rep['moves'])} arm moves")


if __name__ == '__main__':
    main()
