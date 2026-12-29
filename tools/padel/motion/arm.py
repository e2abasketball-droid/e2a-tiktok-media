"""E2A Padel Studio · motion: the arm as one smooth movement.

An arm has seven joint angles (shoulder 3, elbow, forearm turn, wrist 2). Instead of asking inverse kinematics for a pose on every frame (elbows
that flip, wrists that twist), the whole take is one least-squares problem: the angles of all frames together follow the authored path of the tool
as well as they can (soft), pass exactly through the contacts with the ball, stay inside human joint limits, keep the arm and the racket out of the
body, and move with the least jerk. The racket is a rigid extension of the closed hand (rig 'grip'), so it cannot slide or leave it.

Gauss-Newton with a block-banded normal matrix: 1300 frames x 7 angles in a few seconds."""
import numpy as np
from scipy.linalg import solveh_banded

from skeleton import FPS, bc, logq, qconj, qmul, qnorm, qrot, rotvec, unit

R_ = np.radians
#            elbow flexion      forearm turn        wrist palm/back     wrist thumb/little finger (relative to the rest pose, tool hand)
LIM = {'e': (R_(12), R_(142)), 'p': (R_(-82), R_(82)), 'f': (R_(-52), R_(52)), 'd': (R_(-30), R_(28))}
IDLE = {'e': R_(85), 'p': 0.0, 'f': 0.0, 'd': 0.0}


class Arm:
    def __init__(self, sk, tool, c_chest, c_head, H):
        """H = heads of the bones with trunk and legs solved (arms at rest on the chest)"""
        self.sk, self.t = sk, sk.tool[tool]
        s = self.s = self.t['side']
        self.sg = 1.0 if s == 'R' else -1.0
        self.n, self.cc, self.ch, self.H = len(H), c_chest, c_head, H
        n, sc, ix, h = self.n, sk.sc, sk.ix, sk.h
        self.p_cl = H[:, ix[f'clavicle.{s}']]
        self.v_cl = (h[ix[f'upperarm.{s}']] - h[ix[f'clavicle.{s}']]) * sc
        self.v_up, self.v_fo = sk.vec[f'upperarm.{s}'] * sc, sk.vec[f'forearm.{s}'] * sc
        self.hw = h[ix[f'hand.{s}']]
        self.v_tool = (self.t['P'] - self.hw) * sc
        self.fo_ax, self.hg = unit(self.v_fo), sk.hinge[s]
        self.hd, self.pn = unit(sk.vec[f'hand.{s}']), unit(sk.F[s]['palmN'])
        self.fx = unit(np.cross(self.pn, self.hd))         # turning about it by + closes the hand towards the palm or the back; sign fixed below
        if qrot(rotvec(self.fx * 0.3), self.hd) @ self.pn < 0:
            self.fx = -self.fx
        self.dv = self.pn - (self.pn @ self.hd) * self.hd
        self.dv = unit(self.dv)
        th = unit(sk.F[s]['TB'] - sk.F[s]['palm'])
        if qrot(rotvec(self.dv * 0.3), self.hd) @ th < 0:
            self.dv = -self.dv                             # + = towards the thumb
        # neutral forearm (thumb up with the elbow bent): the palm looks along the hinge
        pp = unit(self.pn - (self.pn @ self.fo_ax) * self.fo_ax)
        inn = np.array([1.0 if s == 'R' else -1.0, 0, 0])
        hh = self.hg if self.hg @ inn > 0 else -self.hg
        self.p0 = float(np.arctan2(np.cross(pp, hh) @ self.fo_ax, pp @ hh))      # turn that takes the rest palm to neutral
        self.probe = None

    # ------------------------------------------------------------------ forward kinematics (vectorised over frames)
    def fk(self, x):
        """x = (Q (n, 4) upper arm in the chest frame, a (n, 4) elbow flexion, turn from neutral, wrist f, wrist d)"""
        Q, a = x
        n, sk = self.n, self.sk
        ud = qrot(Q, bc(unit(self.v_up), n))                 # upper arm in the chest frame of the rest pose
        r0 = unit(self.v_up)
        cr = np.cross(bc(r0, n), ud)
        ang = np.arctan2(np.linalg.norm(cr, axis=-1), (ud * r0).sum(-1))
        k = 0.30 * np.maximum(0, ang - 0.12) ** 2 / (np.maximum(0, ang - 0.12) + 0.5)      # the shoulder blade follows a raised or reaching arm
        q_cl = rotvec(unit(cr + 1e-12) * k[:, None])
        c_cl = qmul(self.cc, q_cl)
        sh = self.p_cl + qrot(c_cl, bc(self.v_cl, n))
        c_up = qmul(self.cc, Q)
        el = sh + qrot(c_up, bc(self.v_up, n))
        c_f0 = qmul(c_up, rotvec(self.hg * (a[:, :1] - sk.flex0[self.s])))
        wr = el + qrot(c_f0, bc(self.v_fo, n))
        tw = (a[:, 1:2] + self.p0)
        c_ha = qmul(qmul(c_f0, rotvec(self.fo_ax * tw)), qmul(rotvec(self.fx * a[:, 2:3]), rotvec(self.dv * a[:, 3:4])))
        A, N = qrot(c_ha, bc(self.t['A'], n)), qrot(c_ha, bc(self.t['N'], n))
        P = wr + qrot(c_ha, self.v_tool if self.v_tool.ndim == 2 else bc(self.v_tool, n))
        return {'c_cl': c_cl, 'c_up': c_up, 'c_f0': c_f0, 'c_ha': c_ha, 'tw': tw, 'sh': sh, 'el': el, 'wr': wr, 'P': P, 'A': A, 'N': N, 'C': P + A * self.t['along'], 'ud': ud}

    def limits(self, x, o):
        """penalties of joint limits, one column each, in radians beyond the limit; the shoulder in the chest frame of the rest pose"""
        Q, a = x
        ud = o['ud']                                             # rest frame: x left, y back, z up
        out = ud[:, 0] * -self.sg                                 # outwards from the trunk
        back = ud[:, 1]
        # turn of the upper arm about its own axis (swing-twist from the rest pose)
        ax = unit(self.v_up)
        tw = 2 * np.arctan2((Q[:, :3] * ax).sum(-1), Q[:, 3])
        tw = (tw + np.pi) % (2 * np.pi) - np.pi
        cols = [np.maximum(0, back - 0.62), np.maximum(0, -out - 0.42), np.maximum(0, np.abs(tw) - R_(78)), np.maximum(0, ud[:, 2] - 0.45)]
        for j, k in enumerate(('e', 'p', 'f', 'd')):
            lo, hi = LIM[k]
            cols.append(np.maximum(0, a[:, j] - hi) + np.minimum(0, a[:, j] - lo))
        return np.stack(cols, -1), tw


def d3(n, w):
    """banded pieces of the third difference penalty; w (n,) weight per frame"""
    c = np.array([-1.0, 3, -3, 1])
    K = {}
    for a in range(4):
        for b in range(a, 4):
            v = K.setdefault(b - a, np.zeros(n))
            for i in range(n - 3):
                v[i + a] += c[a] * c[b] * w[i] ** 2
    return K


def solve(arm, track, contacts=(), clear=(), iters=26, calm=None, prior=1.0, x0=None, log=None, jerk=1.0):
    """track: dict of authored channels: C (n,3), wC (n,); A, wA; N, wN  (wX = 1/tolerance: 1/m and 1/rad)
    contacts: [(frame, C, N, V)] exact. clear: functions(o) -> (n, k) distances that must stay positive (metres)."""
    n = arm.n
    w_j = np.array([1.0, 1.0, 1.0, 0.9, 0.75, 0.8, 0.9]) * jerk
    s3 = (FPS / 24.0) ** 3 * 0.55                      # a movement of 1 rad at about 4 Hz costs of the order of one
    wt = np.ones(n) if calm is None else calm
    K3 = d3(n, wt)
    if x0 is None:
        q0 = align_rest(arm)
        x0 = (np.repeat(q0[None], n, 0), np.tile([IDLE['e'], 0, 0, 0], (n, 1)).astype(float))
    Q, a = x0[0].copy(), x0[1].copy()
    fr = np.array([c[0] for c in contacts], int)
    lam, hist = 1e-3, []

    def local(o, x, ramp):
        cols = [(o['C'] - track['C']) * track['wC'][:, None], (o['A'] - track['A']) * track['wA'][:, None], (o['N'] - track['N']) * track['wN'][:, None]]
        L, tw = arm.limits(x, o)
        cols.append(L * 22.0)
        ang = x[1]
        cols.append(prior * np.stack([0.10 * (ang[:, 0] - R_(80)), 0.35 * ang[:, 1], 0.60 * ang[:, 2], 0.60 * ang[:, 3], 0.45 * tw,
                                      0.55 * (o['ud'][:, 2] + 0.80), 0.35 * (o['ud'][:, 0] * -arm.sg - 0.30)], -1))
        for f in clear:
            cols.append(np.maximum(0, -f(o)) / 0.008)
        r = np.concatenate(cols, -1)
        e = np.zeros((n, 6))
        for i, C, N, V in contacts:
            e[i, :3] = (o['C'][i] - C) / (0.0004 + 0.05 * (1 - ramp))
            if N is not None:
                e[i, 3:] = (o['N'][i] - N) / (0.004 + 0.3 * (1 - ramp))
        return np.concatenate([r, e], -1)

    def smooth_res(Q, a):
        w = logq(qmul(Q[1:], qconj(Q[:-1])))
        r = np.zeros((n, 7))
        r[:n - 3, :3] = w[2:] - 2 * w[1:-1] + w[:-2]
        r[:n - 3, 3:] = a[3:] - 3 * a[2:-1] + 3 * a[1:-2] - a[:-3]
        return r * (wt[:, None] * w_j * s3)

    def vel_res(o):
        return np.array([((o['C'][i + 1] - o['C'][i - 1]) * FPS / 2 - V) / 0.8 if V is not None else np.zeros(3) for i, _, _, V in contacts]).reshape(-1, 3)

    def cost(Q, a, ramp):
        o = arm.fk((Q, a))
        return (local(o, (Q, a), ramp) ** 2).sum() + (smooth_res(Q, a) ** 2).sum() + (vel_res(o) ** 2).sum() * ramp

    H_eps = 1e-5
    for it in range(iters):
        ramp = min(1.0, (it + 1) / 8)
        o = arm.fk((Q, a))
        r0 = local(o, (Q, a), ramp)
        Jm, JC = np.zeros((n, r0.shape[1], 7)), np.zeros((n, 3, 7))
        for k in range(7):
            if k < 3:
                e = np.zeros(3); e[k] = H_eps
                x = (qmul(rotvec(bc(e, n)), Q), a)
            else:
                b = a.copy(); b[:, k - 3] += H_eps
                x = (Q, b)
            o1 = arm.fk(x)
            Jm[:, :, k] = (local(o1, x, ramp) - r0) / H_eps
            JC[:, :, k] = (o1['C'] - o['C']) / H_eps
        M = np.einsum('nri,nrj->nij', Jm, Jm)
        g = np.einsum('nri,nr->ni', Jm, r0)
        ab = np.zeros((28, 7 * n))                    # upper form: ab[27 + i - j, j] = M[i, j]
        for i in range(7):
            for j in range(i, 7):
                ab[27 + i - j, j::7] += M[:, i, j]
        for d, v in K3.items():
            for k in range(7):
                if d == 0:
                    ab[27, k::7] += v * (w_j[k] * s3) ** 2
                else:
                    ab[27 - 7 * d, (k + 7 * d)::7] += v[:n - d] * (w_j[k] * s3) ** 2
        rs = smooth_res(Q, a)[:n - 3] * (wt[:n - 3, None] * w_j * s3)
        gs = np.zeros((n, 7))
        for c, off in zip((-1.0, 3, -3, 1), range(4)):
            gs[off:n - 3 + off] += c * rs
        g = g + gs
        vr = vel_res(o)
        for (i, _, _, V), rr in zip(contacts, vr):
            if V is None:
                continue
            k = FPS / 2 / 0.8 * np.sqrt(ramp)
            Jp, Jq = JC[i + 1] * k, -JC[i - 1] * k
            g[i + 1] += Jp.T @ rr * np.sqrt(ramp)
            g[i - 1] += Jq.T @ rr * np.sqrt(ramp)
            for base, B in ((i + 1, Jp.T @ Jp), (i - 1, Jq.T @ Jq)):
                for p in range(7):
                    for q in range(p, 7):
                        ab[27 + p - q, 7 * base + q] += B[p, q]
            B = Jq.T @ Jp                              # rows i-1, columns i+1
            for p in range(7):
                for q in range(7):
                    ab[27 + (7 * (i - 1) + p) - (7 * (i + 1) + q), 7 * (i + 1) + q] += B[p, q]
        c0 = cost(Q, a, ramp)
        for _ in range(6):
            m = ab.copy()
            m[27] += lam * (1 + m[27])
            dx = -solveh_banded(m, g.ravel(), check_finite=False).reshape(n, 7)
            st = np.minimum(1, 0.35 / np.maximum(np.abs(dx).max(), 1e-9))
            dx = dx * st
            Q1, a1 = qnorm(qmul(rotvec(dx[:, :3]), Q)), a + dx[:, 3:]
            c1 = cost(Q1, a1, ramp)
            if c1 < c0 * (1 + 1e-9):
                Q, a, lam = Q1, a1, max(lam * 0.3, 1e-7)
                break
            lam = max(lam, 1e-6) * 8
        hist.append(c1)
        if it > 9 and abs(c0 - c1) < 1e-4 * c0:
            break
    if log:
        log(f'  arm {arm.s}: {it + 1} iterations, cost {hist[0]:.0f} -> {hist[-1]:.1f}')
    return Q, a


def align_rest(arm):
    """start: elbow beside the ribs, forearm forward"""
    from skeleton import align
    d = unit(np.array([-0.35 * arm.sg, -0.25, -0.9]))
    h = unit(np.cross(d, np.array([0, -1.0, 0.1])))
    return align(unit(arm.v_up), arm.hg, d, h)
