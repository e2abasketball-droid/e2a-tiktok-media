"""BALL / dribble engine: push from the hand -> free fall -> floor (restitution 0.76-0.82, friction) -> free flight up ->
hand contact (30-45 % of the cycle) in which hand and ball move together.

Everything is solved per bounce from the HAND TRACKS (where the ball centre would be if that hand held it): the release height
and the catch height are the hand's own heights, moved as little as possible so that the restitution of the floor is respected.
In plan the ball flies straight from release to catch, so the bounce point lies between them (ahead when running, in the
middle of a crossover); the horizontal speed drops by `kappa` at the floor (friction), which also sets the spin.
"""
from dataclasses import dataclass, field

import numpy as np

from gev2.ball.common import E_FLOOR, G, HOLD, R, UP, hermite, lerp_at, norm, seg_dist, smooth

E_OK = (0.76, 0.82)
FRACTION = (0.30, 0.45)      # hand-contact share of the cycle
KAPPA = 0.9                  # horizontal speed kept through a dribble bounce (the push gives the ball nearly rolling spin)
# move -> (lateral, forward, ball height at the top of the hand contact, cycle s) in the body frame, scale 1
STYLE = {'low': (0.40, 0.30, 0.62, 0.42), 'normal': (0.42, 0.30, 0.92, 0.60), 'speed': (0.42, 0.42, 0.98, 0.52), 'hesitation': (0.42, 0.26, 1.06, 0.78)}
SWITCH = {'crossover': ((0.32, 0.42), (0.32, 0.42), 0.62), 'between': ((0.30, 0.22), (0.30, 0.02), 0.66), 'behind': ((0.36, -0.30), (0.36, -0.30), 0.70)}


@dataclass
class Bounce:
    tp: float; tf: float; tc: float            # push release, floor, hand contact again
    s0: str; s1: str                           # pushing hand, receiving hand
    P: np.ndarray; F: np.ndarray; C: np.ndarray
    v1: np.ndarray; v2: np.ndarray             # horizontal velocity before / after the floor
    vp: float; vi: float; vu: float; vc: float  # vertical speeds: push (down), impact, off the floor, at the catch (up)
    e: float
    dz: tuple = (0.0, 0.0)                     # how far the hand had to move (release, catch)
    shift: np.ndarray = field(default_factory=lambda: np.zeros(3))
    kind: str = 'dribble'

    def pos(self, t):
        t = np.asarray(t, float)
        a, b = np.maximum(t - self.tp, 0), t - self.tf
        dn = self.P + self.v1 * a[..., None] + UP * (-(self.vp * a) - 0.5 * G * a * a)[..., None]
        up = self.F + self.v2 * b[..., None] + UP * (self.vu * b - 0.5 * G * b * b)[..., None]
        return np.where((t < self.tf)[..., None], dn, up)

    @property
    def vel_push(self):
        return self.v1 - UP * self.vp

    @property
    def vel_catch(self):
        return self.v2 + UP * self.vc


def solve_bounce(h0, h1, fps, tf, per, e_goal=E_FLOOR, kappa=KAPPA, limit=0.08, tmin=-1e9, tmax=1e9, free=0.62):
    """h0 / h1: ball-centre tracks of the pushing and of the receiving hand (n,3). Finds release and catch times around the
    floor contact tf (cycle length per). Returns (T1, T2, e, a, b): a / b = vertical shift of the hand at release / catch"""
    T1 = np.arange(0.085, 0.31, 0.005)
    T2 = np.arange(0.10, 0.42, 0.005)
    T1, T2 = T1[T1 <= max(0.09, tf - tmin)], T2[T2 <= max(0.105, tmax - tf)]
    zP = lerp_at(h0, (tf - T1) * fps)[:, 2][:, None]
    zC = lerp_at(h1, (tf + T2) * fps)[:, 2][None, :]
    t1, t2 = T1[:, None], T2[None, :]
    best = None
    for e in (e_goal, 0.77, 0.81, E_OK[0], E_OK[1]):
        vi0 = (zP - R) / t1 + 0.5 * G * t1
        vu0 = (zC - R) / t2 + 0.5 * G * t2
        r = e * vi0 - vu0
        ca, cb = -e / t1, 1 / t2
        a, b = r * ca / (ca**2 + cb**2), r * cb / (ca**2 + cb**2)
        vi, vu = vi0 + a / t1, vu0 + b / t2
        vp, vc = vi - G * t1, vu - G * t2
        J = (a / 0.05) ** 2 + (b / 0.05) ** 2 + (((t1 + t2) / per - free) / 0.05) ** 2 + ((e - e_goal) / 0.03) ** 2 * 0.3
        J = J + 40 * np.maximum(0, np.abs(a) - limit) / 0.02 + 40 * np.maximum(0, np.abs(b) - limit) / 0.02
        J = J + (np.maximum(0, 1.0 - vp) / 0.3) ** 2 + (np.maximum(0, vp - 5.0) / 0.6) ** 2
        J = J + (np.maximum(0, 0.25 - vc) / 0.15) ** 2 * 4 + (np.maximum(0, vc - 2.4) / 0.6) ** 2
        i, j = np.unravel_index(np.argmin(J), J.shape)
        if best is None or J[i, j] < best[0]:
            best = (J[i, j], float(T1[i]), float(T2[j]), e, float(a[i, j]), float(b[i, j]))
    return best[1:]


def make_bounce(h0, h1, fps, tf, sol, s0, s1, kappa=KAPPA, shift=None, kind='dribble'):
    T1, T2, e, a, b = sol
    sh = np.zeros(3) if shift is None else np.asarray(shift, float)
    P = lerp_at(h0, (tf - T1) * fps) + UP * a + sh
    C = lerp_at(h1, (tf + T2) * fps) + UP * b + sh
    D = (C - P) * [1, 1, 0]
    v1 = D / (T1 + kappa * T2)
    v2 = v1 * kappa
    vi = (P[2] - R) / T1 + 0.5 * G * T1
    vu = (C[2] - R) / T2 + 0.5 * G * T2
    F = np.array([P[0] + v1[0] * T1, P[1] + v1[1] * T1, R])
    return Bounce(tf - T1, tf, tf + T2, s0, s1, P, F, C, v1, v2, vi - G * T1, vi, vu, vu - G * T2, vu / vi, (a, b), sh, kind)


FAR = 0.26         # m: largest sideways move of a dribble whose hand track goes over the legs (reported)
ROUND = 0.40       # m: the same for a dribble that would hit the floor between his feet


def leg_shift(b, legs, fps, margin=0.03, out=None):
    """horizontal shift that keeps the flying ball clear of legs and feet (list of capsules); returns (shift, worst gap)"""
    t = np.linspace(b.tp, b.tc, 25)
    P = b.pos(t)
    worst, push = 9.0, np.zeros(3)
    for name, a, c, rad in legs:
        d, q = seg_dist(P, lerp_at(a, t * fps), lerp_at(c, t * fps))
        g = d - rad - R
        i = int(np.argmin(g))
        if g[i] < worst:
            worst = float(g[i])
            v = (P[i] - q[i]) * [1, 1, 0]
            push = norm(v if out is None else v + np.asarray(out) * 0.15) * max(0.0, margin - g[i])
    return push, worst


def between(b, feet, frame, fps):
    """m: how far the floor contact of a dribble of one hand lies under the body, inside the foot of that hand (0 = beside the foot of that hand or in front of both). Without a plan nobody
    dribbles through his own legs. feet = {'L': (point a, point b), 'R': ...} tracks (n, 3), frame = (forward, right) (n, 3)"""
    if b.kind != 'dribble' or b.s0 != b.s1:
        return 0.0
    fw, out = (norm(lerp_at(x, b.tf * fps)) for x in frame)
    out = out * (1 if b.s0 == 'R' else -1)
    P = {s: np.stack([lerp_at(x, b.tf * fps) for x in feet[s]]) for s in 'LR'}
    own, oth = P[b.s0], P['L' if b.s0 == 'R' else 'R']
    side = float((own @ out).max() + 0.03 - b.F @ out)                          # to come out beside the foot of the hand
    front = float(max((own @ fw).max(), (oth @ fw).max()) + 0.06 - b.F @ fw)    # to come out in front of both
    back = float(b.F @ fw - min((own @ fw).min(), (oth @ fw).min()))
    return max(0.0, min(side, front)) if back > 0 else 0.0


def plan_rhythm(t0, t1, per, first=0.16, last=0.24):
    """evenly spaced floor contacts for a dribble window: the ball is in the hand at t0 and back in it before t1"""
    a, b = t0 + first, t1 - last
    if b <= a:
        return [0.5 * (t0 + t1)]
    k = max(1, int(round((b - a) / per)))
    return list(np.linspace(a, b, k + 1))


# ------------------------------------------------------------------------------------------------ the rhythm of a person (V2.1)
CONTROL, CHANGE, LONG = 0.56, 0.36, 0.60      # s between floor contacts: standing or walking, around a change of hands, a push ahead on the run
TILT = (0.18, 0.30, 0.30)                       # palm over the front of the ball (standing), behind it (running), outside
SPIN_PUSH = (0.55, 1.05)                       # turns per second of backspin that the hand leaves on the ball at a push (200 to 380 deg/s)


def tempo(v):
    """seconds between two floor contacts at a body speed v (m/s): control, a little quicker when he starts to run, long when he pushes the ball ahead"""
    return CONTROL - 0.05 * smooth((v - 1.6) / 1.4) + (LONG - CONTROL + 0.05) * smooth((v - 3.2) / 1.6)


def plan_natural(first, last, speed, cross, seed):
    """floor contacts between the first and the last one: every interval has the length of its situation (tempo of the body speed, quick around a change
    of hands) and its own small deviation (+-7 %, fixed by the seed). A change of hands stays on its second. Returns (floors, indices of the changes)"""
    r = np.random.default_rng(seed)
    pts = [first] + sorted(c for c in cross if first + 0.25 < c < last - 0.25) + [last]
    out, idx = [first], []
    for j, (a, b) in enumerate(zip(pts, pts[1:])):
        def want(t):
            q = float(tempo(speed(t)))
            for c in pts[1:-1]:
                q = q + (CHANGE + 0.03 - q) * float(smooth(1 - (abs(t - c) - 0.20) / 0.25))
            return q
        g, t = [], a
        while t < b + 1.0:
            g.append(want(min(t + 0.2, b)) * (1 + r.uniform(-0.07, 0.07)))
            t += g[-1]
        m = min(range(1, len(g) + 1), key=lambda q: abs(np.log((b - a) / sum(g[:q]))) + (9.0 if q > 1 and (b - a) / q < 0.335 else 0.0))      # as many as fit best
        g = g[:m]
        k = (b - a) / sum(g)
        out += list(a + np.cumsum(np.array(g) * k))
        out[-1] = b
        if j < len(pts) - 2:
            idx.append(len(out) - 1)
    return [float(x) for x in out], idx


def detect_floors(z, fps, i0, i1, zmax=0.34):
    """floor contact times in a baked ball height track: V-shaped minima, refined between frames"""
    out = []
    for i in range(max(i0, 1), min(i1, len(z) - 2) + 1):
        if z[i] < zmax and z[i] <= z[i - 1] and z[i] < z[i + 1]:
            vd = (z[i - 2] - z[i - 1]) * fps + G * 1.5 / fps if i >= 2 else 4.0
            vu = (z[i + 2] - z[i + 1]) * fps + G * 1.5 / fps if i + 2 < len(z) else 4.0
            if vd > 0.8 and vu > 0.8:   # intersection of the falling line from i-1 and the rising line to i+1 (relative to i)
                x = ((z[i - 1] - z[i + 1]) - vd * 1 / fps + vu * 1 / fps) / (vd + vu)
                out.append((i + float(np.clip(x * fps, -0.9, 0.9))) / fps)
            else:
                out.append(i / fps)
    return out


class Dribble:
    """one dribble window [t0, t1] of one player.
    tracks: {'L': (n,3), 'R': (n,3)} ball-centre track of each hand; floors: floor contact times; sides: list of (push hand,
    receiving hand) per bounce; legs: capsules of legs and feet; arm: {'L': (shoulder track, arm length), 'R': ...} keeps a dribble
    that is moved off the legs where the hand can still reach it"""

    def __init__(self, tracks, fps, t0, t1, floors, sides, legs=(), limit=0.08, kappa=KAPPA, out=None, e_goal=E_FLOOR, kinds=None, leg_limit=None, arm=None, feet=None, frame=None):
        leg_limit = leg_limit or limit
        self.arm, self.feet, self.frame = arm, feet, frame
        self.fps, self.t0, self.t1 = fps, t0, t1
        self.tracks = tracks
        self.bounces, self.notes = [], []
        for k, tf in enumerate(floors):
            nb = [floors[j + 1] - floors[j] for j in (k - 1, k) if 0 <= j < len(floors) - 1]
            per = float(np.clip(np.mean(nb) if nb else 0.55, 0.34, 1.0))
            s0, s1 = sides[k]
            lo = self.bounces[-1].tc + 0.30 * per if self.bounces else t0
            sol = solve_bounce(tracks[s0], tracks[s1], fps, tf, per, e_goal, kappa, limit, lo, t1)
            kd = kinds[k] if kinds else ('dribble' if s0 == s1 else 'crossover')
            b = make_bounce(tracks[s0], tracks[s1], fps, tf, sol, s0, s1, kappa, kind=kd)
            b.leg_gap = leg_shift(b, legs, fps)[1] if legs else None
            if legs and (b.leg_gap < 0.02 or feet and between(b, feet, frame, fps) > 0):
                b = self.clear_legs(b, (tracks[s0], tracks[s1], fps, tf, sol, s0, s1, kappa), kd, legs, leg_limit)
            far = float(np.linalg.norm(b.shift))
            if far > leg_limit + 1e-6:
                self.notes.append(f'bounce at {tf:.2f} s: hand moved {far * 100:.0f} cm to keep the ball off the legs')
            if b.leg_gap is not None and b.leg_gap < 0:
                self.notes.append(f'bounce at {tf:.2f} s: ball {-b.leg_gap * 100:.1f} cm into a leg')
            self.bounces.append(b)

    def clear_legs(self, b, args, kd, legs, limit, want=0.02):
        """smallest sideways / forward move of the hand (release and catch together) that takes the ball path clear of every leg,
        foot and nearby body part; if none is clear, the one that leaves most room"""
        fps = self.fps
        t = np.linspace(b.tp, b.tc, 19)
        near = [(lerp_at(a, t * fps), lerp_at(c, t * fps), rad) for _, a, c, rad in legs]
        P0 = b.pos(t)
        near = [q for q in near if (seg_dist(P0, q[0], q[1])[0] - q[2] - R).min() < limit + want]
        ends = [(X + UP * HOLD - lerp_at(self.arm[s][0], tx * fps), self.arm[s][1]) for s, tx, X in ((b.s0, b.tp, b.P), (b.s1, b.tc, b.C))] if self.arm else []
        best = (-9.0, 9.0, np.zeros(3))
        through = lambda sh: between(make_bounce(*args[:7], args[7], sh, kd), self.feet, self.frame, fps) if self.feet else 0.0      # noqa: E731
        wide = through(np.zeros(3)) > 0
        out = norm(lerp_at(self.frame[1], b.tf * fps)) * (1 if b.s0 == 'R' else -1) if wide else np.zeros(3)
        ways = []
        for r in np.arange(0.0, max(limit, ROUND if wide else FAR) + 1e-6, 0.02):
            if r > limit + 1e-6 and best[0] >= 0 and not wide:    # beyond the usual correction only while the ball would still be inside a leg
                break
            for th in np.arange(0, 2 * np.pi, np.pi / 8) if r > 0 else (0.0,):
                sh = np.array([np.cos(th), np.sin(th), 0.0]) * r
                g = min((float((seg_dist(P0 + sh, x, y)[0] - rad - R).min()) for x, y, rad in near), default=9.0)   # no leg near the path: clear
                g = min(g, want) - max([0.0] + [float(np.linalg.norm(d + sh)) - ln - 0.01 for d, ln in ends])
                g -= through(sh) if wide and g > min(best[0], want - 1e-6) else 0.0
                if g > best[0] + 1e-4:
                    best = (g, r, sh)
                if wide and g >= want - 1e-6:
                    ways.append((r - 0.7 * float(sh @ out), r, sh))
            if best[0] >= want - 1e-6 and not wide:
                break
        if ways:                                     # out of the feet: rather outside than far ahead
            best = (want, *min(ways, key=lambda x: x[0])[1:])
        b = make_bounce(*args[:3], args[3], args[4], args[5], args[6], args[7], best[2], kd)
        b.leg_gap = leg_shift(b, legs, fps)[1]
        return b

    def touching(self, t):
        """hand(s) on the ball at time t: 'L', 'R' or None"""
        for b in self.bounces:
            if t < b.tp - 1e-9:
                return b.s0
            if t < b.tc - 1e-9:
                return None
        return self.bounces[-1].s1 if self.bounces else 'R'

    def contact_path(self, t, a, b, base):
        """ball in the hand between catch a and push b (Bounce or None at the ends of the window)"""
        if a is not None and b is not None and b.tp - a.tc < 0.36:
            return hermite(a.C, a.vel_catch, b.P, b.vel_push, b.tp - a.tc, t - a.tc)
        p = base(t)
        if a is not None:
            T = min(0.16, (b.tp - a.tc) / 2 if b is not None else 9)
            v = (base(a.tc + 1e-3) - base(a.tc)) / 1e-3
            p = p + hermite(a.C - base(a.tc), a.vel_catch - v, np.zeros(3), np.zeros(3), T, t - a.tc)
        if b is not None:
            T = min(0.16, max(0.05, (b.tp - (a.tc if a is not None else self.t0)) / (2 if a is not None else 1)))
            v = (base(b.tp) - base(b.tp - 1e-3)) / 1e-3
            p = p + np.where((t > b.tp - T)[..., None], hermite(np.zeros(3), np.zeros(3), b.P - base(b.tp), b.vel_push - v, T, t - (b.tp - T)), 0.0)
        return p

    def pos(self, t, base=None):
        """ball centre at times t (m,); base(t) -> held-ball track used before the first push and after the last catch"""
        t = np.asarray(t, float)
        fps = self.fps
        out = np.zeros((len(t), 3))
        prev = None
        done = np.zeros(len(t), bool)
        for b in self.bounces + [None]:
            s = b.s0 if b is not None else (prev.s1 if prev is not None else 'R')
            bs = base or (lambda q, s=s: lerp_at(self.tracks[s], np.asarray(q) * fps))
            m = ~done & (t < (b.tp if b is not None else 1e9))
            if m.any():
                out[m] = self.contact_path(t[m], prev, b, bs)
            done |= m
            if b is not None:
                m = ~done & (t < b.tc)
                if m.any():
                    out[m] = b.pos(t[m])
                done |= m
            prev = b
        return out

    def phase(self, t):
        """'down' (from the top of the hand contact to the floor) or 'up'"""
        z = self.pos(np.array([t - 0.004, t + 0.004]))[:, 2]
        return 'down' if z[1] < z[0] else 'up'

    def report(self):
        out = []
        for k, b in enumerate(self.bounces):
            nx = self.bounces[k + 1] if k + 1 < len(self.bounces) else None
            per = nx.tf - b.tf if nx else None
            out.append({'t_push': round(b.tp, 3), 't_floor': round(b.tf, 3), 't_catch': round(b.tc, 3), 'hands': b.s0 + b.s1, 'kind': b.kind, 'e': round(b.e, 3),
                        'push_speed': round(float(b.vp), 2), 'floor_xy': [round(float(x), 3) for x in b.F[:2]], 'z_release': round(float(b.P[2]), 3), 'z_catch': round(float(b.C[2]), 3),
                        'leg_gap': None if b.leg_gap is None else round(b.leg_gap, 3), 'period': None if per is None else round(per, 3),
                        'contact_share': None if per is None else round((nx.tp - b.tc) / per, 3), 'hand_dz': [round(x, 3) for x in b.dz], 'shift': round(float(np.linalg.norm(b.shift)), 3)})
        return out


def body_tracks(pelvis, fwd, sc=1.0, style='normal', pump=None, lead=0.0, speed=None):
    """hand tracks (ball centre, both hands) for a body without arm animation: pelvis (n,3), fwd (n,3) heading. `pump` (n,)
    adds the vertical pumping of the hand (0 = top of the contact, 1 = release height); lead = extra forward metres per m/s"""
    lat, fw, z, _ = STYLE[style]
    rt = np.stack([fwd[:, 1], -fwd[:, 0], np.zeros(len(fwd))], -1)
    zz = z * sc - (0.0 if pump is None else 0.16 * pump)
    f = fw * sc + (0.0 if speed is None else lead * speed)
    base = pelvis * [1, 1, 0] + fwd * np.reshape(f * np.ones(len(pelvis)), (-1, 1))
    return {s: base + rt * (lat * sc * (1 if s == 'R' else -1)) + UP * np.reshape(zz * np.ones(len(pelvis)), (-1, 1)) for s in 'LR'}


def switch_tracks(tracks, pelvis, fwd, fps, floors, sides, moves, sc=1.0):
    """re-aims the hand tracks around hand changes: moves = {bounce index: 'crossover' | 'between' | 'behind'}. The pushing
    hand is at the first spot at the release, the receiving hand waits at the second one"""
    rt = np.stack([fwd[:, 1], -fwd[:, 0], np.zeros(len(fwd))], -1)
    out = {s: tracks[s].copy() for s in 'LR'}
    n = len(pelvis)
    t = np.arange(n) / fps
    for k, mv in moves.items():
        (l0, f0), (l1, f1), z = SWITCH[mv]
        for s, (l, f), tc in ((sides[k][0], (l0, f0), floors[k] - 0.16), (sides[k][1], (l1, f1), floors[k] + 0.18)):
            tgt = pelvis * [1, 1, 0] + fwd * (f * sc) + rt * (l * sc * (1 if s == 'R' else -1)) + UP * (z * sc)
            w = np.clip(1 - np.maximum(0, np.abs(t - tc) - 0.10) / 0.22, 0, 1)
            w = (w * w * (3 - 2 * w))[:, None]
            out[s] = out[s] * (1 - w) + tgt * w
    return out


def palm_dir(fwd, side, run=None):
    """unit vector ball centre -> palm for the dribbling hand: on top, slightly behind and outside. run (n,) 0..1 = natural dribble: standing, the hand lies over the
    top of the ball (a wrist that is bent back 40 degrees instead of 66), on the run it is behind it and pushes it ahead"""
    rt = np.stack([fwd[:, 1], -fwd[:, 0], np.zeros(len(fwd))], -1)
    back = 0.28 if run is None else (-TILT[0] + (TILT[1] + TILT[0]) * np.asarray(run))[:, None]
    return norm(UP * 0.88 - fwd * back + rt * ((0.36 if run is None else TILT[2]) * (1 if side == 'R' else -1)))


__all__ = ['Bounce', 'Dribble', 'solve_bounce', 'make_bounce', 'plan_rhythm', 'detect_floors', 'body_tracks', 'switch_tracks', 'palm_dir', 'STYLE', 'HOLD', 'plan_natural', 'tempo']
