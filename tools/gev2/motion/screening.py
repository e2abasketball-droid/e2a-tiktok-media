"""Contact at a screen: the screener is set wide and low, the defender runs into him, both bodies answer. Everything comes from the skins of the two
athletes (touch.py), the track of the play and the time of the contact; nothing is written per play.

wide_base   one still moment of the screener: feet wider than the shoulders and level, toes and knees out, pelvis over them
take_hit    the screener gives when the other man arrives (hips 5 cm, neck 12 cm, knees 4 cm), stands against it and comes back
step_round  the swinging leg of the defender passes beside the legs of the screener
Meet        the defender: horizontal shift and lean, frame by frame, so that the skins touch (REST) from the contact for HOLD frames and never go deeper
bar_arm     his near arm leads him past the screener, the other one is tucked in
"""
import numpy as np

import impact
from anim import BONES
from behave import reach
from engine import IX, Foot, fk, foot_quat, leg_ik
from mx import axang, gauss, qmul, qz, segdist, smooth01, unit, yaw_of
from plan import FPS, HOLD, bump, dilate
from touch import TRUNK, Skin, signed

REST = 0.004                  # m between the skins while they touch
UP = ('spine', 'chest', 'neck', 'head', 'clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb')
SOLID = TRUNK + ('neck', 'head')
LOW = ('hips', 'thigh', 'shin')


def wide_base(rig, q, h, sc, half=0.40, ahead=0.13, toe=20, knee=34, hip=0.872):
    """q (27, 4), h (3,) of one moment -> the same man on a wide, level base"""
    q, h = q.copy(), h.copy()
    y = float(yaw_of(q[None, 0])[0])
    fw, lf = np.array([np.cos(y), np.sin(y), 0]), np.array([-np.sin(y), np.cos(y), 0])
    H = rig.head[IX['hips']][2] * sc
    h[2] = hip * H + 0.075 * sc                       # compile.py lowers a screener by 0.075 afterwards
    for s, sg in (('L', 1), ('R', -1)):
        T, S, F, B = (IX[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot', 'toe'))
        ft = Foot(rig, s, sc)
        Q, _ = foot_quat(ft, np.array([y + sg * np.radians(toe)]), np.zeros(1), np.zeros(1))
        ball = np.array([h[0], h[1], 0]) + ahead * sc * fw + sg * half * sc * lf
        ball[2] = 0
        from mx import qrot
        ank = ball - qrot(Q, ft.ball[None])[0]
        a = sg * np.radians(knee)
        lq, side = qz(np.array([y + np.pi / 2 + a])), np.array([[-np.sin(y + a), np.cos(y + a), 0]])
        q[T] = qmul(axang(side, np.array([-np.radians(38)])), lq)[0]
        q[S] = qmul(axang(side, np.array([np.radians(30)])), lq)[0]
        q[F] = q[B] = Q[0]
        P = fk(rig, q[None], h[None], sc)
        l1 = np.linalg.norm(rig.head[rig.index[f'shin.{s}']] - rig.head[rig.index[f'thigh.{s}']]) * sc
        l2 = np.linalg.norm(rig.head[rig.index[f'foot.{s}']] - rig.head[rig.index[f'shin.{s}']]) * sc
        (a1, a2), _, _ = leg_ik(q[None, T], q[None, S], P[:, T], P[:, S], P[:, F], ank[None], l1, l2, 0.995)
        q[T], q[S] = a1[0], a2[0]
        q[F] = q[B] = Q[0]
    return q, h


def tilt(qc, axis, ang, pelvis=0.0):
    """the trunk and everything on it turns about a horizontal axis (n, 3) by ang (n,)"""
    qc = qc.copy()
    for i, b in enumerate(BONES):
        r = b.split('.')[0]
        k = {'hips': pelvis, 'spine': 0.5 + 0.4 * pelvis, 'neck': 0.85, 'head': 0.6}.get(r, 1.0) if r in UP or r == 'hips' else 0.0
        if k:
            qc[:, i] = qmul(axang(axis, ang * k), qc[:, i])
    return qc


def chest_over_knees(rig, qc, hips, sc, w, deg=13.0):
    """a set screener: his trunk leans forward by deg against the vertical (slow part of the lean only, the breathing stays)"""
    P = fk(rig, qc, hips, sc)
    y = yaw_of(qc[:, 0])
    fw = np.stack([np.cos(y), np.sin(y)], -1)
    v = P[:, IX['neck']] - P[:, IX['hips']]
    now = gauss(np.arctan2((v[:, :2] * fw).sum(-1), v[:, 2])[:, None], 10)[:, 0]
    return tilt(qc, np.stack([-fw[:, 1], fw[:, 0], np.zeros(len(y))], -1), np.clip(np.radians(deg) - now, -np.radians(14), np.radians(20)) * w)


def take_hit(qc, hips, sc, d, c, back=0.055, deg=8.0, sink=0.038, turn=10.0):
    """the screener takes the load: hips 5 cm, neck about 12 cm back, knees give 4 cm, the shoulder that is hit goes back first; then he stands against it and
    is where he was. d = horizontal direction of the push (2,), c = frame of the contact. Before the foot lock: his feet do not move"""
    n = len(qc)
    d = unit(np.asarray(d, float))
    w = impact.give(n, c, HOLD)
    hips = hips.copy()
    hips[:, :2] += d[None] * (back * sc * w)[:, None]
    x = (np.arange(n) - c + 1) / FPS
    hips[:, 2] -= sink * sc * smooth01(x / 0.09) * (1 - smooth01((x - 0.14) / 0.30))
    y = float(yaw_of(qc[c:c + 1, IX['chest']])[0])
    side = float(np.clip(-(d @ np.array([-np.sin(y), np.cos(y)])) / 0.5, -1, 1))                       # +1: hit on his left
    qc = impact.turn_trunk(qc, qz(np.radians(turn) * side * w))
    return tilt(qc, np.broadcast_to([-d[1], d[0], 0.0], (n, 3)), np.radians(deg) * w), hips


def _gap(rig, q, h, sc, pid, S, frames, parts, other, off=None):
    """signed skin distance of the defender (qc convention) to the posed parts of the screener S[(f, parts)]"""
    K = Skin.of(pid, parts)
    out = np.zeros(len(frames))
    for x, f in enumerate(frames):
        v, m = K.pose(qmul(q[f], rig.R), h[f] + (0 if off is None else off[x]), sc, rig)
        vb, nb = S[f, other]
        out[x] = min(signed(v, m, vb, nb)[0], signed(vb, nb, v, m)[0])
    return out


class Meet:
    """One defender and the screener he runs into. scr = record of the screener in compile.py (final body), c = frame of the contact.
    `apply` moves and leans a body, `solve` corrects shift and lean from the skins of the body it is given (before and after the foot lock)"""

    def __init__(self, rig, qc, hips, sc, pid, scr, c, step=3, arms=False):
        self.rig, self.sc, self.pid, self.c, n = rig, sc, pid, c, len(qc)
        self.f, self.on_id = np.arange(n), scr['q'].id
        self.fr = np.arange(max(0, c - 26), min(n - 1, c + HOLD + 34) + 1, step)
        q2, h2, rs = scr['qc'], scr['hips'], scr['rig']
        part = {SOLID: SOLID + (('upperarm', 'forearm') if arms else ()), LOW: LOW}      # arms (opt-in): his arms, crossed on his front, are part of his volume
        self.S = {(f, p): Skin.of(self.on_id, part[p]).pose(qmul(q2[f], rs.R), h2[f], scr['q'].sc, rs) for p in (SOLID, LOW) for f in self.fr}
        self.u = unit(gauss(unit(h2[:, :2] - hips[:, :2]), 4))                 # from him to the screener
        self.ax = np.stack([-self.u[:, 1], self.u[:, 0], np.zeros(n)], -1)
        self.on = bump(n, c + 1, c + HOLD, 24, 26)                              # weight of the contact
        self.core = (self.f >= c) & (self.f <= c + HOLD)
        y = yaw_of(qc[c:c + HOLD, IX['chest']])
        behind = float((self.u[c:c + HOLD] * np.stack([np.cos(y), np.sin(y)], -1)).sum(-1).mean()) < -0.55
        self.lean_max = np.radians((impact.BEHIND if behind else impact.FRONT)['max'])
        self.s, self.th, self.sh = np.zeros(len(self.fr)), np.zeros(len(self.fr)), np.zeros(n)

    def apply(self, qc, hips):
        allow = np.interp(self.f, self.fr, self.s)                             # further in he would be inside the other man
        sh = np.where(self.core, allow, np.minimum(np.where(allow > 0, allow * self.on, allow), allow))
        sh = gauss(-dilate(-sh, 2)[:, None], 4)[:, 0]                          # the way back starts early enough
        self.sh = sh
        hips = hips.copy()
        hips[:, :2] += self.u * sh[:, None]
        return tilt(qc, self.ax, gauss((np.interp(self.f, self.fr, self.th) * self.on)[:, None], 2)[:, 0], pelvis=0.35), hips

    def gaps(self, qc, hips):
        """skin distances (trunk with head, hips with legs) of a body to the screener at the sample frames"""
        return [_gap(self.rig, qc, hips, self.sc, self.pid, self.S, self.fr, p, p) for p in (SOLID, LOW)]

    def solve(self, qc, hips, gain=1.0):
        """qc, hips = the body as it is now, with the last shift and lean in it"""
        up, low = self.gaps(qc, hips)
        d = np.minimum(up, low) - REST
        d = np.where(d < 0, 2.6, 0.7) * d                                       # the shift is smoothed: a little air is better than one body inside the other
        self.s = np.clip(np.where(self.core[self.fr], self.s, self.sh[self.fr]) + gain * d, -0.34, 0.34)       # outside the contact nothing may add up
        P = fk(self.rig, qc, hips, self.sc)
        v = P[:, IX['neck']] - P[:, IX['hips']]
        now = np.arctan2((v[:, :2] * self.u).sum(-1), v[:, 2])[self.fr]           # lean of his trunk towards the screener
        want = np.arctan((up - d * gain - REST) / 0.46) * gain
        self.th = np.clip(self.th + np.minimum(want, self.lean_max - now), -np.radians(8), np.radians(60))
        return up, low

    def ease(self, qc, hips, rounds=3):
        """after the arms: an arm takes its shoulder with it. What went into the other man goes back by leaning away, pelvis and feet stay"""
        for _ in range(rounds):
            a = np.clip((REST - _gap(self.rig, qc, hips, self.sc, self.pid, self.S, self.fr, SOLID, SOLID)) / 0.46, 0, np.radians(8))
            qc = tilt(qc, self.ax, -gauss(dilate(np.interp(self.f, self.fr, a), 2)[:, None], 3)[:, 0])
        return qc

    def clear_arms(self, qc, hips, scr, rounds=6, most=np.radians(38), near=1.0):
        """opt-in (play flag screenArmClear, Zone Busters 11 seal with a long pin): after all arms, an arm of his that went into the screener (his upper
        arm, forearm and hand against the screener's trunk and arms) swings away about its own shoulder; chest, pelvis and feet stay. It works on every
        frame from just before the contact for as long as the two centres are closer than `near` m (a pinned man is held much longer than HOLD). The
        turn grows and fades over about 0.2 s and is exactly zero where there is no conflict"""
        n = len(qc)
        q2, h2, rs = scr['qc'], scr['hips'], scr['rig']
        dist = np.linalg.norm(h2[:, :2] - hips[:, :2], axis=1)
        fr = np.array([f for f in range(max(0, self.c - 20), n, 2) if dist[f] < near])
        if not len(fr):
            return qc
        mine, other = Skin.of(self.pid, ('upperarm', 'forearm', 'hand')), Skin.of(self.on_id, SOLID + ('upperarm', 'forearm', 'hand', 'thigh', 'shin'))
        S = {f: other.pose(qmul(q2[f], rs.R), h2[f], scr['q'].sc, rs) for f in fr}
        u3 = np.concatenate([self.u, np.zeros((n, 1))], 1)
        total = {s: np.zeros(n) for s in 'LR'}
        chain = ('upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb')
        for _ in range(rounds):
            P = fk(self.rig, qc, hips, self.sc)
            add = {s: np.zeros(len(fr)) for s in 'LR'}
            for x, f in enumerate(fr):
                v, m = mine.pose(qmul(qc[f], self.rig.R), hips[f], self.sc, self.rig)
                vb, nb = S[f]
                for s in 'LR':
                    k = mine.side == s
                    if not k.any():
                        continue
                    g1, pa, _ = signed(v[k], m[k], vb, nb)
                    g2, _, pb = signed(vb, nb, v[k], m[k])
                    g, at = (g1, pa) if g1 <= g2 else (g2, pb)
                    if g < REST + 0.006:
                        lever = max(0.12, float(np.linalg.norm(at - P[f, IX[f'upperarm.{s}']])))
                        add[s][x] = (REST + 0.010 - g) / lever
            moved = False
            for s in 'LR':
                if add[s].max() <= 0:
                    continue
                moved = True
                a = np.interp(self.f, fr, add[s]) * (self.f >= fr[0] - 2) * (self.f <= fr[-1] + 2)
                a = gauss(dilate(a, 4)[:, None], 3)[:, 0]
                a = np.minimum(a, most - total[s])
                total[s] += a
                v = P[:, IX[f'forearm.{s}']] - P[:, IX[f'upperarm.{s}']]
                ax = np.cross(u3, v)
                bad = np.linalg.norm(ax, axis=1) < 1e-4
                ax[bad] = np.cross(u3[bad], [0, 0, 1.0])
                R = axang(ax, a)
                for b in chain:
                    i = IX[f'{b}.{s}']
                    qc[:, i] = qmul(R, qc[:, i])
            if not moved:
                break
        self.arm_turn = {s: round(float(np.degrees(total[s].max())), 1) for s in 'LR'}
        return qc

    def report(self, qc, hips):
        up, low = self.gaps(qc, hips)
        k = (self.fr >= self.c) & (self.fr <= self.c + HOLD)
        return dict(on=self.on_id, contact=round(self.c / FPS, 2), shift=round(float(np.abs(self.sh).max()), 3), lean=round(float(np.degrees(np.abs(self.th[k]).max())), 1),
                    trunk=[round(float(x), 3) for x in up[k]], legs=[round(float(x), 3) for x in low[k]])


def step_round(rig, qc, hips, sc, feet, scr, c, gap=0.058):
    """after the contact his swinging leg goes round the legs of the screener, not through them: the foot in the air makes a small arc away from him.
    After the foot lock"""
    n, s2 = len(qc), scr['q'].sc
    f, qc = np.arange(n), qc.copy()
    P2 = fk(scr['rig'], scr['qc'], scr['hips'], s2)
    away = unit(gauss(unit(((hips - scr['hips']) * [1, 1, 0])), 4))
    for _ in range(3):
        for i, s in enumerate('LR'):
            P = fk(rig, qc, hips, sc)
            T, S, F = IX[f'thigh.{s}'], IX[f'shin.{s}'], IX[f'foot.{s}']
            d = np.min([segdist(P[:, S], P[:, F], P2[:, IX[f'shin.{t}']], P2[:, IX[f'foot.{t}']]) for t in 'LR'], 0)
            down = np.where(feet[:, i, 3] >= 0.5)[0]
            far = np.min(np.abs(f[:, None] - down[None]), 1) if len(down) else np.full(n, 99)
            need = np.clip(gap * (sc + s2) - d, 0, None) * (far > 0) * (f > c - 20) * (f < c + HOLD + 50)
            w = gauss(dilate(need, 5)[:, None], 3)[:, 0] * smooth01(far / 4)
            if w.max() < 0.005:
                continue
            l1, l2 = [float(np.linalg.norm(rig.head[a] - rig.head[b])) * sc for a, b in ((T, S), (S, F))]
            (qt, qs), _, _ = leg_ik(qc[:, T], qc[:, S], P[:, T], P[:, S], P[:, F], P[:, F] + away * (1.5 * w)[:, None], l1, l2)
            on = w > 1e-4
            qc[on, T], qc[on, S] = qt[on], qs[on]
    qc = impact.plant_hit(rig, qc, hips, sc, feet, c, HOLD + 10)
    return impact.knees_apart(rig, qc, hips, sc, scr, c, HOLD + 10)


def bar_arm(rig, qc, hips, sc, root, scr, c):
    """arms of the screened defender: the near one leads him past the screener (forearm along his front), the other one stays in front of his own ribs.
    When the screener is behind him the near elbow goes back a little and feels him"""
    n = len(qc)
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 4)[:, 0]
    fw, lf = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1), np.stack([-np.sin(cy), np.cos(cy), np.zeros(n)], -1)
    zz = np.array([0, 0, 1.0])
    to = unit(np.concatenate([(scr['hips'] - hips)[:, :2], np.zeros((n, 1))], 1))
    side = float((to * lf)[c:c + HOLD].sum(-1).mean())
    behind = float((to * fw)[c:c + HOLD].sum(-1).mean()) < -0.55
    v = root[min(n - 1, c + HOLD + 14)] - root[c]
    if behind and np.linalg.norm(v) > 0.10:                      # he spins off the screener on the side he wants to go
        side = side + 0.8 * float(np.append(unit(v), 0) @ lf[c])
    near = 'L' if side > 0 else 'R'
    w = bump(n, c - 2, c + HOLD + 6, 14, 18)
    for s, sg in (('L', 1), ('R', -1)):
        if s == near and not behind:                              # he gets thin: the near hand goes first, low along the front of the screener, elbow down
            front = max(0.0, float((to * fw)[c:c + HOLD].sum(-1).mean()))
            qc = reach(rig, qc, hips, sc, s, 0.66 * fw + (0.16 - 0.10 * front) * to - 0.52 * zz, 0.80 - 0.26 * front, to, 0.85 * w, curl=0.2, fingers=0.80 * fw + 0.20 * zz + 0.15 * to, elbow=(0.30, 0.95, 0.0))
        elif s == near:
            qc = reach(rig, qc, hips, sc, s, 0.34 * fw - 0.80 * zz + 0.46 * sg * lf, 0.74, -fw - 0.2 * zz, 0.85 * w, curl=0.25, fingers=0.5 * fw - 0.6 * zz + 0.3 * sg * lf, elbow=(0.6, 0.45, 0.65))
        else:
            qc = reach(rig, qc, hips, sc, s, 0.62 * fw - 0.62 * zz + 0.22 * sg * lf, 0.66, -0.7 * sg * lf - 0.4 * zz, 0.85 * w, curl=0.3, fingers=0.7 * fw + 0.25 * zz - 0.35 * sg * lf, elbow=(0.3, 0.9, 0.35))
    return qc
