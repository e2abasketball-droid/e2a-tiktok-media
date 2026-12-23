#!/usr/bin/env python3
"""Distance between the SKINS of two athletes (light A4 mesh, metres), frame by frame. Capsules are too coarse to say whether two bodies touch.

    python3 tools/gev2/motion/touch.py x.anim.json --pair O2,X5 [--t0 2.9 --t1 3.7]        trunk gap of the pair per 0.05 s

gap < 0 = one skin is inside the other one. Parts: trunk = pelvis, spine, chest and shoulders; whole body = trunk, head,
upper arms, thighs, shins.
"""
import argparse
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..'))]
from anim import Anim, Rig  # noqa: E402
from meshstrip import Mesh  # noqa: E402
from mx import matrices, qconj, qmul, unit  # noqa: E402

FPS = 60
TRUNK = ('hips', 'spine', 'chest', 'clavicle', 'shoulder')      # shoulder = the first 10 cm of the upper arm: it is where it is, whatever the arm does
UPPER = TRUNK + ('upperarm',)
BODY = UPPER + ('neck', 'head', 'thigh')
LEGS = ('thigh', 'shin', 'foot', 'toe')


class Skin:
    """vertices of one athlete that belong to the given bones (by the heaviest weight), ready to be posed; a rim of the next part closes the patch"""
    cache = {}

    def __init__(self, pid, bones):
        M = Mesh.of(pid)
        top = M.rig.names
        name = np.array([b.split('.')[0] for b in top], dtype=object)[M.j[np.arange(len(M.j)), M.w.argmax(1)]]
        for s in 'LR':
            near = np.linalg.norm(M.v - M.rig.head[M.rig.index[f'upperarm.{s}']], axis=1) < 0.10
            name[(name == 'upperarm') & near] = 'shoulder'
        m = np.array([x in bones for x in name])
        cap = ~m & (cKDTree(M.v[m]).query(M.v)[0] < 0.10)                    # where the patch ends the body goes on: these vertices have no normal and
        name[cap] = 'cap'                                                   # answer only "that is not the trunk any more" (an armpit is not an inside)
        nor = np.where(cap[:, None], 0.0, M.nor)
        m |= cap
        self.v, self.n, self.j, self.w, self.rig, self.part = M.v[m], nor[m], M.j[m], M.w[m], M.rig, name[m]
        self.table = np.zeros((len(self.v), len(top)))                       # weights as one table: vertex x bone
        np.add.at(self.table, (np.repeat(np.arange(len(self.v)), self.j.shape[1]), self.j.ravel()), self.w.ravel())
        self.side = np.array([b.split('.')[1] if '.' in b else '' for b in top])[self.j[np.arange(len(self.j)), self.w.argmax(1)]]

    @classmethod
    def of(cls, pid, bones):
        k = (''.join(c for c in pid if c.isdigit()), bones)
        if k not in cls.cache:
            cls.cache[k] = cls(pid, bones)
        return cls.cache[k]

    def pose(self, q, hips, sc, R):
        """q (27, 4) world rotations of one frame (file convention), hips (3,), rig R of the animation"""
        P = R.fk(q[None], hips[None], sc)[0]
        d = qmul(q, qconj(R.R))
        o = [R.index[b] for b in self.rig.names]
        d, P = d[o], P[o]
        M = matrices(d)
        G = self.table @ np.concatenate([M.reshape(-1, 9), P - np.einsum('bij,bj->bi', M, self.rig.head) * sc], 1)     # one blended matrix per vertex
        turn = G[:, :9].reshape(-1, 3, 3)
        return np.einsum('vij,vj->vi', turn, self.v) * sc + G[:, 9:], unit(np.einsum('vij,vj->vi', turn, self.n))


def signed(va, na, vb, nb):
    """smallest signed distance of two point clouds with normals, and where: (gap, point on a, point on b)"""
    t = cKDTree(vb, balanced_tree=False, compact_nodes=False)

    def ask(a):
        d, i = t.query(va[a], k=3)
        r = va[a][:, None] - vb[i]
        h = (r * nb[i]).sum(-1)
        ins = ((h < 0).sum(1) >= 2) & (d[:, 0] < 0.12)                  # behind the skin of most of its neighbours = inside
        s = np.where(ins, -np.abs(h).min(1), d[:, 0])
        s[~na[a].any(1) | ~nb[i[:, 0]].any(1)] = 9.0                     # one of the two is beyond the edge of the patch
        k = int(s.argmin())
        return float(s[k]), va[a][k], vb[i[k, 0]]
    # no point is closer to b than to the box around b: what lies further off than the best of the nearest ones (and too far to be inside) is not asked
    box = np.linalg.norm(va - np.clip(va, vb.min(0), vb.max(0)), axis=1)
    best = ask(np.argpartition(box, min(96, len(box) - 1))[:96])[0]
    return ask(np.where(box <= max(best, 0.12) + 1e-9)[0] if best < 9 else np.arange(len(va)))


def pair_gap(A, a, b, frames, pa=TRUNK, pb=TRUNK):
    """signed gap per frame between parts pa of player a and pb of player b"""
    out = np.zeros(len(frames))
    pts = np.zeros((len(frames), 3))
    A_, B_ = A.players[a], A.players[b]
    Sa, Sb, Ra, Rb = Skin.of(a, pa), Skin.of(b, pb), Rig.get(A_.rig), Rig.get(B_.rig)
    for x, f in enumerate(frames):
        va, na = Sa.pose(A_.q[f], A_.hips[f], A_.sc, Ra)
        vb, nb = Sb.pose(B_.q[f], B_.hips[f], B_.sc, Rb)
        g1, p1, _ = signed(va, na, vb, nb)
        g2, _, p2 = signed(vb, nb, va, na)
        out[x] = min(g1, g2)
        pts[x] = p1 if g1 <= g2 else p2
    return out, pts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('file')
    ap.add_argument('--pair', required=True)
    ap.add_argument('--t0', type=float, default=0.0)
    ap.add_argument('--t1', type=float, default=1e9)
    a = ap.parse_args()
    A = Anim.load(a.file)
    x, y = a.pair.split(',')
    fr = np.arange(int(a.t0 * FPS), min(A.n, int(a.t1 * FPS) + 1), 3)
    g, p = pair_gap(A, x, y, fr, TRUNK, TRUNK)
    b, _ = pair_gap(A, x, y, fr, BODY + ('shin',), BODY + ('shin',))
    r = np.linalg.norm((A.players[x].hips - A.players[y].hips)[fr, :2], axis=1)
    for i, f in enumerate(fr):
        print(f'{f / FPS:5.2f} s  trunk and shoulders {g[i] * 100:6.1f} cm at height {p[i, 2]:.2f}  whole bodies {b[i] * 100:6.1f} cm  pelvis to pelvis {r[i]:.2f} m')


if __name__ == '__main__':
    main()
