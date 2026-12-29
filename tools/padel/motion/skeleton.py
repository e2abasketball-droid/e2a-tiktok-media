"""E2A Padel Studio · motion: one athlete's own skeleton and the constants measured on it (bones, hinges, the racket in the closed hand).

Rest pose: faces -y, left = +x, up = +z, rig units (2.10 m tall), sc = metres per rig unit. Rotations are 'changes' from the rest pose in
play space (xyzw), the bone quaternion of the file is change * rest."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2', 'motion'))
from anim import BONES, Rig, qconj, qmul, qnorm, qrot  # noqa: E402,F401
from mx import align, axang, unit  # noqa: E402,F401

ATHLETES = os.path.join(ROOT, 'template', 'public', 'padel', 'athletes')
FPS = 120
UP = np.array([0, 0, 1.0])
FACE = 0.215                 # m, centre of the grip -> centre of the face
HALF_T = 0.019               # m, half the thickness of the racket
SOLE = [(-0.035, -0.250, 0.012, 1), (0.015, -0.262, 0.016, 1), (-0.050, -0.215, 0.002, 1), (0.035, -0.215, 0.002, 1), (-0.055, -0.170, 0.0, 0), (0.038, -0.170, 0.0, 0), (-0.045, 0.045, 0.0005, 0), (0.020, 0.045, 0.0005, 0), (-0.012, 0.070, 0.007, 0)]
PLAYERS = json.load(open(os.path.join(HERE, '..', 'athlete', 'players.json')))


def bc(v, n):
    return np.broadcast_to(np.asarray(v, float), (n, len(v)))


def rotvec(w):
    """exp map (…, 3) -> quaternion"""
    a = np.linalg.norm(w, axis=-1, keepdims=True)
    s = np.where(a < 1e-8, 0.5, np.sin(a / 2) / np.maximum(a, 1e-12))
    return np.concatenate([w * s, np.cos(a / 2)], -1)


def logq(q):
    q = np.where(q[..., 3:4] < 0, -q, q)
    v = np.linalg.norm(q[..., :3], axis=-1, keepdims=True)
    a = 2 * np.arctan2(v, q[..., 3:4])
    return q[..., :3] * np.where(v < 1e-9, 2.0, a / np.maximum(v, 1e-12))


class Skeleton:
    def __init__(self, pid):
        self.pid = pid
        self.profile = PLAYERS[pid]['body']
        self.path = os.path.join('template/public/padel/athletes', f'a4-{self.profile}.rig.json')
        self.rig = Rig.get(os.path.join(ROOT, self.path))
        d = self.rig.raw
        self.sc = d['height_m'] / d['H']
        self.ix, self.h, self.R = self.rig.index, self.rig.head, self.rig.R
        J = self.rig.restJoints
        self.J = J
        f = d['fingers']
        self.F = {s: {k: np.array(v, float) for k, v in f[s].items()} for s in 'LR'}
        h, ix = self.h, self.ix
        self.vec, self.hinge, self.flex0, self.pron_sign = {}, {}, {}, {}
        for s in 'LR':
            up, fo = h[ix[f'forearm.{s}']] - h[ix[f'upperarm.{s}']], h[ix[f'hand.{s}']] - h[ix[f'forearm.{s}']]
            self.vec[f'upperarm.{s}'], self.vec[f'forearm.{s}'] = up, fo
            self.hinge[s] = unit(np.cross(up, fo))
            self.flex0[s] = float(np.arccos(unit(up) @ unit(fo)))
            self.vec[f'hand.{s}'] = self.F[s]['K'] - self.F[s]['W']
            th, sh = h[ix[f'shin.{s}']] - h[ix[f'thigh.{s}']], h[ix[f'foot.{s}']] - h[ix[f'shin.{s}']]
            self.vec[f'thigh.{s}'], self.vec[f'shin.{s}'] = th, sh
        L = lambda k: float(np.linalg.norm(self.vec[k])) * self.sc
        self.l_up, self.l_fo, self.l_th, self.l_sh = L('upperarm.R'), L('forearm.R'), L('thigh.R'), L('shin.R')
        self.hip_h = float(h[ix['thigh.R']][2] * self.sc)           # hip joint height standing at rest
        self.leg = self.l_th + self.l_sh
        # tools held by the hands, rest pose, rig units
        g = d['grip']
        self.tool = {
            'racket': {'side': 'R', 'P': np.array(g['paddle']['C']), 'A': unit(np.array(g['paddle']['A'])), 'N': unit(np.array(g['paddle']['N'])), 'along': FACE},
            'pads': {'side': 'L', 'P': np.array(g['pads']['C']), 'A': unit(self.vec['hand.L']), 'N': unit(self.F['L']['palmN']), 'along': 0.0},
            'ball': {'side': 'L', 'P': np.array(g['ball']['C']), 'A': unit(self.vec['hand.L']), 'N': unit(self.F['L']['palmN']), 'along': 0.0},
        }
        # extreme points of the drawn outsole (rest pose) and how much each follows the toes
        self.sole = {}
        for sd in 'LR':
            g = 1 if sd == 'L' else -1
            jt, x0 = self.h[ix[f'toe.{sd}']], J[f'ball{sd}'][0]
            self.sole[sd] = [(np.array([x0 + g * dx, y, z]), w) for dx, y, z, w in SOLE]
        self._sections()

    def _sections(self):
        """half width, half depth and centre of the dressed trunk at ten heights (rest, rig units)"""
        g = np.load(os.path.join(ATHLETES, f'garment_{self.pid}.npz'))
        V, W, names = g['shirt_V'], g['shirt_W'], [b['name'] for b in self.rig.bones]
        arm = [i for i, n in enumerate(names) if n.split('.')[0] in ('upperarm', 'forearm', 'hand')]
        m = W[:, arm].sum(1) < 0.25
        z0, z1 = self.h[self.ix['hips'], 2] - 0.02, self.h[self.ix['neck'], 2]
        self.sec_u = np.linspace(0, 0.92, 10)
        S = []
        for u in self.sec_u:
            k = m & (np.abs(V[:, 2] - (z0 + (z1 - z0) * u)) < 0.035)
            S.append((min(0.200, np.abs(V[k, 0]).max()), (V[k, 1].max() - V[k, 1].min()) / 2, (V[k, 1].max() + V[k, 1].min()) / 2))
        self.sec = np.array(S)

    # -------------------------------------------------------------- distance fields of the posed body (play space, metres)
    def trunk_gap(self, c_chest, H, P):
        """signed distance of points P (n, k, 3) to the dressed trunk, negative = inside"""
        sc, ix = self.sc, self.ix
        a, z = H[:, ix['hips']], H[:, ix['neck']]
        ax = z - a
        ln = np.linalg.norm(ax, axis=-1)
        u = ax / ln[:, None]
        t = ((P - a[:, None]) * u[:, None]).sum(-1) / ln[:, None]
        k = np.clip(t / 0.6, 0, 1)[..., None]
        rh = unit(H[:, ix['thigh.L']] - H[:, ix['thigh.R']])
        rc = qrot(c_chest, bc([1.0, 0, 0], len(H)))
        r = rh[:, None] * (1 - k) + rc[:, None] * k
        r = unit(r - (r * u[:, None]).sum(-1, keepdims=True) * u[:, None])
        f = np.cross(np.broadcast_to(u[:, None], r.shape), r)          # up x left = backwards (+y at rest)
        d = P - (a[:, None] + u[:, None] * (t * ln[:, None])[..., None])
        A, B, y0 = (np.interp(np.clip(t, 0, 0.92), self.sec_u, self.sec[:, j]) * sc for j in range(3))
        # the line hips -> neck of the rest pose is not vertical: the centre of the section is measured from it
        yl = (self.h[ix['hips'], 1] + (self.h[ix['neck'], 1] - self.h[ix['hips'], 1]) * np.clip(t, 0, 1)) * sc
        x, y = (d * r).sum(-1), (d * f).sum(-1) - (y0 - yl)
        rho = np.sqrt((x / A) ** 2 + (y / B) ** 2)
        g = np.sqrt(x * x + y * y) * (1 - 1 / np.maximum(rho, 1e-3))
        over = np.maximum(np.maximum(-t, t - 0.95) * ln[:, None], 0)
        return np.where(over > 0, np.sqrt(np.maximum(g, 0) ** 2 + over ** 2), g)

    def capsule_gap(self, a, b, r, P):
        ab = b - a
        t = np.clip(((P - a[:, None]) * ab[:, None]).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-9)[:, None], 0, 1)
        return np.linalg.norm(P - (a[:, None] + ab[:, None] * t[..., None]), axis=-1) - r

    def body_gap(self, c_chest, c_head, H, P, legs=True):
        """distance to trunk, head and thighs: the smallest"""
        n, sc, ix = len(H), self.sc, self.ix
        g = self.trunk_gap(c_chest, H, P)
        hc = H[:, ix['head']] + qrot(c_head, bc(np.array([0, -0.035, 0.095]) * sc, n))
        g = np.minimum(g, np.linalg.norm(P - hc[:, None], axis=-1) - 0.125 * sc)
        if legs:
            for s in 'LR':
                g = np.minimum(g, self.capsule_gap(H[:, ix[f'thigh.{s}']], H[:, ix[f'shin.{s}']], 0.098 * sc, P))
                g = np.minimum(g, self.capsule_gap(H[:, ix[f'shin.{s}']], H[:, ix[f'foot.{s}']], 0.062 * sc, P))
        return g


def two_bone(a, t, l1, l2, pole):
    """joint of a two-bone chain from a (root) towards t, bending towards pole; clamps the reach"""
    d = t - a
    L = np.linalg.norm(d, axis=-1, keepdims=True)
    Lc = np.clip(L, abs(l1 - l2) + 1e-3, (l1 + l2) * 0.9995)
    dn = d / np.maximum(L, 1e-9)
    x = (l1 ** 2 - l2 ** 2 + Lc ** 2) / (2 * Lc)
    y = np.sqrt(np.maximum(l1 ** 2 - x ** 2, 0))
    p = unit(pole - (pole * dn).sum(-1, keepdims=True) * dn)
    return a + dn * x + p * y, a + dn * Lc, L[..., 0] - (l1 + l2) * 0.9995


# ------------------------------------------------------------------ channels
def mono_cubic(keys, t):
    """monotone cubic (Fritsch-Carlson) through keys [(t, value or vector)], held at the ends"""
    ks = sorted(keys, key=lambda k: k[0])
    T = np.array([k[0] for k in ks], float)
    V = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in ks])
    t = np.atleast_1d(np.asarray(t, float))
    if len(T) == 1:
        return np.repeat(V, len(t), 0)
    h = np.diff(T)[:, None]
    d = np.diff(V, axis=0) / h
    m = np.zeros_like(V)
    a, b = d[:-1], d[1:]
    m[1:-1] = np.where(a * b <= 0, 0, 2 * a * b / np.where(np.abs(a + b) < 1e-12, 1e-12, a + b))
    i = np.clip(np.searchsorted(T, t, side='right') - 1, 0, len(T) - 2)
    u = np.clip((t - T[i]) / h[i, 0], 0, 1)[:, None]
    return ((2 * u ** 3 - 3 * u ** 2 + 1) * V[i] + (u ** 3 - 2 * u ** 2 + u) * h[i] * m[i] + (-2 * u ** 3 + 3 * u ** 2) * V[i + 1] + (u ** 3 - u ** 2) * h[i] * m[i + 1])


def smooth01(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def bump(t, t0, rise, fall):
    return np.where(t < t0, smooth01(1 - (t0 - t) / rise), smooth01(1 - (t - t0) / fall))


def gauss(x, sigma_s):
    """gaussian over time (sigma in seconds) of (n,) or (n, k)"""
    s = sigma_s * FPS
    if s < 0.2:
        return np.array(x, float)
    r = int(np.ceil(s * 3.2))
    g = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    g /= g.sum()
    x = np.asarray(x, float)
    y = x.reshape(len(x), -1)
    out = np.stack([np.convolve(np.pad(y[:, k], r, mode='edge'), g, mode='valid') for k in range(y.shape[1])], -1)
    return out.reshape(x.shape)


def gauss_q(q, sigma_s):
    q = np.array(q, float)
    for i in range(1, len(q)):
        if (q[i] * q[i - 1]).sum() < 0:
            q[i] = -q[i]
    return qnorm(gauss(q, sigma_s))
