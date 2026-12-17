#!/usr/bin/env python3
"""E2A COMPACT SCREEN RECOVERY + DYNAMIC PURSUIT TARGET (2026-12-09, Stack Pick-and-Roll Remastered V2). Reusable, opt-in.

Owner rule (brief V2 sec. 4-7, 52): a ball screen creates a SMALL, TEMPORARY advantage. The on-ball defender is never parked
in the screen and never chases a fixed spot: he tracks the ball handler, meets the screener, loses a short real-time delay,
navigates COMPACTLY around the screener's body, re-accelerates at once and pressures the ball handler's rear hip.

Kinematic agent (play metres, diagram or engine coordinates: the maths is mirror-invariant), integrated at 120 Hz:
  STATE 1 track      target = a guarding spot `gap` m in front of the ball handler (between ball and rim), seen with a
                     perception delay `react` (no clairvoyance: he reacts to where the ball handler WAS `react` s ago)
  STATE 2 recognise  the screener is only an obstacle once he is SET and within `see` m of the defender's path (real
                     visibility); the defender then bends his path to the screener's chosen side (over = ball side)
  STATE 3 delay      body contact with the screener (centre distance < r_body) -> speed capped at `v_fight` for
                     `delay` s of REAL play time (not editorial slow motion), feet keep moving (never a frozen hold)
  STATE 4 navigate   compact path tangent to the screener's body circle (r_nav), never through it (hard constraint)
  STATE 5 re-accel   acceleration limited to `acc` m/s^2, deceleration to `dec`, turn rate to `turn` rad/s
  STATE 6 rear hip   DYNAMIC PURSUIT TARGET = ball handler position (with `lead` s look-ahead) - `trail` m along his
                     heading + `side` m towards the rim side; updated every step from the real tracks
Returns keyframes [[t, x, y], ...] every `out_dt` s and a measured report (centre-to-centre distances, metres).
"""
import math


def _at(w, t):
    if t <= w[0][0]:
        return (w[0][1], w[0][2])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]))
    return (w[-1][1], w[-1][2])


def _vel(w, t, h=0.04):
    a, b = _at(w, t - h), _at(w, t + h)
    return ((b[0] - a[0]) / (2 * h), (b[1] - a[1]) / (2 * h))


def _norm(v):
    n = math.hypot(*v)
    return (v[0] / n, v[1] / n) if n > 1e-9 else (0.0, 0.0)


DEFAULTS = dict(react=0.18, gap=0.85, trail=0.9, side=0.25, lead=0.15, vmax=4.8, acc=6.5, dec=8.0, turn=9.0,
                r_body=0.62, r_nav=0.68, see=2.2, nav_on=0.1, past=0.15, delay=0.4, v_fight=1.2, over_sign=+1, rim=(0.0, 1.575),
                o1_min=0.6, dt=1 / 120, out_dt=0.05)


def simulate(ball, screener, x0, t0, t1, t_go, t_set, others=(), **kw):
    """ball / screener: tracks [[t, x, y]]; x0: defender start; t_go: ball handler starts attacking (pursuit replaces the
    pre-action guard); t_set: screen is set (visible obstacle from then on). others: extra bodies [(track, r)] to respect."""
    P = dict(DEFAULTS); P.update(kw)
    dt = P['dt']
    p, v = list(x0), [0.0, 0.0]
    t = t0
    out, rep = [[round(t, 3), round(p[0], 3), round(p[1], 3)]], {'contact': None, 'free': None, 'min_scr': 9.0, 'min_o1': 9.0}
    heading = (0.0, -1.0)
    nxt = t0 + P['out_dt']
    while t < t1 - 1e-9:
        # ---- perceived ball handler (perception delay) and dynamic pursuit target
        tb = max(t0, t - P['react'])
        b = _at(ball, tb + P['lead']); bv = _vel(ball, tb)
        sp = math.hypot(*bv)
        if sp > 0.4:
            heading = _norm(bv)
        to_rim = _norm((P['rim'][0] - b[0], P['rim'][1] - b[1]))
        if t < t_go or rep['free'] is None:
            # STATE 1 guard until he has fought through the screen (or the ball handler has stopped): between ball and rim
            tgt = (b[0] + to_rim[0] * P['gap'], b[1] + to_rim[1] * P['gap'])
        else:
            # STATE 6 rear-hip pressure: behind along his heading, slightly to the rim side
            n = (-heading[1], heading[0])
            if n[0] * to_rim[0] + n[1] * to_rim[1] < 0:
                n = (-n[0], -n[1])
            tgt = (b[0] - heading[0] * P['trail'] + n[0] * P['side'], b[1] - heading[1] * P['trail'] + n[1] * P['side'])
        # ---- STATE 2/4: screener as a visible obstacle once set; compact tangent navigation on the chosen side
        s = _at(screener, t)
        ds = math.hypot(p[0] - s[0], p[1] - s[1])
        d_t = _norm((tgt[0] - p[0], tgt[1] - p[1]))
        # recognition is late and partial (he sees the body only when he is on it): the path bends only within nav_on m of
        # the body surface, so the screen produces real contact instead of a clairvoyant detour
        if t >= t_set and ds < P['r_body'] + P['nav_on']:
            # OVER the screen = on the ball side: aim at the screener's ball-side shoulder, a little past it along the ball
            # handler's heading, until the defender's hips are past the screener's body (then the pursuit target again)
            nb = _norm((b[0] - s[0], b[1] - s[1]))
            rel = (p[0] - s[0], p[1] - s[1])
            if rel[0] * heading[0] + rel[1] * heading[1] < P['past']:
                wpt = (s[0] + nb[0] * P['r_nav'] + heading[0] * 0.45, s[1] + nb[1] * P['r_nav'] + heading[1] * 0.45)
                d_t = _norm((wpt[0] - p[0], wpt[1] - p[1]))
        # ---- STATE 3: real-time delay after the first body contact
        vcap = P['vmax']
        if ds < P['r_body'] + 0.03 and rep['contact'] is None and t >= t_set:
            rep['contact'] = round(t, 3)
        if rep['contact'] is not None and t < rep['contact'] + P['delay']:
            vcap = P['v_fight']
        elif rep['contact'] is not None and rep['free'] is None:
            rep['free'] = round(t, 3)
        if rep['contact'] is None and rep['free'] is None and t > t_go + 1.2:
            rep['free'] = round(t, 3)        # the screen never caught him: pursue anyway (never parked in a guard spot)
        dist_t = math.hypot(tgt[0] - p[0], tgt[1] - p[1])
        want = min(vcap, math.sqrt(2 * P['dec'] * max(0.0, dist_t - 0.05)))     # arrival: can still stop on the target
        dv = (d_t[0] * want - v[0], d_t[1] * want - v[1])
        cur = math.hypot(*v)
        lim = (P['acc'] if want >= cur else P['dec']) * dt
        m = math.hypot(*dv)
        if m > lim:
            dv = (dv[0] / m * lim, dv[1] / m * lim)
        nv = (v[0] + dv[0], v[1] + dv[1])
        # turn-rate limit (no instant direction change at speed)
        if cur > 0.8 and math.hypot(*nv) > 0.8:
            a0, a1 = math.atan2(v[1], v[0]), math.atan2(nv[1], nv[0])
            da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
            mx = P['turn'] * dt * max(1.0, 3.0 / max(cur, 1e-6))
            if abs(da) > mx:
                a1 = a0 + math.copysign(mx, da); sn = math.hypot(*nv)
                nv = (math.cos(a1) * sn, math.sin(a1) * sn)
        v = list(nv)
        p = [p[0] + v[0] * dt, p[1] + v[1] * dt]
        t += dt
        # ---- hard body constraints: never through the screener, never through the ball handler or other bodies
        for trk, rr in [(screener, P['r_body']), (ball, P['o1_min'])] + list(others):
            q = _at(trk, t)
            d = math.hypot(p[0] - q[0], p[1] - q[1])
            if d < rr:
                nrm = _norm((p[0] - q[0], p[1] - q[1]))
                p = [q[0] + nrm[0] * rr, q[1] + nrm[1] * rr]
                vin = v[0] * nrm[0] + v[1] * nrm[1]
                if vin < 0:
                    v = [v[0] - vin * nrm[0], v[1] - vin * nrm[1]]
        s = _at(screener, t); q = _at(ball, t)
        rep['min_scr'] = min(rep['min_scr'], math.hypot(p[0] - s[0], p[1] - s[1]))
        rep['min_o1'] = min(rep['min_o1'], math.hypot(p[0] - q[0], p[1] - q[1]))
        if t >= nxt - 1e-9:
            out.append([round(t, 3), round(p[0], 3), round(p[1], 3)]); nxt += P['out_dt']
    rep['min_scr'] = round(rep['min_scr'], 3); rep['min_o1'] = round(rep['min_o1'], 3)
    return out, rep


def measure(def_track, ball, screener, t_bump, t_dec, t_a, t_b, dt=1 / 60):
    """Defensive Distance Validation: CENTRE-TO-CENTRE horizontal distances (play metres, court scale = FIBA metres),
    from the play tracks (the same data the renderer reads). Surface distance = centre - 2 x 0.25 m body radius (approx.)."""
    def d(t):
        a, b = _at(def_track, t), _at(ball, t)
        return math.hypot(a[0] - b[0], a[1] - b[1])
    ts = [t_a + i * dt for i in range(int((t_b - t_a) / dt) + 1)]
    seps = [(t, d(t)) for t in ts]
    path = 0.0
    for t in [t_bump + i * dt for i in range(int((t_dec - t_bump) / dt))]:
        a, b = _at(def_track, t), _at(def_track, t + dt)
        path += math.hypot(b[0] - a[0], b[1] - a[1])
    w = [(t, x) for t, x in seps if t_bump - 0.3 <= t <= t_dec]
    tmax, dmax = max(w, key=lambda q: q[1])
    # recovery start = first instant after the bump where the defender moves >= 2.5 m/s
    rec = None
    for t in [t_bump + i * dt for i in range(int(2.0 / dt))]:
        a, b = _at(def_track, t), _at(def_track, t + dt)
        if math.hypot(b[0] - a[0], b[1] - a[1]) / dt >= 2.5:
            rec = t; break
    minscr = min(math.hypot(_at(def_track, t)[0] - _at(screener, t)[0], _at(def_track, t)[1] - _at(screener, t)[1])
                 for t in ts)
    return {'sep_before_screen': round(d(t_bump - 0.5), 2), 'sep_at_contact': round(d(t_bump), 2),
            'max_sep': round(dmax, 2), 'max_sep_t': round(tmax, 2), 'sep_at_decision': round(d(t_dec), 2),
            'sep_decision_plus_0_5': round(d(t_dec + 0.5), 2),
            'recovery_starts_after_bump_s': None if rec is None else round(rec - t_bump, 2),
            'path_bump_to_decision_m': round(path, 2), 'min_centre_dist_screener': round(minscr, 2)}
