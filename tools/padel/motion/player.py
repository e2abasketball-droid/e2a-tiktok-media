"""E2A Padel Studio · motion: one athlete over a take. The author gives intent (where the hips travel, how trunk and shoulders turn, footsteps, strokes,
where the eyes go); the engine adds what a body does by itself and solves every frame:

  feet    planted on the ball of the foot (never slides; the heel lifts and the foot may pivot), swing arcs, landing on forefoot or heel
  hips    smoothed, sink on landings, list towards the swinging leg, lean into acceleration and braking, split-step hops are ballistic
  trunk   pelvis, lumbar spine and chest share the turn (hips first, shoulders after)
  head    eyes on the target, upright, limited turn, no jitter
  arms    arm.py: one least-jerk movement per take, racket rigid in the closed right hand, exact ball contacts
"""
import numpy as np

import arm as AR
from skeleton import (BONES, FACE, FPS, HALF_T, UP, Skeleton, align, axang, bc, bump, gauss, gauss_q, mono_cubic, qconj, qmul, qnorm, qrot, rotvec, smooth01,
                      two_bone, unit)

PI = np.pi
G = 9.81
READY = dict(C=(0.05, 0.47, -0.17), A=(-0.20, 0.42, 0.90), N=(-0.80, 0.58, 0.0))


def seg(keys, T, t0=0.0):
    return mono_cubic([(t0 + k[0], k[1]) for k in keys], T)


class Player:
    def __init__(self, pid, team, n, label='', seed=1):
        self.pid, self.team, self.n, self.label, self.seed = pid, team, n, label, seed
        self.sk = Skeleton(pid)
        self.sc, self.H0 = self.sk.sc, self.sk.hip_h
        self.T = np.arange(n) / FPS
        z = np.zeros(n)
        self.pel = np.zeros((n, 3))
        self.yaw, self.lean, self.side, self.twist = z.copy(), z.copy(), z.copy(), z.copy()
        self.alert, self.gait, self.calm = z + 1.0, z + 1.0, z + 0.0       # heels light; automatic gait turns; 1 = no idle movement
        self.dz = z.copy()                                                    # hops and landings on top of the hip path
        self.look = np.zeros((n, 3))
        self.steps, self.start = [], {}
        self.rk, self.lk, self.hits = [], [], []
        self.throat = z + 1.0                                                 # 1 = the left hand supports the throat of the racket
        self.ballhand = z.copy()

    def fr(self, t):
        return int(round(t * FPS))

    # ------------------------------------------------------------ frames of reference
    def fwd(self, yaw=None):
        y = self.yaw if yaw is None else np.asarray(yaw, float)
        return np.stack([np.cos(y), np.sin(y), np.zeros_like(y)], -1)

    def right(self, yaw=None):
        f = self.fwd(yaw)
        return np.stack([f[..., 1], -f[..., 0], np.zeros_like(f[..., 0])], -1)

    # ------------------------------------------------------------ authoring: body
    def path(self, pel, yaw, lean, twist, side=((0, 0.0),)):
        """keys (t, value); pel height as a fraction of the standing hip height"""
        p = mono_cubic(pel, self.T)
        p[:, 2] *= self.H0
        self.pel[:] = p
        for k, v in (('yaw', yaw), ('lean', lean), ('twist', twist), ('side', side)):
            getattr(self, k)[:] = mono_cubic(v, self.T)[:, 0]

    def over(self, t0, keys, name, fade_in, fade_out):
        """keys relative to t0 replace a channel (yaw, lean, twist, side) with soft ends"""
        ch = getattr(self, name)
        a, b = t0 + keys[0][0], t0 + keys[-1][0]
        k = smooth01((self.T - a) / fade_in) * (1 - smooth01((self.T - (b - fade_out)) / fade_out))
        ch[:] = ch * (1 - k) + seg(keys, self.T, t0)[:, 0] * k

    def step(self, foot, t0, t1, xy, yaw, lift=0.05, land='fore'):
        self.steps.append(dict(foot=foot, t0=t0, t1=t1, xy=np.array(xy, float), yaw=yaw, lift=lift, land=land))

    def now(self, foot, t):
        """where a foot stands at time t: (centre, yaw)"""
        (x, y), fy = self.start[foot]
        q = np.array([x, y], float)
        for k in sorted((k for k in self.steps if k['foot'] == foot and k['t1'] <= t + 1e-6), key=lambda k: k['t0']):
            q, fy = (q if k['xy'] is None else k['xy']), k['yaw']
        return q, fy

    def follow(self, t0, t1, width=0.60, thr=0.11, toe=0.17, lift=0.05, land='fore', front=(0.0, 0.0), quick=1.0, gap=0.025):
        """footwork planner: while the hips travel, the foot that is furthest from its place under them takes a short step to where it will be
        needed; never crosses, never leaves the ground with both feet. front = (left, right) foot ahead of the hips"""
        t, last = t0, None
        pel, yaw = gauss(self.pel[:, :2], 0.04), gauss(self.yaw, 0.04)
        R, F = self.right(yaw)[:, :2], self.fwd(yaw)[:, :2]
        cur = {s: self.now(s, t0) for s in 'LR'}
        while t < t1:
            v = np.linalg.norm(pel[min(self.n - 1, self.fr(t) + 12)] - pel[min(self.n - 1, self.fr(t))]) * FPS / 12
            d = np.interp(v, [0.2, 1.0, 2.6], [0.235, 0.195, 0.160]) / quick
            if t + d > t1 + 1e-6:
                break
            i = min(self.n - 1, self.fr(t + d + d / 2 + gap))
            best = None
            for s, sd, fr in (('L', -1, front[0]), ('R', 1, front[1])):
                h = pel[i] + R[i] * sd * width / 2 + F[i] * fr
                e = np.linalg.norm(h - cur[s][0]) + 0.12 * abs(((yaw[i] - sd * toe - cur[s][1] + PI) % (2 * PI)) - PI) - 0.07 * (s == last)
                if best is None or e > best[0]:
                    best = (e, s, h, yaw[i] - sd * toe)
            if best[0] < thr:
                t += 1 / 60
                continue
            _, s, h, fy = best
            stride = np.linalg.norm(h - cur[s][0])
            self.step(s, t, t + d, h, fy, lift * min(1.0, 0.55 + stride), land)
            cur[s], last = (h, fy), s
            t += d + gap
        return self

    def pivot(self, foot, t0, t1, yaw, heel=0.25):
        """the planted foot turns on its ball"""
        self.steps.append(dict(foot=foot, t0=t0, t1=t1, xy=None, yaw=yaw, lift=0.0, land='pivot', heel=heel))

    def split(self, t_land, L, R, yL, yR, air=0.17, stay=0.02, sink=0.055, first=0.012):
        """split step: both feet leave the floor and land wide, the hips fly and are caught by the knees; first = the first foot lands earlier"""
        t0 = t_land - air
        self.step('L', t0 + stay * 0.5, t_land + first, L, yL, 0.045)
        self.step('R', t0, t_land, R, yR, 0.045)
        u = np.clip((self.T - t0) / air, 0, 1)
        self.dz += G * air ** 2 / 2 * u * (1 - u)
        self.dz -= 0.028 * bump(self.T, t0 - 0.05, 0.16, 0.06)              # loads the knees before leaving
        self.dz -= sink * np.where(self.T < t_land, 0, np.sin(np.clip((self.T - t_land) / 0.34, 0, 1) * PI) ** 1.0 * np.exp(-np.maximum(self.T - t_land, 0) / 0.25) * 1.9)

    def run(self, first, t0, t1, cad, width, lift=0.09, swing=0.9, land='heel', yaw_in=0.06, ahead=0.5):
        """alternating steps along the path of the hips; swing > 1 (in steps) = running with a flight phase"""
        s, t = first, t0
        p = gauss(self.pel[:, :2], 0.03)
        while t + cad * swing <= t1 + 1e-6:
            tl = t + cad * swing
            i = min(self.n - 1, self.fr(min(tl + cad * max(0.05, (2 - swing)) * ahead, t1 + 0.06)))
            sd = 1 if s == 'R' else -1
            q = p[i] + self.right()[i, :2] * sd * width / 2
            self.step(s, t, tl, q, self.yaw[i] - sd * yaw_in, lift, land)
            s = 'L' if s == 'R' else 'R'
            t += cad
        return s, t

    def idle(self, quiet=()):
        """breathing and slow changes of weight; quiet = [(t, half width)]"""
        T, ph = self.T, self.seed * 1.73
        k = np.ones(self.n)
        for t, w in quiet:
            k *= 1 - bump(T, t, w, w)
        s = lambda f, p: np.sin(2 * PI * f * T + p)
        side = 0.016 * s(0.41, ph) + 0.008 * s(0.93, 2.1 * ph)
        self.pel[:, :2] += (k * side)[:, None] * self.right()[:, :2]
        self.pel[:, 2] += k * (0.008 * s(0.83, 1.3 * ph) + 0.004 * s(1.7, ph))
        self.lean += k * 0.014 * s(0.29, ph)
        self.twist += k * 0.030 * s(0.36, 0.6 * ph)
        self.side += k * 0.012 * s(0.52, 1.9 * ph)

    def ready(self, *spans):
        """waiting for the ball a player is never still: light spring on the balls of the feet, weight from one leg to the other. (t0, t1, Hz, metres, phase)"""
        T = self.T
        for t0, t1, f, a, ph in spans:
            k = smooth01((T - t0) / 0.5) * (1 - smooth01((T - t1 + 0.35) / 0.35)) * (0.72 + 0.28 * np.sin(2 * PI * 0.31 * T + ph))
            w = 2 * PI * f * T + ph
            self.pel[:, 2] += k * a * (np.sin(w) - 0.35)
            self.pel[:, :2] += (k * a * 1.5 * np.sin(w / 2 + 0.6))[:, None] * self.right()[:, :2]
            self.side += k * 0.020 * np.sin(w / 2 + 0.2)
            self.twist += k * 0.045 * np.sin(w / 2 - 0.5)
            self.lean += k * 0.012 * np.sin(w - 0.9)

    # ------------------------------------------------------------ authoring: racket and left hand
    def racket(self, t0, keys, fade=(0.16, 0.24), frame='chest', w=1.0):
        """keys (dt, C, A, N[, tolerance factor]) in the shoulder frame: right, forward, up (metres from the middle of the shoulders)"""
        self.rk.append((t0, keys, fade, frame, w))

    def left(self, t0, keys, fade=(0.16, 0.24), frame='chest'):
        """left palm: keys (dt, P, palm direction[, tolerance factor]) in the shoulder frame; lets go of the throat meanwhile"""
        self.lk.append((t0, keys, fade, frame))
        a, b = t0 + keys[0][0], t0 + keys[-1][0]
        self.throat *= 1 - smooth01((self.T - a) / fade[0]) * (1 - smooth01((self.T - (b - fade[1])) / fade[1]))

    def hit(self, t, C, N, V):
        self.hits.append((self.fr(t), np.asarray(C, float), unit(np.asarray(N, float)), None if V is None else np.asarray(V, float)))

    # ------------------------------------------------------------ solve: hips, trunk, head, legs
    def _plan_feet(self):
        T, n, sk = self.T, self.n, self.sk
        J = sk.J
        self.half_foot = float(np.linalg.norm((J['ballR'] - J['heelR'])[:2])) * self.sc / 2
        self.ball, self.fyaw, self.pitch, self.sup, self.lift_ = {}, {}, {}, {}, {}
        for s in 'LR':
            (x, y), fy = self.start[s]
            ff = np.array([np.cos(fy), np.sin(fy)])
            p0 = np.array([x, y]) + ff * self.half_foot
            ball, yaw, sup = np.zeros((n, 3)), np.full(n, float(fy)), np.ones(n)
            ball[:, :2] = p0
            base = 0.10 * self.alert                       # heels light while alert
            pit = base.copy()
            own = sorted([k for k in self.steps if k['foot'] == s], key=lambda k: k['t0'])
            for a, b in zip(own, own[1:]):
                assert a['t1'] <= b['t0'] + 1e-6, f"{self.pid} {s}: steps overlap at {b['t0']:.2f}"
            for k in own:
                t0, t1 = k['t0'], k['t1']
                i0, i1 = self.fr(t0), min(n - 1, self.fr(t1))
                if i0 >= n - 1:
                    continue
                u = np.clip((T[i0:i1 + 1] - t0) / (t1 - t0), 0, 1)
                dy = ((k['yaw'] - fy + PI) % (2 * PI)) - PI
                if k['land'] == 'pivot':
                    yaw[i0:i1 + 1], yaw[i1 + 1:] = fy + dy * smooth01(u), fy + dy
                    # he turns on the middle of the toes' patch of sole, 3 cm in front of the joint
                    c0 = p0 + np.array([np.cos(fy), np.sin(fy)]) * 0.030
                    ball[i0:, :2] = c0 - np.stack([np.cos(yaw[i0:]), np.sin(yaw[i0:])], -1) * 0.030
                    p0 = ball[-1, :2].copy()
                    pit = np.maximum(pit, k['heel'] * bump(T, (t0 + t1) / 2, (t1 - t0) * 0.8, (t1 - t0) * 0.9))
                    fy = fy + dy
                    continue
                ny = fy + dy
                p1 = k['xy'] + np.array([np.cos(ny), np.sin(ny)]) * self.half_foot
                stride = float(np.hypot(*(p1 - p0)))
                v = u ** 1.0
                e = v * v * (3 - 2 * v) * 0.55 + smooth01(v) * 0.45
                ball[i0:i1 + 1, :2] = p0 + (p1 - p0) * e[:, None]
                ball[i0:i1 + 1, 2] = k['lift'] * np.sin(PI * u ** 0.86) ** 1.05
                ball[i1 + 1:] = [p1[0], p1[1], 0]
                yaw[i0:i1 + 1], yaw[i1 + 1:] = fy + dy * smooth01(u), ny
                sup[i0:i1 + 1] = 0
                # the heel peels off before the lift, the foot hangs, then lands on the forefoot or on the heel
                push = np.clip(0.22 + 0.75 * stride, 0.15, 0.95)
                pre = 0.13 if stride > 0.3 else 0.09
                m = (T >= t0 - pre) & (T < t0)
                pit[m] = np.maximum(pit[m], base[m] + (push - base[m]) * smooth01((T[m] - (t0 - pre)) / pre))
                td = {'heel': -0.10 - 0.16 * min(1, stride / 1.0), 'fore': 0.16, 'flat': 0.02}[k['land']]
                m = np.arange(i0, i1 + 1)
                pit[m] = push + (td - push) * smooth01(u / 0.92)
                rel = 0.075 if td < 0 else 0.10
                m = (T > t1) & (T <= t1 + rel)
                pit[m] = td + (base[m] - td) * smooth01((T[m] - t1) / rel)
                p0, fy = p1, ny
            pit = gauss(pit, 0.012)
            sup = np.where(sup > 0.5, 1.0, 0.0)
            self.ball[s], self.fyaw[s], self.pitch[s], self.sup[s] = ball, yaw, pit, sup
            self.lift_[s] = np.zeros(n)

    def _ankle(self, s, pitch):
        n, sk, sc = self.n, self.sk, self.sc
        fy = self.fyaw[s]
        ff = self.fwd(fy)
        # rest feet point a little outwards: undo it so that yaw is the direction of the foot
        d = sk.J[f'ball{s}'] - sk.J[f'heel{s}']
        out = rotvec(-UP * (np.arctan2(d[1], d[0]) + PI / 2))
        qz = rotvec(UP * (fy + PI / 2)[:, None])
        flat = qmul(qz, bc(out, n))
        c = qmul(qmul(qz, rotvec(bc([1.0, 0, 0], n) * pitch[:, None])), bc(out, n))      # + = heel up, toes down
        # a lifted heel turns the foot round the joint of the toes (they stay flat on the turf), lifted toes round the heel: what touches the ground never moves
        ankle, ball = sk.h[sk.ix[f'foot.{s}']], sk.J[f'ball{s}']
        toe, heel = sk.h[sk.ix[f'toe.{s}']], sk.J[f'heel{s}']
        k = np.where(pitch > 0, 1.0, 0.0)[:, None]
        via = lambda o: self.ball[s] + qrot(flat, bc((o - ball) * sc, n)) + qrot(c, bc((ankle - o) * sc, n))
        a = via(toe) * k + via(heel) * (1 - k) + UP * self.lift_[s][:, None]
        return a, c, ff

    def _toes(self, s, c_foot):
        """the toes stay flat on the floor under a lifted heel, in the air they follow the foot"""
        air = smooth01(self.ball[s][:, 2] / 0.12)
        d = self.sk.J[f'ball{s}'] - self.sk.J[f'heel{s}']
        o = -UP * (np.arctan2(d[1], d[0]) + PI / 2)
        ax = qrot(qconj(rotvec(o)), np.array([1.0, 0, 0]))                    # sideways axis of the straightened foot, seen from its rest pose
        return qmul(c_foot, rotvec(ax * -(np.maximum(self.pitch[s], 0) * (1 - 0.75 * air))[:, None]))

    def _clear(self, s):
        """a swinging foot never scrapes the turf: how much it must be higher for its lowest point (toes, front, heel) to pass over it"""
        sk, sc, n = self.sk, self.sc, self.n
        a, c, _ = self._ankle(s, self.pitch[s])
        t = self._toes(s, c)
        an, tj = sk.h[sk.ix[f'foot.{s}']], sk.h[sk.ix[f'toe.{s}']]
        j = a + qrot(c, bc((tj - an) * sc, n))
        low = np.full(n, 9.0)
        for v, w in sk.sole[s]:
            z = (j + qrot(t, bc((v - tj) * sc, n)) if w > 0.5 else a + qrot(c, bc((v - an) * sc, n)))[:, 2]
            low = np.minimum(low, z)
        return np.maximum(-low, 0)

    def body(self):
        """hips, trunk, head, legs"""
        n, sk, sc, T, ix = self.n, self.sk, self.sc, self.T, self.sk.ix
        self._plan_feet()
        sL, sR = gauss(self.sup['L'], 0.045), gauss(self.sup['R'], 0.045)
        lat = np.clip(sR - sL, -1, 1)                                     # + = the weight is on the right foot
        pel = gauss(self.pel, 0.045)
        acc = np.gradient(np.gradient(gauss(pel[:, :2], 0.06), axis=0), axis=0) * FPS ** 2
        F, R = self.fwd(), self.right()
        af, ar = (acc * F[:, :2]).sum(-1), (acc * R[:, :2]).sum(-1)
        yaw, lean, twist, side = (gauss(x, 0.035) for x in (self.yaw, self.lean, self.twist, self.side))
        lean = lean + np.clip(0.50 * af / G, -0.14, 0.20)
        side = side - np.clip(0.45 * ar / G, -0.16, 0.16)
        # stride: the hips turn with the leading leg, the shoulders against it
        lead = ((self.ball['L'] - self.ball['R'])[:, :2] * F[:, :2]).sum(-1) * self.gait
        lead = gauss(np.clip(lead / 0.8, -1, 1), 0.03)
        yaw = yaw - 0.13 * lead
        twist = twist + 0.30 * lead
        pel[:, :2] += R[:, :2] * (0.022 * lat)[:, None]
        pel[:, 2] += gauss(self.dz, 0.010)
        contact = self.sup['L'] + self.sup['R']
        pel[:, 2] += gauss(np.where(contact < 0.5, 0.012, np.where(contact > 1.5, -0.006, 0.0)), 0.05)
        roll = 0.075 * lat                                                # the hip of the swinging leg drops
        self.pel_s, self.yaw_s = pel, yaw
        qz = lambda a: rotvec(UP * np.asarray(a)[:, None])
        qx = lambda a: rotvec(np.array([1.0, 0, 0]) * np.asarray(a)[:, None])
        qy = lambda a: rotvec(np.array([0, 1.0, 0]) * np.asarray(a)[:, None])
        base = qz(yaw + PI / 2)
        chg = {}
        for name, kl, ks, kt, kr in (('hips', 0.45, 0.25, 0.0, 1.0), ('spine', 0.74, 0.65, 0.42, 0.35), ('chest', 1.0, 1.0, 1.0, -0.15)):
            chg[name] = qmul(qmul(qmul(base, qx(lean * kl)), qy(side * ks - roll * kr)), qz(twist * kt))
        self.cc = chg['chest']
        q = np.zeros((n, len(BONES), 4))
        q[:] = sk.R
        put = lambda name, c: q.__setitem__((slice(None), ix[name]), qmul(c, bc(sk.R[ix[name]], n)))
        for k, c in chg.items():
            put(k, c)
        for s in 'LR':
            put(f'clavicle.{s}', self.cc)
        Hh = sk.rig.fk(q, pel, sc)
        # head: eyes on the target; the neck shares the turn
        eye = Hh[:, ix['head']] + UP * 0.09
        d = self.look - eye
        dist = np.linalg.norm(d, axis=-1)
        d = unit(gauss(d / np.maximum(dist, 1.2)[:, None], 0.055))
        cf = unit(qrot(self.cc, bc([0, -1.0, 0], n)) * [1, 1, 0])
        ya = np.arctan2(cf[:, 0] * d[:, 1] - cf[:, 1] * d[:, 0], (cf[:, :2] * d[:, :2]).sum(-1))
        lim = np.radians(72)
        ya = np.unwrap(ya)
        ya = lim * np.tanh(ya / lim * 0.98) if np.abs(ya).max() > lim * 0.8 else ya
        el = np.clip(np.arcsin(np.clip(d[:, 2], -1, 1)), -0.72, 0.60)
        ya, el = gauss(ya, 0.03), gauss(el, 0.03)
        cy = np.arctan2(cf[:, 1], cf[:, 0])
        cy = np.unwrap(cy)
        head = qmul(qmul(qz(cy + ya + PI / 2), qx(-el * 0.85 + 0.03)), qy(0.25 * side))
        neck = qnorm(self._mix(self.cc, head, 0.48))
        put('neck', neck), put('head', head)
        self.c_head, self.head_yaw = head, ya
        Hh = sk.rig.fk(q, pel, sc)
        for s in 'LR':
            up = np.where(self.sup[s] < 0.5, self._clear(s), 0)
            self.lift_[s] = np.where(self.sup[s] < 0.5, np.maximum(gauss(up, 0.012), up), 0)
        # legs that do not reach: first the heel lifts, then the hips sink
        full = sk.leg
        for s in 'LR':
            hip = Hh[:, ix[f'thigh.{s}']]
            for _ in range(3):
                a, *_r = self._ankle(s, self.pitch[s])
                need = np.maximum(np.linalg.norm(hip - a, axis=-1) - 0.985 * full, 0)
                self.pitch[s] = np.minimum(np.maximum(self.pitch[s], gauss(self.pitch[s] + need / (0.15 * sc) * (self.pitch[s] > -0.02), 0.02)), 1.05)
        drop = np.zeros(n)
        for s in 'LR':
            a, *_r = self._ankle(s, self.pitch[s])
            d_ = Hh[:, ix[f'thigh.{s}']] - a
            drop = np.maximum(drop, d_[:, 2] - np.sqrt(np.maximum((0.992 * full) ** 2 - (d_[:, :2] ** 2).sum(-1), 0.01)))
        self.drop = np.maximum(drop, 0)
        if self.drop.max() > 1e-4:
            w = 6
            m = np.max([np.roll(self.drop, k) for k in range(-w, w + 1)], 0)
            self.drop = np.maximum(gauss(m, 0.03), self.drop)
            pel[:, 2] -= self.drop
            Hh = sk.rig.fk(q, pel, sc)
        self.leg_over = {}
        for s in 'LR':
            hip = Hh[:, ix[f'thigh.{s}']]
            ank, c_foot, ff = self._ankle(s, self.pitch[s])
            sd = 1 if s == 'R' else -1
            pole = unit(ff * 1.0 + self.fwd(yaw) * 0.35 + self.right(yaw) * 0.10 * sd)
            kn, an2, over = two_bone(hip, ank, sk.l_th, sk.l_sh, pole)
            self.leg_over[s] = over
            rp = np.array([0, -1.0, 0])
            for name, a0, d1 in ((f'thigh.{s}', sk.vec[f'thigh.{s}'], kn - hip), (f'shin.{s}', sk.vec[f'shin.{s}'], an2 - kn)):
                put(name, align(bc(a0, n), bc(unit(np.cross(rp, a0)), n), d1, unit(np.cross(pole, d1))))
            put(f'foot.{s}', c_foot)
            put(f'toe.{s}', self._toes(s, c_foot))
        self.q, self.H = q, sk.rig.fk(q, pel, sc)
        return self

    @staticmethod
    def _mix(a, b, k):
        b = np.where((a * b).sum(-1, keepdims=True) < 0, -b, b)
        return a * (1 - k) + b * k

    # ------------------------------------------------------------ solve: arms
    def shoulder_frame(self):
        ix = self.sk.ix
        O = (self.H[:, ix['upperarm.L']] + self.H[:, ix['upperarm.R']]) / 2
        f = unit(qrot(self.cc, bc([0, -1.0, 0], self.n)) * [1, 1, 0])
        r = np.stack([f[:, 1], -f[:, 0], np.zeros(self.n)], -1)
        return O, r, f

    def _pt(self, v, frame):
        O, r, f = self.sf if frame == 'chest' else self.pf
        return O + r * v[:, :1] + f * v[:, 1:2] + UP * v[:, 2:3]

    def _dir(self, v, frame):
        _, r, f = self.sf if frame == 'chest' else self.pf
        return unit(r * v[:, :1] + f * v[:, 1:2] + UP * v[:, 2:3])

    def arms(self, ball=None, log=None):
        n, sk, T, ix = self.n, self.sk, self.T, self.sk.ix
        self.sf = self.shoulder_frame()
        F, R = self.fwd(gauss(self.yaw, 0.05)), self.right(gauss(self.yaw, 0.05))
        self.pf = (self.pel_s * [1, 1, 0] + UP * self.sf[0][:, 2:3], R, F)
        one = np.ones((n, 1))
        C, A, N = self._pt(one * READY['C'], 'chest'), self._dir(one * READY['A'], 'chest'), self._dir(one * READY['N'], 'chest')
        wC, wA, wN = np.full(n, 1 / 0.05), np.full(n, 1 / 0.22), np.full(n, 1 / 0.30)
        for t0, keys, fade, frame, w in self.rk:
            c, a, m = (seg([(k[0], k[j]) for k in keys], T, t0) for j in (1, 2, 3))
            tol = seg([(k[0], k[4] if len(k) > 4 else 1.0) for k in keys], T, t0)[:, 0]
            c, a, m = self._pt(c, frame), self._dir(a, frame), self._dir(m, frame)
            k = smooth01((T - (t0 + keys[0][0])) / fade[0]) * (1 - smooth01((T - (t0 + keys[-1][0] - fade[1])) / fade[1]))
            kk = k[:, None]
            C, A, N = C * (1 - kk) + c * kk, unit(A * (1 - kk) + a * kk), unit(N * (1 - kk) + m * kk)
            wC, wA, wN = (x * (1 - k) + x * w / tol * k for x in (wC, wA, wN))
        for i, c, m, v in self.hits:                       # around a contact the authored path steps back
            w = 1 - 0.9 * np.exp(-((np.arange(n) - i) / (0.045 * FPS)) ** 2)
            wC, wA, wN = wC * w, wA * w ** 0.5, wN * w
        N = unit(N - (N * A).sum(-1, keepdims=True) * A)
        self.want = dict(C=C, A=A, N=N, wC=wC, wA=wA, wN=wN)
        ar = self.ar = AR.Arm(sk, 'racket', self.cc, self.c_head, self.H)
        rim = [(0.128 * np.cos(x), FACE + 0.128 * np.sin(x)) for x in np.arange(8) * PI / 4]

        def limb(o, a):
            k = np.linspace(0, 1, 6)[None, :, None]
            P = np.concatenate([o['el'][:, None] * (1 - k) + o['wr'][:, None] * k, o['sh'][:, None] * 0.25 + o['el'][:, None] * 0.75], 1) if False else np.concatenate(
                [o['el'][:, None] * (1 - k) + o['wr'][:, None] * k, (o['sh'] * 0.25 + o['el'] * 0.75)[:, None]], 1)
            return sk.trunk_gap(self.cc, self.H, P) - 0.036 * self.sc

        def tool(o):
            X = np.cross(o['A'], o['N'])
            P = np.stack([o['P'] + X * x + o['A'] * y for x, y in rim] + [o['P'] - o['A'] * 0.07, o['C']], 1)
            return sk.body_gap(self.cc, self.c_head, self.H, P) - 0.045

        self.xR = AR.solve(ar, self.want, self.hits, (lambda o: limb(o, ar), tool), log=log)
        oR = self.oR = ar.fk(self.xR)
        # left arm -------------------------------------------------
        al = self.al = AR.Arm(sk, 'pads', self.cc, self.c_head, self.H)
        Xr = np.cross(oR['A'], oR['N'])
        thr = oR['P'] + oR['A'] * 0.118 + oR['N'] * (HALF_T + 0.0015)              # the pads of the fingers rest on the lower part of the face
        palm = -oR['N']
        hand = self.sf[2] * 0.62 + UP * 0.45 + self.sf[1] * 0.25
        hand = unit(hand - (hand * oR['N']).sum(-1, keepdims=True) * oR['N'])
        free = self._pt(one * (-0.24, 0.30, -0.30), 'chest')
        fp = self._dir(one * (0.55, 0.10, -0.55), 'chest')
        fh = None
        k = self.throat[:, None]
        C, N = free, fp
        wC, wN, wA = np.full(n, 1 / 0.10), np.full(n, 1 / 0.6), np.full(n, 1e-3)
        for t0, keys, fade, frame in self.lk:
            c, m = (seg([(x[0], x[j]) for x in keys], T, t0) for j in (1, 2))
            tol = seg([(x[0], x[3] if len(x) > 3 else 1.0) for x in keys], T, t0)[:, 0]
            c, m = self._pt(c, frame), self._dir(m, frame)
            w = smooth01((T - (t0 + keys[0][0])) / fade[0]) * (1 - smooth01((T - (t0 + keys[-1][0] - fade[1])) / fade[1]))
            C, N = C * (1 - w[:, None]) + c * w[:, None], unit(N * (1 - w[:, None]) + m * w[:, None])
            wC, wN = wC * (1 - w) + w / (0.05 * tol), wN * (1 - w) + w / (0.45 * tol)
        C, N = C * (1 - k) + thr * k, unit(N * (1 - k) + palm * k)
        A = unit(self.sf[2] * (1 - k) + hand * k)
        wC, wN, wA = (x * (1 - k[:, 0]) + y * k[:, 0] ** 3 for x, y in ((wC, 1 / 0.004), (wN, 1 / 0.16), (wA, 1 / 0.45)))
        cons = []
        if ball is not None and self.ballhand.max() > 0:      # the ball lies in the fingers until it is let go
            b = self.ballhand
            al.v_tool = al.v_tool + (sk.tool['ball']['P'] - sk.tool['pads']['P']) * self.sc * smooth01(b / 0.5)[:, None]
            C, N = C * (1 - b[:, None]) + ball * b[:, None], unit(N * (1 - b[:, None]) + (UP * 0.85 + self.sf[1] * 0.5) * b[:, None])
            wC, wN = wC * (1 - b) + b / 0.004, wN * (1 - b) + b / 0.30
        self.lwant = dict(C=C, A=A, N=N, wC=wC, wA=wA, wN=wN)

        def offracket(o):
            """limb of the left arm against the plane of the racket head"""
            kk = np.linspace(0, 1, 5)[None, :, None]
            palm_ = o['wr'] + qrot(o['c_ha'], bc((sk.F['L']['K'] * 0.6 + sk.F['L']['W'] * 0.4 - sk.F['L']['W']) * self.sc, n))
            P = np.concatenate([o['el'][:, None] * (1 - kk) + o['wr'][:, None] * kk, palm_[:, None]], 1)
            r = np.array([0.045] * 4 + [0.036, 0.024])
            d = P - oR['P'][:, None]
            x, y, z = ((d * v[:, None]).sum(-1) for v in (Xr, oR['A'], oR['N']))
            e = np.sqrt((x / 0.130) ** 2 + ((y - 0.215) / 0.143) ** 2)
            out = (e - 1) * 0.13
            slab = np.abs(z) - HALF_T
            g = np.where(out > 0, np.sqrt(out ** 2 + np.maximum(slab, 0) ** 2), slab)
            return g - r

        self.xL = AR.solve(al, self.lwant, (), (lambda o: limb(o, al), offracket), log=log, jerk=0.9)
        oL = self.oL = al.fk(self.xL)
        q = self.q
        for s, o in (('R', oR), ('L', oL)):
            put = lambda name, c: q.__setitem__((slice(None), ix[name]), qmul(c, bc(sk.R[ix[name]], n)))
            put(f'clavicle.{s}', o['c_cl']), put(f'upperarm.{s}', o['c_up'])
            a = ar if s == 'R' else al
            put(f'forearm.{s}', qmul(o['c_f0'], rotvec(a.fo_ax * o['tw'] * 0.60)))
            for b in ('hand', 'fingers1', 'fingers2', 'thumb'):
                put(f'{b}.{s}', o['c_ha'])
        self.q = qnorm(q)
        self.H = sk.rig.fk(self.q, self.pel_s, self.sc)
        return self

    # ------------------------------------------------------------ results
    def racket_world(self):
        o = self.oR
        return o['P'], o['A'], o['N'], o['C']

    def joints(self):
        q, H, sk, sc = self.q, self.H, self.sk, self.sc
        J = {k: H[:, sk.ix[b]] for k, b in (('pelvis', 'hips'), ('chest', 'chest'), ('neck', 'neck'), ('head', 'head'))}
        for s in 'LR':
            for k, b in (('sh', 'upperarm'), ('el', 'forearm'), ('wr', 'hand'), ('hip', 'thigh'), ('kn', 'shin'), ('an', 'foot')):
                J[k + s] = H[:, sk.ix[f'{b}.{s}']]
            J['heel' + s] = sk.rig.point(q, H, sc, f'foot.{s}', sk.J[f'heel{s}'])
            J['toe' + s] = sk.rig.point(q, H, sc, f'foot.{s}', sk.J[f'ball{s}'])
            J['palm' + s] = sk.rig.point(q, H, sc, f'hand.{s}', sk.F[s]['palm'])
        return J
