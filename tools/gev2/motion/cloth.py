#!/usr/bin/env python3
"""The clothes of a play: a light cloth simulation, offline, stored as a few numbers per frame (last stage, after clearance.py).

    python3 tools/gev2/motion/cloth.py in.anim.json out.anim.json [--report r.json]        (the same file twice = in place)

Every leg of the shorts is a tube of ROWS x COLS points in the pattern of the garment, the free part of the jersey is a third tube between chest and
waist. The tubes hang on the skinned cloth of the real athlete (LOD0, correctives included): gravity, the acceleration of the body, air drag, cloth that
does not stretch but folds, the thigh inside. What the simulation adds to the skinned cloth is written as a low cosine series round the tube (world
axes, metres of the rest body), one byte per number, every second frame: key `drape` of a player (CONTRACTS.md 1d). Files without it look as before.
The shader (template/src/gev2/cloth.ts) adds the series to the skinned vertices and turns the normals with it. Deterministic: no random numbers.
"""
import argparse
import base64
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..'))]
from anim import ROOT, Anim, Rig, qconj, qmul, qrot  # noqa: E402
from mx import gauss, matrices, unit  # noqa: E402

DIR = os.path.join(ROOT, 'template', 'public', 'gev2', 'athletes')
PROFILES = ('base', 'escolta', 'alero', 'ala-pivot', 'pivot')
TYPES = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
SIZE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
# ---- the tube of a leg: columns round it (0 = inner seam at the front, 0.5 = side seam), rows down the pattern (1 = hem)
COLS = 20
ROWS = (0.30, 0.42, 0.54, 0.66, 0.78, 0.90, 1.0)
V0 = 0.36                        # above this line the shader adds nothing
# ---- the tube of the trunk: the jersey between the arm holes and the elastic, fast at both ends
TROWS = (0.50, 0.57, 0.64, 0.71, 0.78, 0.85, 0.91)
T0, T1 = 0.47, 0.92
MODES = 3                        # cosine series round the tube: 1, cos, sin, cos 2, sin 2, cos 3, sin 3
TERMS = (2 * MODES + 1) * 2      # times two profiles down the tube (s = 0 at V0, 1 at the hem)
STEP = 2                         # stored every second frame (30 per second)
LIMIT = 0.127                    # metres: what +-127 means
REACH = 0.10                     # metres: nothing moves further than this from the skinned cloth
AIR = (0.70, 0.006, 0.60)        # the cloth may come as near to the skin as: room * .70 - 6 mm, and more where it slid round the leg (squared, over .6 m)
# ---- cloth
P = dict(trunk=1.7, slack=1.03, belly=0.6, sub=8, g=9.81, spring=(5.0, 1.15), damp=1.6, stretch=1.0, squash=(0.030, 0.0015), shear=0.10, bend=(0.05, 0.0020), wind=1.5, lee=0.6, skin=0.55, bell=(1.20, 1.00), shut=0.12, keep=0.85, bounce=0.0, gain=1.0)


def glb(path):
    with open(path, 'rb') as f:
        b = f.read()
    n = struct.unpack('<I', b[12:16])[0]
    j, raw = json.loads(b[20:20 + n]), b[28 + n:]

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
    return j, acc


def play_axes(v):
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


class Part:
    """one mesh of an athlete in play axes with weights and correctives"""

    def __init__(self, j, acc, rig, name):
        m = next(m for m in j['meshes'] if m['name'] == name)
        p = m['primitives'][0]
        A = p['attributes']
        order = np.array([rig.index[j['nodes'][i]['name']] for i in j['skins'][0]['joints']])
        w = acc(A['WEIGHTS_0'])
        self.name, self.rig = name, rig
        self.v, self.n, self.uv = play_axes(acc(A['POSITION'])), unit(play_axes(acc(A['NORMAL']))), acc(A['TEXCOORD_0'])
        self.f = acc(p['indices']).astype(int).reshape(-1, 3)
        self.w = np.zeros((len(self.v), len(rig.names)))
        np.add.at(self.w, (np.repeat(np.arange(len(w)), 4), order[acc(A['JOINTS_0']).astype(int)].ravel()), (w / np.maximum(w.sum(1, keepdims=True), 1e-9)).ravel())
        self.mo = {k: play_axes(acc(t['POSITION'])) for k, t in zip((m.get('extras') or {}).get('targetNames', []), p.get('targets', []))}
        self.mo = {k: x for k, x in self.mo.items() if np.abs(x).max() > 1e-5}
        self.hem = acc(A['_E2A_HEM'])[:, 0] if '_E2A_HEM' in A else np.zeros(len(self.v))
        self.ease = acc(A['_E2A_EASE'])[:, 0] if '_E2A_EASE' in A else np.zeros(len(self.v))

    def pose(self, q, hips, sc, weights, k=slice(None)):
        """skinned positions and normals of the vertices k: (n, V, 3) twice"""
        r, n = self.rig, len(q)
        on = np.where(self.w[k].max(0) > 0)[0]
        M = matrices(qmul(q[:, on], np.broadcast_to(qconj(r.R[on]), (n, len(on), 4))))
        T = r.fk(q, hips, sc)[:, on] - np.einsum('nbij,bj->nbi', M, r.head[on]) * sc
        x = np.broadcast_to(self.v[k][None], (n, len(self.v[k]), 3))
        for m, d in self.mo.items():
            if m in weights:
                x = x + weights[m][:, None, None] * d[k][None]
        W = self.w[k][:, on]
        G = np.einsum('vb,nbij->nvij', W, M)
        return np.einsum('nvij,nvj->nvi', G, x) * sc + np.einsum('vb,nbi->nvi', W, T), unit(np.einsum('nvij,vj->nvi', G, self.n[k]))


def leg_of(uv, px):
    """pattern of the shorts -> (side 0 = left / 1 = right, x 0..1 round the leg, v down): both halves count from the front centre to the side seam to the
    back centre. The seam lines u = .25 and .75 exist in both halves: there the place on the body (px, left = +) decides"""
    u, v = uv[:, 0], uv[:, 1]
    left = np.where(np.minimum(np.abs(u - 0.25), np.abs(u - 0.75)) < 1e-4, px >= 0, (u > 0.25) & (u < 0.75))
    return np.where(left, 0, 1), np.where(left, (u - 0.25) / 0.5, np.where(u <= 0.25, (0.25 - u) / 0.5, (1.25 - u) / 0.5)), v


class Suit:
    cache = {}

    def __init__(self, profile, folder=DIR):
        j, acc = glb(os.path.join(folder, f'a4_{profile}.glb'))
        self.rig = Rig.get(os.path.join(folder, f'a4-{profile}.rig.json'))
        self.shorts = Part(j, acc, self.rig, 'E2A_Shorts')
        side, x, v = leg_of(self.shorts.uv, self.shorts.v[:, 0])
        # the vertex of the mesh at every point of the two tubes
        c, r = np.meshgrid(np.arange(COLS) / COLS, ROWS)
        self.at = np.stack([[np.argmin((side != s) * 9 + np.abs(x - a) + 3 * np.abs(v - b)) for a, b in zip(c.ravel(), r.ravel())] for s in (0, 1)])
        self.rest = self.shorts.v[self.at].reshape(2, len(ROWS), COLS, 3)
        self.ease = self.shorts.ease[self.at].reshape(2, len(ROWS), COLS)
        J = self.jersey = Part(j, acc, self.rig, 'E2A_Jersey')
        c, r = np.meshgrid(np.arange(COLS) / COLS, TROWS)
        self.tat = np.array([np.argmin(np.minimum(np.abs(J.uv[:, 0] - a), 1 - np.abs(J.uv[:, 0] - a)) + np.abs(J.uv[:, 1] - b)) for a, b in zip(c.ravel(), r.ravel())])
        self.rest = np.concatenate([self.rest, J.v[self.tat].reshape(1, len(TROWS), COLS, 3)])
        self.ease = np.concatenate([self.ease, J.ease[self.tat].reshape(1, len(TROWS), COLS)])

    @classmethod
    def of(cls, pid, folder=DIR):
        k = PROFILES[max(0, min(4, int(''.join(c for c in pid if c.isdigit()) or 1) - 1))]
        if (k, folder) not in cls.cache:
            cls.cache[k, folder] = cls(k, folder)
        return cls.cache[k, folder]


# ------------------------------------------------------------------------------------------------ the series
def basis(x, v):
    """(points, TERMS): cosine series round the tube times two profiles down the tube: the hem (s * s) and the middle of the leg"""
    a, s = 2 * np.pi * np.asarray(x, float), np.clip((np.asarray(v, float) - V0) / (1 - V0), 0, 1)
    return np.concatenate([ring(a) * (s * s)[..., None], ring(a) * (6.75 * s * s * (1 - s))[..., None]], -1)


def ring(a):
    return np.stack([np.ones_like(a)] + [f(m * a) for m in range(1, MODES + 1) for f in (np.cos, np.sin)], -1)


def tbasis(x, v):
    """the same for the trunk: zero at both ends"""
    a, s = 2 * np.pi * np.asarray(x, float), np.pi * np.clip((np.asarray(v, float) - T0) / (T1 - T0), 0, 1)
    w = np.sin(s) ** 2
    return np.concatenate([ring(a) * w[..., None], ring(a) * (1.5 * w * np.cos(s))[..., None]], -1)


def away(p, root, down):
    """direction from the bone of the thigh to the points p: that way is out"""
    d = p - root
    return unit(d - (d * down).sum(-1, keepdims=True) * down)


def offset(K, side, x, v, p, root, down, ease):
    """what the vertex shader adds (cloth.ts: e2aTube): K (2, TERMS, 3) of one frame, vertices with leg, place in the tube, skinned position, room to the
    skin; root, down (2, 3) = place and direction of the thighs. Metres of the rest body"""
    n = away(p, root[side], down[side])
    s, a, f = np.clip((v - V0) / (1 - V0), 0, 1), 2 * np.pi * x, side * TERMS * 0.13
    d = np.einsum('vk,vki->vi', basis(x, v), K[side])
    dn, up = (d * n).sum(1), -(d * down[side]).sum(1)
    slide = np.maximum(0, (d * d).sum(1) - dn * dn - up * up)                             # round the leg: the thigh curves away
    fold = np.clip(0.16 * up, 0, 0.0075) * np.sin(2 * np.pi * (2.6 * s + 0.30 * np.sin(2 * a + f)) + 3 * f) * s
    fold = fold + np.minimum(0.0080, 0.22 * np.maximum(0, dn)) * np.sin(4 * a + 1.1 + f + 1.6 * s) * s
    dn = dn + fold
    return (d + n * (fold + np.maximum(0, -dn - np.maximum(0, AIR[0] * ease - AIR[1]) - slide / AIR[2]))[:, None]) * (v > V0)[:, None]


def toffset(K, twist, x, v, p, root, down, ease):
    """the same for the jersey: K (TERMS, 3); twist = shoulders against hips, radians: the cloth pulls diagonal folds"""
    n, s = away(p, root, down), np.clip((v - T0) / (T1 - T0), 0, 1)
    d = tbasis(x, v) @ K
    fold = np.clip(0.020 * twist, -0.0075, 0.0075) * np.sin(2 * np.pi * (5 * x + np.sign(twist) * 1.4 * s)) * np.sin(np.pi * s) ** 2
    dn = (d * n).sum(1) + fold
    return d + n * (fold + np.maximum(0, -dn - np.maximum(0, AIR[0] * ease - AIR[1])))[:, None]


# ------------------------------------------------------------------------------------------------ the simulation
def simulate(X, N, axis, rest, ease, sc, p=P, warm=45):                 # noqa: C901
    """X, N (n, L, R, C, 3): skinned cloth at 60 per second (L tubes at once) and the way out of the leg; axis (n, L, 1, 1, 3) down the leg; rest (L, R, C, 3) lengths; ease (L, R, C) room to the skin, metres.
    Returns the simulated cloth (n, L, R, C, 3). Position based dynamics with small steps: one pass over the constraints in each of `sub` steps"""
    n, L, R, C = X.shape[:4]
    S = p['sub']
    h = 1 / (60 * S)
    sc = np.asarray(sc, float)[:, None, None]
    trunk = np.arange(L) % 3 == 2                                       # every player: left leg, right leg, trunk
    legs = np.where(trunk, 0.0, 1.0)[:, None, None, None]
    free = np.ones((L, R, 1, 1))
    free[:, 0] = 0
    free[trunk, -1] = 0
    pairs = []                                                          # (r0, c0, r1, c1, stretch, squash)

    def add(r0, dc, dr, stretch, squash, par):
        for k in range(2 if par else 1):
            rr = [r for r in r0 if not par or par == 'c' or r // max(dr, 1) % 2 == k]
            if not rr:
                continue
            cc = np.arange(k, C, 2) if par == 'c' else np.arange(C)
            a, b = np.repeat(rr, len(cc)), np.tile(cc, len(rr))
            a1, b1 = a + dr, (b + dc) % C
            d = np.linalg.norm(rest[:, a, b] - rest[:, a1, b1], axis=-1) * sc[:, 0]
            w0, w1 = free[:, a, 0, 0], free[:, a1, 0, 0]
            pairs.append((a, b, a1, b1, d * (np.where(trunk, p['slack'], 1)[:, None] if dr else 1), stretch, squash, (w0 / np.maximum(w0 + w1, 1))[..., None], (w1 / np.maximum(w0 + w1, 1))[..., None]))
    rows = np.arange(R)
    add(rows[1:], 1, 0, p['stretch'], p['squash'][0], 'c')
    add(rows[:-1], 0, 1, p['stretch'], p['squash'][1], 'r')              # down the leg cloth buckles under nothing
    add(rows[:-1], 1, 1, p['shear'], p['squash'][1], 'r')
    add(rows[:-1], -1, 1, p['shear'], p['squash'][1], 'r')
    add(rows[:-2], 0, 2, 0.0, p['bend'][1], 'r')
    for k in range(2):                                                  # opposite of a fold: columns two apart keep their distance a little
        cc = np.array([c for c in range(C) if c // 2 % 2 == k])
        a, b = np.repeat(rows[1:], len(cc)), np.tile(cc, R - 1)
        d = np.linalg.norm(rest[:, a, b] - rest[:, a, (b + 2) % C], axis=-1) * sc[:, 0]
        pairs.append((a, b, a, (b + 2) % C, d, 0.0, p['bend'][0], 0.5 * free[:, a, 0], 0.5 * free[:, a, 0]))
    reach = np.cumsum(np.concatenate([np.zeros((L, 1, C)), np.linalg.norm(np.diff(rest, axis=1), axis=-1)], 1), 1)[..., None] * sc[..., None]
    t = (np.arange(R) / (R - 1.0))[None, :, None, None]
    om = 2 * np.pi * np.where(trunk[:, None, None, None], p['trunk'], p['spring'][0] * (1 - t) + p['spring'][1] * t)
    room = (p['keep'] * ease * sc)[..., None]
    x, v = X[0].copy(), np.zeros_like(X[0])
    out = np.empty_like(X)
    G = np.array([0, 0, -p['g']])
    for f in range(-warm, n):
        a, b = X[max(f - 1, 0)], X[max(f, 0)]
        Na = N[max(f, 0)]
        v0 = (b - a) * 60
        for k in range(S):
            tgt = a + (b - a) * ((k + 1) / S)
            vn = (v * Na).sum(-1, keepdims=True)
            # air: a panel that moves against it is pushed back (square of the speed), the side behind the leg less; skin friction along the cloth
            acc = G - om * om * (x - tgt) - np.where(vn > 0, p['wind'], p['lee']) * vn * np.abs(vn) * Na - p['skin'] * v - p['damp'] * (v - v0)
            # a leg of the shorts is a bell: when it moves towards its opening the air goes in, lifts the hem and opens it; the other way round it closes
            va = (v * axis[max(f, 0)]).sum(-1, keepdims=True) * legs
            acc = acc + np.where(va > 0, p['bell'][1] * Na - p['bell'][0] * axis[max(f, 0)], p['shut'] * (axis[max(f, 0)] - Na)) * va * va * t
            v = v + h * acc * free
            old = x
            x = x + h * v
            x = np.where(free > 0, x, tgt)
            # no point gets further from the fixed row than the cloth between them is long: a landing stops the hem, it does not bounce like rubber
            e = x - x[:, :1]
            x = x[:, :1] + e * np.where(trunk[:, None, None, None], 1, np.minimum(1, reach / np.maximum(np.linalg.norm(e, axis=-1, keepdims=True), 1e-6)))
            for r0, c0, r1, c1, d, st, sq, w0, w1 in pairs:
                A, B = x[:, r0, c0], x[:, r1, c1]
                e = B - A
                l = np.sqrt((e * e).sum(-1))
                g = (l - d) / np.maximum(l, 1e-6)
                g = np.where(g > 0, st * g, sq * g)[..., None] * e
                x[:, r0, c0] = A + g * w0
                x[:, r1, c1] = B - g * w1
            # the thigh: round, so a panel that slides sideways gets more room
            e = x - tgt
            dn = (e * Na).sum(-1, keepdims=True)
            along = (e * axis[max(f, 0)]).sum(-1, keepdims=True)
            side = np.maximum(0, (e * e).sum(-1, keepdims=True) - dn * dn - along * along) / AIR[2]
            x = x + Na * np.maximum(0, -room - side - dn) * free
            v = (x - old) / h
        if f >= 0:
            out[f] = x
    return out


def tubes(A, folder=DIR):
    """the skinned legs and trunks of all players: X, N (n, 3 players, R, C, 3), axis, rest lengths, room, scales, thigh rotations (n, L, 3, 3)"""
    X, N, axis, rest, ease, sc, rot = [], [], [], [], [], [], []
    for pid, p in A.players.items():
        S = Suit.of(pid, folder)
        w = {k: p.morph[i] for i, k in enumerate(p.morph_names)}
        x = S.shorts.pose(p.q, p.hips, p.sc, w, S.at.ravel())[0].reshape(-1, 2, len(ROWS), COLS, 3)
        J, I = S.rig.fk(p.q, p.hips, p.sc), S.rig.index
        x = np.concatenate([x, S.jersey.pose(p.q, p.hips, p.sc, w, S.tat)[0].reshape(-1, 1, len(TROWS), COLS, 3)], 1)
        root = np.stack([J[:, I[b]] for b in ('thigh.L', 'thigh.R', 'chest')], 1)[:, :, None, None]
        axis.append(unit(np.stack([J[:, I[b]] for b in ('shin.L', 'shin.R', 'hips')], 1)[:, :, None, None] - root))
        X.append(x); N.append(away(x, root, axis[-1]))
        rest.append(S.rest); ease.append(S.ease); sc += [p.sc] * 3
        for b in ('thigh.L', 'thigh.R', 'spine'):
            i = S.rig.index[b]
            rot.append(matrices(qmul(p.q[:, i], np.broadcast_to(qconj(S.rig.R[i]), p.q[:, i].shape))))
    return np.concatenate(X, 1), np.concatenate(N, 1), np.concatenate(axis, 1), np.concatenate(rest), np.concatenate(ease), np.array(sc), np.stack(rot, 1)


def standing(rest, ease, sc, folder=DIR, p=P):
    """what the simulation does to the shorts of a man who only stands: that is the look of the mesh already, so it is taken off"""
    X = np.broadcast_to((rest * sc[:, None, None, None])[None], (2,) + rest.shape).copy()
    axis = unit(X[:, :, -1:].mean(3, keepdims=True) - X[:, :, 1:2].mean(3, keepdims=True))
    n = away(X, X[:, :, 1:2].mean(3, keepdims=True), axis)
    return (simulate(X, n, axis, rest, ease, sc, p, warm=150)[-1] - X[-1])


def twist(rig, q):
    """shoulders against hips round the spine, radians (cloth.ts: setTubes)"""
    f = [qrot(qmul(q[:, rig.index[b]], np.broadcast_to(qconj(rig.R[rig.index[b]]), (len(q), 4))), np.broadcast_to([0, -1.0, 0], (len(q), 3))) for b in ('hips', 'chest')]
    return np.arctan2(f[0][:, 0] * f[1][:, 1] - f[0][:, 1] * f[1][:, 0], (f[0][:, :2] * f[1][:, :2]).sum(1))


def drape(A, folder=DIR, p=P):
    """coefficients of every tube and frame: (n, 3 players, TERMS, 3), metres in the size of the rest body, world axes"""
    X, N, axis, rest, ease, sc, rot = tubes(A, folder)
    D = simulate(X, N, axis, rest, ease, sc, p) - X
    D = D - np.einsum('nlij,lrcj->nlrci', rot, standing(rest, ease, sc, folder, p))
    m = np.linalg.norm(D, axis=-1, keepdims=True)
    D = D * np.tanh(m / REACH) * REACH / np.maximum(m, 1e-9)               # a leg of the shorts is not a skirt: the hem never leaves its place by more than this
    D = D.reshape(*D.shape[:2], -1, 3) / sc[None, :, None, None]
    K = np.zeros((*D.shape[:2], TERMS, 3))
    for part, rows, f in ((np.arange(len(sc)) % 3 < 2, ROWS, basis), (np.arange(len(sc)) % 3 == 2, TROWS, tbasis)):
        c, r = np.meshgrid(np.arange(COLS) / COLS, rows)
        B = f(c.ravel(), r.ravel())
        W = np.repeat(np.clip((np.array(rows) - rows[0]) / (rows[-1] - rows[0]), 0, 1) ** 0.5, COLS)[:, None]      # the hem counts most
        inv = np.linalg.solve((B * W).T @ (B * W) + 0.02 * np.eye(TERMS), (B * W).T * W[:, 0])
        K[:, part] = np.einsum('kp,nlpi->nlki', inv, D[:, part]) * (p['gain'] if f is basis else p['belly'])       # a jersey that hangs as far as it could looks like a belly
    n = len(K)
    return gauss(K.reshape(n, -1), 1.0).reshape(K.shape), X, N, rest, ease, sc


def store(d, A, K):
    """write the coefficients into the JSON of the animation (only the key `drape` of the players)"""
    for i, pid in enumerate(A.players):
        k = np.clip(np.round(K[::STEP, 3 * i:3 * i + 3] / LIMIT * 127), -127, 127).astype('i1')
        d['players'][pid]['drape'] = {'v': 1, 'step': STEP, 'limit': LIMIT, 'terms': TERMS, 'tubes': base64.b64encode(np.ascontiguousarray(k).tobytes()).decode()}


def load(d, pid):
    """(frames, left leg / right leg / trunk, TERMS, 3) metres of the rest body, or None"""
    k = d['players'][pid].get('drape')
    return None if not k else np.frombuffer(base64.b64decode(k['tubes']), 'i1').reshape(-1, 3, k['terms'], 3) / 127 * k['limit']


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('--athletes', default=DIR)
    ap.add_argument('--report')
    a = ap.parse_args()
    A = Anim.load(a.src)
    K, *_ = drape(A, a.athletes)
    with open(a.src) as f:
        d = json.load(f)
    store(d, A, K)
    with open(a.out, 'w') as f:
        json.dump(d, f, separators=(',', ':'))
    h = np.linalg.norm(K[:, :, 0], axis=-1)
    r = {pid: {'hem_mean_cm': round(100 * h[:, 3 * i:3 * i + 2].mean(), 2), 'hem_max_cm': round(100 * h[:, 3 * i:3 * i + 2].max(), 2), 'jersey_max_cm': round(100 * h[:, 3 * i + 2].max(), 2)} for i, pid in enumerate(A.players)}
    if a.report:
        with open(a.report, 'w') as f:
            json.dump(r, f, indent=1)
    print(a.out, 'bytes per player and frame %.0f' % (3 * TERMS * 3 / STEP), json.dumps(r))


if __name__ == '__main__':
    main()
