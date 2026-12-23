"""BALL / passes: ballistic solutions between the REAL release point (hands at t0) and the REAL catch point (hands at t1).
No drag. A pass that the authored times make impossible (or limp) is reported with a corrected arrival time, never bent."""
from dataclasses import dataclass

import numpy as np

from gev2.ball.common import G, R, UP, clearance, norm

# plausible mean horizontal speed of the ball (m/s): limp below lo, not throwable above hi, nominal used for the proposal
SPEED = {'chest': (6.5, 16.0, 10.0), 'bounce': (5.0, 12.0, 8.0), 'lateral': (6.0, 14.0, 9.0), 'overhead': (7.0, 17.0, 11.0), 'skip': (8.0, 17.0, 12.0),
         'outlet': (9.0, 18.0, 13.0), 'pocket': (3.5, 9.0, 5.5), 'lob': (4.0, 10.0, 7.0), 'corner': (7.0, 16.0, 11.0)}
SPIN_HZ = {'chest': -2.2, 'overhead': -2.0, 'skip': -2.4, 'outlet': -2.4, 'lateral': -1.4, 'corner': -2.2, 'lob': -1.8, 'bounce': 1.2, 'pocket': 1.4}  # < 0 backspin
KAPPA_PASS = 0.65         # horizontal speed kept by a thrown ball at the floor (friction grips: 0.6 with no spin)


@dataclass
class Flight:
    t0: float
    t1: float
    P0: np.ndarray
    P1: np.ndarray
    v0: np.ndarray
    tb: float = None              # floor contact of a bounce pass
    F: np.ndarray = None
    vb: np.ndarray = None         # velocity right after the floor
    style: str = 'chest'
    e: float = None

    def pos(self, t):
        t = np.asarray(t, float)
        a = (t - self.t0)[..., None]
        p = self.P0 + self.v0 * a - 0.5 * G * UP * a * a
        if self.tb is None:
            return p
        b = (t - self.tb)[..., None]
        return np.where(b < 0, p, self.F + self.vb * b - 0.5 * G * UP * b * b)

    def vel(self, t):
        if self.tb is None or t < self.tb:
            return self.v0 - G * UP * (t - self.t0)
        return self.vb - G * UP * (t - self.tb)

    @property
    def speed(self):
        return float(np.hypot(*(self.P1 - self.P0)[:2]) / max(1e-6, self.t1 - self.t0))

    def spin_axis(self):
        """unit axis of a ROLLING (top) spin for the flight direction; backspin = negative rate about it"""
        return norm(np.cross(UP, self.v0 * [1, 1, 0]))


def ballistic(P0, P1, t0, t1, style='chest'):
    T = t1 - t0
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    return Flight(t0, t1, P0, P1, (P1 - P0) / T + 0.5 * G * T * UP, style=style)


def bounce_pass(P0, P1, t0, t1, e=0.80, kappa=KAPPA_PASS):
    """release -> floor -> catch with a real floor: solves the time of the bounce so that the vertical restitution is `e`;
    the place of the bounce follows from the friction (kappa). For a catch at the waist that is 50-60 % of the way; two
    thirds needs a low catch (knee height) or a slower ball."""
    P0, P1, T = np.asarray(P0, float), np.asarray(P1, float), t1 - t0

    def rest(T1):
        T2 = T - T1
        return ((P1[2] - R) / T2 + 0.5 * G * T2) / ((P0[2] - R) / T1 + 0.5 * G * T1)
    lo, hi = 0.05 * T, 0.95 * T
    for _ in range(60):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if rest(m) < e else (lo, m)
    T1 = 0.5 * (lo + hi)
    T2 = T - T1
    D = (P1 - P0) * [1, 1, 0]
    v1 = D / (T1 + kappa * T2)
    F = P0 + v1 * T1
    F[2] = R
    vz0 = -((P0[2] - R) / T1 - 0.5 * G * T1)
    vu = (P1[2] - R) / T2 + 0.5 * G * T2
    f = Flight(t0, t1, P0, P1, v1 + UP * vz0, t0 + T1, F, v1 * kappa + UP * vu, 'bounce', e)
    f.share = T1 / (T1 + kappa * T2)
    f.kappa = kappa
    return f


def lob(P0, P1, t0, peak=3.4, style='lob'):
    """pass with a given apex height: the flight time follows"""
    zp = max(peak, P0[2] + 0.05, P1[2] + 0.05)
    T = np.sqrt(2 * (zp - P0[2]) / G) + np.sqrt(2 * (zp - P1[2]) / G)
    return ballistic(P0, P1, t0, t0 + float(T), style)


def lead_catch(track, t1, v=None, reach=0.0):
    """catch point of a moving player: his hands at t1 (track callable) + `reach` metres along his run"""
    p = np.asarray(track(t1), float)
    if v is None:
        v = (np.asarray(track(t1 + 0.02)) - np.asarray(track(t1 - 0.02))) / 0.04
    return p + norm(v) * reach * (np.linalg.norm(v) > 0.5)


def solve(style, P0, P1, t0, t1):
    return bounce_pass(P0, P1, t0, t1) if style in ('bounce', 'pocket') and P0[2] > 0.45 else ballistic(P0, P1, t0, t1, style)


def check(f, style=None):
    """plausibility of a pass: list of (level, text) and the proposed t1 when the authored one is off"""
    s = style or f.style
    lo, hi, nom = SPEED.get(s, SPEED['chest'])
    D = float(np.hypot(*(f.P1 - f.P0)[:2]))
    out, prop = [], None
    if f.speed > hi:
        prop = f.t0 + D / nom
        out.append(('ERROR', f'{s} pass needs {f.speed:.1f} m/s over {D:.1f} m (max {hi:.0f}): arrive at {prop:.2f} s instead of {f.t1:.2f} s'))
    elif f.speed < lo:
        prop = f.t0 + D / nom
        out.append(('WARN', f'{s} pass floats at {f.speed:.1f} m/s over {D:.1f} m (apex {apex(f):.2f} m): a real one arrives at {prop:.2f} s instead of {f.t1:.2f} s'))
    if f.tb is not None:
        if f.v0[2] > 0.3:
            out.append(('ERROR', f'bounce pass would have to be thrown UP ({f.v0[2]:.1f} m/s): too slow, the ball cannot come back to {f.P1[2]:.2f} m'))
        if not 0.42 <= f.share <= 0.75:
            out.append(('WARN', f'bounce at {f.share * 100:.0f} % of the distance'))
    return out, prop


def apex(f):
    vz = f.v0[2]
    return float(f.P0[2] + max(0.0, vz) ** 2 / (2 * G))


def lane_margin(f, caps_by_player, fps, skip=0.06):
    """smallest gap between the flying ball and the bodies / arms of the given players: (gap, player, part, time)"""
    t = np.arange(f.t0 + skip, f.t1 - skip + 1e-9, 1 / 120)
    P = f.pos(t)
    best = (9.0, None, None, None)
    for pid, caps in caps_by_player.items():
        for name, g in clearance(P, caps, t * fps).items():
            i = int(np.argmin(g))
            if g[i] < best[0]:
                best = (float(g[i]), pid, name, float(t[i]))
    return best


def handoff(giver, taker, t0, t1):
    """hand-off: the ball never flies, it slides from the giver's hands to the taker's. giver / taker: callables t -> centre"""
    def pos(t):
        u = np.clip((np.asarray(t, float) - t0) / max(1e-3, t1 - t0), 0, 1)
        w = (u * u * (3 - 2 * u))[..., None]
        return np.asarray(giver(t)) * (1 - w) + np.asarray(taker(t)) * w
    return pos
