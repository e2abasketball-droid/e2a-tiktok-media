#!/usr/bin/env python3
"""E2A INNOVATION LAB - generator-side motion feasibility (Wave D, anim2, 2026-12-20).

Motion V5 (template/src/lab/motion/motionV5.ts) re-times runs AFTER a play is written. This module puts the same limits
INTO the generators: before a generator writes a move it asks "can a human do this path in this time?" and gets either a
feasible timing (dense [t, x, y] keys ready for the track) or a plain infeasibility report (how much earlier the move must
start, or how far the target must come in, or how wide the turn must be).

Limits (same constants as Motion V5, literature-scale estimates, NOT fitted to data, see docs/innovation-lab/animation/):
  start profile   a_acc(v) = 7 * max(0.35, 1 - v/9) m/s^2       (7 from rest, ~4 at 4 m/s)
  braking         <= 7 m/s^2, a run ends at rest (play.ts splits tracks into rest-to-rest runs)
  turn cap        v <= sqrt(7.5 / kappa)                          (7.5 m/s^2 lateral)
  speed cap       v <= 7.0 m/s                                    (qc2 speed_warn is 8)
  friction circle |a| <= 9 m/s^2 (tangential shrinks inside turns)

Pure python (no numpy needed). Also holds a port of the engine sampler (play.ts posAt: clamped cubic spline per run) so
tools can measure a track exactly as the engine draws it without node.

Generator use (any generator, incl. learn/lib/playkit.Mover):
    from feasible import plan_move, go_feasible
    pl = plan_move((2.3, 5.35), (0.4, 4.35), t_arrive=7.75, t_start=6.8)          # straight move
    pl = plan_move(a, b, t_arrive=6.95, via=[(-0.95, 9.85)], t_start=5.5)       # curved move (turn through 'via')
    if not pl.feasible: print(pl.explain())   # "start 0.21 s earlier (at 5.29 s) or ... "
    track += pl.keys                           # [[t, x, y], ...] rest to rest
    go_feasible(mover, t_arrive, pts)          # playkit.Mover adapter: appends keys, raises with the report if infeasible
"""
import math
from dataclasses import dataclass, field

LIMITS = {
    'a0': 7.0,          # m/s^2 start acceleration from rest
    'v_fade': 9.0,      # m/s at which the start profile would reach 0 (floored)
    'a_floor': 0.35,    # share of a0 kept at high speed
    'brake': 7.0,       # m/s^2
    'a_lat': 7.5,       # m/s^2 lateral (turn) acceleration
    'v_cap': 7.0,       # m/s
    'a_total': 9.0,     # m/s^2 friction circle: tangential is limited to sqrt(a_total^2 - a_lat_used^2) in turns
    'ds': 0.01,         # m path resolution
}
# a softer set for "what is the least change that clears qc2" (qc2 ERROR = 14 m/s^2 over 0.1 s): ~30 % margin below it.
QC_SAFE = dict(LIMITS, a0=10.0, brake=10.0, a_lat=10.0, a_total=11.5)
MICRO_KNOT = 0.012       # s: a key interval shorter than this makes the engine spline spike
CUSP = 2.1                # rad (120 deg) of heading change within +-0.15 m = a reversal: the player stops
STEP = 0.04             # s between written keys (engine spline goes through them; 25 Hz like playkit.Mover)


def a_start(v, L=LIMITS):
    return L['a0'] * max(L['a_floor'], 1.0 - v / L['v_fade'])


# ------------------------------------------------------------------ geometry
def catmull(pts, n=40):
    """Catmull-Rom through pts, identical to template/learn/lib/playkit.catmull (so plans match playkit paths)."""
    pts = [tuple(p) for p in pts]
    if len(pts) == 2:
        return [(pts[0][0] + (pts[1][0] - pts[0][0]) * i / n, pts[0][1] + (pts[1][1] - pts[0][1]) * i / n) for i in range(n + 1)]
    P = [pts[0]] + pts + [pts[-1]]
    out = []
    for k in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[k - 1], P[k], P[k + 1], P[k + 2]
        for i in range(n if k < len(P) - 3 else n + 1):
            u = i / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
    return out


class Path:
    """polyline resampled at a fixed arclength step, with curvature (1/m) per sample."""

    def __init__(self, poly, ds=LIMITS['ds']):
        poly = [tuple(map(float, p)) for p in poly]
        cum = [0.0]
        for a, b in zip(poly, poly[1:]):
            cum.append(cum[-1] + math.dist(a, b))
        self.length = cum[-1]
        n = max(2, int(math.ceil(self.length / ds)) + 1)
        self.ds = self.length / (n - 1) if self.length > 0 else 0.0
        xy, j = [], 0
        for i in range(n):
            s = i * self.ds
            while j < len(cum) - 2 and cum[j + 1] < s:
                j += 1
            d = cum[j + 1] - cum[j]
            f = 0.0 if d <= 0 else min(1.0, max(0.0, (s - cum[j]) / d))
            xy.append((poly[j][0] + (poly[j + 1][0] - poly[j][0]) * f, poly[j][1] + (poly[j + 1][1] - poly[j][1]) * f))
        self.xy = xy
        self.s = [i * self.ds for i in range(n)]
        self.turn = []
        self.kappa = self._curvature()
        # cusps (reversal > 120 deg inside +-0.15 m, e.g. jab step then drive): the player must stop there
        # = the middle of each contiguous stretch where the +-span heading change exceeds CUSP
        self.cusps, i = [], 0
        while i < len(self.turn):
            if self.turn[i] > CUSP:
                j = i
                while j + 1 < len(self.turn) and self.turn[j + 1] > CUSP:
                    j += 1
                self.cusps.append((i + j) // 2)
                i = j + 1
            else:
                i += 1

    def _curvature(self, span=0.15):
        """turning angle over +-span metres / arc length (robust to the polyline's corners)."""
        n = len(self.xy)
        if n < 3 or self.ds <= 0:
            self.turn = [0.0] * n
            return [0.0] * n
        k = max(1, int(round(span / self.ds)))
        out = []
        for i in range(n):
            a, b = max(0, i - k), min(n - 1, i + k)
            if b - a < 2:
                out.append(0.0)
                self.turn.append(0.0)
                continue
            m = (a + b) // 2
            h1 = math.atan2(self.xy[m][1] - self.xy[a][1], self.xy[m][0] - self.xy[a][0])
            h2 = math.atan2(self.xy[b][1] - self.xy[m][1], self.xy[b][0] - self.xy[m][0])
            d = abs((h2 - h1 + math.pi) % (2 * math.pi) - math.pi)
            self.turn.append(d)
            out.append(d / max(1e-9, (b - a) * self.ds / 2))
        return out

    def at(self, s):
        if s <= 0:
            return self.xy[0]
        if s >= self.length:
            return self.xy[-1]
        i = min(len(self.xy) - 2, int(s / self.ds))
        f = (s - i * self.ds) / self.ds
        a, b = self.xy[i], self.xy[i + 1]
        return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)

    def truncated(self, s_end):
        i = max(1, min(len(self.xy) - 1, int(round(s_end / self.ds))))
        return Path(self.xy[:i + 1], self.ds)


def make_path(p_from, p_to, via=None, n=40):
    pts = [tuple(p_from)] + [tuple(v) for v in (via or [])] + [tuple(p_to)]
    return Path(catmull(pts, n))


# ------------------------------------------------------------------ speed profiles
def speed_profile(path, v0=0.0, v1=0.0, v_cruise=None, L=LIMITS):
    """time-optimal speed along the path (forward start profile, backward braking, turn and cruise caps)."""
    n = len(path.s)
    cap = min(L['v_cap'], v_cruise if v_cruise is not None else L['v_cap'])
    lim = [min(cap, math.sqrt(L['a_lat'] / k) if k > 1e-6 else cap) for k in path.kappa]
    for i in getattr(path, 'cusps', []):
        lim[i] = 0.0
    v = [0.0] * n
    v[0] = min(v0, lim[0])
    At = L.get('a_total', 1e9)
    side = lambda vv, k: math.sqrt(max(0.0, At * At - (vv * vv * k) ** 2))   # tangential left inside the friction circle
    for i in range(1, n):          # forward: a_acc(v) with RK2 on v^2
        ds = path.ds
        k = path.kappa[i]
        vm = math.sqrt(v[i - 1] ** 2 + min(a_start(v[i - 1], L), side(v[i - 1], k)) * ds)
        v[i] = min(lim[i], math.sqrt(v[i - 1] ** 2 + 2 * max(0.0, min(a_start(vm, L), side(vm, k))) * ds))
    v[-1] = min(v[-1], v1)
    for i in range(n - 2, -1, -1):  # backward: braking
        v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + 2 * max(0.0, min(L['brake'], side(v[i + 1], path.kappa[i]))) * path.ds))
    return v


def times(path, v):
    t = [0.0]
    for i in range(1, len(v)):
        vm = (v[i] + v[i - 1]) / 2
        if vm < 1e-9 and (v[i] > 0 or v[i - 1] > 0 or i in (1, len(v) - 1)):
            vm = max(v[i], v[i - 1], 1e-9)
        t.append(t[-1] + (path.ds / vm if vm > 1e-9 else float('inf')))
    return t


def min_time(path, v0=0.0, v1=0.0, L=LIMITS):
    if path.length < 1e-6:
        return 0.0
    return times(path, speed_profile(path, v0, v1, None, L))[-1]


def profile_for(path, T, v0=0.0, v1=0.0, L=LIMITS):
    """speed profile lasting exactly T (cruise cap lowered by bisection), or None if T < min_time."""
    if path.length < 1e-6:
        return [0.0] * len(path.s)
    if T < min_time(path, v0, v1, L) - 1e-9:
        return None
    lo, hi = 1e-3, L['v_cap']
    for _ in range(60):
        mid = (lo + hi) / 2
        if times(path, speed_profile(path, v0, v1, mid, L))[-1] > T:
            lo = mid
        else:
            hi = mid
    return speed_profile(path, v0, v1, hi, L)


def reach(path, T, v0=0.0, L=LIMITS):
    """longest prefix of the path (m) a player can cover rest to rest in T s."""
    if min_time(path, v0, 0.0, L) <= T:
        return path.length
    lo, hi = 0.0, path.length
    for _ in range(40):
        mid = (lo + hi) / 2
        if mid < 2 * path.ds or min_time(path.truncated(mid), v0, 0.0, L) <= T:
            lo = mid
        else:
            hi = mid
    return lo


def accel_stats(path, v):
    """peak tangential / lateral / total acceleration (m/s^2) of a speed profile and the turn it implies."""
    pk_t = pk_n = pk = 0.0
    r_min, v_at_r = float('inf'), 0.0
    for i in range(1, len(v)):
        at = (v[i] ** 2 - v[i - 1] ** 2) / (2 * path.ds) if path.ds > 0 else 0.0
        vm = (v[i] + v[i - 1]) / 2
        an = vm * vm * path.kappa[i]
        pk_t, pk_n, pk = max(pk_t, abs(at)), max(pk_n, an), max(pk, math.hypot(at, an))
        if path.kappa[i] > 1e-6 and 1 / path.kappa[i] < r_min:
            r_min, v_at_r = 1 / path.kappa[i], vm
    return {'peak_acc': pk, 'peak_tan': pk_t, 'peak_lat': pk_n, 'min_radius': r_min, 'v_at_min_radius': v_at_r,
            'v_peak': max(v) if v else 0.0}


def keys_from(path, v, t0, step=STEP):
    """dense [t, x, y] keys (rest to rest) sampling the profile every `step` s, last key exactly at the arrival."""
    tt = times(path, v)
    T = tt[-1]
    out, j = [], 0
    k = 0
    while True:
        t = min(T, k * step)
        while j < len(tt) - 2 and tt[j + 1] < t:
            j += 1
        d = tt[j + 1] - tt[j]
        f = 0.0 if d <= 0 or not math.isfinite(d) else min(1.0, max(0.0, (t - tt[j]) / d))
        x, y = path.at(path.s[j] + f * path.ds)
        out.append([round(t0 + t, 4), round(x, 4), round(y, 4)])
        if t >= T - 1e-9:
            break
        k += 1
    if len(out) >= 2 and out[-1][0] - out[-2][0] < 0.5 * step:   # no micro interval before the arrival (spline spike)
        out.pop(-2)
    return out


# ------------------------------------------------------------------ the generator API
@dataclass
class Plan:
    feasible: bool
    length: float
    t_start: float
    t_arrive: float
    t_min: float                 # minimum rest-to-rest duration of this path
    latest_start: float          # t_arrive - t_min: the move must start at or before this time
    lead_needed: float           # extra seconds the move needs (0 when feasible)
    reach_m: float               # how far along the path a player gets in the given time
    shortfall_m: float           # how much the target must come in along the path (0 when feasible)
    stats: dict = field(default_factory=dict)        # of the planned (or time-optimal, if infeasible) profile
    keys: list = field(default_factory=list)         # [[t, x, y], ...] when feasible
    who: str = ''

    def explain(self):
        s = self.stats
        head = (f'{self.who + ": " if self.who else ""}{self.length:.2f} m from {self.t_start:.2f} to {self.t_arrive:.2f} s '
                f'({self.t_arrive - self.t_start:.2f} s, needs >= {self.t_min:.2f} s)')
        if self.feasible:
            return (f'{head}: FEASIBLE, peak {s["peak_acc"]:.1f} m/s^2, top speed {s["v_peak"]:.1f} m/s, '
                    f'tightest turn r = {s["min_radius"]:.2f} m')
        fixes = [f'start {self.lead_needed:.2f} s earlier (at {self.latest_start:.2f} s)',
                 f'or arrive {self.lead_needed:.2f} s later (at {self.t_start + self.t_min:.2f} s)',
                 f'or end the move {self.shortfall_m:.2f} m shorter along its path (reachable: {self.reach_m:.2f} m)']
        if s.get('min_radius', 99) < 1.0 and s.get('peak_lat', 0) > 0.5 * s.get('peak_acc', 1):
            fixes.append(f'or open the turn (tightest radius now {s["min_radius"]:.2f} m)')
        return f'{head}: INFEASIBLE - ' + ', '.join(fixes)


STOP = 0.02    # s standstill written at a cusp (two keys at the same spot = play.ts splits the run there)


def split_cusps(path):
    if not getattr(path, 'cusps', None):
        return [path]
    cut = [0] + path.cusps + [len(path.xy) - 1]
    return [Path(path.xy[a:b + 1], path.ds) for a, b in zip(cut, cut[1:]) if b - a >= 2]


def plan_path(path, t_arrive, t_start, v0=0.0, v1=0.0, L=LIMITS, who='', split=True):
    subs = split_cusps(path) if split else [path]
    if len(subs) > 1:
        # a reversal (jab step then drive): plan each piece rest to rest, time shared in proportion to each minimum,
        # a STOP s standstill at every cusp (written as two equal keys, so the engine splits the spline there)
        tm = [min_time(p, 0.0, 0.0, L) for p in subs]
        T = t_arrive - t_start - STOP * (len(subs) - 1)
        tmin = sum(tm) + STOP * (len(subs) - 1)
        if T < sum(tm) - 1e-9:
            whole = plan_path(path, t_arrive, t_start, v0, v1, L, who, split=False)  # report on the whole path
            whole.t_min, whole.latest_start, whole.lead_needed = tmin, t_arrive - tmin, tmin - (t_arrive - t_start)
            whole.feasible, whole.keys = False, []
            return whole
        keys, t, st = [], t_start, []
        for p, m in zip(subs, tm):
            Ti = m * T / sum(tm)
            pl = plan_path(p, t + Ti, t, 0.0, 0.0, L, who)
            if keys:
                keys.append([round(t, 4), *keys[-1][1:]])
            keys += pl.keys if not keys else pl.keys[1:]
            st.append(pl.stats)
            t += Ti + STOP
        stats = max(st, key=lambda d: d['peak_acc'])
        stats = dict(stats, min_radius=min(d['min_radius'] for d in st), v_peak=max(d['v_peak'] for d in st))
        return Plan(True, path.length, t_start, t_arrive, tmin, t_arrive - tmin, 0.0, path.length, 0.0, stats, keys, who)
    tmin = min_time(path, v0, v1, L)
    T = t_arrive - t_start
    v = profile_for(path, T, v0, v1, L) if T > 0 else None
    ok = v is not None
    vv = v if ok else speed_profile(path, v0, v1, None, L)
    rch = reach(path, max(T, 0.0), v0, L) if not ok else path.length
    return Plan(feasible=ok, length=path.length, t_start=t_start, t_arrive=t_arrive, t_min=tmin,
                latest_start=t_arrive - tmin, lead_needed=0.0 if ok else tmin - T, reach_m=rch,
                shortfall_m=0.0 if ok else path.length - rch, stats=accel_stats(path, vv),
                keys=keys_from(path, v, t_start) if ok else [], who=who)


def plan_move(p_from, p_to, t_arrive, via=None, t_start=None, v0=0.0, v1=0.0, L=LIMITS, who=''):
    """Plan one rest-to-rest move. t_start None = start as late as possible (minimum lead)."""
    path = make_path(p_from, p_to, via)
    if t_start is None:
        t_start = t_arrive - min_time(path, v0, v1, L)
    return plan_path(path, t_arrive, t_start, v0, v1, L, who)


# ------------------------------------------------------------------ screen-set rule (S2 bbfix, OPT-IN)
SCREEN_SET_LEAD = 0.15   # s: states.py SCREEN_NOT_SET wants the screener still (<= 0.3 m/s) >= 0.15 s before contact
SCREEN_SET_MARGIN = 0.05  # s: the engine spline's slow tail before the arrival key is still "moving" at 30 Hz sampling


def screen_arrival(t_contact, screen_set_lead=SCREEN_SET_LEAD, margin=SCREEN_SET_MARGIN):
    """latest arrival key for a screener whose screen is hit at t_contact."""
    return t_contact - screen_set_lead - margin


def plan_screen(p_from, p_to, t_contact, via=None, t_start=None, screen_set_lead=SCREEN_SET_LEAD, L=LIMITS, who=''):
    """plan_move for a SCREENER: arrive (at rest) screen_set_lead (+ margin) before the screen contact, so the screen is
    set, not moving (states.py SCREEN_NOT_SET). t_start None = as late as possible."""
    return plan_move(p_from, p_to, screen_arrival(t_contact, screen_set_lead), via=via, t_start=t_start, L=L, who=who)


def go_feasible(mover, t_arrive, pts, t_start=None, L=LIMITS, screen_contact=None, screen_set_lead=None):
    """learn/lib/playkit.Mover adapter: plan from the mover's current spot through pts, append the keys, return t_arrive.
    Raises ValueError with the plain report when the move is infeasible (the generator must change the choreography).
    Opt-in screen rule (default off = unchanged): screen_contact=<t> + screen_set_lead=0.15 caps the arrival at
    screen_arrival(t, lead) so the screener is set before contact."""
    if screen_contact is not None and screen_set_lead is not None:
        t_arrive = min(t_arrive, screen_arrival(screen_contact, screen_set_lead))
    pts = [tuple(p) for p in pts]
    t0 = mover.t if t_start is None else t_start
    pl = plan_move(mover.pos, pts[-1], t_arrive, via=pts[:-1], t_start=t0, L=L, who=getattr(mover, 'name', ''))
    if not pl.feasible:
        raise ValueError(pl.explain())
    if pl.keys[0][0] > mover.t + 1e-6:
        mover.wp.append([pl.keys[0][0], round(mover.pos[0], 4), round(mover.pos[1], 4)])
    mover.wp.extend(pl.keys[1:])
    mover.pos, mover.t = pts[-1], t_arrive
    return t_arrive


# ------------------------------------------------------------------ engine sampler port (template/src/tactical/play.ts)
def _clamped(t, y, free_start=False):
    n = len(t)
    if n < 2:
        return [0.0]
    h = [t[i + 1] - t[i] for i in range(n - 1)]
    a, b, c, d = [0.0] * n, [0.0] * n, [0.0] * n, [0.0] * n
    b[0] = 1.0 if free_start else 2 * h[0]
    c[0] = 0.0 if free_start else h[0]
    d[0] = 0.0 if free_start else 6 * ((y[1] - y[0]) / h[0])
    for i in range(1, n - 1):
        a[i], b[i], c[i] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        d[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    a[n - 1], b[n - 1] = h[n - 2], 2 * h[n - 2]
    d[n - 1] = 6 * (0 - (y[n - 1] - y[n - 2]) / h[n - 2])
    for i in range(1, n):
        w = a[i] / b[i - 1]
        b[i] -= w * c[i - 1]
        d[i] -= w * d[i - 1]
    M = [0.0] * n
    M[n - 1] = d[n - 1] / b[n - 1]
    for i in range(n - 2, -1, -1):
        M[i] = (d[i] - c[i] * M[i + 1]) / b[i]
    return M


def engine_runs(wp):
    """split a track like play.ts runs(): equal consecutive waypoints are a stop. -> [{t, x, y, mx, my, i0, i1}]"""
    out, cur, i0 = [], [wp[0]], 0
    same = lambda p, q: abs(p[1] - q[1]) < 1e-6 and abs(p[2] - q[2]) < 1e-6

    def flush(i1):
        if len(cur) < 2:
            return
        t = [w[0] for w in cur]
        fly = cur[0] is wp[0] and len(wp[0]) > 3 and wp[0][3] == 'fly'
        xs, ys = [w[1] for w in cur], [w[2] for w in cur]
        out.append({'t': t, 'x': xs, 'y': ys, 'mx': _clamped(t, xs, fly), 'my': _clamped(t, ys, fly), 'i0': i0, 'i1': i1})
    for i in range(1, len(wp)):
        if same(wp[i], wp[i - 1]):
            flush(i - 1)
            cur, i0 = [wp[i]], i
        else:
            cur.append(wp[i])
    flush(len(wp) - 1)
    return out


class EngineTrack:
    """posAt(track, t) exactly as play.ts draws it."""

    def __init__(self, wp):
        self.wp = wp
        self.runs = engine_runs(wp)

    def pos(self, t):
        wp = self.wp
        if t <= wp[0][0]:
            return (wp[0][1], wp[0][2])
        if t >= wp[-1][0]:
            return (wp[-1][1], wp[-1][2])
        r = next((g for g in self.runs if g['t'][0] <= t <= g['t'][-1]), None)
        if r is None:
            prev = [w for w in wp if w[0] <= t][-1]
            return (prev[1], prev[2])
        T = r['t']
        i = 0
        while i < len(T) - 2 and t > T[i + 1]:
            i += 1
        h = T[i + 1] - T[i]
        A, B = (T[i + 1] - t) / h, (t - T[i]) / h
        ev = lambda y, M: A * y[i] + B * y[i + 1] + ((A ** 3 - A) * M[i] + (B ** 3 - B) * M[i + 1]) * h * h / 6
        return (ev(r['x'], r['mx']), ev(r['y'], r['my']))


# ------------------------------------------------------------------ re-timing an authored run (keeps its exact path)
def run_at(wp, t):
    """the engine run (rest to rest) of a track that covers time t."""
    return next((r for r in engine_runs(wp) if r['t'][0] - 1e-9 <= t <= r['t'][-1] + 1e-9), None)


def retime_run(wp, t_in_run, t_start=None, t_arrive=None, L=LIMITS, who=''):
    """Replace the run of track `wp` that covers `t_in_run` by a feasible re-timing of the SAME path (sampled with the
    engine spline) from t_start to t_arrive (defaults: the run's own times). An earlier start / later arrival may only
    eat standing time (keys at the same spot). Returns (new_track, Plan); the track is returned unchanged when the plan
    is infeasible (Plan.explain() says what is needed)."""
    r = run_at(wp, t_in_run)
    assert r is not None, (who, 'no run at', t_in_run)
    E = EngineTrack(wp)
    a, b = r['t'][0], r['t'][-1]
    n = max(2, int((b - a) * 200) + 1)
    path = Path([E.pos(a + (b - a) * i / (n - 1)) for i in range(n)])
    t0 = a if t_start is None else t_start
    t1 = b if t_arrive is None else t_arrive
    pl = plan_path(path, t1, t0, L=L, who=who)
    if not pl.feasible:
        return wp, pl
    p0, p1 = (r['x'][0], r['y'][0]), (r['x'][-1], r['y'][-1])
    at = lambda w, p: abs(w[1] - p[0]) < 1e-6 and abs(w[2] - p[1]) < 1e-6
    before = [list(w) for w in wp[:r['i0']]]
    after = [list(w) for w in wp[r['i1'] + 1:]]
    if t0 < a:
        late = [w for w in before if w[0] >= t0 - 1e-9]
        if not all(at(w, p0) for w in late) or len(late) == len(before):
            raise ValueError(f'{who}: an earlier start at {t0:.3f} s would cut into a previous move')
        before = [w for w in before if w[0] < t0 - 1e-9]
    else:
        before.append([round(a, 4), round(p0[0], 4), round(p0[1], 4)])
    if t1 > b:
        early = [w for w in after if w[0] <= t1 + 1e-9]
        if not all(at(w, p1) for w in early):
            raise ValueError(f'{who}: a later arrival at {t1:.3f} s would cut into the next move')
        after = [w for w in after if w[0] > t1 + 1e-9]
    if after and after[0][0] - t1 < MICRO_KNOT and at(after[0], p1) and len(after) > 1:
        after = after[1:]
    keys = [list(k) for k in pl.keys]
    keys[0][1:], keys[-1][1:] = [round(p0[0], 4), round(p0[1], 4)], [round(p1[0], 4), round(p1[1], 4)]
    if before and before[-1][0] >= keys[0][0] - 1e-9:
        keys = keys[1:] if abs(before[-1][0] - keys[0][0]) < 1e-9 else keys
    if t1 < b and not after:
        after = [[round(b, 4), *keys[-1][1:]]]
    return before + keys + after, pl
