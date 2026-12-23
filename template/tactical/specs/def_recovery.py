#!/usr/bin/env python3
"""E2A DEFENSIVE RECOVERY SYSTEM V3 (2026-12-11, Box Screen the Screener V2). Reusable, opt-in, non-destructive.

Why it exists (root cause measured in BSTS V1, engine dump 60 Hz): the on-ball defender after a dribble hand-off was a
STATIC waypoint path chosen before the attacker's final spot ("trail over the top hip", ends at a fixed point) followed by
`hold` = he stood still (v = 0.00 m/s for > 1 s) and stayed on the outside/behind the receiver. A route that does not know
where the attacker is cannot defend him.

What it does: a kinematic agent (same integration family as specs/screen_recovery.py, 120 Hz) whose target is recomputed
every step from the REAL attacker track:
  ON_BALL_DEFENCE        target = attacker + `gap` m toward the rim (between man and basket), perception delay `react`
  HANDOFF_RECOGNITION    the hand-off man / screener is an obstacle only when the defender is within `nav_on` m of his body
  SCREEN_NAVIGATION      body contact -> speed capped at `v_fight` for `delay` s of real time, path tangent to the body
                         circle on the chosen side (never through it: hard constraint)
  IMMEDIATE_RECOVERY     re-acceleration <= `acc`, turn-rate limit; target = INSIDE SHOULDER: attacker + `lead` s look-ahead
                         + `gap` toward the rim + `ahead` m along the attacker's heading (cut off the drive line)
  HIP_CONTAINMENT        same target while the attacker moves > 1.5 m/s
  BALL_BASKET_ALIGNMENT  attacker decelerating: the look-ahead shrinks with his speed (no overshoot)
  DEFENSIVE_STANCE       attacker (almost) stopped: small foot adjustments = the target breathes +-`jit` m across the
                         man-rim line with period `jit_T` s (never a frozen hold)
Returns keyframes [[t, x, y]] every `out_dt` s, a state timeline and a measured report (centre-to-centre metres).
Coordinates: play metres (diagram or engine); the maths is mirror-invariant if `rim` is given in the same frame.
"""
import math

from screen_recovery import _at, _vel, _norm

DEFAULTS = dict(react=0.16, gap=1.0, ahead=0.25, lead=0.2, vmax=5.4, acc=7.0, dec=8.0, turn=9.0, r_body=0.62, nav_on=0.12,
                delay=0.3, v_fight=1.6, past=0.15, nav='under', look_others=0.45, rim=(0.0, 1.575), o_min=0.62, jit=0.06, jit_T=0.9, stop_v=0.6,
                dt=1 / 120, out_dt=0.05)

STATES = ['ON_BALL_DEFENCE', 'HANDOFF_RECOGNITION', 'SCREEN_NAVIGATION', 'IMMEDIATE_RECOVERY', 'HIP_CONTAINMENT',
          'BALL_BASKET_ALIGNMENT', 'DEFENSIVE_STANCE']


def recover(man, screener, x0, t0, t1, t_set, t_recog=None, others=(), v_init=(0.0, 0.0), **kw):
    """man: attacker track; screener: hand-off man / screener track (obstacle from t_set); x0 defender start (at t0).
    t_recog: start of HANDOFF_RECOGNITION in the state log (default t_set - 0.4). others: [(track, radius)] extra bodies."""
    P = dict(DEFAULTS); P.update(kw)
    dt = P['dt']
    p, v = list(x0), list(v_init)
    t = t0
    t_recog = t_set - 0.4 if t_recog is None else t_recog
    out = [[round(t, 3), round(p[0], 3), round(p[1], 3)]]
    log, rep = [], {'contact': None, 'free': None, 'min_scr': 9.0, 'min_man': 9.0}
    heading = (0.0, -1.0)
    nxt = t0 + P['out_dt']
    state = None
    phase0 = None
    while t < t1 - 1e-9:
        tb = max(t0, t - P['react'])
        bv = _vel(man, tb); sp = math.hypot(*bv)
        if sp > 0.4:
            heading = _norm(bv)
        look = P['lead'] * min(1.0, sp / 3.0)                      # BALL_BASKET_ALIGNMENT: look-ahead shrinks as he stops
        b = _at(man, tb + look)
        to_rim = _norm((P['rim'][0] - b[0], P['rim'][1] - b[1]))
        ahead = P['ahead'] * min(1.0, sp / 3.0)
        gap = P['gap_fn'](t) if P.get('gap_fn') else P['gap']     # e.g. RESPECT THE DRIVE: drop step after a jab fake
        tgt = [b[0] + to_rim[0] * gap + heading[0] * ahead, b[1] + to_rim[1] * gap + heading[1] * ahead]
        # ---- state of the defender (for the log; the steering is continuous)
        if rep['contact'] is not None and rep['free'] is None:
            st = 'SCREEN_NAVIGATION'
        elif rep['free'] is not None and t < rep['free'] + 0.5:
            st = 'IMMEDIATE_RECOVERY'
        elif t < t_recog:
            st = 'ON_BALL_DEFENCE'
        elif rep['contact'] is None and t < t_set + 0.6:
            st = 'HANDOFF_RECOGNITION'
        elif sp > 1.5:
            st = 'HIP_CONTAINMENT'
        elif sp > P['stop_v']:
            st = 'BALL_BASKET_ALIGNMENT'
        else:
            st = 'DEFENSIVE_STANCE'
        if st == 'DEFENSIVE_STANCE':
            if phase0 is None:
                phase0 = t
            n = (-to_rim[1], to_rim[0])
            j = P['jit'] * math.sin(2 * math.pi * (t - phase0) / P['jit_T'])
            jr = 0.5 * P['jit'] * math.sin(2 * math.pi * (t - phase0) / (0.5 * P['jit_T']) + 0.7)
            tgt = [tgt[0] + n[0] * j + to_rim[0] * jr, tgt[1] + n[1] * j + to_rim[1] * jr]
        else:
            phase0 = None
        if st != state:
            log.append([round(t, 3), st]); state = st
        # ---- screener as an obstacle (late, partial recognition: only near his body)
        s = _at(screener, t)
        ds = math.hypot(p[0] - s[0], p[1] - s[1])
        d_t = _norm((tgt[0] - p[0], tgt[1] - p[1]))
        if t >= t_set and ds < P['r_body'] + P['nav_on']:
            nb = _norm((b[0] - s[0], b[1] - s[1]))
            rel = (p[0] - s[0], p[1] - s[1])
            if P['nav'] == 'under':        # UNDER = between the screener and the rim (fastest way to the inside shoulder)
                nb = _norm((P['rim'][0] - s[0], P['rim'][1] - s[1]))
            if rel[0] * heading[0] + rel[1] * heading[1] < P['past']:
                wpt = (s[0] + nb[0] * (P['r_body'] + 0.06) + heading[0] * 0.45, s[1] + nb[1] * (P['r_body'] + 0.06) + heading[1] * 0.45)
                d_t = _norm((wpt[0] - p[0], wpt[1] - p[1]))
        # other bodies (team-mates, other attackers): steer round them early (tangent), never get pinned or dragged
        for trk, rr in others:
            q = _at(trk, t)
            rel = (q[0] - p[0], q[1] - p[1]); dq = math.hypot(*rel)
            fwd = rel[0] * d_t[0] + rel[1] * d_t[1]
            lat = rel[0] * d_t[1] - rel[1] * d_t[0]
            if dq < rr + P['look_others'] + 0.3 and fwd > 0 and abs(lat) < rr + 0.08:
                # lat > 0: body on the RIGHT of the path -> bend LEFT, else bend RIGHT (weight grows as it gets closer)
                side = (-d_t[1], d_t[0]) if lat > 0 else (d_t[1], -d_t[0])
                w = min(1.5, (rr + P['look_others'] + 0.3 - dq) / 0.4)
                d_t = _norm((d_t[0] + side[0] * w, d_t[1] + side[1] * w))
        vcap = P['vmax']
        if ds < P['r_body'] + 0.03 and rep['contact'] is None and t >= t_set:
            rep['contact'] = round(t, 3)
        if rep['contact'] is not None and t < rep['contact'] + P['delay']:
            vcap = P['v_fight']
        elif rep['contact'] is not None and rep['free'] is None:
            rep['free'] = round(t, 3)
        dist_t = math.hypot(tgt[0] - p[0], tgt[1] - p[1])
        want = min(vcap, math.sqrt(2 * P['dec'] * max(0.0, dist_t - 0.02)))
        # match the man's speed when on target (contain, do not stop-and-go)
        if dist_t < 0.6 and st in ('HIP_CONTAINMENT', 'BALL_BASKET_ALIGNMENT'):
            mv = _vel(man, t)
            dv0 = (mv[0] + d_t[0] * want * 0.6, mv[1] + d_t[1] * want * 0.6)
        else:
            dv0 = (d_t[0] * want, d_t[1] * want)
        dv = (dv0[0] - v[0], dv0[1] - v[1])
        cur = math.hypot(*v)
        lim = (P['acc'] if math.hypot(*dv0) >= cur else P['dec']) * dt
        m = math.hypot(*dv)
        if m > lim:
            dv = (dv[0] / m * lim, dv[1] / m * lim)
        nv = (v[0] + dv[0], v[1] + dv[1])
        if cur > 0.8 and math.hypot(*nv) > 0.8:
            a0, a1 = math.atan2(v[1], v[0]), math.atan2(nv[1], nv[0])
            da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
            mx = P['turn'] * dt * max(1.0, 3.0 / max(cur, 1e-6))
            if abs(da) > mx:
                a1 = a0 + math.copysign(mx, da); sn = math.hypot(*nv)
                nv = (math.cos(a1) * sn, math.sin(a1) * sn)
        sn = math.hypot(*nv)
        if sn > vcap + 0.3:
            nv = (nv[0] / sn * (vcap + 0.3), nv[1] / sn * (vcap + 0.3))
        v = list(nv)
        p = [p[0] + v[0] * dt, p[1] + v[1] * dt]
        t += dt
        for trk, rr in [(screener, P['r_body']), (man, P['o_min'])] + list(others):
            q = _at(trk, t)
            d = math.hypot(p[0] - q[0], p[1] - q[1])
            if d < rr:
                nrm = _norm((p[0] - q[0], p[1] - q[1]))
                p = [q[0] + nrm[0] * rr, q[1] + nrm[1] * rr]
                vin = v[0] * nrm[0] + v[1] * nrm[1]
                if vin < 0:
                    v = [v[0] - vin * nrm[0], v[1] - vin * nrm[1]]
        s = _at(screener, t); q = _at(man, t)
        rep['min_scr'] = min(rep['min_scr'], math.hypot(p[0] - s[0], p[1] - s[1]))
        rep['min_man'] = min(rep['min_man'], math.hypot(p[0] - q[0], p[1] - q[1]))
        if t >= nxt - 1e-9:
            out.append([round(t, 3), round(p[0], 3), round(p[1], 3)]); nxt += P['out_dt']
    rep['min_scr'] = round(rep['min_scr'], 3); rep['min_man'] = round(rep['min_man'], 3)
    rep['states'] = log
    return out, rep


def inside_metrics(def_track, man, t_a, t_b, rim=(0.0, 1.575), dt=1 / 60):
    """Separation (centre to centre) and RIM-SIDE check: `rim_side` = projection of (defender - man) on the man->rim unit
    vector (> 0 = the defender is between his man and the basket); `lateral` = distance off the man-rim line."""
    rows = []
    for i in range(int((t_b - t_a) / dt) + 1):
        t = t_a + i * dt
        a, b = _at(def_track, t), _at(man, t)
        u = _norm((rim[0] - b[0], rim[1] - b[1]))
        rel = (a[0] - b[0], a[1] - b[1])
        rows.append((t, math.hypot(*rel), rel[0] * u[0] + rel[1] * u[1], abs(rel[0] * u[1] - rel[1] * u[0])))
    return rows


def static_spans(track, t_a, t_b, v_eps=0.05, min_len=0.8, dt=1 / 60):
    """spans where a player is (almost) frozen: speed < v_eps for >= min_len s (the V1 'idle defender' defect)"""
    spans, s0 = [], None
    for i in range(int((t_b - t_a) / dt) + 1):
        t = t_a + i * dt
        v = math.hypot(*_vel(track, t, h=dt))
        if v < v_eps:
            s0 = t if s0 is None else s0
        else:
            if s0 is not None and t - s0 >= min_len:
                spans.append((round(s0, 2), round(t, 2)))
            s0 = None
    if s0 is not None and t_b - s0 >= min_len:
        spans.append((round(s0, 2), round(t_b, 2)))
    return spans


def alive(track, t_a, t_b, face_to=None, amp=0.05, period=1.0, v_eps=0.05, min_len=0.6, step=0.1):
    """DEFENSIVE STANCE micro-adjustments: inside every frozen span longer than min_len (between t_a and t_b), the player
    keeps small balanced shuffles (+-amp m, period s) instead of a frozen hold. face_to(t) -> point (the man / ball) sets
    the shuffle axis (lateral to that direction). Keyframes outside the spans are untouched."""
    spans = static_spans(track, t_a, t_b, v_eps=v_eps, min_len=min_len)
    if not spans:
        return track, []
    out = [list(k) for k in track]
    for s0, s1 in spans:
        base = _at(track, s0)
        keep = [k for k in out if not (s0 + 1e-6 < k[0] < s1 - 1e-6)]
        add = []
        n = int((s1 - s0) / step)
        for i in range(1, n):
            t = s0 + i * step
            env = min(1.0, (t - s0) / 0.3, (s1 - t) / 0.3)
            if face_to is not None:
                f = face_to(t); u = _norm((f[0] - base[0], f[1] - base[1]))
            else:
                u = (0.0, 1.0)
            n_ = (-u[1], u[0])
            j = amp * env * math.sin(2 * math.pi * (t - s0) / period)
            k = 0.4 * amp * env * math.sin(2 * math.pi * (t - s0) / (0.5 * period) + 0.9)
            p = _at(track, t)
            add.append([round(t, 3), round(p[0] + n_[0] * j + u[0] * k, 3), round(p[1] + n_[1] * j + u[1] * k, 3)])
        out = sorted(keep + add, key=lambda k: k[0])
    return out, spans
