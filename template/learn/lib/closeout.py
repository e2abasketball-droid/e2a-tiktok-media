#!/usr/bin/env python3
"""E2A LEARN - CLOSEOUT AND DEFENSIVE FOOTWORK KIT (reusable, 2026-12-09, pilot E2AL-016 Closeouts and Defensive Footwork).

One place for the individual-defence motion of a Learn lesson, on top of playkit / helkit (same coach frame: sx metres
right, y from the baseline, rim (0, 1.575)).

  closeout_spot(o, dist, shade)   where a defender should arrive: `dist` metres from the attacker toward the rim, turned
                                  `shade` degrees toward the MIDDLE (+, forces baseline) or the BASELINE (-)
  closeout(p, x, o, t, ...)       ONE continuous speed profile (no stop-and-go between "sprint" and "chop"):
                                    accelerate (<= 6.5 m/s2) to vmax, brake to `v_chop` before the last `chop` metres,
                                    short chop steps (speed falls to 0 at the spot, <= 4.5 m/s2). Styles:
                                      'shooter'  tight (0.8-0.9 m), high hand (closeout stance) from the chop on
                                      'ctrl'     arm's length (~1.0 m), closeout stance on arrival, then stance
                                      'short'    stops 1.6-2.4 m away (driver / non-shooter), low active hands
                                      'long'     long rotation: turn and run, chop earlier (chop 2.0 m), arrive a little short
                                      'fly'      MISTAKE: no chop; brakes late (8 m/s2) and runs PAST the spot (overrun)
                                      'nobal'    MISTAKE: no chop; arrives fast and upright-ish (stance only after arrival)
  contain(p, x, o, t0, t1, dist)  the defender slides in front of a dribbler: every key is on the driver -> rim line at
                                  `dist` metres (+ shade), `lag` seconds behind the driver (reaction); smooth splines.
  upright(p, x, t0, t1)           MISTAKE: the defender stands up (engine 'relax' stance) - a teaching error, not a bug.
  approach_angle(...)             reporting helpers used by validate_closeout.py

Every closeout move is logged in p.closeouts (style, start, arrival, spot, attacker) for the validator and the edit.
"""
import math
from playkit import r3, RIM


def unit(vx, vy):
    L = math.hypot(vx, vy) or 1.0
    return vx / L, vy / L


def rot(v, deg):
    a = math.radians(deg)
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))


def closeout_spot(o, dist=1.0, shade=15.0):
    """`dist` m from attacker position o toward the rim, rotated `shade` deg toward the middle (+) or baseline (-)"""
    u = unit(RIM[0] - o[0], RIM[1] - o[1])
    if abs(o[0]) < 0.4:                      # top of the key: no middle side, + = toward the attacker's right (-x... +x)
        r = rot(u, -shade)
    else:
        a, b = rot(u, abs(shade)), rot(u, -abs(shade))
        m = unit(0.0 - o[0], 6.0 - o[1])     # the middle of the floor (free-throw area) from the attacker
        mid, base = (a, b) if a[0] * m[0] + a[1] * m[1] >= b[0] * m[0] + b[1] * m[1] else (b, a)
        r = mid if shade >= 0 else base
    return (r3(o[0] + r[0] * dist), r3(o[1] + r[1] * dist))


def _profile(L, vmax, a_up, chop, v_chop, a_brake, a_end, v0=0.0, overrun=0.0, dt=0.02):
    """arc length s(t) samples [(t, s)] of one continuous run of length L (+ overrun past the spot)"""
    out = [(0.0, 0.0)]
    s, v, t = 0.0, v0, 0.0
    Lt = L + overrun
    while s < Lt - 1e-4 and t < 12:
        rem = Lt - s
        if overrun > 0 or chop <= 0:
            allow = min(vmax, math.sqrt(max(0.0, 2 * a_end * rem)))
        elif rem > chop:
            allow = min(vmax, math.sqrt(v_chop ** 2 + 2 * a_brake * (rem - chop)))
        else:
            allow = min(v_chop, math.sqrt(max(0.0, 2 * a_end * rem)))
        nv = min(v + a_up * dt, allow)
        if nv < v - a_brake * dt * 1.3:
            nv = v - a_brake * dt * 1.3
        if nv < 0.05 and rem > 1e-3:
            nv = min(0.05, rem / dt)
        s = min(Lt, s + (v + nv) / 2 * dt)
        v = nv
        t += dt
        out.append((t, s))
    # soft landing (2026-12-09): the sqrt braking curve ends with a one-sample stop (25-28 m/s2 in test-play); a 7-tap
    # moving average over the last 0.3 s (+ 0.1 s settled tail) rounds the final stop without moving the spot
    out += [(t + dt * (k + 1), Lt) for k in range(5)]
    n = len(out)
    k0 = max(1, n - 21)
    sm = list(out)
    for i in range(k0, n - 1):
        w = [out[j][1] for j in range(max(0, i - 3), min(n, i + 4))]
        sm[i] = (out[i][0], sum(w) / len(w))
    return sm


STYLES = {
    #           vmax  a_up chop  v_chop a_brake a_end
    'ctrl':    (5.2, 6.5, 0.9, 2.0, 6.5, 5.0),
    'shooter': (5.4, 6.5, 0.85, 2.0, 6.5, 5.2),
    'short':   (4.8, 6.5, 0.9, 1.8, 6.0, 4.8),
    'long':    (5.9, 6.5, 1.6, 2.2, 6.0, 5.0),
    'fly':     (5.6, 6.5, 0.0, 5.6, 7.0, 6.8),
    'nobal':   (5.5, 6.5, 0.0, 5.5, 7.5, 7.5),
}


def closeout(p, x, o, t, dist=1.0, shade=15.0, style='ctrl', via=None, spot=None, overrun=0.0, hold=1.2, hand=True, v0=0.0, teach=None):
    """defender x closes out on attacker o (at o's position when x arrives). Returns the arrival time.
    via = optional waypoint (curved approach: e.g. come from the middle side); spot = explicit arrival spot;
    overrun = metres run PAST the spot along the approach direction ('fly')."""
    mv = p.m[x]
    t = max(t, mv.t + 0.02)
    mv.hold(t)
    a = mv.pos
    tgt = spot or closeout_spot(p.m[o].pos, dist, shade)
    pts = [a] + ([via] if via else []) + [tgt]
    if overrun > 0:
        u = unit(tgt[0] - pts[-2][0], tgt[1] - pts[-2][1])
        pts.append((tgt[0] + u[0] * overrun, tgt[1] + u[1] * overrun))
    # dense polyline (catmull through the points) and its arc length
    from playkit import catmull, arclen, at_s
    path = catmull(pts) if len(pts) > 2 else pts
    S = arclen(path)
    L = S[-1]
    vmax, a_up, chop, v_chop, a_brake, a_end = STYLES[style]
    Lspot = L - overrun if overrun > 0 else L
    if overrun > 0:
        prof = _profile(Lspot, vmax, a_up, chop, v_chop, a_brake, a_end, v0=v0, overrun=overrun)
    else:
        prof = _profile(L, vmax, a_up, chop, v_chop, a_brake, a_end, v0=v0)
    keys = []
    t_spot = None
    t_chop = None
    for k, (tt, s) in enumerate(prof[1:], 1):
        if k % 2 and k != len(prof) - 1:
            continue
        q = at_s(path, S, s)
        keys.append((r3(t + tt), round(q[0], 4), round(q[1], 4)))
        if t_spot is None and s >= Lspot - 0.02:
            t_spot = t + tt
        if t_chop is None and chop > 0 and s >= Lspot - chop:
            t_chop = t + tt
    mv.raw(keys)
    arr = mv.t
    t_spot = t_spot or arr
    t_chop = t_chop or t_spot
    mv.moves.append({'kind': 'closeout-' + style, 't0': r3(t), 't1': r3(arr), 'L': r3(L), 'peak': vmax, 'tag': 'closeout ' + style})
    if hand and style in ('shooter', 'ctrl', 'long'):
        # high hand from the chop steps to the end of the hold (closeout stance: hand up, weight back)
        p.act(x, {'type': 'closeout', 'face': o, 'from': r3(t_chop - 0.1), 'to': r3(arr + hold)})
    elif style in ('fly', 'nobal'):
        p.act(x, {'type': 'closeout', 'face': o, 'from': r3(t + 0.35), 'to': r3(arr + 0.25)})
    else:
        p.act(x, {'type': 'face', 'face': o, 'from': r3(t_chop), 'to': r3(arr + 0.2)})
    if not hasattr(p, 'closeouts'):
        p.closeouts = []
    p.closeouts.append({'x': x, 'o': o, 'style': style, 't0': r3(t), 't_chop': r3(t_chop), 't_spot': r3(t_spot), 'arrive': r3(arr),
                        'spot': list(tgt), 'start': [r3(a[0]), r3(a[1])], 'dist': dist, 'shade': shade, 'overrun': overrun, 'teach': teach})
    return arr


def contain(p, x, o, t0, t1, dist=1.1, shade=12.0, lag=0.18, step=0.08, blend=0.5):
    """the defender stays in front of the (moving) attacker o: on the o -> rim line, `dist` metres, shaded `shade` deg
    toward the middle, `lag` s late (reaction). Keys every `step` s, blended in from where x stands."""
    from mankit import _build
    mv = p.m[x]
    t0 = max(t0, mv.t + 0.02)
    mv.hold(t0)
    start = mv.pos
    keys = [(t0, start[0], start[1])]
    n = max(2, int(round((t1 - t0) / step)))
    for i in range(1, n + 1):
        t = t0 + (t1 - t0) * i / n
        q = p.m[o].at(max(0.0, t - lag))
        s = closeout_spot(q, dist, shade)
        w = min(1.0, (t - t0) / blend)
        w = w * w * (3 - 2 * w)
        keys.append((t, start[0] * (1 - w) + s[0] * w, start[1] * (1 - w) + s[1] * w))
    dense = _build(keys)
    mv.raw([[r3(t), round(px, 4), round(py, 4)] for t, px, py in dense[1:]])
    mv.moves.append({'kind': 'contain', 't0': r3(t0), 't1': r3(t1), 'L': 0, 'peak': 0, 'tag': 'slides in front', 'shade': shade})
    p.act(x, {'type': 'face', 'face': o, 'from': r3(t0), 'to': r3(t1)})
    return t1


def upright(p, x, t0, t1):
    """teaching error: the defender stands up straight (engine 'relax' stance)"""
    p.act(x, {'type': 'relax', 'face': 'ball', 'from': r3(t0), 'to': r3(t1)})


def follow(p, x, o, t0, t1, gap=0.9, side=0.6, lag=0.3, amax=7.0, vmax=6.0, dt=0.02):
    """beaten defender: turns and chases, ending `gap` m behind the attacker's hip (`side` m toward the rim). A physical
    follower (spring toward the target point, acceleration <= amax, speed <= vmax): he starts from rest where he
    stands, so the chase never jumps to the attacker's speed."""
    mv = p.m[x]
    t0 = max(t0, mv.t + 0.02)
    mv.hold(t0)
    pa, pb = p.m[o].at(t0), p.m[o].at(t1)
    ux, uy = unit(pb[0] - pa[0], pb[1] - pa[1])
    nx, ny = -uy, ux
    if nx * (RIM[0] - pb[0]) + ny * (RIM[1] - pb[1]) < 0:
        nx, ny = -nx, -ny
    off = (-ux * gap + nx * side, -uy * gap + ny * side)
    px, py = mv.pos
    vx = vy = 0.0
    keys = []
    t = t0
    k, c = 9.0, 6.0
    while t < t1 + 2.0:
        t += dt
        q = p.m[o].at(max(0.0, min(t, t1) - lag))
        tx, ty = q[0] + off[0], q[1] + off[1]
        if t > t1 and math.hypot(vx, vy) < 0.05 and math.hypot(tx - px, ty - py) < 0.05:
            break
        ax, ay = k * (tx - px) - c * vx, k * (ty - py) - c * vy
        a = math.hypot(ax, ay)
        if a > amax:
            ax, ay = ax / a * amax, ay / a * amax
        vx, vy = vx + ax * dt, vy + ay * dt
        v = math.hypot(vx, vy)
        if v > vmax:
            vx, vy = vx / v * vmax, vy / v * vmax
        px, py = px + vx * dt, py + vy * dt
        keys.append((r3(t), round(px, 4), round(py, 4)))
    mv.raw(keys[1::2] + ([keys[-1]] if len(keys) % 2 == 1 else []))
    mv.moves.append({'kind': 'run', 't0': r3(t0), 't1': r3(mv.t), 'L': 0, 'peak': 0, 'tag': 'beaten, chases'})
    return mv.t
