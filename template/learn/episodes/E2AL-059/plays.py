#!/usr/bin/env python3
"""E2A LEARN 059 - THE 1-2-1-1 PRESS INTO HALF-COURT DEFENSE: every new play of the lesson (game speed; the edit remaps
time). Built with learn/lib/recover.py (on transition.py + the E2AL-005 press rules): press phase authored with the
diamond states, then from the recovery trigger the defence is computed (reaction lag, 6.0 m/s, 7 m/s2). Both teams share
the same speed ceilings: the defence recovers by position, reaction and angles, never by running faster.

Reused from E2AL-038 (V2 versions: rim runs out of the lane; edit only): e2al38-c9-drag (early ball screen), e2al38-p3 (trailer, drive and kick),
e2al38-m-trailer (mistake: trailer ignored).

  python3 learn/episodes/E2AL-059/plays.py [ids...]   -> template/tactical/plays/e2al59-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from recover import setup_rec as _setup_rec  # noqa: E402


def setup_rec(*a, **k):
    """V2 (13 Dec, SYS-2): keep_catch opt-in (as E2AL-038 V2): a capped pass is released later, the catch time is kept"""
    p = _setup_rec(*a, **k)
    p.keep_catch = True
    return p

ALL = {}
ONLY = sys.argv[1:]
RIM = (0.0, 1.575)


def reg(p, end=None, **meta):
    p.finish(end=end)
    p.defend()
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def shadow(p, x, ball, t0, t1, front=1.6, kind='shuffle', step=0.3, lat=0.0):
    """authored press-phase containment: x stays `front` m in front of the ball handler (towards the rim) from t0 to t1"""
    pts, t = [], t0 + step
    while t < t1 + 1e-6:
        b = p.pos(ball, t)
        L = math.hypot(RIM[0] - b[0], RIM[1] - b[1]) or 1
        pts.append((r3(b[0] + (RIM[0] - b[0]) / L * front + lat), r3(b[1] + (RIM[1] - b[1]) / L * front)))
        t += step
    return p.move(x, t0, pts, kind, dur=t1 - t0, tag='contain')


def face(p, pid, who, t0, t1):
    p.act(pid, {'type': 'face', 'face': who, 'from': r3(t0), 'to': r3(t1)})


# ======================================================================================= planned recovery into the 2-3
def planned_zone():
    """first trap, pass back to the inbounder, D3 contains him up the left-middle, the diamond retreats in front; the ball
    reaches half court (the PLANNED spot): fill the 2-3 from the basket out (D5 middle, next back D4 ball-side low, last
    back D2 weak low, D3 on the ball top-left, D1 top-right); two zone shifts"""
    p = setup_rec('e2al59-zone', 'E2AL-059 planned recovery: diamond press into the 2-3 zone')
    c = p.first_trap(hold=1.3)
    t = r3(c + 1.15)
    cb = p.lob('O1', 'O4', t, arc=3.6, over_trap=['X1', 'X2'], mark='back')
    p.press(t, 'BACK', 1, kinds={'X1': 'run'}, only=['X1', 'X2', 'X4', 'X5'])
    e = p.drive('O4', cb + 0.35, [(-0.6, 24.2), (-2.2, 19.0), (-2.5, 14.4)], vmax=4.3, mark='push')
    shadow(p, 'X3', 'O4', t + 0.3, e, front=1.7)
    # the rest of the diamond retreats in front of the ball (press lines move with the ball)
    p.move('X4', cb + 0.45, [(-0.6, 16.0), (-1.4, 9.4)], 'run', dur=e - cb - 0.45)
    p.move('X1', cb + 0.55, [(-0.2, 21.0), (1.0, 12.8)], 'run', dur=e - cb - 0.55)
    p.move('X2', cb + 0.5, [(3.4, 20.0), (3.6, 11.6)], 'run', dur=e - cb - 0.5)
    p.move('X5', cb + 0.6, [(0.2, 7.0)], 'jog', dur=e - cb - 0.6)
    p.move('O2', cb + 0.2, [(-3.8, 18.0), (-5.0, 9.0), (-5.05, 7.0)], 'run', vmax=4.6)
    p.move('O3', cb + 0.3, [(5.4, 14.0), (5.05, 7.0)], 'run', vmax=4.6)
    p.move('O5', cb + 0.4, [(2.2, 6.0), (2.75, 2.4)], 'run', vmax=3.6)
    p.move('O1', cb + 0.6, [(4.4, 20.0), (2.4, 12.0), (2.3, 8.8)], 'run', vmax=5.0)
    p.trigger(e - 0.05, 'spot', planned=True, by='O4')
    p.call(e + 0.1, 'X5', '"ZONE!"')
    p.recognize(e - 0.05, {'X3': 0.2, 'X5': 0.2, 'X4': 0.25, 'X1': 0.3, 'X2': 0.3})
    A = {'TL': 'X3', 'TR': 'X1', 'LL': 'X4', 'LR': 'X2', 'M': 'X5'}
    e2 = p.drive('O4', e + 0.02, [(-2.3, 10.4), (-2.2, 8.9)], vmax=3.2, mark='slow')
    p.zone23(e + 0.15, 'L_SLOT', A, mark='fill')
    p.mark('set', e2 + 0.6)
    c2 = p.pass_('O4', 'O2', e2 + 0.9, mark='p_wing')
    p.zone23(e2 + 0.9, 'L_WING', A)
    p.move('O4', c2 + 0.3, [(-0.6, 9.0)], 'jog')
    c3 = p.pass_('O2', 'O4', c2 + 1.6, mark='p_back')
    p.zone23(c2 + 1.6, 'TOP', A)
    return reg(p, end=c3 + 1.4)


# ======================================================================================= the press broken through the middle
MID_O2 = (-0.9, 20.7)


def _mid_start(p, d4=True, o5=(2.6, 12.4)):
    """first trap; O1 lobs out of it over D3 to O2 flashing middle (the dangerous pass). D4 reads the release and steps
    across to get in front of the receiver (MIDDLE rule, authored press move). Returns (release, catch)."""
    c = p.first_trap(o2=MID_O2, o5=o5, hold=1.2)
    t = r3(c + 1.0)
    cm = p.lob('O1', 'O2', t, arc=3.2, over_trap=['X1', 'X2', 'X3'], mark='middle')
    if d4:
        p.move('X4', t + 0.15, [(1.2, 19.4), (-0.4, 17.9)], 'run', vmax=5.0, tag='press:MIDDLE stop the ball')
    p.trigger(t, 'penetration', by='O1')      # the pass goes past the trap (defenders read the release)
    return t, cm


def mid(pid='e2al59-mid', mode='good'):
    """good: D5 basket, D4 stops the ball, D3 / D1 / D2 sprint back in straight lanes, then match up (D4-O2, D5-O5, D3-O3,
    D1-O1, D2-O4 cross-match); O2 swings to O3 at the wing, D3 closes out under control.
    bad:   D1/D2/D3 chase the ball from behind, D5 steps up to the ball too -> nobody home, bounce pass, layup.
    slow:  same offence, everybody reacts a second late (no authored D4 read) -> 2 v 1 at the rim, layup.
    trap2: D4 + D3 throw a second trap at half court with nobody behind it -> pass over it, 2 v 1, layup."""
    titles = {'good': 'E2AL-059 press broken in the middle: basket, ball, sprint, match up',
              'bad': 'E2AL-059 MISTAKE: chasing the ball after the press is broken',
              'slow': 'E2AL-059 MISTAKE: recovering too slowly',
              'trap2': 'E2AL-059 MISTAKE: a second trap without support'}
    p = setup_rec(pid, titles[mode])
    t, cm = _mid_start(p, d4=(mode != 'slow'))
    p.move('O3', t + 0.1, [(5.4, 13.0), (5.05, 7.0)], 'run', vmax=5.6, tag='right lane')
    p.move('O1', t + 0.6, [(4.6, 21.0), (3.4, 13.4)], 'run', vmax=5.0, tag='trails')
    p.move('O4', t + 0.5, [(0.6, 23.0), (-1.6, 15.0) if mode != 'trap2' else (2.2, 18.6)], 'run', vmax=4.6, tag='trailer')
    if mode == 'good':
        p.recognize(cm, {'X4': 0.15, 'X5': 0.2, 'X3': 0.25, 'X1': 0.35, 'X2': 0.35})
        p.stop('X4', cm + 0.15, 'O2', front=1.8)
        p.rim('X5', cm + 0.2, d=2.4)
        p.sprint('X3', cm + 0.25, (1.8, 6.4))
        p.sprint('X1', cm + 0.35, (0.4, 8.8))
        p.sprint('X2', cm + 0.35, (-1.6, 9.6))
        p.call(cm + 0.4, 'X5', '"BASKET!"')
        p.call(cm + 0.6, 'X4', '"BALL!"')
        e = p.drive('O2', cm + 0.3, [(-0.8, 16.2), (-0.4, 12.6)], vmax=5.0, mark='push')
        e = p.drive('O2', e + 0.02, [(0.0, 10.8), (0.3, 9.9)], vmax=2.6, mark='slow')
        p.mark('stopped', e)
        p.move('O5', t + 0.3, [(1.6, 6.0), (2.75, 2.3)], 'run', vmax=5.0, tag='rim run')
        p.guard('X5', 'O5', cm + 3.0)
        p.guard('X3', 'O3', cm + 2.6)
        p.guard('X1', 'O1', cm + 3.2)
        p.guard('X2', 'O4', cm + 3.0)
        p.guard('X4', 'O2', e - 0.2)
        c2 = p.pass_('O2', 'O3', e + 0.45, mark='swing')
        p.move('O2', c2 + 0.3, [(-1.6, 9.2)], 'jog')
        p.mark('organized', c2 + 0.6)
        return reg(p, end=c2 + 1.8)
    p.move('O5', t + 0.3, [(1.8, 7.0), (2.75, 2.4) if mode != 'trap2' else (-2.75, 3.2)], 'run', vmax=4.6, tag='rim run')   # V2 C-059-1: ends outside the lane (dunker spot)
    if mode == 'bad':
        p.recognize(cm, {'X4': 0.15, 'X5': 0.3, 'X3': 0.3, 'X1': 0.35, 'X2': 0.35})
        p.stop('X4', cm + 0.15, 'O2', front=1.6)
        p.sprint('X3', cm + 0.3, (-0.2, 15.6))
        p.sprint('X1', cm + 0.35, (1.2, 15.0))
        p.sprint('X2', cm + 0.35, (2.6, 14.0))
        p.trap2('X5', 'O2', cm + 0.6, side=1.0, front=True)
        e = p.drive('O2', cm + 0.3, [(-0.8, 15.6), (-0.6, 10.8)], vmax=4.8, mark='push')
        p.flags['mistake'] = 'two on the ball'
        p.flags['teach'] = 'keeps chasing a broken press: nobody home'
    elif mode == 'slow':
        p.recognize(cm, {'X4': 1.0, 'X5': 0.3, 'X3': 1.1, 'X1': 1.2, 'X2': 1.2})
        p.rim('X5', cm + 0.3, d=3.4)
        p.sprint('X4', cm + 1.0, (2.2, 9.6))
        p.sprint('X3', cm + 1.1, (1.6, 6.4))
        p.sprint('X1', cm + 1.2, (0.8, 9.0))
        p.sprint('X2', cm + 1.2, (-1.6, 9.6))
        e = p.drive('O2', cm + 0.3, [(-0.8, 15.6), (-0.6, 9.4)], vmax=5.2, mark='push')
        p.stop('X5', e - 0.9, 'O2', front=1.3, up=2)
        p.flags['mistake'] = 'recovering too slowly'
    else:   # trap2
        p.recognize(cm, {'X4': 0.15, 'X5': 0.3, 'X3': 0.25, 'X1': 0.35, 'X2': 0.35})
        p.stop('X4', cm + 0.15, 'O2', front=1.2)
        p.trap2('X3', 'O2', cm + 0.25, side=1.0)
        p.sprint('X1', cm + 0.35, (1.4, 12.0))
        p.sprint('X2', cm + 0.35, (3.0, 11.0))
        p.rim('X5', cm + 0.3, d=3.6)
        e = p.drive('O2', cm + 0.3, [(-0.8, 17.4)], vmax=3.0, mark='push')
        p.trap(e - 0.2, 'O2', 'X4', 'X3', until=e + 0.6, settle=0.5)
        p.flags['mistake'] = 'second trap without support'
        cl = p.lob('O2', 'O3', e + 0.25, arc=3.4, over_trap=['X4', 'X3'], mark='over')
        p.stop('X5', cl - 0.3, 'O3', front=1.4, up=3)
        e2 = p.drive('O3', cl + 0.2, [(4.0, 5.0)], vmax=4.4, mark='attack')
        c3 = p.pass_('O3', 'O5', e2 + 0.05, style='chest', lead=True, mark='kick')
        p.layup('O5', c3, v_gather=3.0)   # V2: O5 now starts the finish from the short corner (smooth gather)
        p.claim_n(cl + 0.2, '2 v 1', 2, 1)
        return reg(p)
    c3 = p.pass_('O2', 'O5', e + 0.05, style='bounce', lead=True, mark='kick')
    p.layup('O5', c3)
    return reg(p)


# ======================================================================================= recovery into man-to-man
def man(pid='e2al59-man', own=False):
    """inside out after the middle break: D5 basket (O5), D4 the ball (O2), D3 the nearest open man (O3), D1 O1, D2 the
    trailer O4 = cross-match (D2-O4, D4-O2). The ball stops at the wing: both call the switch and trade back.
    own=True: MISTAKE - D2 runs across the floor to find his own man (O2, already guarded): the trailer O4 is open."""
    p = setup_rec(pid, 'E2AL-059 recovery into man-to-man: inside out, cross-match, switch back' if not own else
                  'E2AL-059 MISTAKE: searching for your own man too early')
    t, cm = _mid_start(p)
    p.move('O3', t + 0.1, [(5.4, 13.0), (5.05, 7.0)], 'run', vmax=5.6, tag='right lane')
    p.move('O1', t + 0.6, [(4.6, 21.0), (3.0, 12.0), (2.6, 9.6)], 'run', vmax=5.0, tag='trails')
    p.move('O5', t + 0.3, [(1.6, 6.0), (2.75, 2.3)], 'run', vmax=5.0, tag='rim run')
    p.recognize(cm, {'X4': 0.15, 'X5': 0.2, 'X3': 0.25, 'X1': 0.35, 'X2': 0.35})
    p.stop('X4', cm + 0.15, 'O2', front=1.8)
    p.rim('X5', cm + 0.2, d=2.4)
    p.sprint('X3', cm + 0.25, (2.6, 6.8))
    p.sprint('X1', cm + 0.35, (2.0, 10.0))
    p.call(cm + 0.5, 'X5', '"I HAVE 5!"')
    e = p.drive('O2', cm + 0.3, [(-0.8, 16.2), (-0.6, 12.6)], vmax=5.0, mark='push')
    e = p.drive('O2', e + 0.02, [(-0.6, 10.8), (-0.6, 9.9)], vmax=2.6, mark='slow')
    p.mark('stopped', e)
    p.guard('X5', 'O5', cm + 3.0)
    p.guard('X3', 'O3', cm + 2.4)
    p.guard('X1', 'O1', cm + 2.8)
    p.guard('X4', 'O2', e - 0.2)
    if own:
        p.move('O4', t + 0.5, [(0.6, 22.0), (-3.4, 13.0), (-4.6, 9.4)], 'run', vmax=4.8, tag='trailer')
        p.sprint('X2', cm + 0.35, (-2.0, 12.0))
        p.guard('X2', 'O2', cm + 1.8)                 # runs to his own man (already guarded by D4)
        p.flags['mistake'] = 'searching for the original man'
        c2 = p.pass_('O2', 'O4', e + 0.4, mark='swing')
        p.shot('O4', c2 + 0.8, make=True, three=True)
        return reg(p)
    p.move('O4', t + 0.5, [(0.6, 22.0), (-1.2, 14.0), (-1.8, 10.8)], 'run', vmax=4.8, tag='trailer')
    p.sprint('X2', cm + 0.35, (-0.6, 13.4))
    p.guard('X2', 'O4', cm + 2.2)
    p.mark('cross', cm + 2.4)
    p.call(cm + 2.4, 'X2', '"I HAVE 4!"')
    c2 = p.pass_('O2', 'O3', e + 0.45, mark='wing')
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.1), 'to': r3(c2 + 2.4)})
    p.move('O2', c2 + 0.25, [(-2.0, 8.8)], 'jog')
    p.mark('switch', c2 + 0.7)
    p.call(c2 + 0.6, 'X4', '"SWITCH!"')
    p.switch('X4', 'O4', c2 + 0.8)
    p.switch('X2', 'O2', c2 + 0.8)
    p.mark('home', c2 + 2.2)
    return reg(p, end=c2 + 2.8)


# ======================================================================================= long pass beyond the press
def long_pass(pid='e2al59-long', bad=False):
    """trigger 'beyond': the long pass over the press. good: D5 stops the ball in front of the basket (no fly-by) and
    delays; D4 sprints to the rim behind him, the others to the paint, then match up. bad: D5 played too high, he chases
    from behind, nobody at the basket, layup."""
    p = setup_rec(pid, 'E2AL-059 long pass beyond the press: stop the ball, protect the rim' if not bad else
                  'E2AL-059 MISTAKE: nobody protects the basket', deff={'X5': (0.4, 15.2)} if bad else {'X5': (0.9, 7.4)})
    c = p.first_trap(o5=None, hold=1.4)
    t = r3(c + 1.1)
    if bad:
        p.move('O5', t - 0.9, [(0.8, 10.6), (2.5, 9.1)], 'run', vmax=4.6, tag='long run')   # V2 C-059-1/2: catches above the lane (tense 16 m pass), then attacks
    else:
        p.move('O5', t - 1.0, [(0.8, 10.6), (2.6, 10.2)], 'run', vmax=4.0, tag='long run')   # V2 C-059-2: catch a little higher (tense pass <= 14 m/s)
    cl = p.lob('O1', 'O5', t, arc=4.0, over_trap=['X1', 'X2'], lead=True, mark='long')
    p.trigger(t + 0.1, 'beyond', by='O1')
    p.move('O3', t + 0.2, [(5.8, 15.0), (6.2, 10.4)], 'run', vmax=5.6)
    p.move('O2', t + 0.3, [(-1.4, 16.0), (-4.6, 8.0)], 'run', vmax=5.6)
    p.move('O4', t + 0.6, [(0.2, 20.0)], 'run', vmax=4.0)
    p.move('O1', t + 0.8, [(4.4, 20.0)], 'jog')
    if bad:
        p.recognize(t + 0.1, {'X5': 0.3, 'X4': 0.3, 'X3': 0.35, 'X1': 0.4, 'X2': 0.4})
        p.sprint('X5', t + 0.4, (1.6, 9.0))
        for x, at in (('X4', (2.4, 9.0)), ('X3', (0.0, 10.0)), ('X1', (3.4, 13.0)), ('X2', (4.6, 13.0))):
            p.sprint(x, t + 0.4, at)
        p.flags['mistake'] = 'nobody at the rim'
        mk = p.layup('O5', cl)
        return reg(p, end=mk + 1.0)
    p.recognize(t + 0.1, {'X5': 0.2, 'X4': 0.25, 'X3': 0.3, 'X1': 0.35, 'X2': 0.35})
    p.stop('X5', t + 0.3, 'O5', front=2.6, up=0.4)
    p.rim('X4', t + 0.35, d=1.8)
    p.sprint('X3', t + 0.3, (3.6, 8.0))
    p.sprint('X1', t + 0.35, (-2.4, 8.0))
    p.sprint('X2', t + 0.35, (0.6, 11.0))
    p.call(t + 0.5, 'X5', '"BALL!"')
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(cl + 0.1), 'to': r3(cl + 1.6)})
    c2 = p.pass_('O5', 'O3', cl + 1.7, mark='out')
    p.guard('X3', 'O3', c2 - 0.3)
    p.guard('X5', 'O5', c2 + 0.2)
    p.guard('X1', 'O2', cl + 2.0)
    p.guard('X4', 'O5', c2 + 1.2)
    p.guard('X5', 'O4', c2 + 1.2)
    p.guard('X2', 'O1', c2 + 0.5)
    return reg(p, end=c2 + 1.6)


# ======================================================================================= numbers: 2 v 1 and 3 v 2
def two_on_one(pid='e2al59-2v1'):
    """emergency: D4 gambles on the pass up the line, the middle pass beats him; O2 pushes with O3 in the right lane:
    2 v 1 on D5. D5 starts in the paint, fakes at the ball and drops; O2 passes; D5 contests the finish without fouling;
    the trailer D3 arrives"""
    p = setup_rec(pid, 'E2AL-059 two on one after the press: fake, drop, contest')
    c = p.first_trap(o2=MID_O2, o5=(-3.4, 22.0), hold=1.2)
    t = r3(c + 1.0)
    p.move('X4', t - 0.3, [(5.0, 21.6)], 'shuffle', tag='gambles up the line')
    cm = p.lob('O1', 'O2', t, arc=3.2, over_trap=['X1', 'X2', 'X3'], mark='middle')
    p.trigger(t, 'penetration', by='O1')
    p.move('O3', t + 0.9, [(5.4, 13.0), (4.9, 7.0), (3.4, 3.8), (1.6, 2.2)], 'run', vmax=5.0, tag='right lane')
    p.recognize(cm, {'X5': 0.2, 'X3': 0.25, 'X4': 0.6, 'X1': 0.4, 'X2': 0.4})
    p.sprint('X5', cm + 0.2, (0.3, 5.4), vmax=4.4)
    for x, at in (('X3', (-0.6, 5.0)), ('X4', (2.4, 7.0)), ('X1', (0.8, 10.0)), ('X2', (3.2, 11.0))):
        p.sprint(x, p.at(x), at)
    p.move('O5', t + 0.4, [(-3.8, 14.0)], 'run', vmax=4.6)
    p.move('O4', t + 0.6, [(0.4, 21.0)], 'run', vmax=4.0)
    p.move('O1', t + 0.8, [(4.4, 20.0)], 'jog')
    e = p.drive('O2', cm + 0.3, [(-0.4, 14.0), (0.3, 8.0)], vmax=5.2, mark='push')
    p.mark('fake', e - 0.7)
    p.mode('X5', 'spot', e - 0.7, at=(-0.1, 6.3), vmax=4.0, tau=0.18)
    p.mode('X5', 'spot', e - 0.25, at=(-0.3, 3.3), vmax=4.6, tau=0.25)
    c2 = p.pass_('O2', 'O3', e + 0.15, mark='pass')
    p.mode('X5', 'onball', c2 + 0.05, man='O3', front=0.95, trail=False, shade=0.0)
    p.layup('O3', c2)
    p.ball[-1]['contested'] = True
    p.claim_n(cm + 0.4, '2 v 1', 2, 1)
    return reg(p)


def three_on_two(pid='e2al59-3v2'):
    """emergency: the middle pass beats D4 too: O2 pushes with O3 and O5 in the lanes, 3 v 2. Tandem: D4 top (stops the
    ball at the free-throw line), D5 bottom (the rim); on the wing pass the bottom takes the ball and the top drops; the
    trailers D3 / D1 / D2 arrive, the ball goes back out: no easy basket"""
    p = setup_rec(pid, 'E2AL-059 three on two after the press: tandem until the trailers arrive')
    c = p.first_trap(o2=MID_O2, o5=(-2.4, 13.4), hold=1.2)
    t = r3(c + 1.0)
    cm = p.lob('O1', 'O2', t, arc=3.2, over_trap=['X1', 'X2', 'X3'], mark='middle')
    p.move('X4', t + 0.15, [(1.6, 16.0), (0.6, 11.4)], 'run', vmax=5.4, tag='press:MIDDLE sprint back')
    p.move('X5', t + 0.2, [(0.6, 6.0)], 'run', vmax=4.4, tag='basket')
    p.trigger(t, 'penetration', by='O1')
    p.move('O3', t + 0.1, [(5.4, 13.0), (5.05, 6.8)], 'run', vmax=5.6, tag='right lane')
    p.move('O5', t + 0.2, [(-4.8, 10.0), (-4.9, 6.8)], 'run', vmax=5.2, tag='left lane')
    p.recognize(cm, {'X4': 0.15, 'X5': 0.2, 'X3': 0.6, 'X1': 0.7, 'X2': 0.3})   # V3: the beaten trappers turn late
    p.top('X4', cm + 0.15, 'O2', front=1.6, ymin=5.9)
    p.rim('X5', cm + 0.2, d=2.0)
    # V3 (owner 20 Dec, 2:51): the beaten trappers are TRAILERS: they run back behind the ball line, so at the wing pass
    # the bottom defender (D5) is really the nearest defender to the receiver (V2 had D3 sprint to (2.6, 4.6), next to O3)
    p.sprint('X3', cm + 0.6, (1.2, 10.6), vmax=4.2)
    p.sprint('X1', cm + 0.7, (-2.6, 11.8), vmax=4.2)
    p.sprint('X2', cm + 0.3, (0.2, 12.8), vmax=3.8)
    e = p.drive('O2', cm + 0.3, [(-0.6, 14.0), (0.2, 8.6)], vmax=5.2, mark='push')
    c2 = p.pass_('O2', 'O3', e + 0.1, mark='wing')
    p.sprint('X3', c2 + 0.15, (3.4, 7.6))
    p.sprint('X1', c2 + 0.2, (-2.8, 8.0))
    p.sprint('X2', c2 + 0.1, (0.9, 9.8))
    p.stop('X5', e + 0.2, 'O3', front=1.1)
    p.rim('X4', e + 0.25, d=2.2)
    p.call(e + 0.3, 'X5', '"BALL!"')
    p.call(e + 0.45, 'X4', '"BASKET!"')
    p.mark('trailers', c2 + 1.2)
    p.guard('X3', 'O3', c2 + 1.15)
    p.guard('X1', 'O5', c2 + 1.25)
    p.guard('X2', 'O2', c2 + 1.0)
    p.move('O1', t + 0.6, [(4.4, 20.0), (3.0, 14.0)], 'run', vmax=4.6)
    p.move('O4', t + 0.6, [(0.4, 22.0), (-0.6, 15.0)], 'run', vmax=4.4)
    c3 = p.pass_('O3', 'O2', c2 + 1.7, mark='back')
    p.guard('X5', 'O5', c3 + 0.3)
    p.guard('X1', 'O4', c3 + 0.4)
    p.guard('X4', 'O1', c3 + 0.6)
    p.claim_n(cm + 0.5, '3 v 2', 3, 2)
    return reg(p, end=c3 + 1.6)


# ======================================================================================= early offense against the recovered zone
ZA = {'TL': 'X3', 'TR': 'X1', 'LL': 'X4', 'LR': 'X2', 'M': 'X5'}
ZOFF = {'O1': (0.0, 9.2), 'O2': (-5.0, 7.2), 'O3': (5.05, 7.4), 'O4': (-6.2, 1.4), 'O5': (-0.6, 6.1)}   # V2 C-059-1 / SYS-1: high post outside the restricted area (y >= 5.95)


def _zone_start(pid, title, off=None):
    from playkit import zone_spots
    zs = zone_spots('TOP')
    from recover import ZROLE
    deff = {x: zs[ZROLE[r]] for r, x in ZA.items()}
    o = dict(ZOFF)
    o.update(off or {})
    p = setup_rec(pid, title, off=o, deff=deff, ball='O1')
    p.trigger(0.0, 'spot', planned=True)
    p.flags['halfcourt'] = True
    p.recognize(0.0, {x: 0.2 for x in ['X1', 'X2', 'X3', 'X4', 'X5']})
    p.zone23(0.2, 'TOP', ZA)
    return p


def zone_cut():
    """baseline cut behind the zone: ball to the right wing; O4 cuts from the left corner along the baseline; the weak-side
    low defender D4 bumps him, D5 picks him up in the middle and passes him on to D2 (ball-side low)"""
    p = _zone_start('e2al59-cut', 'E2AL-059 early offense: baseline cut behind the zone (bump and pass on)')
    c = p.pass_('O1', 'O3', 0.9, mark='wing')
    p.zone23(0.9, 'R_WING', ZA)
    p.move('O4', 1.3, [(-3.6, 0.9), (0.0, 0.8), (3.8, 1.0)], 'cut', tag='baseline cut')
    p.mark('cut', 1.3)
    p.mode('X4', 'spot', 1.6, at=(-1.5, 1.4), vmax=4.0, tau=0.25)
    p.mark('bump', 2.1)
    p.mode('X5', 'spot', 2.3, at=(1.4, 1.5), vmax=4.0, tau=0.25)
    p.mark('pass_on', 3.0)
    p.zone23(3.3, 'R_WING', ZA, over={'X2': (4.0, 1.9), 'X5': (2.0, 2.4)})
    p.call(2.0, 'X4', '"CUTTER!"')
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.1), 'to': r3(c + 2.6)})
    c2 = p.pass_('O3', 'O1', c + 2.9, mark='back')
    p.zone23(c + 2.9, 'TOP', ZA)
    return reg(p, end=c2 + 1.2)


def zone_seal():
    """interior seal: ball at the right wing, O5 seals on the ball-side block; D5 gets in front (3/4 front, ball side),
    the weak-side low defender D4 drops behind him (help on the lob): no entry, the ball goes back out"""
    p = _zone_start('e2al59-seal', 'E2AL-059 early offense: interior seal (front, weak-side help)')
    c = p.pass_('O1', 'O3', 0.9, mark='wing')
    p.zone23(0.9, 'R_WING', ZA, over={'X5': (2.9, 2.9), 'X4': (1.0, 1.8)})
    p.move('O5', 1.0, [(2.5, 4.4), (2.8, 2.5)], 'cut', vmax=3.2, tag='seal')   # V2: seals just outside the lane
    p.mark('seal', 1.9)
    p.call(1.6, 'X4', '"HELP BEHIND!"')
    p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.1), 'to': r3(c + 2.4)})
    c2 = p.pass_('O3', 'O1', c + 2.6, mark='back')
    p.zone23(c + 2.6, 'TOP', ZA)
    p.move('O5', c2, [(1.2, 6.2)], 'jog')
    return reg(p, end=c2 + 1.2)


# ======================================================================================= communication
def talk(pid='e2al59-talk', bad=False):
    """recovering on the right side: O1 drives the right lane, O3 runs to the right corner. bad (silent): D2 also steps to
    the driver, two defenders on one threat, the kick-out finds the corner three. good: D4 "I have ball", D2 "I have
    corner": one defender, one threat; no shot, the ball goes back out"""
    p = setup_rec(pid, 'E2AL-059 communication: one defender, one threat' if not bad else
                  'E2AL-059 MISTAKE: silent recovery, two on the driver, open corner',
                  off={'O1': (3.0, 17.0), 'O3': (5.6, 15.4), 'O2': (-4.6, 15.0), 'O5': (-0.6, 13.6), 'O4': (0.6, 20.4)},
                  deff={'X4': (2.6, 13.6), 'X2': (4.6, 12.2), 'X3': (-4.0, 11.4), 'X5': (-0.2, 8.4), 'X1': (0.6, 16.6)}, ball='O1')
    p.trigger(0.0, 'penetration')
    p.flags['halfcourt'] = True
    p.recognize(0.0, {'X4': 0.2, 'X2': 0.2, 'X3': 0.25, 'X5': 0.25, 'X1': 0.3})
    p.stop('X4', 0.2, 'O1', front=1.6)
    p.guard('X3', 'O2', 0.25)
    p.guard('X5', 'O5', 0.25)
    p.guard('X1', 'O4', 0.3)
    p.move('O3', 0.1, [(6.3, 8.0), (6.6, 1.4)], 'run', vmax=5.4, tag='corner')
    p.move('O2', 0.2, [(-5.0, 8.0)], 'run', vmax=4.6)
    p.move('O5', 0.3, [(-2.8, 4.6)], 'run', vmax=4.0)   # V2: outside the lane
    p.move('O4', 0.4, [(0.2, 10.4)], 'run', vmax=4.2)
    e = p.drive('O1', 0.3, [(3.4, 11.0), (3.4, 6.4)], vmax=4.6, mark='drive')
    if bad:
        p.trap2('X2', 'O1', 0.2, side=1.0, front=True)
        p.flags['mistake'] = 'two defenders, one threat'
        c = p.pass_('O1', 'O3', e + 0.05, mark='kick')
        p.shot('O3', c + 0.5, make=True, three=True)
        return reg(p)
    p.guard('X2', 'O3', 0.2)
    p.call(0.5, 'X4', '"I HAVE BALL!"')
    p.call(0.9, 'X2', '"YOU HAVE CORNER!"')
    c = p.pass_('O1', 'O4', e + 0.5, mark='out')
    return reg(p, end=c + 1.4)


PLAYS = [planned_zone, mid, lambda: mid('e2al59-mid-bad', 'bad'), lambda: mid('e2al59-mid-slow', 'slow'),
         lambda: mid('e2al59-mid-trap2', 'trap2'), man, lambda: man('e2al59-man-own', own=True), long_pass,
         lambda: long_pass('e2al59-long-bad', bad=True), two_on_one, three_on_two, zone_cut, zone_seal, talk,
         lambda: talk('e2al59-talk-bad', bad=True)]

if __name__ == '__main__':
    for f in PLAYS:
        f()
    ix = os.path.join(HERE, 'plays-index.json')
    old = json.load(open(ix)) if (ONLY and os.path.exists(ix)) else {}
    old.update(ALL)
    json.dump(old, open(ix, 'w'), indent=1)
    print(len(ALL), 'plays:', ', '.join(sorted(ALL)))
