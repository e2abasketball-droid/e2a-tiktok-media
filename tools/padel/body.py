"""E2A Padel Studio: body engine. Controllable, reproducible padel motion on the E2A 27-bone rig (e2a.anim/v1, the format the
Graphics Engine renders). Nothing here is generated video: every frame is solved from authored intent.

Per player and frame the author gives intent channels:
  pelvis position, facing yaw, trunk lean, chest twist, side bend   (keyed, monotone cubic, no overshoot)
  footsteps (planted anchors; swing arcs between them)              -> foot locking by construction, IK legs (2-bone, knee pole)
  paddle frame (face centre C, handle->head axis A, face normal N)  -> right hand rotation from the grip, IK arm to the wrist
  left hand target (throat of the paddle, the ball, balance)        -> IK arm
  look target                                                       -> head / neck share of the turn
Strokes are keyed in the body frame and pulled onto the ball on the contact frame (the paddle face centre is exactly where
the ball is minus radius + half thickness, same frame).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'gev2'))
sys.path.insert(0, os.path.join(HERE, '..', 'gev2', 'motion'))
from anim import BONES, Rig, qmul, qconj, qrot, qnorm  # noqa: E402
from mx import align, unit, axang  # noqa: E402

FPS = 60
RIG = Rig.get('e2a-off-v32')
IX = RIG.index
UP = np.array([0, 0, 1.0])
PADDLE_GRIP_TO_FACE = 0.215     # m, grip centre to face centre (45.5 cm bat, 26 cm wide, 3.8 cm thick)
PADDLE_HALF_T = 0.019


# ------------------------------------------------------------------ keyed channels
def mono_cubic(keys, t):
    """monotone cubic (Fritsch-Carlson) through keys [(t, value or vector)], held at the ends"""
    ks = sorted(keys, key=lambda k: k[0])
    T = np.array([k[0] for k in ks], float)
    V = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in ks])
    t = np.atleast_1d(np.asarray(t, float))
    out = np.zeros((len(t), V.shape[1]))
    if len(T) == 1:
        out[:] = V[0]
        return out
    d = np.diff(V, axis=0) / np.diff(T)[:, None]
    m = np.zeros_like(V)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(T) - 1):
        a, b = d[i - 1], d[i]
        m[i] = np.where(a * b <= 0, 0, 2 * a * b / np.where(np.abs(a + b) < 1e-12, 1e-12, a + b))
    # flat ends feel better for authored motion
    m[0] = 0
    m[-1] = 0
    for j, x in enumerate(t):
        if x <= T[0]:
            out[j] = V[0]
            continue
        if x >= T[-1]:
            out[j] = V[-1]
            continue
        i = np.searchsorted(T, x) - 1
        h = T[i + 1] - T[i]
        u = (x - T[i]) / h
        h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
        out[j] = h00 * V[i] + h10 * h * m[i] + h01 * V[i + 1] + h11 * h * m[i + 1]
    return out


def smooth01(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def bump(t, t0, rise, fall):
    """0 .. 1 .. 0 window around t0 (smooth)"""
    return np.where(t < t0, smooth01(1 - (t0 - t) / rise), smooth01(1 - (t - t0) / fall))


def _smooth(x, sigma):
    r = int(np.ceil(sigma * 3.2))
    g = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    return np.convolve(np.pad(x, r, mode='edge'), g / g.sum(), mode='valid')


def _smooth_q(q, sigma):
    """gaussian over time on rotations: a hand that has to turn over does it in a tenth of a second, not in one frame"""
    q = q.copy()
    for i in range(1, len(q)):
        if (q[i] * q[i - 1]).sum() < 0:
            q[i] = -q[i]
    return qnorm(np.stack([_smooth(q[:, k], sigma) for k in range(4)], -1))


def _dilate(x, k):
    p = np.pad(x, k, mode='edge')
    return np.max([p[j:j + len(x)] for j in range(2 * k + 1)], axis=0)


# ------------------------------------------------------------------ rest-pose geometry
def _rest():
    h, J, fg = RIG.head, RIG.restJoints, RIG.fingers
    r = {}
    for s in 'LR':
        up = h[IX[f'forearm.{s}']] - h[IX[f'upperarm.{s}']]
        fo = h[IX[f'hand.{s}']] - h[IX[f'forearm.{s}']]
        hinge = unit(np.cross(up, fo))
        r[f'upperarm.{s}'] = (up, hinge)
        r[f'forearm.{s}'] = (fo, hinge)
        hd = np.array(fg[s]['K']) - np.array(fg[s]['W'])
        r[f'hand.{s}'] = (hd, np.array(fg[s]['palmN']))
        th = h[IX[f'shin.{s}']] - h[IX[f'thigh.{s}']]
        sh = h[IX[f'foot.{s}']] - h[IX[f'shin.{s}']]
        pole = np.array([0, -1.0, 0])
        r[f'thigh.{s}'] = (th, unit(np.cross(pole, th)))
        r[f'shin.{s}'] = (sh, unit(np.cross(pole, sh)))
        b, he = J[f'ball{s}'], J[f'heel{s}']
        r[f'foot.{s}'] = (b - he, UP)
        r[f'toe.{s}'] = (b - he, UP)
    for n in ('hips', 'spine', 'chest', 'neck', 'head'):
        i = IX[n]
        r[n] = (RIG.tail[i] - RIG.head[i], np.array([1.0, 0, 0]))   # +x = left side at rest
    return r


REST = _rest()
L_UP = np.linalg.norm(REST['upperarm.R'][0])
L_FO = np.linalg.norm(REST['forearm.R'][0])
L_TH = np.linalg.norm(REST['thigh.R'][0])
L_SH = np.linalg.norm(REST['shin.R'][0])
ANKLE_H = RIG.head[IX['foot.R']][2]
FG = RIG.fingers


def paddle_rest(s='R'):
    """paddle frame attached to the rest hand (rig units): grip point, axis A (handle -> head), face normal N.
    Continental grip: handle across the palm, head out on the thumb side, 60 deg from the line of the hand."""
    f = FG[s]
    W_, K_, TB = np.array(f['W']), np.array(f['K']), np.array(f['TB'])
    palm, pn = np.array(f['palm']), unit(np.array(f['palmN']))
    hd = unit(K_ - W_)
    thumb_side = TB - palm
    thumb_side = unit(thumb_side - (thumb_side @ hd) * hd - (thumb_side @ pn) * pn)
    A = unit(thumb_side * 0.87 + hd * 0.50)
    N = unit(pn - (pn @ A) * A)
    grip = palm + pn * 0.012 + hd * 0.012
    return grip, A, N


PAD_GRIP, PAD_A, PAD_N = paddle_rest('R')


def hand_change(A, N, s='R'):
    """world rotation CHANGE of the hand so that the rest paddle frame (PAD_A, PAD_N) becomes (A, N)"""
    return align(PAD_A, PAD_N, A, N)


# ------------------------------------------------------------------ IK
def two_bone(a, t, l1, l2, pole):
    """joint position of a two-bone chain from a (root) towards t, bending towards pole; clamps reach"""
    d = t - a
    L = np.linalg.norm(d, axis=-1, keepdims=True)
    Lc = np.clip(L, abs(l1 - l2) + 1e-3, (l1 + l2) * 0.9995)
    dn = d / np.maximum(L, 1e-9)
    t2 = a + dn * Lc
    x = (l1 ** 2 - l2 ** 2 + Lc ** 2) / (2 * Lc)
    y = np.sqrt(np.maximum(l1 ** 2 - x ** 2, 0))
    p = pole - (pole * dn).sum(-1, keepdims=True) * dn
    p = unit(p)
    return a + dn * x + p * y, t2, (L[..., 0] > (l1 + l2) * 0.9995)


class Body:
    """one player's intent over n frames"""

    def __init__(self, pid, team, n, sc, hand='R', label=''):
        self.pid, self.team, self.n, self.sc, self.hand, self.label = pid, team, n, sc, hand, label
        self.t = np.arange(n) / FPS
        z = np.zeros(n)
        self.pel = np.zeros((n, 3))
        self.yaw = z.copy()          # facing angle: forward = (cos yaw, sin yaw)
        self.lean = z.copy()         # forward pitch of the trunk (rad)
        self.twist = z.copy()        # chest yaw relative to pelvis (+ = turns left)
        self.side = z.copy()         # side bend (+ = towards the left)
        self.feet = {s: np.zeros((n, 3)) for s in 'LR'}
        self.fyaw = {s: z.copy() for s in 'LR'}
        self.heel = {s: z.copy() for s in 'LR'}
        self.support = {s: np.ones(n) for s in 'LR'}
        self.C = np.zeros((n, 3))
        self.A = np.zeros((n, 3))
        self.N = np.zeros((n, 3))
        self.lh = np.zeros((n, 3))   # left hand target
        self.lh_palm = np.zeros((n, 3))   # left palm normal wish
        self.look = np.zeros((n, 3))
        self.lh_dir = None
        self.exact = np.zeros(n)     # 1 = the face normal is given by the ball (contact), 0 = free to be comfortable
        self.elbow_pole_R = np.zeros((n, 3))
        self.elbow_pole_L = np.zeros((n, 3))
        self.hands = {'grip.R': np.full(n, 0.0), 'fist.R': np.full(n, 1.0), 'grip.L': np.full(n, 0.35), 'open.L': np.full(n, 0.25)}
        self.tags = ['ready'] * n

    # frame helpers -----------------------------------------------------------
    def fwd(self, yaw=None):
        y = self.yaw if yaw is None else yaw
        return np.stack([np.cos(y), np.sin(y), np.zeros_like(y)], -1)

    def right(self, yaw=None):
        f = self.fwd(yaw)
        return np.stack([f[..., 1], -f[..., 0], np.zeros_like(f[..., 0])], -1)

    def local(self, r, f, h, yaw=None, at=None):
        """body-frame point (right, forward, height above floor) -> world"""
        at = self.pel if at is None else at
        R, F = self.right(yaw), self.fwd(yaw)
        base = at.copy()
        base[..., 2] = 0
        return base + R * np.asarray(r)[..., None] + F * np.asarray(f)[..., None] + UP * np.asarray(h)[..., None]

    def ldir(self, r, f, h, yaw=None):
        R, F = self.right(yaw), self.fwd(yaw)
        return unit(R * np.asarray(r)[..., None] + F * np.asarray(f)[..., None] + UP * np.asarray(h)[..., None])

    # feet ----------------------------------------------------------------------
    def plan_feet(self, steps, start):
        """steps: list of (foot, t_lift, t_land, (x, y), yaw, lift_h); start: {'L': ((x, y), yaw), 'R': ...}"""
        t = self.t
        for s in 'LR':
            (x, y), fy = start[s]
            self.feet[s][:] = [x, y, 0]
            self.fyaw[s][:] = fy
        for s in 'LR':
            own = sorted([st for st in steps if st[0] == s], key=lambda k: k[1])
            (px, py), pyaw = start[s]
            for (_, t0, t1, (x, y), fy, lh) in own:
                i0, i1 = int(round(t0 * FPS)), int(round(t1 * FPS))
                u = smooth01((t[i0:i1 + 1] - t0) / max(1e-6, t1 - t0))
                self.feet[s][i0:i1 + 1, 0] = px + (x - px) * u
                self.feet[s][i0:i1 + 1, 1] = py + (y - py) * u
                self.feet[s][i0:i1 + 1, 2] = lh * np.sin(np.pi * np.clip((t[i0:i1 + 1] - t0) / max(1e-6, t1 - t0), 0, 1))
                self.fyaw[s][i0:i1 + 1] = pyaw + (((fy - pyaw + np.pi) % (2 * np.pi)) - np.pi) * u
                self.support[s][i0:i1 + 1] = 0
                self.support[s][i0] = self.support[s][i1] = 0.5
                self.feet[s][i1 + 1:] = [x, y, 0]
                self.fyaw[s][i1 + 1:] = fy
                # heel peels before the lift, toe-first landing is ignored (padel: flat landings)
                stride = float(np.hypot(x - px, y - py))
                peak = np.clip(0.18 + 0.62 * stride, 0.12, 0.95)
                pre = (t >= t0 - 0.11) & (t < t0)
                self.heel[s][pre] = np.maximum(self.heel[s][pre], peak * smooth01((t[pre] - (t0 - 0.11)) / 0.11) ** 1.4)
                mid = (t >= t0) & (t <= t1)
                um = (t[mid] - t0) / (t1 - t0)
                self.heel[s][mid] = np.maximum(self.heel[s][mid], peak * (1 - smooth01(um / 0.72)))
                px, py, pyaw = x, y, fy

    def _ankle(self, s, heel):
        """ankle point and foot rotation change for the planted (or swinging) foot with this heel lift"""
        n, sc = self.n, self.sc
        fy = self.fyaw[s]
        ff = np.stack([np.cos(fy), np.sin(fy), np.zeros(n)], -1)
        fl = unit(np.cross(UP, ff))
        fdir = unit(ff * np.cos(heel)[:, None] - UP * np.sin(heel)[:, None])
        J = RIG.restJoints
        ball_r, heel_r, ank_r = J[f'ball{s}'], J[f'heel{s}'], RIG.head[IX[f'foot.{s}']]
        mid_r = (ball_r + heel_r) / 2
        c = align(np.broadcast_to(REST[f'foot.{s}'][0], (n, 3)), np.broadcast_to(UP, (n, 3)), fdir, unit(np.cross(fdir, fl)))
        # the ball of the foot stays where the flat foot has it: the heel turns around it
        flat = align(np.broadcast_to(REST[f'foot.{s}'][0], (n, 3)), np.broadcast_to(UP, (n, 3)), ff, np.broadcast_to(UP, (n, 3)))
        r = np.broadcast_to((ball_r - mid_r) * sc, (n, 3))
        anchor = self.feet[s] + qrot(flat, r) - qrot(c, r)
        return anchor + qrot(c, np.broadcast_to((ank_r - mid_r) * sc, (n, 3))), c, ff, fl

    def _fit_legs(self, q, H):
        sc, full = self.sc, (L_TH + L_SH) * self.sc
        g = np.exp(-0.5 * (np.arange(-9, 10) / 3.0) ** 2)
        g /= g.sum()
        sm = lambda x: np.convolve(np.pad(x, 9, mode='edge'), g, mode='valid')
        for s in 'LR':
            hip = H[:, IX[f'thigh.{s}']]
            for _ in range(3):
                a, *_r = self._ankle(s, self.heel[s])
                need = np.linalg.norm(hip - a, axis=-1) - 0.975 * full
                self.heel[s] = np.clip(np.maximum(self.heel[s], sm(np.maximum(0, self.heel[s] + np.maximum(need, 0) / (0.17 * sc)))), 0, 1.05)
        drop = np.zeros(self.n)
        for s in 'LR':
            hip = H[:, IX[f'thigh.{s}']]
            a, *_r = self._ankle(s, self.heel[s])
            d = hip - a
            lim = 0.988 * full
            h2 = np.maximum(lim ** 2 - (d[:, :2] ** 2).sum(-1), 0.01)
            drop = np.maximum(drop, d[:, 2] - np.sqrt(h2))
        drop = np.maximum(drop, 0)
        if drop.max() > 1e-4:
            m = np.maximum.reduce([np.roll(drop, k) for k in range(-4, 5)])
            self.pel_drop = np.maximum(sm(m), drop)
            self.pel = self.pel - UP * self.pel_drop[:, None]
            H = RIG.fk(q, self.pel, sc)
        return H

    # solve -----------------------------------------------------------------------
    def solve(self):
        n, sc = self.n, self.sc
        q = np.zeros((n, len(BONES), 4))
        q[:] = RIG.R
        R = RIG.R
        fw, up = self.fwd(), np.broadcast_to(UP, (n, 3))

        def torso_dir(yaw, lean, side):
            f = self.fwd(yaw)
            r = self.right(yaw)
            u = unit(up * np.cos(lean)[:, None] + f * np.sin(lean)[:, None] - r * np.sin(side)[:, None])
            left = unit(np.cross(u, np.cross(-r, u)) * -1)  # left axis orthogonal to u
            left = unit(-r - (-r * u).sum(-1, keepdims=True) * u)
            return u, left, f

        # trunk chain: hips (pelvis yaw), spine (1/3 twist), chest (full twist), neck/head (look)
        shares = {'hips': (0.0, 0.25, 0.3), 'spine': (0.45, 0.6, 0.7), 'chest': (1.0, 1.0, 1.0)}
        chg = {}
        for name, (tw, ln, sd) in shares.items():
            u, left, _ = torso_dir(self.yaw + self.twist * tw, self.lean * ln, self.side * sd)
            d0, s0 = REST[name]
            # rest bone directions tilt forward a little: keep that tilt relative to the new up
            c = align(np.broadcast_to(UP, (n, 3)), np.broadcast_to([1.0, 0, 0], (n, 3)), u, left)
            chg[name] = c
            q[:, IX[name]] = qmul(c, np.broadcast_to(R[IX[name]], (n, 4)))
        H = RIG.fk(q, self.pel, sc)
        # head: look at target, limited share over the chest
        neck_p = H[:, IX['neck']]
        look = unit(self.look - neck_p - np.array([0, 0, 0.12]))
        look = unit(np.stack([_smooth(look[:, k], 5.0) for k in range(3)], -1))      # the head follows a struck ball in about a tenth of a second
        cf = qrot(chg['chest'], np.broadcast_to([0, -1.0, 0], (n, 3)))
        lf = unit(look * np.array([1, 1, 0.6]))
        for name, k in (('neck', 0.45), ('head', 1.0)):
            f = unit(cf * (1 - k) + lf * k)
            f[:, 2] = np.clip(f[:, 2], -0.55, 0.45)
            f = unit(f)
            left = unit(np.cross(UP, f))
            u = unit(np.cross(f, left))
            c = align(np.broadcast_to([0, -1.0, 0], (n, 3)), np.broadcast_to([1.0, 0, 0], (n, 3)), f, left)
            q[:, IX[name]] = qmul(c, np.broadcast_to(R[IX[name]], (n, 4)))
        for s in 'LR':
            q[:, IX[f'clavicle.{s}']] = qmul(chg['chest'], np.broadcast_to(R[IX[f'clavicle.{s}']], (n, 4)))
        H = RIG.fk(q, self.pel, sc)
        H = self._fit_legs(q, H)

        # legs
        for s in 'LR':
            hip = H[:, IX[f'thigh.{s}']]
            ankle, c_foot, ff, fl = self._ankle(s, self.heel[s])
            pole = unit(ff * 0.8 + fw * 0.4 + (fl * (1 if s == 'L' else -1)) * 0.15)
            knee, ank2, over = two_bone(hip, ankle, L_TH * sc, L_SH * sc, pole)
            self.leg_over = getattr(self, 'leg_over', {})
            self.leg_over[s] = over
            th_d, sh_d = knee - hip, ank2 - knee
            c = align(np.broadcast_to(REST[f'thigh.{s}'][0], (n, 3)), np.broadcast_to(REST[f'thigh.{s}'][1], (n, 3)), th_d, unit(np.cross(pole, th_d)))
            q[:, IX[f'thigh.{s}']] = qmul(c, np.broadcast_to(R[IX[f'thigh.{s}']], (n, 4)))
            c = align(np.broadcast_to(REST[f'shin.{s}'][0], (n, 3)), np.broadcast_to(REST[f'shin.{s}'][1], (n, 3)), sh_d, unit(np.cross(pole, sh_d)))
            q[:, IX[f'shin.{s}']] = qmul(c, np.broadcast_to(R[IX[f'shin.{s}']], (n, 4)))
            q[:, IX[f'foot.{s}']] = qmul(c_foot, np.broadcast_to(R[IX[f'foot.{s}']], (n, 4)))
            # toes stay flat on the floor under a lifted heel and follow the foot in the air
            tp = _smooth(self.heel[s] * smooth01(self.feet[s][:, 2] / 0.05) * 0.8, 2.0)
            tdir = unit(ff * np.cos(tp)[:, None] - UP * np.sin(tp)[:, None])
            c_toe = align(np.broadcast_to(REST[f'toe.{s}'][0], (n, 3)), np.broadcast_to(UP, (n, 3)), tdir, unit(np.cross(tdir, fl)))
            q[:, IX[f'toe.{s}']] = qmul(c_toe, np.broadcast_to(R[IX[f'toe.{s}']], (n, 4)))
        H = RIG.fk(q, self.pel, sc)

        # right arm: paddle -> hand -> wrist -> IK
        raw = self.A.copy(), self.N.copy()
        self.pull = np.zeros(n)
        for _again in range(2):
            self.A, self.N = raw
            self._comfort(H)
            for _ in range(3):      # an authored path that runs out of the arm is pulled in smoothly (never on the contact frames)
                wrist_R, cH = self._wrist_R()
                H = self._girdle(q, chg['chest'], 'R', wrist_R, H)
                sh = H[:, IX['upperarm.R']]
                d = wrist_R - sh
                L = np.linalg.norm(d, axis=-1)
                far = _smooth(_dilate(np.maximum(0, L - 0.975 * (L_UP + L_FO) * sc), 6), 4.0) * (1 - self.exact)
                self.C = self.C - d / L[:, None] * far[:, None]
                self.pull += far
            wrist_R, cH = self._wrist_R()
            self.elbow_pole_R = self._clear(H, 'R', wrist_R, self.elbow_pole_R)
            if np.abs(self.swing['R']).max() < 0.15:
                break               # else once more: with the elbow in its new place the wrist looks again for its most comfortable angle
        self._arm(q, H, 'R', wrist_R, cH, self.elbow_pole_R)
        # left arm: the hand continues the line of the forearm, the palm turns towards its wish
        palm_L = np.array(FG['L']['palm'])
        lp = unit(self.lh_palm)
        H = self._girdle(q, chg['chest'], 'L', self.lh, H)
        sh = H[:, IX['upperarm.L']]
        d = self.lh - sh
        L = np.linalg.norm(d, axis=-1)
        lim, soft = (L_UP + L_FO) * sc * 0.97 + 0.07 * sc, 0.12 * sc        # palm distance with an almost straight arm
        x = np.maximum(0, L - (lim - soft))
        self.lh = sh + d / L[:, None] * (np.minimum(L, lim - soft) + soft * (1 - np.exp(-x / soft)))[:, None]
        d = unit(self.lh - sh)
        for _ in range(4):
            cL = _smooth_q(align(np.broadcast_to(REST['hand.L'][0], (n, 3)), np.broadcast_to(REST['hand.L'][1], (n, 3)), d, lp), 5.0)
            wrist_L = self.lh - qrot(cL, np.broadcast_to((palm_L - RIG.head[IX['hand.L']]) * sc, (n, 3)))
            el, wr, _o = two_bone(sh, wrist_L, L_UP * sc, L_FO * sc, self.elbow_pole_L)
            d = unit(unit(wr - el) + unit(self.lh_dir) * 0.35 if self.lh_dir is not None else wr - el)
        self.elbow_pole_L = self._clear(H, 'L', wrist_L, self.elbow_pole_L)
        self._arm(q, H, 'L', wrist_L, cL, self.elbow_pole_L)
        self.q = qnorm(q)
        self.H = RIG.fk(self.q, self.pel, sc)
        return self.q

    def _wrist_R(self):
        cH = hand_change(self.A, self.N)
        off = qrot(cH, np.broadcast_to((PAD_GRIP - RIG.head[IX['hand.R']]) * self.sc, (self.n, 3)))
        return self.C - self.A * PADDLE_GRIP_TO_FACE - off, cH

    def _girdle(self, q, c_chest, s, target, H):
        """the shoulder blade follows a long reach: the clavicle turns up to 14 deg towards the hand"""
        n, sc = self.n, self.sc
        i, j = IX[f'clavicle.{s}'], IX[f'upperarm.{s}']
        base = qmul(c_chest, np.broadcast_to(RIG.R[i], (n, 4)))
        q[:, i] = base
        H0 = RIG.fk(q, self.pel, sc)
        a, b = H0[:, i], H0[:, j]
        d = target - b
        k = _smooth(smooth01((np.linalg.norm(d, axis=-1) / ((L_UP + L_FO) * sc) - 0.62) / 0.40), 3.0) * 0.25
        ax = np.cross(unit(b - a), unit(d))
        q[:, i] = qnorm(qmul(axang(unit(ax + 1e-9), k * np.minimum(1, np.linalg.norm(ax, axis=-1))), base))
        return RIG.fk(q, self.pel, sc)

    def trunk_gap(self, H, P):
        """signed distance (m, about) of points P (n, k, 3) to the skin of the trunk: an ellipse 37 x 27 cm (measured on the shirt of the
        athletes, rig size) that turns from the hips to the shoulders; negative = inside"""
        sc = self.sc
        a, z = H[:, IX['hips']], H[:, IX['neck']]
        u = unit(z - a)
        h = ((P - a[:, None]) * u[:, None]).sum(-1) / np.linalg.norm(z - a, axis=-1)[:, None]
        k = np.clip(h / 0.65, 0, 1)[..., None]
        r = (H[:, IX['thigh.R']] - H[:, IX['thigh.L']])[:, None] * (1 - k) + (H[:, IX['upperarm.R']] - H[:, IX['upperarm.L']])[:, None] * k * 0.5
        r = unit(r - (r * u[:, None]).sum(-1, keepdims=True) * u[:, None])
        f = np.cross(np.broadcast_to(u[:, None], r.shape), r)
        d = P - (a[:, None] + u[:, None] * (h * np.linalg.norm(z - a, axis=-1)[:, None])[..., None])
        x, y = (d * r).sum(-1) / (0.187 * sc), ((d * f).sum(-1) / sc - 0.035) / 0.135
        rho = np.sqrt(x ** 2 + y ** 2)
        g = np.linalg.norm(np.stack([x * 0.187, y * 0.135], -1), axis=-1) * sc * (1 - 1 / np.maximum(rho, 1e-3))
        return np.where((h < 0.02) | (h > 0.86), 1.0, g)

    def arm_gap(self, H, s, el, wr):
        """smallest distance of the skin of the forearm and of the lower half of the upper arm to the trunk"""
        sh = H[:, IX[f'upperarm.{s}']]
        k = np.linspace(0, 1, 9)[None, :, None]
        fo = self.trunk_gap(H, el[:, None] * (1 - k) + wr[:, None] * k) - 0.040 * self.sc
        k = np.linspace(0.6, 1, 4)[None, :, None]
        up = self.trunk_gap(H, sh[:, None] * (1 - k) + el[:, None] * k) - 0.040 * self.sc
        return np.minimum(fo.min(1), up.min(1))

    def _clear(self, H, s, wrist, pole):
        """the elbow swings around the line shoulder-wrist, as little and as smoothly as possible, until the arm is outside the trunk
        (the hand does not move). Frames with a free arm keep the authored elbow."""
        n, sc = self.n, self.sc
        sh = H[:, IX[f'upperarm.{s}']]
        ax = unit(wrist - sh)
        p0 = unit(pole - (pole * ax).sum(-1, keepdims=True) * ax)
        phi = np.radians(np.arange(-130, 131, 6.5))
        turned = lambda f: p0 * np.cos(f)[:, None] + np.cross(ax, p0) * np.sin(f)[:, None]
        gap = np.zeros((n, len(phi)))
        for k, f in enumerate(phi):
            el, wr, _ = two_bone(sh, wrist, L_UP * sc, L_FO * sc, turned(np.full(n, f)))
            gap[:, k] = self.arm_gap(H, s, el, wr)
        pen = np.maximum(0, -0.008 - gap)          # the cloth gives way a little
        cost = (pen / 0.012) ** 2 * 3 + (phi / 0.9) ** 2 * 0.25
        step = (phi[:, None] - phi[None]) ** 2 * 45.0
        best, back = cost[0].copy(), np.zeros((n, len(phi)), int)
        for i in range(1, n):
            c = best[:, None] + step
            back[i] = c.argmin(0)
            best = c.min(0) + cost[i]
        k, path = int(best.argmin()), np.zeros(n, int)
        for i in range(n - 1, -1, -1):
            path[i] = k
            k = back[i, k]
        self.swing = getattr(self, 'swing', {})
        self.swing[s] = _smooth(phi[path], 4.0)
        return turned(self.swing[s])

    def _comfort(self, H):
        """the author gives the path of the paddle face and roughly how it looks; the wrist decides the rest. Around every authored
        orientation the paddle may turn about its normal (th) and about its axis (ph); a path through time with the least wrist bend,
        forearm twist and deviation is found (Viterbi) and smoothed. Where `exact` is 1 the normal is not touched."""
        n, sc = self.n, self.sc
        th = np.radians(np.arange(-80, 81, 10.0))
        ph = np.radians(np.arange(-60, 61, 15.0))
        TH, PH = [x.ravel() for x in np.meshgrid(th, ph, indexing='ij')]
        K = len(TH)
        sh = H[:, IX['upperarm.R']]
        cost = np.zeros((n, K))
        for k in range(K):
            A, N = self._turned(np.full(n, TH[k]), np.full(n, PH[k]))
            bend, twist, over = self._wrist(sh, A, N)
            cost[:, k] = (bend / 0.60) ** 2 + 6 * np.maximum(bend - 0.85, 0) ** 2 + 2.0 * np.maximum(np.abs(twist) - 1.0, 0) ** 2 + (TH[k] / 0.8) ** 2 * (1 + 0.6 * self.exact) + (PH[k] / 0.75) ** 2 * (1 + 60 * self.exact) + 40 * np.minimum(over, 0.3)
        step = ((TH[:, None] - TH[None]) ** 2 + (PH[:, None] - PH[None]) ** 2) * 60.0
        best, back = cost[0].copy(), np.zeros((n, K), int)
        for i in range(1, n):
            c = best[:, None] + step
            back[i] = c.argmin(0)
            best = c.min(0) + cost[i]
        k = int(best.argmin())
        path = np.zeros(n, int)
        for i in range(n - 1, -1, -1):
            path[i] = k
            k = back[i, k]
        g = np.exp(-0.5 * (np.arange(-18, 19) / 5.0) ** 2)
        g /= g.sum()
        sm = lambda x: np.convolve(np.pad(x, 18, mode='edge'), g, mode='valid')
        t1, p1 = sm(TH[path]), sm(PH[path])
        p1 = p1 * (1 - self.exact)
        self.A, self.N = self._turned(t1, p1)
        self.comfort = (t1, p1)

    def _turned(self, th, ph):
        from anim import qrot as rot
        A = rot(axang(self.N, th), self.A)
        return A, rot(axang(A, ph), self.N)

    def _wrist(self, sh, A, N):
        """wrist bend, forearm twist (rad) and missing reach (m) of the right arm for a paddle frame"""
        n, sc = self.n, self.sc
        c = hand_change(A, N)
        wrist = self.C - A * PADDLE_GRIP_TO_FACE - qrot(c, np.broadcast_to((PAD_GRIP - RIG.head[IX['hand.R']]) * sc, (n, 3)))
        el, wr, _ = two_bone(sh, wrist, L_UP * sc, L_FO * sc, self.elbow_pole_R)
        up_d, fo = unit(el - sh), unit(wr - el)
        hd = qrot(c, np.broadcast_to(unit(REST['hand.R'][0]), (n, 3)))
        bend = np.arccos(np.clip((hd * fo).sum(-1), -1, 1))
        hinge = unit(np.cross(up_d, fo) + self.elbow_pole_R * 1e-6)
        cf = align(np.broadcast_to(REST['forearm.R'][0], (n, 3)), np.broadcast_to(REST['forearm.R'][1], (n, 3)), fo, hinge)
        want, now = (qrot(x, np.broadcast_to(REST['hand.R'][1], (n, 3))) for x in (c, cf))
        pw, pn = (unit(v - (v * fo).sum(-1, keepdims=True) * fo) for v in (want, now))
        tw = np.arctan2((np.cross(pn, pw) * fo).sum(-1), (pn * pw).sum(-1))
        return bend, tw, np.linalg.norm(wr - wrist, axis=-1)

    def _arm(self, q, H, s, wrist, c_hand, pole):
        n, sc, R = self.n, self.sc, RIG.R
        sh = H[:, IX[f'upperarm.{s}']]
        el, wr2, over = two_bone(sh, wrist, L_UP * sc, L_FO * sc, pole)
        setattr(self, f'arm_over_{s}', over)
        up_d, fo_d = el - sh, wr2 - el
        hinge = unit(np.cross(up_d, fo_d))
        straight = np.linalg.norm(np.cross(unit(up_d), unit(fo_d)), axis=-1) < 0.05
        hinge = np.where(straight[:, None], unit(np.cross(up_d, pole)), hinge)
        c = align(np.broadcast_to(REST[f'upperarm.{s}'][0], (n, 3)), np.broadcast_to(REST[f'upperarm.{s}'][1], (n, 3)), up_d, hinge)
        q[:, IX[f'upperarm.{s}']] = qmul(c, np.broadcast_to(R[IX[f'upperarm.{s}']], (n, 4)))
        # forearm: hinge frame, then half of the twist the hand needs (pronation / supination shared by forearm and wrist)
        cf = align(np.broadcast_to(REST[f'forearm.{s}'][0], (n, 3)), np.broadcast_to(REST[f'forearm.{s}'][1], (n, 3)), fo_d, hinge)
        ax = unit(fo_d)
        palm_want = qrot(c_hand, np.broadcast_to(REST[f'hand.{s}'][1], (n, 3)))
        palm_now = qrot(cf, np.broadcast_to(REST[f'hand.{s}'][1], (n, 3)))
        pw = unit(palm_want - (palm_want * ax).sum(-1, keepdims=True) * ax)
        pn = unit(palm_now - (palm_now * ax).sum(-1, keepdims=True) * ax)
        ang = np.unwrap(np.arctan2((np.cross(pn, pw) * ax).sum(-1), (pn * pw).sum(-1)))
        ang -= 2 * np.pi * np.round(np.median(ang) / (2 * np.pi))
        cf = qmul(axang(ax, ang * 0.6), cf)
        q[:, IX[f'forearm.{s}']] = qmul(cf, np.broadcast_to(R[IX[f'forearm.{s}']], (n, 4)))
        self.wrist_twist = getattr(self, 'wrist_twist', {})
        self.wrist_twist[s] = ang * 0.4
        q[:, IX[f'hand.{s}']] = qmul(c_hand, np.broadcast_to(R[IX[f'hand.{s}']], (n, 4)))
        for fn in ('fingers1', 'fingers2', 'thumb'):
            q[:, IX[f'{fn}.{s}']] = qmul(c_hand, np.broadcast_to(R[IX[f'{fn}.{s}']], (n, 4)))
        self.reach_err = getattr(self, 'reach_err', {})
        self.reach_err[s] = np.linalg.norm(wr2 - wrist, axis=-1)

    # derived ---------------------------------------------------------------------
    def joints(self):
        q, H, sc = self.q, self.H, self.sc
        J = {}
        for s in 'LR':
            J['heel' + s] = RIG.point(q, H, sc, f'foot.{s}', RIG.restJoints[f'heel{s}'])
            J['toe' + s] = RIG.point(q, H, sc, f'foot.{s}', RIG.restJoints[f'ball{s}'])
            J['palm' + s] = RIG.point(q, H, sc, f'hand.{s}', np.array(FG[s]['palm']))
            J['wr' + s] = H[:, IX[f'hand.{s}']]
            J['el' + s] = H[:, IX[f'forearm.{s}']]
            J['sh' + s] = H[:, IX[f'upperarm.{s}']]
            J['kn' + s] = H[:, IX[f'shin.{s}']]
            J['an' + s] = H[:, IX[f'foot.{s}']]
            J['hip' + s] = H[:, IX[f'thigh.{s}']]
        J['head'] = H[:, IX['head']]
        J['pelvis'] = H[:, IX['hips']]
        J['chest'] = H[:, IX['chest']]
        return J

    def paddle_world(self):
        """paddle frame as drawn from the SOLVED hand (what the renderer shows): face centre, axis, normal"""
        q, H, sc = self.q, self.H, self.sc
        ch = qmul(q[:, IX['hand.R']], qconj(np.broadcast_to(RIG.R[IX['hand.R']], (self.n, 4))))
        A = qrot(ch, np.broadcast_to(PAD_A, (self.n, 3)))
        N = qrot(ch, np.broadcast_to(PAD_N, (self.n, 3)))
        grip = H[:, IX['hand.R']] + qrot(ch, np.broadcast_to((PAD_GRIP - RIG.head[IX['hand.R']]) * sc, (self.n, 3)))
        return grip + A * PADDLE_GRIP_TO_FACE, A, N, grip
