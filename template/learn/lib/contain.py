#!/usr/bin/env python3
"""E2A LEARN - INDIVIDUAL PRESSURE / CONTAINMENT KIT (reusable, 2026-12-10, pilot E2AL-054 "The Full-Court Man-to-Man
Press"). Additive: manpress.py, fullcourt.py and the engine are unchanged; no new overlay type (only existing ones:
tether, separation, deny wedge, passLane, pin, openSpace, ring).

Two layers:

1. Play side (call after MPPlay.defend()):
     attach_roles(p, dt=0.1)   writes learnMeta.roles = {Xn: [[t, role, man], ...]} (only changes) with the role each
                               defender REALLY plays at every moment, resolved from the man-press rules exactly as
                               manpress._target resolves 'man': onball / deny / help / safety, or the scripted
                               trapper / spot / hold. The edit and the QC read it (no guessing from positions).

2. Edit side (play = the written play JSON dict, coach frame (sx, y), engine x = -sx):
     role_at(play, x, t)                    -> (role, man)
     role_pins(play, t, fr, to, pin, ids)   one pin per defender: BALL / DENY / HELP / DEEP / TRAP (+ D-number)
     assignment_tethers(play, fr, to)       defender -> his man elastic link (white, turns coral when he is > ~4.7 m
                                            away = lost / switched / helping); follows the CURRENT man from roles
     cushion(d, o, fr, to)                  arm's-length separation bar between the on-ball defender and the dribbler
     contain_wedge(play, d, t, fr, to)      gold wedge from the on-ball defender toward the MIDDLE he takes away
     lane_open(o, toward, fr, to)           red straight-line drive lane (mistake clips)
"""
import math

GOLD, WHITE, RED = '#C9A24D', '#FFFFFF', '#E5483A'
DEF = ['X1', 'X2', 'X3', 'X4', 'X5']
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']
ROLE_TXT = {'onball': 'BALL', 'deny': 'DENY', 'help': 'HELP', 'safety': 'DEEP', 'trapper': 'TRAP', 'spot': None, 'hold': None}
r3 = lambda v: round(float(v), 3)
E = lambda x, y: [r3(-x), r3(y)]


# ------------------------------------------------------------------------------------------------ play side
def _resolve(p, x, t, deepest):
    st = p._state(x, t)
    mode, o = st['mode'], st.get('man')
    if mode == 'man':
        h, _ = p.holder_at(t)
        bxy = p.ball_xy(t)
        po = p.pos(o, t)
        if h == o:
            mode = 'onball'
        elif x == 'X5' and deepest is not None and bxy is not None and bxy[1] > 14.0:
            mode = 'safety'
        elif st.get('deny', 0) and bxy is not None and math.hypot(po[0] - bxy[0], po[1] - bxy[1]) < 9.5:
            mode = 'deny'
        else:
            mode = 'help'
    return mode, o


def attach_roles(p, dt=0.1):
    """learnMeta.roles timeline (changes only). Stored on the play object; MPPlay.to_dict picks it up via write()."""
    from fullcourt import L_COURT
    roles = {x: [] for x in DEF}
    n = int(p.END / dt) + 1
    for i in range(n):
        t = i * dt
        ys = [p.pos(o, t)[1] for o in OFF if p.pos(o, t)[1] < L_COURT]
        deepest = min(ys) if ys else None
        for x in DEF:
            m, o = _resolve(p, x, t, deepest)
            if not roles[x] or roles[x][-1][1] != m or roles[x][-1][2] != o:
                roles[x].append([r3(t), m, o])
    p.roles = roles
    base = p.to_dict

    def to_dict():
        d = base()
        d['learnMeta']['roles'] = roles
        return d
    p.to_dict = to_dict
    return roles


# ------------------------------------------------------------------------------------------------ edit side
def role_at(play, x, t):
    rl = play['learnMeta'].get('roles', {}).get(x) or [[0, 'man', 'O' + x[1]]]
    cur = rl[0]
    for e in rl:
        if e[0] <= t + 1e-6:
            cur = e
    return cur[1], cur[2]


def _pin(pfn, x, text, fr, to, tone, size):
    return pfn(x, text, fr, to, tone, size) if size else pfn(x, text, fr, to, tone)


def role_pins(play, t, fr, to, pin, ids=DEF, size=None, label=True):
    """pins with the role of each defender at play time t (gold = on the ball / trap, white = off the ball)"""
    out = []
    for x in ids:
        role, _ = role_at(play, x, t)
        txt = ROLE_TXT.get(role)
        if not txt:
            continue
        lab = play['learnMeta'].get('labels', {}).get(x, x)
        out.append(_pin(pin, x, (f'{lab} · {txt}' if label else txt), fr, to, 'gold' if role in ('onball', 'trapper') else 'white', size))
    return out


def assignment_tethers(play, fr, to, ids=DEF, pfrom=None, pto=None):
    """elastic defender -> man links; the man follows the roles timeline (a switch re-links on the switch)"""
    out = []
    for x in ids:
        rl = play['learnMeta'].get('roles', {}).get(x) or [[0, 'man', 'O' + x[1]]]
        mans = [(e[0], e[2]) for e in rl if e[2]]
        if not mans:
            continue
        segs = []
        for (t0, m), nxt in zip(mans, mans[1:] + [(9e9, None)]):
            if segs and segs[-1][2] == m:
                segs[-1][1] = nxt[0]
            else:
                segs.append([t0, nxt[0], m])
        for t0, t1, m in segs:
            o = {'type': 'tether', 'a': x, 'b': m, 'rest': 3.4, 'snap': 6.0, 'from': fr, 'to': to}
            lo, hi = max(t0, pfrom if pfrom is not None else -1), min(t1, pto if pto is not None else 9e9)
            if hi <= lo:
                continue
            o['pfrom'], o['pto'] = lo, hi
            out.append(o)
    return out


def cushion(d, o, fr, to, color=GOLD):
    return {'type': 'separation', 'a': d, 'b': o, 'color': color, 'from': fr, 'to': to}


def contain_wedge(play, d, t, fr, to, color=GOLD, middle=True):
    """wedge from the on-ball defender toward the side he takes away (the middle by default) at play time t"""
    tr = play['tracks'][d]
    x = next((k for k in tr if k[0] >= t), tr[-1])
    sx = -x[1]
    toward = (0.0 if middle else (7.5 if sx > 0 else -7.5), x[2] - 2.4)
    return {'type': 'deny', 'player': d, 'toward': E(*toward), 'color': color, 'from': fr, 'to': to}


def lane_open(o, toward, fr, to, color=RED):
    return {'type': 'passLane', 'src': o, 'dst': E(*toward), 'color': color, 'w': 1.6, 'from': fr, 'to': to}
