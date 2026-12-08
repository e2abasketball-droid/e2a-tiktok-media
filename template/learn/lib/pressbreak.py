#!/usr/bin/env python3
"""E2A LEARN - FULL-COURT OFFENCE KIT: breaking pressure (reusable, 2026-12-08, pilot E2AL-006).

Offensive counterpart of the E2AL-005 press system. It uses the SAME full-court frame, play class and defensive rules:
learn/lib/fullcourt.py (FIBA full court, FCPlay, throw-in from out of bounds, cameras) and learn/lib/press.py (1-2-1-1
diamond alignment + reaction rules). Nothing here moves a defender by hand except where a lesson needs a deliberate
defensive choice (e.g. "the middle defender jumps the flash"): those choices are still made with the press.py rule
helpers, so the press behaves the same way in 005 and 006.

Frame (E2AL-005 coach frame): sx = metres to the RIGHT seen from behind the attacked basket's half court... the offence
attacks the basket at y = 0 (rim y = 1.575), the half-court line is y = 14, the throw-in comes from behind the far endline
(y = 28). Engine x = -sx.

Offensive roles (numbering kept in every alignment of every lesson):
    O4  inbounder (passer; after the throw-in he steps in as the safety / reversal outlet)
    O1  right receiver (point guard)          O2  left receiver (second guard)
    O3  middle (flash man, near half court)   O5  deep (stretches the safety; long-pass target)

Reusable pieces for future lessons (2-2-1 press, man-to-man full-court pressure, 1-3-1 press, inbounds against pressure,
numerical advantages, transition offence, decision-making under pressure):
    ALIGN['balanced'] / ALIGN['bunched'] / ALIGN['stack']   start spots (bunched = teaching mistake)
    vcut(P, pid, t, catch)        sell + change of direction and speed, returns arrival time
    backdoor(P, pid, t, to)       backdoor cut against an overplay
    flash(P, pid, t, spot)        flash to the middle / a gap
    step_in(P, t, spot)           the thrower-in enters the court as the safety outlet
    fill_lane(P, pid, t, sx)      sprint a wide transition lane (keeps attacking width)
    triangle(play_dict, t)        forward / middle / back options of the ball handler at t (for overlays and checks)
    advantage(play_dict, t)       attackers vs defenders between the ball and the basket at t
"""
import math

from playkit import r3

# ------------------------------------------------------------------------------------------------ offensive spots
HALF, ENDLINE = 14.0, 28.0
FT_EXT = ENDLINE - 5.8          # backcourt free-throw line extended (y = 22.2)
SPOTS_PB = {
    'INB': (1.9, 28.75), 'INB_L': (-1.9, 28.75),          # thrower-in: behind the endline, beside the backboard (never behind it)
    'REC_R': (4.4, FT_EXT), 'REC_L': (-4.4, FT_EXT),      # first receivers, free-throw line extended
    'MID': (0.0, 16.4),                                   # middle man, a step inside the backcourt
    'DEEP': (-1.2, 9.6),                                  # deep man in the frontcourt
    'SAFE_R': (2.2, 25.4), 'SAFE_L': (-2.2, 25.4),        # thrower-in after stepping in (behind the ball)
    'CATCH_R': (4.8, 21.0), 'CATCH_L': (-4.8, 21.0),      # good first catch: high, off the sideline
    'CORNER_R': (6.3, 26.6), 'CORNER_L': (-6.3, 26.6),    # bad first catch: backcourt corner (trap)
    'UPLINE_R': (6.4, 15.2), 'UPLINE_L': (-6.4, 15.2),    # up the sideline near half court
    'GAP_R': (1.9, 19.3), 'GAP_L': (-1.9, 19.3),          # middle gap behind the first line
    'LANE_R': (5.6, 6.5), 'LANE_L': (-5.6, 6.5),          # wide transition lanes (frontcourt)
}
ALIGN = {
    'balanced': {'O4': 'INB', 'O1': 'REC_R', 'O2': 'REC_L', 'O3': 'MID', 'O5': 'DEEP'},
    # teaching mistake: everybody near the ball, empty middle, nobody deep
    'bunched': {'O4': 'INB', 'O1': (3.4, 24.6), 'O2': (1.0, 23.4), 'O3': (4.9, 22.6), 'O5': (-0.6, 21.6)},
}


def S(p):
    return SPOTS_PB[p] if isinstance(p, str) else p


def start_spots(name):
    return {k: S(v) for k, v in ALIGN[name].items()}


# ------------------------------------------------------------------------------------------------ movement helpers
def vcut(P, pid, t, catch, sell=1.6, kind='cut'):
    """V-cut: walk the defender 1.6 m towards the endline / away from the ball, plant, explode to the catch spot."""
    c = S(catch)
    p = P.pos(pid)
    vx, vy = c[0] - p[0], c[1] - p[1]
    L = math.hypot(vx, vy) or 1.0
    sell_pt = (r3(p[0] - vx / L * 0.4 + (0.6 if c[0] > 0 else -0.6) * 0.3), r3(p[1] + sell))
    t1 = P.move(pid, t, [sell_pt], 'jog', tag='vcut-sell')
    return P.move(pid, t1 + 0.08, [c], kind, tag='vcut')


def backdoor(P, pid, t, to, kind='cut'):
    return P.move(pid, t, [S(to)], kind, tag='backdoor')


def flash(P, pid, t, spot, kind='cut'):
    return P.move(pid, t, [S(spot)], kind, tag='flash')


def step_in(P, t, spot='SAFE_R', pid='O4'):
    """the thrower-in enters the court after the throw-in and becomes the safety / reversal outlet"""
    p = P.pos(pid)
    s = S(spot)
    mid = (r3((p[0] + s[0]) / 2), r3(min(ENDLINE - 0.6, (p[1] + s[1]) / 2 + 0.4)))
    return P.move(pid, t, [mid, s], 'run', tag='step-in')


def fill_lane(P, pid, t, sx, y, kind='sprint'):
    return P.move(pid, t, [(sx, y)], kind, tag='lane')


# ------------------------------------------------------------------------------------------------ analysis (engine JSON)
def _pos(pl, pid, t):
    w = pl['tracks'][pid]
    if t <= w[0][0]:
        return (-w[0][1], w[0][2])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (-(a[1] + f * (b[1] - a[1])), a[2] + f * (b[2] - a[2]))
    return (-w[-1][1], w[-1][2])


def holder(pl, t):
    for e in pl['ball']:
        if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
            return e['player']
    return None


def triangle(pl, t, who=None):
    """forward / middle / back options of the ball handler at t (coach frame, attack towards y = 0).
    forward = the nearest teammate >= 2.5 m closer to the basket on the ball side half of the court,
    middle  = the nearest teammate with |sx| <= 2.6 that is not behind the ball,
    back    = the nearest teammate >= 1.5 m behind the ball (further from the basket)."""
    h = who or holder(pl, t)
    if h is None:
        return None
    b = _pos(pl, h, t)
    mates = [(k, _pos(pl, k, t)) for k in ['O1', 'O2', 'O3', 'O4', 'O5'] if k != h]
    d = lambda p: math.hypot(p[0] - b[0], p[1] - b[1])
    side = 1 if b[0] >= 0 else -1
    fwd = [m for m in mates if m[1][1] <= b[1] - 2.5 and m[1][0] * side >= -1.0]
    mid = [m for m in mates if abs(m[1][0]) <= 2.6 and m[1][1] <= b[1] + 0.5]
    back = [m for m in mates if m[1][1] >= b[1] + 1.5]
    pick = lambda L, ex=(): min([m for m in L if m[0] not in ex], key=lambda m: d(m[1]), default=None)
    f = pick(fwd)
    mm = pick(mid, (f[0],) if f else ())
    bk = pick(back, tuple(x[0] for x in (f, mm) if x))
    return {'ball': h, 'forward': f and f[0], 'middle': mm and mm[0], 'back': bk and bk[0]}


def advantage(pl, t, margin=0.5):
    """(attackers, defenders) between the ball and the attacked basket at t"""
    h = holder(pl, t)
    if h is None:
        return None
    by = _pos(pl, h, t)[1]
    o = sum(1 for k in ['O1', 'O2', 'O3', 'O4', 'O5'] if _pos(pl, k, t)[1] < by + margin)
    x = sum(1 for k in ['X1', 'X2', 'X3', 'X4', 'X5'] if _pos(pl, k, t)[1] < by + margin)
    return o, x
