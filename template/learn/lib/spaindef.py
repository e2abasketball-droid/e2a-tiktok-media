#!/usr/bin/env python3
"""E2A LEARN - SPAIN PICK AND ROLL KIT, offence + DEFENCE (reusable, 2026-12-10, pilot E2AL-044 Defending the Spain PnR).

The Spain geometry of E2AL-003 (same coordinates, so both lessons show the same action), extracted from the E2AL-003
episode into a library, plus the defensive coverages of E2AL-044. Built on learn/lib/mankit.py (timed tracks, screens
with recorded contact, guard log for switches), so validate_man.py and every Learn audit apply unchanged.

Coach frame: sx metres right of the basket line seen from half court, y metres from the baseline, rim (0, 1.575).
  O1 ball handler at the top, O5 ball screen on X1's right hip -> O1 comes off to the RIGHT;
  O2 starts on the weak-side (left) block, back-screens the roller's defender, pops to the left slot;
  O3 ball-side (right) corner, O4 weak-side (left) corner = X4 is the LOW MAN. Xn guards On.

Offence pieces (E2AL-003 timing): ballscreen, backscreen, roll_start, pop, corners, hedge_offence.
Defence pieces (E2AL-044): drop_deep (big's defender below the back screen), attach (X2 trails the back screener),
bs_switch (X2 takes the roller, X5 out to the pop), call() = a communication action ('call' type, shown as a voice
bubble by the overlays), lowman_tag (X4 leaves the corner as the roller turns), closeout(ctrl=True|False).

    from spaindef import new, ballscreen, backscreen, roll_start, pop, ...
    p = new('e2al44-drop', 'drop'); ballscreen(p); ...; reg(p, ALL)
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mankit import MPlay, r3  # noqa: E402
from playkit import SECURE_CATCH, PLAYS_DIR  # noqa: E402

START_OFF = {'O1': (0.0, 9.0), 'O2': (-1.6, 2.6), 'O3': (6.95, 1.3), 'O4': (-6.95, 1.3), 'O5': (2.0, 6.4)}
START_DEF = {'X1': (0.0, 8.15), 'X2': (-2.0, 3.6), 'X3': (5.5, 2.2), 'X4': (-4.6, 2.6), 'X5': (1.4, 5.6)}
ROLES_DEF = {'X1': 'Ball defender', 'X2': "Back screener's defender", 'X3': 'Ball-side corner', 'X4': 'Low man (weak-side corner)',
             'X5': "Big's defender"}


def T_(p, pid, T, pts):
    return p.timed(pid, [(r3(T + t), xy) for t, xy in pts])


def new(pid, title, start_off=None, start_def=None):
    p = MPlay(pid, title)
    p.shot_ready = True
    p.secure_catch = SECURE_CATCH
    p.start(dict(start_off or START_OFF), dict(start_def or START_DEF))
    for x, r in ROLES_DEF.items():
        p.role(x, r)
    return p


def reg(p, ALL, end=None, mirror=False, **meta):
    """finish + write; mirror=True negates every engine x (the same action run to the other side)"""
    p.finish(end=end)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    if not mirror:
        p.write()
        return p
    from playkit import ball_rules
    d = p.to_dict()
    for k, tr in d['tracks'].items():
        d['tracks'][k] = [[w[0], round(-w[1], 4) + 0.0, w[2]] for w in tr]
    for e in d['ball']:
        if 'hitLat' in e:
            e['hitLat'] = -e['hitLat']
        if 'hand' in e:
            e['hand'] = -e['hand']
    d['coords']['mirrored'] = True
    ball_rules(d, SECURE_CATCH)
    json.dump(d, open(os.path.join(PLAYS_DIR, p.pid + '.json'), 'w'), indent=1)
    return p


def call(p, x, t, dur=0.45, text=None):
    """a defender talks (communication): engine 'call' action; the text is kept in the marks for the edit"""
    p.act(x, {'type': 'call', 'from': r3(t), 'to': r3(t + dur)})
    if text:
        p.marks['call_' + x] = r3(t)


# ------------------------------------------------------------------------------------------------ offence (E2AL-003)
def ballscreen(p, T=0.0):
    """O5 walks up, is STATIONARY on X1's right hip from 0.94 to 1.40; O1 sells left, comes off tight"""
    T_(p, 'O5', T, [(0.30, (1.8, 6.8)), (0.60, (1.22, 7.55)), (0.78, (0.92, 7.92)), (0.94, (0.78, 8.06)), (1.40, (0.78, 8.06))])
    p.screen('O5', 'X1', T + 0.94, T + 1.40, contact=T + 1.22, kind='ball')
    T_(p, 'O1', T, [(0.35, (-0.28, 9.1)), (0.72, (-0.22, 9.12)), (1.02, (0.55, 9.2)), (1.30, (1.45, 8.98)), (1.62, (2.3, 8.3))])
    T_(p, 'X1', T, [(0.38, (-0.24, 8.22)), (0.80, (-0.1, 8.3)), (1.10, (0.32, 8.52)), (1.32, (0.52, 8.7)), (1.62, (1.25, 8.92))])
    p.mark('ballscreen', T + 0.94)
    p.mark('contact1', T + 1.22)
    p.mark('attack', T + 1.02)


def drop_x5(p, T=0.0):
    """E2AL-003 'soft' drop at the level of the free-throw line (the back screen will catch it)"""
    T_(p, 'X5', T, [(0.55, (1.48, 5.75)), (1.40, (1.66, 6.08)), (1.62, (1.5, 5.95)), (1.85, (1.35, 5.88))])


def backscreen(p, T=0.0, hold_to=2.05, hit=True, x2=True):
    """O2 from the weak-side block up the lane, decelerates and is stationary behind X5 (blind side) from 1.55"""
    T_(p, 'O2', T, [(0.20, (-1.58, 2.66)), (0.62, (-0.9, 3.5)), (1.05, (0.3, 4.62)), (1.40, (0.88, 5.2)), (1.55, (0.98, 5.3)),
                    (hold_to, (0.98, 5.3))])
    p.screen('O2', 'X5', T + 1.55, T + hold_to, contact=(T + 1.82) if hit else None, kind='back', hit=hit)
    if x2:
        T_(p, 'X2', T, [(0.30, (-1.95, 3.66)), (0.75, (-1.35, 3.95)), (1.15, (-0.55, 4.3)), (1.5, (0.2, 4.65)), (1.75, (0.4, 4.75))])
    p.mark('backscreen', T + 1.55)
    p.mark('lift', T + 0.2)
    if hit:
        p.mark('contact2', T + 1.82)


def roll_start(p, T=0.0):
    T_(p, 'O5', T, [(1.58, (0.62, 7.86)), (1.80, (0.25, 7.4)), (2.10, (-0.3, 6.62))])
    p.roll('O5', T + 1.42, T + 2.6)
    p.mark('roll', T + 1.40)


def pop(p, T=0.0, t0=2.05):
    """O2 relocates to the left slot behind the arc (set, turned to the rim, before the catch)"""
    d = t0 - 2.05
    T_(p, 'O2', T, [(2.35 + d, (0.9, 5.8)), (2.65 + d, (0.3, 6.7)), (2.95 + d, (-0.5, 7.6)), (3.2 + d, (-1.1, 8.1)), (3.4 + d, (-1.4, 8.33)),
                    (3.6 + d, (-1.5, 8.38))])
    p.mark('pop', T + t0)


def x2_home(p, T=0.0, t0=2.45):
    d = t0 - 2.45
    T_(p, 'X2', T, [(t0, (0.4, 4.75)), (2.8 + d, (0.35, 5.35)), (3.1 + d, (0.05, 6.2)), (3.4 + d, (-0.6, 7.1)), (3.75 + d, (-1.1, 7.6))])


def corners(p, T=0.0, t=3.1):
    T_(p, 'X3', T, [(t, (5.1, 2.4))])
    T_(p, 'X4', T, [(t, (-4.3, 2.7))])


def hedge_offence(p, T=0.0, back=True, roll='short'):
    """E2AL-003 hedge: X5 jumps high above the screen (blitz action), O1 is pushed back and wide, X1 recovers over;
    with back=True O2 back-screens X5's recovery (right of the lane), else O2 lifts and pops without contact"""
    T_(p, 'O5', T, [(0.30, (1.8, 6.8)), (0.60, (1.22, 7.55)), (0.78, (0.92, 7.92)), (0.94, (0.78, 8.06)), (1.40, (0.78, 8.06))])
    p.screen('O5', 'X1', T + 0.94, T + 1.40, contact=T + 1.22, kind='ball')
    T_(p, 'O1', T, [(0.35, (-0.28, 9.1)), (0.72, (-0.22, 9.12)), (1.02, (0.55, 9.3)), (1.3, (1.2, 9.6)), (1.6, (1.95, 9.95)), (1.9, (2.75, 10.0)),
                    (2.25, (3.05, 9.85))])
    T_(p, 'X1', T, [(0.38, (-0.24, 8.22)), (0.80, (-0.1, 8.3)), (1.10, (0.32, 8.52)), (1.32, (0.48, 8.7)), (1.6, (0.95, 9.4)), (1.95, (1.85, 10.15)),
                    (2.3, (2.4, 10.45)), (2.6, (2.3, 10.25))])
    T_(p, 'X5', T, [(0.5, (1.6, 6.4)), (0.9, (1.75, 7.45)), (1.25, (1.95, 8.45)), (1.55, (2.1, 8.9)), (1.8, (2.12, 8.98))])
    p.act('X5', {'type': 'blitz', 'face': 'O1', 'from': T + 1.15, 'to': T + 1.75})
    if roll == 'short':   # V2 of E2AL-003: the short roll stays on the RIGHT half, away from the weak-side help
        T_(p, 'O5', T, [(1.7, (0.55, 7.62)), (2.0, (0.3, 6.9)), (2.3, (0.45, 6.25)), (2.6, (0.7, 5.85)), (2.85, (0.76, 5.75))])
    else:                 # full roll to the rim (nobody tags him)
        T_(p, 'O5', T, [(1.7, (0.55, 7.62)), (2.0, (0.45, 6.9)), (2.3, (0.6, 6.1)), (2.6, (0.6, 5.3)), (2.9, (0.56, 4.55)), (3.2, (0.52, 3.85)), (3.5, (0.5, 3.2))])
    p.roll('O5', T + 1.42, T + 2.4)
    p.mark('hedge', T + 1.15)
    p.mark('trap', T + 1.55)
    p.mark('shortroll', T + 1.6)
    if back:
        T_(p, 'X5', T, [(2.1, (1.95, 8.55)), (2.4, (1.85, 7.65)), (2.6, (1.95, 7.4)), (2.85, (2.45, 7.2)), (3.1, (2.6, 6.6)), (3.4, (2.45, 6.1)),
                        (3.7, (2.25, 5.8)), (4.0, (2.0, 5.5))])
        T_(p, 'O2', T, [(0.5, (-1.2, 3.4)), (1.0, (0.0, 4.6)), (1.45, (1.2, 5.8)), (1.8, (1.72, 6.38)), (2.1, (1.9, 6.6)), (2.85, (1.9, 6.6))])
        p.screen('O2', 'X5', T + 2.1, T + 2.8, contact=T + 2.5, kind='back')
