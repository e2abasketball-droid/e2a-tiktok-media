"""BALL / shots: jump shot, floater, hook, layup (finger roll over the front of the ring or off the glass) as gravity
parabolas from the release hand, and what happens afterwards: net, floor, or rim / board and a rebound.

A made shot is defined by the ball CENTRE crossing the ring plane at the ring centre from above; the flight time follows
from the release angle, so an authored time that would send the ball through the iron is corrected and reported."""
from dataclasses import dataclass, field

import numpy as np

from gev2.ball.common import BOARD_Y, E_BOARD, E_FLOOR, E_RIM, G, NET_L, R, RIM, RING_IN, UP, board_gap, lerp_at, norm, ring_gap

ANGLE = {'shot': (47.0, 56.0), 'floater': (56.0, 66.0), 'hook': (50.0, 62.0)}
SPIN_HZ = {'shot': -2.1, 'floater': -1.6, 'hook': -1.4, 'layup': -0.8, 'glass': -1.0}


@dataclass
class Shot:
    t0: float; t1: float                    # release, ball centre in the ring plane
    P0: np.ndarray; v0: np.ndarray
    kind: str = 'shot'
    tg: float = None; Pg: np.ndarray = None; vg: np.ndarray = None  # glass contact and velocity after it
    notes: list = field(default_factory=list)

    def pos(self, t):
        t = np.asarray(t, float)
        a = (t - self.t0)[..., None]
        p = self.P0 + self.v0 * a - 0.5 * G * UP * a * a
        if self.tg is None:
            return p
        b = (t - self.tg)[..., None]
        return np.where(b < 0, p, self.Pg + self.vg * b - 0.5 * G * UP * b * b)

    def vel(self, t):
        return self.v0 - G * UP * (t - self.t0) if self.tg is None or t < self.tg else self.vg - G * UP * (t - self.tg)

    @property
    def release_deg(self):
        return float(np.degrees(np.arctan2(self.v0[2], np.hypot(*self.v0[:2]))))

    @property
    def entry_deg(self):
        v = self.vel(self.t1)
        return float(np.degrees(np.arctan2(-v[2], np.hypot(*v[:2]))))

    @property
    def apex(self):
        return float(self.P0[2] + max(0, self.v0[2]) ** 2 / (2 * G))


def time_for_angle(P0, deg, aim=RIM):
    D, dz = float(np.hypot(*(aim - P0)[:2])), float(aim[2] - P0[2])
    k = D * np.tan(np.radians(deg)) - dz
    return float(np.sqrt(2 * k / G)) if k > 0 else None


def arc(P0, t0, T, aim=RIM, kind='shot'):
    P0 = np.asarray(P0, float)
    return Shot(t0, t0 + T, P0, (aim - P0) / T + 0.5 * G * T * UP, kind)


def jump_shot(P0, t0, t1=None, kind='shot', angle=None, aim=RIM):
    """release angle kept inside the realistic band; the authored flight time is used when it already gives such an angle"""
    lo, hi = angle or ANGLE[kind]
    P0 = np.asarray(P0, float)
    Tl, Th = time_for_angle(P0, lo, aim), time_for_angle(P0, hi, aim)
    T = np.clip(t1 - t0, Tl, Th) if t1 is not None else 0.5 * (Tl + Th)
    s = arc(P0, t0, float(T), aim, kind)
    if t1 is not None and abs(T - (t1 - t0)) > 1e-3:
        a = arc(P0, t0, t1 - t0, aim, kind)
        s.notes.append(f'authored flight {t1 - t0:.2f} s = {a.release_deg:.0f} deg release: used {T:.2f} s ({s.release_deg:.0f} deg)')
    return s


def _ok_ring(s, margin=0.004):
    """clearance of the flight to the ring iron and board before the ball centre crosses the ring plane"""
    t = np.linspace(s.t0, s.t1, 90)
    P = s.pos(t)
    g = ring_gap(P)
    b = board_gap(P)
    if s.tg is not None:
        b = np.where(np.abs(t - s.tg) < 0.035, 9.0, b)
    return float(g.min()), float(b.min())


def glass(P0, t0, ta, e=E_BOARD, cx=0.85, cz=0.90):
    """bank: release -> front of the board (ball centre one radius off it) after ta s -> ring centre. Closed form."""
    P0 = np.asarray(P0, float)
    yg = BOARD_Y + R
    vy = (yg - P0[1]) / ta
    if vy >= -0.05:
        return None
    vy2 = -e * vy
    tb = (RIM[1] - yg) / vy2
    zg = (RIM[2] + 0.5 * G * tb * tb + cz * tb * (P0[2] / ta + 0.5 * G * ta)) / (1 + cz * tb / ta)
    xg = cx * tb / ta * P0[0] / (1 + cx * tb / ta)
    Pg = np.array([xg, yg, zg])
    v0 = (Pg - P0) / ta + 0.5 * G * ta * UP
    vin = v0 - G * ta * UP
    s = Shot(t0, t0 + ta + tb, P0, v0, 'glass', t0 + ta, Pg, np.array([vin[0] * cx, vy2, vin[2] * cz]))
    return s


def layup(P0, t0, t1=None, prefer=None, tmax=1.05):
    """picks the quickest clean way in: finger roll over the ring or off the glass. prefer: None | 'glass' | 'direct'"""
    P0 = np.asarray(P0, float)
    side = abs(np.degrees(np.arctan2(P0[0], P0[1] - RIM[1])))      # 0 = in front of the ring, 90 = beside it
    cand = []
    for T in np.arange(0.34, tmax, 0.01):
        s = arc(P0, t0, float(T), RIM, 'layup')
        if s.entry_deg < 38 or s.vel(s.t1)[2] > -0.8:
            continue
        g, b = _ok_ring(s)
        J = T + 6 * max(0, 0.004 - g) / 0.01 + 6 * max(0, 0.0 - b) / 0.01 + (0.25 if prefer == 'glass' else 0) + (0.12 if 25 <= side <= 75 else 0)
        cand.append((J, min(g, b), s))
    for ta in np.arange(0.22, 0.95, 0.01):
        s = glass(P0, t0, float(ta))
        if s is None or not 3.22 <= s.Pg[2] <= 3.80 or abs(s.Pg[0]) > 0.62 or s.vel(s.t1)[2] > -0.6:
            continue
        g, b = _ok_ring(s)
        J = (s.t1 - t0) + 6 * max(0, 0.004 - g) / 0.01 + 6 * max(0, 0.0 - b) / 0.01 + 0.4 * abs(s.Pg[2] - 3.42) + (0.4 if prefer == 'direct' else 0)
        cand.append((J, min(g, b), s))
    if not cand:
        s = arc(P0, t0, 0.62, RIM, 'layup')
        s.notes.append('no clean layup path from this release point')
        return s
    J, g, s = min(cand, key=lambda c: c[0])
    s.gap = g
    if g < -0.005:
        s.notes.append(f'best path still grazes the iron / glass by {-g * 100:.1f} cm')
    if t1 is not None and abs(s.t1 - t1) > 0.05:
        a = arc(P0, t0, t1 - t0, RIM + UP * 0.05, 'layup')
        s.notes.append(f'authored {t1 - t0:.2f} s flight tops out {max(0, a.apex - RIM[2]) * 100:.0f} cm above the ring plane, ring overlap {max(0, -_ok_ring(a)[0]) * 100:.0f} cm: '
                       f'needs {s.t1 - t0:.2f} s ({"off the glass" if s.tg else "over the front of the ring"})')
    return s


# ------------------------------------------------------------------------------------------------ free ball after the shot
def _hit(p, v, q, rad, e, keep=0.72):
    d = p - q
    L = float(np.linalg.norm(d))
    if L >= rad or L < 1e-9:
        return p, v, False
    n = d / L
    vn = float(v @ n)
    p = q + n * rad
    if vn >= 0:
        return p, v, False
    vt = v - vn * n
    return p, vt * keep - e * vn * n, True


def free_ball(P, v, t0, t1, bodies=None, fps=60, net=None, hz=480, omega=None, centre=1.0):
    """simulates a loose ball from (P, v) at t0 to t1 against floor, board, ring, net and bodies. bodies: list of
    (name, a (n,3), b (n,3), radius) capsules sampled at fps. net: None, or 'make' when the ball is dropping through the ring.
    centre: how much the cords stop the sideways speed (1 = a swish falls straight down, less for a ball that was thrown down).
    Returns (times, positions, velocities, contacts [(t, kind, speed)])"""
    dt = 1.0 / hz
    N = int(np.ceil((t1 - t0) * hz)) + 1
    p, v = np.array(P, float), np.array(v, float)
    T, X, V, ev = np.zeros(N), np.zeros((N, 3)), np.zeros((N, 3)), []
    names = [b[0] for b in bodies] if bodies else []
    A = np.stack([b[1] for b in bodies]) if bodies else None
    B = np.stack([b[2] for b in bodies]) if bodies else None
    rad = np.array([b[3] for b in bodies]) if bodies else None
    in_net = net == 'make'
    lo, hi = np.array([-0.9, 1.17, 2.9]), np.array([0.9, 1.2, 3.95])
    rest = False
    for i in range(N):
        t = t0 + i * dt
        T[i], X[i], V[i] = t, p, v
        if in_net:
            d = (p - RIM) * [1, 1, 0]
            depth = RIM[2] - p[2]
            if depth > NET_L * 1.02:
                in_net = False
            else:
                # the cords slow the ball and centre it (critically damped: no kick back): 0.45 m of net take a swish from ~5.5 m/s to ~3.5 m/s
                brake = 3.4 * max(0.0, -v[2] - 2.0) * (1.0 if depth > 0.05 else 0.3)
                v = v + (-d * 900 * centre - v * [1, 1, 0] * 66.0 * centre) * dt * min(1.0, max(0.0, depth + 0.06) / 0.12) + UP * (brake - G) * dt
                p = p + v * dt
                continue
        if rest:
            sp = float(np.hypot(v[0], v[1]))
            v = v * max(0.0, 1 - 0.25 * dt / max(sp, 1e-6)) * [1, 1, 0]
        else:
            v = v - G * UP * dt
        p = p + v * dt - (0 if rest else 0.5 * G * dt * dt * UP * -1)
        if p[2] < R:
            vn = -v[2]
            p = np.array([p[0], p[1], R])
            if vn > 0.35:
                ev.append((t, 'floor', vn))
                v = np.array([v[0] * 0.86, v[1] * 0.86, E_FLOOR * vn])
            else:
                v = v * [1, 1, 0]
                rest = True
        q = np.clip(p, lo, hi)
        s0 = float(np.linalg.norm(v))
        p, v, h = _hit(p, v, q, R, E_BOARD)
        if h:
            ev.append((t, 'board', s0))
        d = p - RIM
        rho = float(np.hypot(d[0], d[1]))
        if abs(d[2]) < 0.2 and rho > 1e-6:
            q = np.array([RIM[0] + d[0] / rho * (RING_IN + 0.009), RIM[1] + d[1] / rho * (RING_IN + 0.009), RIM[2]])
            p, v, h = _hit(p, v, q, R + 0.009, E_RIM)
            if h:
                ev.append((t, 'rim', s0))
        if bodies:
            f = min(t * fps, A.shape[1] - 1)
            j = int(f)
            j1 = min(j + 1, A.shape[1] - 1)
            a, b = A[:, j] + (A[:, j1] - A[:, j]) * (f - j), B[:, j] + (B[:, j1] - B[:, j]) * (f - j)
            ab = b - a
            u = np.clip(((p - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9), 0, 1)
            q = a + ab * u[:, None]
            g = np.linalg.norm(p - q, axis=1) - rad - R
            k = int(np.argmin(g))
            if g[k] < 0:
                p2, v2, h = _hit(p, v, q[k], rad[k] + R, 0.35)
                if p2[2] >= R - 1e-6:
                    p, v = p2, v2
                    rest = False
                if h:
                    ev.append((t, f'body {names[k]}', s0))
    return T, X, V, ev


def _miss_shot(P0, t0, t1, hit, side, off):
    f = norm((RIM - P0) * [1, 1, 0])
    lat = np.array([f[1], -f[0], 0.0]) * side
    if hit == 'board':
        aim = np.array([RIM[0] + side * (0.34 + off), BOARD_Y + R, RIM[2] + 0.30 + 0.5 * off])
    else:
        aim = {'back': RIM + f * (0.17 + off), 'front': RIM - f * (0.19 + off), 'side': RIM + lat * (0.20 + off)}[hit] + UP * 0.10
    s = jump_shot(P0, t0, t1, 'shot', aim=aim)
    s.kind = 'miss'
    return s


def miss(P0, t0, t1, hit='back', side=1, off=None):
    """jump shot that touches the iron or the glass first (hit: back | front | side | board) and stays out. The aim is scanned and the
    most ordinary rebound of free_ball() wins: top about 0.6 m above the ring, dropping to 2.45 m about 1.6 m away from it"""
    P0 = np.asarray(P0, float)
    if off is not None:
        return _miss_shot(P0, t0, t1, hit, side, off)
    best = None
    for h in dict.fromkeys((hit, 'back', 'front')):
        for o in np.arange(-0.045, 0.0751, 0.015):
            s = _miss_shot(P0, t0, t1, h, side, float(o))
            if s.vel(s.t1)[2] > -1.0:
                continue
            a = s.t1 - 0.06
            T, X, _, ev = free_ball(s.pos(a), s.vel(a), a, s.t1 + 1.6, hz=240)
            if not ev or ev[0][1] != ('board' if h == 'board' else 'rim') or ev[0][0] > s.t1 + 0.12:
                continue
            z = X[:, 2] - RIM[2]
            rho = np.hypot(X[:, 0] - RIM[0], X[:, 1] - RIM[1])
            if ((z[:-1] >= 0) & (z[1:] < 0) & (rho[1:] < 0.24)).any():     # it would go in
                continue
            k = int(np.searchsorted(T, ev[0][0]))
            low = np.where(X[k:, 2] < 2.45)[0]
            out = rho[k + low[0]] if len(low) else 0.0
            n_hits = sum(1 for e in ev if e[1] in ('rim', 'board'))
            J = (2.0 * (z[k:].max() - 0.6)) ** 2 + (out - 1.6) ** 2 + 0.1 * n_hits
            if best is None or J < best[0]:
                best = (J, s, h)
        if best is not None:
            break
    if best is None:
        return _miss_shot(P0, t0, t1, 'back', side, 0.0)
    if best[2] != hit:
        best[1].notes.append(f'no {hit} miss exists from there: the shot touches the {best[2]} of the ring')
    return best[1]


def rim_rebound(P0, t0, t1, H1, t2):
    """a miss whose rebound arrives in the rebounder's hands: the shot leaves P0 at t0, touches the iron at t1 and the ball is at H1 at t2,
    everything under gravity. The point of the iron is searched so that the change of velocity is a real impact: along the contact
    normal (friction below 0.35 of it) with a restitution of 0.35-0.75. When the authored t1 gives a release angle outside the
    human band, or no such impact, the moment of the contact moves (the catch does not) and it is noted.
    Returns (Shot, C, v_out, restitution, friction, cost)"""
    P0, H1 = np.asarray(P0, float), np.asarray(H1, float)
    ph, ps = (x.ravel() for x in np.meshgrid(np.radians(np.arange(0, 360, 4.0)), np.radians(np.arange(8, 173, 4.0)), indexing='ij'))
    r = np.stack([np.cos(ph), np.sin(ph), 0 * ph], 1)
    n = r * np.cos(ps)[:, None] + UP * np.sin(ps)[:, None]
    C = RIM + r * (RING_IN + 0.009) + n * (R + 0.0095)
    u = np.linspace(0, 1, 60)[:, None]

    def at(tc, top=25):
        Ta, Tb = tc - t0, t2 - tc
        vi = (C - P0) / Ta - 0.5 * G * Ta * UP
        vo = (H1 - C) / Tb + 0.5 * G * Tb * UP
        a, b = (vi * n).sum(1), (vo * n).sum(1)
        dv = vo - vi
        dn = (dv * n).sum(1)
        fr = np.linalg.norm(dv - dn[:, None] * n, axis=1) / np.maximum(dn, 1e-3)
        e = b / np.maximum(-a, 1e-3)
        J = fr / 0.35 + 10 * np.maximum(0, e - 0.70) + 10 * np.maximum(0, 0.40 - e) + 50 * (a > -0.4) + 50 * (b < 0.1) + 50 * (C[:, 1] < BOARD_Y + R + 0.004)
        best = None
        for i in np.argsort(J)[:top]:
            X0 = P0 + (vi[i] + G * Ta * UP) * Ta * u - 0.5 * G * UP * (Ta * u) ** 2
            X1 = C[i] + vo[i] * Tb * u - 0.5 * G * UP * (Tb * u) ** 2
            g = min(ring_gap(X0)[u[:, 0] * Ta < Ta - 0.03].min(), ring_gap(X1)[u[:, 0] * Tb > 0.03].min(), board_gap(X0).min(), board_gap(X1).min())
            z = X1[:, 2] - RIM[2]
            inn = ((z[:-1] >= 0) & (z[1:] < 0) & (np.hypot(*(X1[1:, :2] - RIM[:2]).T) < 0.23)).any()
            c = J[i] + 60 * max(0.0, -g) + 20 * inn
            if best is None or c < best[0]:
                best = (float(c), i, g, inn)
        c, i, g, inn = best
        s = Shot(t0, tc, P0, vi[i] + G * Ta * UP, 'miss')
        lo, hi = ANGLE['shot']
        off = max(0.0, lo - s.release_deg, s.release_deg - hi)
        return c + 0.25 * off, s, C[i], vo[i], float(e[i]), float(fr[i]), g, inn
    w = at(t1)
    ang = w[1].release_deg
    if w[0] > 1.0:                                              # move the contact, not the catch
        cand = [at(x, 8) for x in np.arange(max(t0 + 0.35, t1 - 0.35), min(t2 - 0.30, t1 + 0.35) + 1e-9, 0.05)]
        k = min(cand, key=lambda x: x[0] + 1.5 * abs(x[1].t1 - t1))
        if k[0] + 0.4 < w[0]:
            w = k
    c, s, Ci, vi, e, fr, g, inn = w
    if abs(s.t1 - t1) > 1e-6:
        s.notes.append(f'authored {t1 - t0:.2f} s to the iron = {ang:.0f} deg release and {t2 - t1:.2f} s to the rebounder: used {s.t1 - t0:.2f} s ({s.release_deg:.0f} deg) and {t2 - s.t1:.2f} s')
    if g < -0.01 or inn:
        s.notes.append('the way from the iron to the hands of the rebounder ' + (f'goes {-g * 100:.0f} cm through the ring' if g < -0.01 else 'goes through the hoop') + ': he waits under the ring')
    elif c > 1.6:
        s.notes.append(f'the rebound does not fit an impact on the iron (needs restitution {e:.2f}, sideways push {fr:.2f} of the impact, release {s.release_deg:.0f} deg)')
    return s, Ci, vi, e, fr, c


__all__ = ['Shot', 'jump_shot', 'layup', 'glass', 'arc', 'free_ball', 'miss', 'rim_rebound', 'time_for_angle', 'SPIN_HZ', 'ANGLE', 'lerp_at']
