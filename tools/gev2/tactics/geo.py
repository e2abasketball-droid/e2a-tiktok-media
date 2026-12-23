"""E2A Graphics Engine V2 / tactics: FIBA half-court geometry, kinematic helpers and the bridge to the existing motion library.

2D points are python complex numbers (x + iy, metres, engine play space: hoop at (0, 1.575), y grows to half court).
Limits and the track sampler are NOT re-invented here: they come from tools/lab/motion/feasible.py.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
for _p in (os.path.join(REPO, 'tools', 'lab', 'motion'), os.path.join(REPO, 'tools')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import feasible as F  # noqa: E402

HOOP = complex(0, 1.575)
RIM_Z = 3.05
HALF_W, HALF_L = 7.5, 14.0
KEY_W, FT_Y = 2.45, 5.80
ARC_R, CORNER_X = 6.75, 6.60
ARC_JOIN_Y = 1.575 + math.sqrt(ARC_R ** 2 - CORNER_X ** 2)
NO_CHARGE_R = 1.25
DT = 0.02                      # simulation step (50 Hz); tracks are written every 0.04 s
KEY = 2


def c(p):
    return p if isinstance(p, complex) else complex(p[0], p[1])


def xy(z, n=4):
    return [round(z.real, n), round(z.imag, n)]


def unit(z):
    a = abs(z)
    return z / a if a > 1e-9 else 0j


def dot(a, b):
    return a.real * b.real + a.imag * b.imag


def cross(a, b):
    return a.real * b.imag - a.imag * b.real


def clamp(x, a, b):
    return a if x < a else b if x > b else x


def smooth(x, a, b):
    u = clamp((x - a) / (b - a), 0.0, 1.0)
    return u * u * (3 - 2 * u)


def seg(p, a, b):
    """(distance, parameter 0..1, closest point) of p to the segment a-b"""
    v = b - a
    L2 = dot(v, v)
    u = 0.0 if L2 < 1e-12 else clamp(dot(p - a, v) / L2, 0.0, 1.0)
    q = a + v * u
    return abs(p - q), u, q


def is_three(p):
    return abs(p.real) >= CORNER_X if p.imag <= ARC_JOIN_Y else abs(p - HOOP) >= ARC_R


def in_paint(p):
    return abs(p.real) <= KEY_W and 0 <= p.imag <= FT_Y


def in_corner(p):
    return abs(p.real) >= 5.6 and p.imag <= 3.6


def side(p, mid=1.0):
    """-1 / +1 = side of the court (sign of x), 0 = middle lane"""
    return 0 if abs(p.real) < mid else (1 if p.real > 0 else -1)


# ---------------------------------------------------------------- how long a defender needs (reaction not included)
REACH_A, REACH_V = 6.0, 6.5    # same as template/src/lab/vi/analytics.ts TH.defAccel / TH.defVmax


def reach_in(t, v0=0.0):
    """metres covered in t s from closing speed v0"""
    if t <= 0:
        return 0.0
    v = clamp(v0, 0.0, REACH_V)
    ta = (REACH_V - v) / REACH_A
    if t <= ta:
        return v * t + 0.5 * REACH_A * t * t
    return v * ta + 0.5 * REACH_A * ta * ta + REACH_V * (t - ta)


def time_for(d, v0=0.0):
    """seconds to cover d metres from closing speed v0 (inverse of reach_in)"""
    if d <= 0:
        return 0.0
    v = clamp(v0, 0.0, REACH_V)
    ta = (REACH_V - v) / REACH_A
    da = v * ta + 0.5 * REACH_A * ta * ta
    if d <= da:
        return (-v + math.sqrt(v * v + 2 * REACH_A * d)) / REACH_A
    return ta + (d - da) / REACH_V


# ---------------------------------------------------------------- attacker runs: one path, speed caps at via points
PACE = {'walk': 1.5, 'jog': 2.8, 'space': 3.0, 'drift': 2.8, 'lift': 3.4, 'fill': 3.8, 'dribble': 3.0, 'run': 4.4, 'pop': 4.0,
        'cut': 5.0, 'roll': 5.0, 'drive': 5.4, 'sprint': 6.2, 'screen': 3.8, 'use': 4.6}


def profile(path, pace, caps, L=F.LIMITS):
    """time-optimal speed under the human limits of feasible.py plus speed caps {sample index: v}"""
    n = len(path.s)
    lim = [min(pace, math.sqrt(L['a_lat'] / k) if k > 1e-6 else pace) for k in path.kappa]
    for i in path.cusps:
        lim[i] = min(lim[i], 0.3)
    for i, v in caps.items():
        lim[i] = min(lim[i], v)
    At = L['a_total']
    tan = lambda v, k: math.sqrt(max(0.0, At * At - (v * v * k) ** 2))
    v = [0.0] * n
    for i in range(1, n):
        vm = math.sqrt(v[i - 1] ** 2 + min(F.a_start(v[i - 1], L), tan(v[i - 1], path.kappa[i])) * path.ds)
        v[i] = min(lim[i], math.sqrt(v[i - 1] ** 2 + 2 * max(0.0, min(F.a_start(vm, L), tan(vm, path.kappa[i]))) * path.ds))
    v[-1] = 0.0
    for i in range(n - 2, -1, -1):
        v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + 2 * max(0.0, min(L['brake'], tan(v[i + 1], path.kappa[i]))) * path.ds))
    return v


def plan_run(p0, pts, t0, pace, t1=None):
    """Rest-to-rest run of an attacker through pts = [[x, y, (speed cap), (name)], ...]. Returns (keys, t_end, {name: time}).
    t1 asks for an arrival time: the pace is lowered to arrive exactly then (never raised above the human limit)."""
    P = [[p0.real, p0.imag]] + [list(p[:2]) for p in pts]
    path = F.Path(F.catmull(P))
    if path.length < 0.02:
        return [], t0, {}
    idx = []
    k0 = 0
    for q in P[1:]:                                  # nearest path sample of every via point (monotone)
        k0 = min(range(k0, len(path.xy)), key=lambda i: (path.xy[i][0] - q[0]) ** 2 + (path.xy[i][1] - q[1]) ** 2)
        idx.append(k0)
    caps = {i: float(p[2]) for i, p in zip(idx, pts) if len(p) > 2 and p[2] is not None}
    v = profile(path, pace, caps)
    T = F.times(path, v)[-1]
    if t1 is not None and t1 - t0 > T + 1e-6:
        lo, hi = 0.2, pace
        for _ in range(40):
            m = (lo + hi) / 2
            if F.times(path, profile(path, m, {i: min(x, m) for i, x in caps.items()}))[-1] > t1 - t0:
                lo = m
            else:
                hi = m
        v = profile(path, hi, {i: min(x, hi) for i, x in caps.items()})
    tt = F.times(path, v)
    names = {p[3]: t0 + tt[i] for i, p in zip(idx, pts) if len(p) > 3 and p[3]}
    keys = F.keys_from(path, v, t0)
    return keys, t0 + tt[-1], names


def ball_z(e, u):
    """height of the ball on a pass at u (0..1), same formulas as template/src/tactical/play.ts (hand heights: 1.35 m chest,
    2.05 m loaded overhead, catch 1.40 m)"""
    T, st = e['t1'] - e['t0'], e.get('style', 'chest')
    if st == 'overhead':
        z0, z1 = 2.05, 1.40
        return z0 + (z1 - z0) * u + max(0.25, e.get('arc', 2.4) - (z0 + z1) / 2) * math.sin(math.pi * u)
    if st == 'bounce':
        k = 0.62
        return 1.20 * (1 - u / k) ** 1.15 + 0.12 * (u / k) if u < k else 0.12 + 1.1 * math.sin(((u - k) / (1 - k)) * math.pi * 0.5)
    if st == 'handoff':
        return 1.0
    return 1.35 + 0.05 * u + 0.5 * 9.81 * T * T * u * (1 - u)


def arm(z):
    """horizontal distance a standing defender covers with his arms at height z (m): 0.75 up to the shoulders, 0 above 2.75"""
    return 0.75 * (1 - clamp((z - 1.9) / 0.85, 0.0, 1.0))
