#!/usr/bin/env python3
"""E2A LEARN 038 - TRANSITION DEFENSE: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/transition.py (on manpress.py): the attack (O1-O5, the team that just GAINED the ball) is scripted;
the DEFENCE (X1-X5 = D1-D5, the team that just LOST it) is computed from transition rules with the manpress pursuit
controller (reaction lag, 6.0 m/s, 7 m/s2). Both teams share the same speed ceilings: a defender gets back by being
closer (floor balance) or reacting sooner (recognition), never by being faster.

Coach frame: the attack goes to the y = 0 basket (screen right on the side camera), centre line y = 14; the defence was
attacking the far basket (y = 26.4). Every play starts AT the change of possession (the engine shoots at y = 0 only).

  python3 learn/episodes/E2AL-038/plays.py [ids...]   -> template/tactical/plays/e2al38-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, pass_tmax  # noqa: E402
from transition import setup_tr as _setup_tr  # noqa: E402


def setup_tr(*a, **k):
    """V2 (13 Dec 2026, owner QA SYS-2): passes capped to the authorised apex (playkit / fullcourt), released later so every
    catch keeps its V1 time (voice anchors and the defence's timing unchanged)"""
    p = _setup_tr(*a, **k)
    p.keep_catch = True
    return p

ALL = {}
ONLY = sys.argv[1:]


def reg(p, end=None, **meta):
    p.finish(end=end)
    p.defend()
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def chin(p, pid, t0, t1):
    p.act(pid, {'type': 'chin', 'from': r3(t0), 'to': r3(t1)})


def face(p, pid, who, t0, t1):
    p.act(pid, {'type': 'face', 'face': who, 'from': r3(t0), 'to': r3(t1)})


# ============================================================================================================ chapter 1
def c1_balance():
    """two back above the ball (D1 top, D2 half back): rebound, outlet, D1 stops the outlet, D2 to the rim -> no advantage"""
    p = setup_tr('e2al38-c1-balance', 'E2AL-038 floor balance: two back, the outlet is stopped',
                 off={'O5': (0.4, 25.6), 'O4': (-1.9, 25.0), 'O3': (-3.6, 23.6), 'O2': (3.0, 24.6), 'O1': (4.3, 21.7)},
                 deff={'X1': (0.4, 18.4), 'X2': (4.7, 20.3), 'X3': (-2.6, 24.2), 'X4': (1.6, 24.9), 'X5': (-0.8, 24.5)}, ball='O5')
    p.change(0.0, 'defensive rebound', by='O5')
    chin(p, 'O5', 0.0, 0.7)
    p.move('O1', 0.1, [(5.3, 22.5)], 'jog')
    c = p.pass_('O5', 'O1', 0.8, mark='outlet')
    p.recognize(0.0, {'X1': 0.2, 'X2': 0.25, 'X3': 0.3, 'X4': 0.35, 'X5': 0.4})
    p.stop('X1', 0.2, 'O1', front=1.9)
    p.rim('X2', 0.25)
    p.sprint('X3', 0.3, (-3.2, 6.0))
    p.sprint('X4', 0.35, (1.8, 6.4))
    p.sprint('X5', 0.4, (-0.6, 9.5))
    e = p.drive('O1', c + 0.35, [(4.9, 17.5), (4.4, 14.0)], vmax=5.0, mark='push')
    e = p.drive('O1', e + 0.02, [(4.3, 11.6), (4.5, 10.2)], vmax=2.6, mark='slow')
    p.mark('stopped', e)
    p.run('O2', 0.35, [(1.6, 14.0), (1.4, 6.0)], vmax=5.6)
    p.run('O3', 0.45, [(-4.6, 15.0), (-5.0, 7.0)], vmax=5.6)
    p.run('O4', 0.9, [(-1.2, 16.0), (-1.4, 11.0)], vmax=4.6, kind='run')
    p.move('O5', 1.3, [(0.4, 17.5)], 'jog')
    p.guard('X3', 'O3', 3.9)
    p.guard('X4', 'O2', 3.6)
    p.guard('X5', 'O4', 4.2)
    p.claim_n(3.4, 'no advantage', 3, 4)
    p.flags['balance'] = 'two back'
    return reg(p, end=e + 1.6)


def c1_crash():
    """all five crash: rebound, outlet, O2 leaks out, long pass, layup; D1 sprints back but cannot catch him"""
    p = setup_tr('e2al38-c1-crash', 'E2AL-038 everybody crashes: one outlet, one long pass, layup',
                 off={'O5': (0.2, 26.0), 'O4': (3.4, 25.4), 'O3': (-2.4, 25.6), 'O2': (-4.4, 23.0), 'O1': (2.4, 23.7)},
                 deff={'X1': (1.2, 23.9), 'X2': (4.3, 24.3), 'X3': (-3.4, 24.5), 'X4': (2.7, 26.1), 'X5': (-0.9, 25.3)}, ball='O5')
    p.change(0.0, 'defensive rebound', by='O5')
    chin(p, 'O5', 0.0, 0.55)
    p.move('O1', 0.1, [(3.5, 22.4)], 'jog')
    p.run('O2', 0.15, [(-5.0, 18.0), (-4.2, 9.5), (-1.8, 4.6)], vmax=5.6, tag='leak out')
    c = p.pass_('O5', 'O1', 0.65, mark='outlet')
    # V2 (C-038-2, SYS-2): V1 lobbed 18.3 m from a standstill (arc 4.2, 1.69 s flight, apex 5.05 m). Now O1 pushes two dribbles
    # up the floor and throws a 15 m baseball pass at the full-court cap (apex <= 4.0 m, ~12.5 m/s); the catch keeps its V1 time
    e1 = p.drive('O1', c + 0.05, [(3.2, 20.4)], vmax=5.0, mark='push')
    assert e1 < 2.7, e1
    tc = r3(c + 2.685)                                   # V1 catch time of the long pass (voice anchor)
    c2 = p.pass_('O1', 'O2', r3(tc - pass_tmax('overhead', 4.0, True)), style='overhead', arc=4.0, lead=True, mark='long',
                 fl=pass_tmax('overhead', 4.0, True))
    p.layup('O2', c2)
    p.ball[-1]['contested'] = True          # the late chaser arrives behind the finish
    p.recognize(0.0, {'X1': 0.45, 'X2': 0.35, 'X3': 0.3, 'X4': 1.05, 'X5': 0.45})
    p.rim('X1', 0.45)
    p.sprint('X3', 0.3, (-2.0, 5.0))
    p.sprint('X2', 0.35, (2.2, 6.0))
    p.sprint('X4', 1.05, (0.4, 9.0))
    p.sprint('X5', 0.45, (-0.8, 12.0))
    p.run('O3', 0.6, [(-3.0, 15.0)], vmax=5.0, kind='run')
    p.run('O4', 0.8, [(2.0, 21.5), (2.2, 15.0)], vmax=5.0, kind='run')
    p.move('O5', 1.2, [(0.4, 21.0)], 'jog')
    p.claim_n(c2, '1 v 0', 1, 0)
    p.flags['balance'] = 'nobody back'
    return reg(p)


# ============================================================================================================ chapter 2
def c2_long():
    """long rebound at the three-point line: the break starts at once; D1 (the safety) stops the ball"""
    p = setup_tr('e2al38-c2-long', 'E2AL-038 long rebound: the break starts now',
                 off={'O3': (-3.4, 19.9), 'O1': (2.6, 22.1), 'O2': (5.6, 23.7), 'O4': (1.4, 25.8), 'O5': (-1.8, 25.1)},
                 deff={'X1': (1.8, 18.0), 'X2': (5.0, 21.6), 'X3': (-4.4, 21.3), 'X4': (0.9, 24.7), 'X5': (-0.6, 23.4)}, ball='O3')
    p.change(0.0, 'long rebound', by='O3')
    chin(p, 'O3', 0.0, 0.3)
    p.recognize(0.0, {'X1': 0.2, 'X2': 0.3, 'X3': 0.25, 'X4': 0.35, 'X5': 0.4})
    e = p.drive('O3', 0.35, [(-3.4, 15.0), (-2.6, 10.6)], vmax=4.8, mark='push')
    p.stop('X1', 0.2, 'O3', front=1.9)
    p.sprint('X3', 0.25, (-2.6, 4.4))
    p.sprint('X2', 0.3, (2.4, 4.6))
    p.sprint('X4', 0.35, (0.6, 7.6))
    p.sprint('X5', 0.4, (-0.6, 10.5))
    p.run('O1', 0.25, [(1.4, 15.0), (0.8, 7.0)], vmax=5.6)
    p.run('O2', 0.3, [(5.4, 15.0), (5.2, 6.4)], vmax=5.6)
    p.move('O4', 0.9, [(1.2, 18.0)], 'run')
    p.move('O5', 1.0, [(-1.0, 18.5)], 'run')
    return reg(p, end=e + 0.8)


def c2_dreb():
    """defensive rebound under the far basket: the defence sprints before the outlet pass"""
    p = setup_tr('e2al38-c2-dreb', 'E2AL-038 defensive rebound: sprint before the outlet',
                 off={'O4': (-0.6, 25.9), 'O1': (4.0, 23.0), 'O2': (-3.8, 23.3), 'O3': (2.3, 25.7), 'O5': (-2.8, 25.6)},
                 deff={'X1': (0.6, 19.3), 'X2': (4.8, 21.9), 'X3': (-4.6, 22.2), 'X4': (1.3, 24.8), 'X5': (-1.9, 24.7)}, ball='O4')
    p.change(0.0, 'defensive rebound', by='O4')
    chin(p, 'O4', 0.0, 0.9)
    p.move('O1', 0.15, [(5.4, 21.6)], 'jog')
    c = p.pass_('O4', 'O1', 1.05, mark='outlet')
    p.recognize(0.0, {'X1': 0.2, 'X2': 0.2, 'X3': 0.25, 'X4': 0.25, 'X5': 0.3})
    p.stop('X2', 0.2, 'O1', front=1.9)
    p.sprint('X1', 0.2, (0.2, 4.0))
    p.sprint('X3', 0.25, (-3.4, 6.0))
    p.sprint('X4', 0.25, (2.0, 6.5))
    p.sprint('X5', 0.3, (-0.6, 9.5))
    e = p.drive('O1', c + 0.4, [(5.0, 17.0)], vmax=4.6, mark='push')
    p.run('O2', 0.5, [(-4.8, 15.0), (-4.6, 9.0)], vmax=5.6)
    p.run('O3', 0.6, [(1.6, 16.0), (1.2, 10.0)], vmax=5.6)
    p.move('O5', 1.2, [(-1.8, 19.5)], 'run')
    return reg(p, end=e + 0.8)


def c2_made():
    """made basket + quick throw-in from behind the far endline: the possession is not over"""
    p = setup_tr('e2al38-c2-made', 'E2AL-038 made basket, quick inbound',
                 off={'O5': (0.9, 28.7), 'O1': (-2.4, 25.6), 'O2': (3.8, 24.2), 'O3': (-3.2, 22.3), 'O4': (1.0, 24.2)},
                 deff={'X1': (-1.6, 24.0), 'X2': (2.6, 22.6), 'X3': (-4.3, 23.1), 'X4': (1.8, 25.6), 'X5': (-0.4, 26.6)}, ball='O5')
    p.change(0.0, 'made basket', by='O5')
    p.move('O1', 0.05, [(-3.4, 26.1)], 'jog')
    c = p.inbound('O5', 'O1', 0.7, step_in=(1.4, 25.8))
    p.recognize(0.0, {'X1': 0.25, 'X2': 0.3, 'X3': 0.3, 'X4': 0.35, 'X5': 0.35})
    p.stop('X1', 0.25, 'O1', front=1.8)
    p.sprint('X2', 0.3, (0.6, 4.0))
    p.sprint('X3', 0.3, (-3.4, 7.0))
    p.sprint('X4', 0.35, (2.4, 7.5))
    p.sprint('X5', 0.35, (-0.4, 11.0))
    e = p.drive('O1', c + 0.35, [(-3.8, 21.0), (-3.0, 15.5)], vmax=5.2, mark='push')
    p.run('O2', 0.4, [(4.8, 15.0), (4.8, 8.0)], vmax=5.6)
    p.run('O3', 0.3, [(-5.2, 16.0), (-5.0, 9.0)], vmax=5.6)
    p.move('O4', 0.8, [(0.8, 17.0)], 'run')
    return reg(p, end=e + 0.6)


# ============================================================================================ chapters 2 / 3 / 6 / 11 (P1)
def p1(pid='e2al38-p1', watch=False):
    """live-ball turnover: O1 jumps the lane and steals the wing pass. D1 (ahead of the ball) stops it, D4 (deepest)
    sprints to the rim, D2 / D3 / D5 sprint their lanes to the paint and match up with the runners near them (D4 takes
    the rim runner O5, D5 the trailer O4). The ball is stopped at the wing: half-court defense.
    watch=True: MISTAKE (D1 watches the steal, nobody stops the ball, O1 finds the rim runner)."""
    p = setup_tr(pid, 'E2AL-038 live-ball turnover: rim, ball, lanes, match up' if not watch else 'E2AL-038 MISTAKE: watching the ball after a turnover',
                 off={'O1': (4.4, 21.0), 'O2': (-4.4, 22.4), 'O3': (-1.2, 24.6), 'O4': (2.0, 25.6), 'O5': (0.5, 23.1)},
                 deff={'X1': (0.3, 19.6), 'X2': (5.0, 22.2), 'X3': (-5.2, 21.6), 'X4': (-1.8, 18.2), 'X5': (1.3, 24.4)}, ball='X1')
    p.move('X1', 0.0, [(0.3, 19.6)], 'adjust')
    p.track('X1', 0.0)
    face(p, 'X1', 'X2', 0.0, 0.8)            # the passer looks at his receiver (a holder never 'faces the ball')
    p.move('O1', 0.3, [(3.9, 20.5)], 'cut', tag='jumps the lane')
    c = p.steal('X1', 'O1', 0.62, mark='steal')
    p.change(c, 'live-ball turnover', by='O1')
    chin(p, 'O1', c, c + 0.35)
    if not watch:
        p.recognize(c, {'X1': 0.2, 'X4': 0.25, 'X2': 0.35, 'X3': 0.35, 'X5': 0.45})
        p.stop('X1', c + 0.2, 'O1', front=1.9)
        p.rim('X4', c + 0.25, d=2.4)
        p.sprint('X2', c + 0.35, (4.2, 6.8))
        p.sprint('X3', c + 0.35, (-2.8, 7.4))
        p.sprint('X5', c + 0.45, (0.9, 11.0))
        e = p.drive('O1', c + 0.45, [(3.4, 16.5), (3.1, 14.0)], vmax=5.2, mark='push')
        e = p.drive('O1', e + 0.02, [(3.6, 11.0), (4.6, 8.6)], vmax=3.0, mark='slow')
        p.mark('stopped', e)
        # V2 (C-038-1): the rim runner does not get the ball, so he finishes OUTSIDE the lane (ball-side block)
        p.run('O5', c + 0.1, [(0.4, 12.0), (0.9, 4.6), (2.85, 3.0)], vmax=5.6, tag='rim run')
        p.run('O2', c + 0.15, [(-5.4, 14.0), (-5.4, 6.4)], vmax=5.6)
        p.run('O3', c + 0.3, [(-1.4, 15.0), (4.4, 5.2), (6.95, 1.6)], vmax=5.6, tag='corner')   # gev2 remake: behind the corner line (was 6.3, inside)
        p.run('O4', c + 0.7, [(0.8, 15.0), (-0.3, 9.4)], vmax=5.0, kind='run', tag='trailer')
        p.guard('X4', 'O5', c + 3.6)
        p.guard('X3', 'O2', c + 3.2)
        p.guard('X2', 'O3', c + 3.4)
        p.guard('X5', 'O4', c + 3.7)
        p.guard('X1', 'O1', e - 0.2)
        c2 = p.pass_('O1', 'O4', e + 0.55, mark='reverse')
        p.move('O5', c2 + 0.3, [(2.9, 3.6)], 'jog')          # V2: stays outside the lane (was (-1.8, 3.2), inside)
        p.move('O2', c2 + 0.2, [(-5.6, 7.4)], 'jog')
        return reg(p, end=max(c2 + 1.6, 9.618))       # V2: keep the V1 duration (the summary / outro clips run to the end)
    # MISTAKE: D1 watches (1.3 s), nobody stops the ball, O1 drives, D4 must take him, the rim runner is open
    p.recognize(c, {'X1': 1.3, 'X4': 0.25, 'X2': 0.5, 'X3': 0.5, 'X5': 0.6})
    p.mode('X1', 'hold', c)
    p.sprint('X1', c + 1.3, (1.4, 5.0))
    p.rim('X4', c + 0.25, d=2.4)
    p.sprint('X2', c + 0.5, (4.4, 7.0))
    p.sprint('X3', c + 0.5, (-4.2, 8.0))
    p.sprint('X5', c + 0.6, (0.9, 12.0))
    p.lag('X4', c, c + 9, 0.3)
    e = p.drive('O1', c + 0.4, [(2.8, 14.0), (2.0, 7.6)], vmax=5.4, mark='push')
    p.run('O5', c + 0.1, [(-0.8, 12.0), (-1.8, 4.4)], vmax=5.6, tag='rim run')
    p.run('O2', c + 0.15, [(-5.4, 14.0), (-5.4, 6.4)], vmax=5.6)
    p.mode('X4', 'onball', e - 0.5, man='O1', front=1.4, trail=False, shade=0.0)
    c2 = p.pass_('O1', 'O5', e + 0.05, style='bounce', lead=True, mark='pass')
    p.layup('O5', c2)
    p.flags['mistake'] = 'watching'
    return reg(p)


# ============================================================================================================ chapter 4
def _two_on_one(pid, title):
    p = setup_tr(pid, title,
                 off={'O1': (0.6, 16.4), 'O2': (5.0, 15.6), 'O3': (-3.0, 25.0), 'O4': (2.4, 26.0), 'O5': (-0.6, 26.6)},
                 deff={'X1': (0.2, 10.0), 'X2': (-1.4, 20.2), 'X3': (-3.6, 25.8), 'X4': (3.2, 26.4), 'X5': (0.6, 25.6)}, ball='O1')
    p.change(0.0, 'turnover (two on one)', by='O1')
    p.recognize(0.0, {'X1': 0.0, 'X2': 0.0, 'X3': 0.3, 'X4': 0.3, 'X5': 0.3})
    p.sprint('X2', 0.0, (-0.6, 4.2))          # the trailer: sprints to the paint
    for k, at in (('X3', (-4.4, 19.6)), ('X4', (3.6, 19.4)), ('X5', (0.6, 19.6))):
        p.mode(k, 'spot', 0.3, at=at, vmax=5.0)
    for k, at in (('O3', (-2.4, 18.0)), ('O4', (1.8, 18.2)), ('O5', (-0.8, 20.6))):
        p.move(k, 0.2, [at], 'run')
    p.run('O2', 0.0, [(5.0, 9.0), (4.4, 5.2)], vmax=5.6)
    return p


def c4_hold():
    """CORRECT: D1 in the paint, fakes at the ball and drops; O1 picks up early and passes; D1 contests O2's layup
    (they still score), the trailer D2 arrives"""
    p = _two_on_one('e2al38-c4-hold', 'E2AL-038 two on one: fake, drop, contest')
    p.spot('X1', 0.0, (0.2, 5.6), vmax=5.0)
    e = p.drive('O1', 0.0, [(0.4, 11.0), (0.3, 8.75)], vmax=5.2, mark='push')   # gev2 remake: picks up 0.6 m off the arc (was on it)
    p.mark('fake', e - 0.75)
    p.mode('X1', 'spot', e - 0.75, at=(0.3, 6.6), vmax=4.0, tau=0.18)
    p.mode('X1', 'spot', e - 0.25, at=(1.6, 3.9), vmax=4.6, tau=0.25)
    c = p.pass_('O1', 'O2', e + 0.15, mark='pass')
    p.mode('X1', 'onball', c - 0.1, man='O2', front=0.95, trail=False, shade=0.0)
    p.layup('O2', c)
    p.ball[-1]['contested'] = True
    p.claim_n(0.8, '2 v 1', 2, 1)
    return reg(p)


def c4_keep():
    """CORRECT, other decision: O1 keeps it; D1 stays between ball and basket (no early commit) and contests the layup
    vertically"""
    p = _two_on_one('e2al38-c4-keep', 'E2AL-038 two on one: he keeps it, D1 stays home and contests')
    p.spot('X1', 0.0, (0.4, 5.4), vmax=5.0)
    e = p.drive('O1', 0.0, [(0.5, 10.0), (0.9, 6.4)], vmax=5.2, mark='push')
    p.mode('X1', 'spot', e - 0.6, at=(0.9, 3.4), vmax=4.0, tau=0.25)
    p.layup('O1', e - 0.05, finish=(0.6, 1.5))
    p.ball[-1]['contested'] = True
    p.claim_n(0.8, '2 v 1', 2, 1)
    return reg(p)


def c4_commit():
    """MISTAKE: D1 commits too soon (runs up to stop the dribble at the top of the key): one pass, open layup"""
    p = _two_on_one('e2al38-c4-commit', 'E2AL-038 MISTAKE: two on one, committed too soon')
    p.spot('X1', 0.0, (-0.3, 11.2), vmax=4.0)       # steps up to meet the dribble: commits
    e = p.drive('O1', 0.0, [(0.4, 12.8)], vmax=5.2, mark='push')
    p.mark('commit', e - 0.6)
    c = p.pass_('O1', 'O2', e + 0.1, mark='pass')
    p.layup('O2', c)
    p.flags['mistake'] = 'committed early'
    return reg(p)


# ======================================================================================================= chapters 5 / 11
def _three_on_two(pid, title):
    p = setup_tr(pid, title,
                 off={'O1': (0.4, 18.2), 'O2': (5.0, 17.2), 'O3': (-5.0, 17.6), 'O4': (3.6, 23.0), 'O5': (-3.0, 23.9)},
                 deff={'X1': (0.3, 11.6), 'X2': (0.6, 7.0), 'X3': (-2.0, 21.0), 'X4': (2.6, 21.6), 'X5': (-0.4, 23.8)}, ball='O1')
    p.change(0.0, 'turnover (three on two)', by='O1')
    p.recognize(0.0, {'X1': 0.0, 'X2': 0.0, 'X3': 0.15, 'X4': 0.2, 'X5': 0.3})
    p.top('X1', 0.0, 'O1', front=1.6, ymin=5.9)
    p.rim('X2', 0.0, d=2.0)
    p.run('O2', 0.1, [(5.1, 10.0), (4.9, 6.6)], vmax=5.6)
    p.run('O3', 0.15, [(-5.0, 10.0), (-4.9, 6.8)], vmax=5.6)
    return p


def p2():
    """3 v 2 (CONCEDED): top stops the ball at the free-throw line, pass to the wing: bottom takes it, top drops. The quick
    extra pass to the weak-side cutter beats the tandem: layup contested by D1, the trailers one step late."""
    p = _three_on_two('e2al38-p2', 'E2AL-038 three on two: tandem, extra pass, they score')
    e = p.drive('O1', 0.2, [(0.3, 12.0), (0.2, 8.0)], vmax=5.2, mark='push')
    c = p.pass_('O1', 'O2', e + 0.1, mark='wing')
    p.stop('X2', e + 0.25, 'O2', front=1.1)
    p.rim('X1', e + 0.3, d=1.9)
    p.run('O3', c - 0.1, [(-3.4, 4.6), (-1.9, 2.7)], vmax=5.0, kind='cut', tag='cut')
    c2 = p.pass_('O2', 'O3', c + 0.6, style='bounce', lead=True, mark='extra', min_hold=0.5)
    p.mode('X1', 'onball', c2 - 0.15, man='O3', front=0.9, trail=False, shade=0.0)
    p.layup('O3', c2, finish=(-0.7, 1.4))
    p.ball[-1]['contested'] = True
    p.sprint('X3', 0.15, (-1.6, 4.0))
    p.sprint('X4', 0.2, (1.4, 5.2))
    p.sprint('X5', 0.3, (0.2, 9.0))
    p.move('O4', 0.4, [(4.4, 14.0)], 'run')
    p.move('O5', 0.5, [(-2.0, 15.0)], 'run')
    p.claim_n(1.2, '3 v 2', 3, 2)
    p.flags['conceded'] = True
    return reg(p)


def c5_tandem():
    """3 v 2 (CORRECT, delayed): same start; the wing holds, D2 has the ball, D1 at the basket, the trailers arrive and
    match up: three on three"""
    p = _three_on_two('e2al38-c5-tandem', 'E2AL-038 three on two: tandem until the trailers arrive')
    e = p.drive('O1', 0.2, [(0.3, 12.0), (0.2, 8.0)], vmax=5.2, mark='push')
    c = p.pass_('O1', 'O2', e + 0.1, mark='wing')
    p.stop('X2', e + 0.25, 'O2', front=1.1)
    p.rim('X1', e + 0.3, d=2.2)
    p.mark('trailers', c + 1.3)
    p.sprint('X3', 0.15, (-3.2, 6.0))
    p.sprint('X4', 0.2, (0.8, 9.2))
    p.sprint('X5', 0.3, (0.0, 12.0))
    p.guard('X3', 'O3', c + 0.9)
    p.guard('X4', 'O1', c + 0.8)
    c2 = p.pass_('O2', 'O1', c + 1.7, mark='back')
    p.guard('X2', 'O2', c2 - 0.2)
    p.move('O4', 0.4, [(2.6, 14.0)], 'run')
    p.move('O5', 0.5, [(-2.0, 15.0)], 'run')
    p.claim_n(1.2, '3 v 2', 3, 2)
    return reg(p, end=c2 + 1.6)


# ======================================================================================================= chapters 6 / 10
def c6_own():
    """MISTAKE: D4 runs across the court to find his own man O4, leaving O3 open on the left wing: catch and three"""
    p = setup_tr('e2al38-c6-own', 'E2AL-038 MISTAKE: searching for his own man',
                 off={'O1': (4.2, 18.4), 'O3': (-4.6, 17.2), 'O4': (3.6, 22.6), 'O2': (5.4, 15.0), 'O5': (-1.0, 23.4)},
                 deff={'X1': (2.6, 15.4), 'X2': (0.4, 9.0), 'X3': (-1.6, 24.0), 'X4': (-3.0, 16.4), 'X5': (1.4, 24.6)}, ball='O1')
    p.change(0.0, 'turnover', by='O1')
    p.recognize(0.0, {'X1': 0.0, 'X2': 0.0, 'X3': 0.3, 'X4': 0.2, 'X5': 0.35})
    p.stop('X1', 0.0, 'O1', front=1.8)
    p.rim('X2', 0.0, d=2.6)
    p.sprint('X4', 0.2, (2.6, 11.0))                 # across the court, to O4 (his own man)
    p.guard('X4', 'O4', 1.6)
    p.sprint('X3', 0.3, (-2.0, 9.0))
    p.sprint('X5', 0.35, (0.6, 12.0))
    e = p.drive('O1', 0.1, [(4.2, 13.0), (3.6, 9.6)], vmax=5.0, mark='push')
    p.run('O3', 0.0, [(-5.2, 10.0), (-5.3, 7.4)], vmax=5.6)
    p.run('O2', 0.1, [(5.6, 8.0), (6.1, 3.0)], vmax=5.4)
    p.move('O4', 0.3, [(3.4, 14.0)], 'run')
    p.move('O5', 0.5, [(-0.6, 16.0)], 'run')
    p.act('O3', {'type': 'shotready', 'face': 'rim', 'from': r3(e - 0.2), 'to': r3(e + 1.0)})
    c = p.pass_('O1', 'O3', e + 0.1, mark='skip')
    p.shot('O3', c + 0.32, make=True, three=True)
    p.flags['mistake'] = 'own man'
    return reg(p)


# ============================================================================================================ chapter 8
def c8_cross():
    """cross-match: after the turnover the guard D1 is deepest and takes the rim runner O5 (the centre); the big D5 picks
    up the ball handler O1 (the point guard). The ball stops at the wing (pass to O2, held): they call the switch and
    trade back (D1 -> O1, D5 -> O5)."""
    p = setup_tr('e2al38-c8-cross', 'E2AL-038 cross-match, then switch back when the ball stops',
                 off={'O1': (1.0, 20.6), 'O5': (-1.2, 21.4), 'O2': (4.8, 20.0), 'O3': (-4.6, 21.2), 'O4': (2.0, 24.4)},
                 deff={'X1': (-0.4, 15.0), 'X5': (1.6, 18.6), 'X2': (5.0, 23.0), 'X3': (-4.8, 23.6), 'X4': (0.4, 25.0)}, ball='O1')
    p.change(0.0, 'turnover', by='O1')
    p.recognize(0.0, {'X1': 0.2, 'X5': 0.25, 'X2': 0.3, 'X3': 0.3, 'X4': 0.4})
    p.rim('X1', 0.2, d=2.4)
    p.stop('X5', 0.25, 'O1', front=1.9)
    p.sprint('X2', 0.3, (3.4, 8.0))
    p.sprint('X3', 0.3, (-3.4, 8.0))
    p.sprint('X4', 0.4, (0.2, 12.0))
    e = p.drive('O1', 0.3, [(1.4, 15.0), (2.0, 10.6)], vmax=4.8, mark='push')
    p.run('O5', 0.2, [(-0.6, 12.0), (-1.4, 4.6), (-2.85, 3.0)], vmax=5.6, tag='rim run')   # V2: ends outside the lane
    p.run('O2', 0.25, [(5.2, 13.0), (5.2, 7.4)], vmax=5.6)
    p.run('O3', 0.3, [(-5.0, 13.0), (-5.2, 7.6)], vmax=5.6)
    p.move('O4', 0.8, [(-0.6, 13.6)], 'run')
    p.guard('X1', 'O5', 3.0)
    p.guard('X2', 'O2', 3.4)
    p.guard('X3', 'O3', 3.6)
    p.guard('X4', 'O4', 3.4)
    p.mark('cross', e - 0.4)
    c = p.pass_('O1', 'O2', e + 0.4, mark='wing')
    p.move('O1', c + 0.2, [(1.4, 8.6)], 'jog')
    p.mark('switch', c + 0.5)
    p.guard('X1', 'O1', c + 0.5)
    p.guard('X5', 'O5', c + 0.5)
    return reg(p, end=c + 3.0)


# ======================================================================================================= chapters 7 / 11
def p3(pid='e2al38-p3', mistake=None):
    """early perimeter spacing: O2 runs to the right corner, O3 fills the left wing, O4 trails to the top, O5 runs the
    rim. Paint first, then out: D2 (in O2's lane) stays one pass away from the corner and closes out under control, D5
    (last back) finds the trailer, D3 closes out to the kick-out. No easy three.
    mistake='trailer': D5 stays in the paint -> the trailer's open three.  'closeout': D3 flies by -> drive, layup."""
    p = setup_tr(pid, {None: 'E2AL-038 early perimeter spacing: paint first, then out', 'trailer': 'E2AL-038 MISTAKE: ignoring the trailer',
                       'closeout': 'E2AL-038 MISTAKE: uncontrolled closeout'}[mistake],
                 off={'O1': (-0.8, 19.0), 'O2': (4.6, 19.6), 'O3': (-4.4, 20.4), 'O4': (1.6, 24.4), 'O5': (-1.6, 21.4)},
                 deff={'X1': (0.2, 15.6), 'X2': (3.4, 17.6), 'X3': (-3.6, 18.6), 'X4': (-0.6, 14.4), 'X5': (1.4, 22.8)}, ball='O1')
    p.change(0.0, 'defensive rebound, outlet', by='O1')
    p.recognize(0.0, {'X1': 0.15, 'X2': 0.2, 'X3': 0.2, 'X4': 0.2, 'X5': 0.35})
    p.stop('X1', 0.15, 'O1', front=2.0)
    p.rim('X4', 0.2, d=2.2)
    p.sprint('X2', 0.2, (2.6, 4.6))
    p.sprint('X3', 0.2, (-2.8, 5.6))
    p.sprint('X5', 0.35, (0.4, 9.8) if mistake != 'trailer' else (0.6, 4.4))
    e = p.drive('O1', 0.2, [(1.4, 14.0), (3.6, 9.0)], vmax=5.0, mark='push')
    p.run('O2', 0.1, [(5.4, 12.0), (6.5, 4.0), (6.95, 1.3)], vmax=5.6, tag='corner runner')   # gev2 remake: was 6.6 = on the line
    p.run('O3', 0.15, [(-5.0, 12.0), (-5.2, 6.8)], vmax=5.6)
    # V2 (C-038-1): the rim run ends on the right block OUTSIDE the lane (was (-1.4, 3.2): 10-11 s inside)
    p.run('O5', 0.25, [(-0.8, 12.0), (0.4, 4.6), (2.85, 3.0)], vmax=5.6, tag='rim run')
    p.run('O4', 1.0, [(0.8, 15.0), (0.2, 8.9)], vmax=5.0, kind='run', tag='trailer')
    p.mode('X2', 'spot', 2.9, at=(4.6, 3.4), vmax=4.0, tau=0.4)          # one pass away from the corner
    p.guard('X3', 'O3', 3.2)
    p.guard('X4', 'O5', 3.4)
    p.guard('X1', 'O1', e - 0.3)
    p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(e - 0.3), 'to': r3(e + 1.0)})
    c = p.pass_('O1', 'O2', e + 0.1, mark='corner')
    p.stop('X2', c - 0.35, 'O2', front=1.0)
    p.act('X2', {'type': 'closeout', 'face': 'O2', 'from': r3(c - 0.2), 'to': r3(c + 0.55)})
    if mistake != 'trailer':
        p.guard('X5', 'O4', 3.7)
    else:
        p.mode('X5', 'spot', 3.0, at=(0.6, 4.6), vmax=3.0)
    c2 = p.pass_('O2', 'O1', c + 0.9, mark='swing')
    if mistake == 'trailer':
        p.act('O4', {'type': 'shotready', 'face': 'rim', 'from': r3(c2 + 0.5), 'to': r3(c2 + 2.0)})
        c3 = p.pass_('O1', 'O4', c2 + 0.75, mark='trailer')
        p.shot('O4', c3 + 0.45, make=True, three=True)
        p.flags['mistake'] = 'trailer'
        return reg(p)
    c3 = p.pass_('O1', 'O4', c2 + 0.75, mark='trailer')
    p.mode('X5', 'onball', c3 - 0.3, man='O4', front=1.0, trail=False)
    # O4 drives the middle, D4 (the help) stops the drive, kick-out to O3 on the left wing, D3 closes out
    e4 = p.drive('O4', c3 + 0.45, [(-0.4, 6.6), (-0.9, 5.4)], vmax=4.0, mark='drive')
    p.mode('X4', 'spot', c3 + 0.45, at=(-0.9, 4.2), vmax=4.0, tau=0.25)
    p.mark('help', c3 + 0.6)
    p.move('O4', e4 + 0.35, [(-0.7, 6.7)], 'jog')       # V2 (C-038-1): after the kick-out O4 steps back above the FT line
    p.act('O3', {'type': 'shotready', 'face': 'rim', 'from': r3(e4 - 0.1), 'to': r3(e4 + 1.0)})
    c4 = p.pass_('O4', 'O3', e4 + 0.1, mark='kick', style='overhead', arc=2.9, fl=0.62)
    if mistake == 'closeout':
        p.sprint('X3', c4 + 0.1, (-6.4, 8.2), vmax=5.5)                     # flies past (no chop, no balance)
        p.act('X3', {'type': 'contest', 'face': 'O3', 'from': r3(c4 - 0.1), 'to': r3(c4 + 0.6)})
        p.lag('X3', c4 + 0.5, c4 + 4, 0.6)
        p.guard('X3', 'O3', c4 + 0.75)
        e5 = p.drive('O3', c4 + 0.45, [(-4.4, 4.6), (-2.4, 2.4)], vmax=5.0, mark='blowby')
        p.guard('X4', 'O5', c4 - 0.2)
        p.layup('O3', e5 - 0.05, finish=(-0.8, 1.45))
        p.ball[-1]['contested'] = True        # the beaten closer chases the drive
        p.flags['mistake'] = 'closeout'
        return reg(p)
    p.stop('X3', c4 + 0.12, 'O3', front=1.05)
    p.act('X3', {'type': 'closeout', 'face': 'O3', 'from': r3(c4 - 0.1), 'to': r3(c4 + 0.7)})
    p.guard('X4', 'O5', c4 + 0.1)
    p.guard('X5', 'O4', c4 + 0.1)
    p.mark('closeout', c4)
    c5 = p.pass_('O3', 'O1', c4 + 1.3, mark='swing2', style='overhead')
    return reg(p, end=c5 + 1.4)


# ============================================================================================================ chapter 9
def c9_drag():
    """from emergency spots to the half-court defense: the defenders leave their emergency spots for their own men
    (talk, point), then an early drag screen O5 for O1: D5 calls it and drops (normal coverage), D1 goes over."""
    p = setup_tr('e2al38-c9-drag', 'E2AL-038 into the half-court defense: early ball screen',
                 off={'O1': (0.6, 16.6), 'O2': (-5.4, 9.8), 'O3': (6.95, 1.6), 'O4': (-6.95, 1.6), 'O5': (-1.6, 19.0)},   # gev2 remake: corners behind the line (were 6.3 / 5.8)
                 deff={'X1': (0.5, 13.6), 'X2': (-1.6, 4.4), 'X3': (2.2, 3.4), 'X4': (-0.4, 2.6), 'X5': (1.2, 11.2)}, ball='O1')
    p.change(0.0, 'transition (emergency spots)', by='O1')
    p.recognize(0.0, {k: 0.0 for k in ('X1', 'X2', 'X3', 'X4', 'X5')})
    p.guard('X1', 'O1', 0.0)
    p.mode('X1', 'onball', 0.0, man='O1', front=1.6, trail=False)
    p.mode('X2', 'hold', 0.0)
    p.mode('X3', 'hold', 0.0)
    p.mode('X4', 'hold', 0.0)
    p.mode('X5', 'hold', 0.0)
    p.mark('talk', 0.5)
    p.guard('X2', 'O2', 0.9)
    p.guard('X3', 'O3', 1.0)
    p.guard('X4', 'O4', 1.0)
    p.guard('X5', 'O5', 1.1)
    e = p.drive('O1', 0.3, [(0.4, 12.0), (0.6, 10.4)], vmax=3.6, mark='push')
    p.move('O5', 0.4, [(-0.2, 12.4), (-0.5, 9.6)], 'run', tag='drag')
    ts = p.m['O5'].t + 0.25
    p.screen('O5', 'X1', ts, ts + 1.0, contact=ts + 0.55)
    p.mark('screen', ts)
    e2 = p.drive('O1', ts + 0.35, [(-1.0, 10.6), (-2.2, 8.8), (-2.6, 7.4)], vmax=3.4, mark='use')
    p.mode('X5', 'spot', ts + 0.15, at=(-1.1, 6.6), vmax=4.0, tau=0.3)     # drop: contain the ball, protect the paint
    p.mark('drop', ts + 0.15)
    p.move('O5', ts + 1.0, [(0.6, 4.6)], 'run', tag='roll')
    p.guard('X5', 'O5', e2 - 0.1)
    p.guard('X1', 'O1', ts + 1.1)
    c = p.pass_('O1', 'O2', e2 + 0.3, mark='out')
    p.move('O5', c - 0.5, [(-2.85, 4.4)], 'jog')        # V2 (C-038-1): the roller seals toward the ball side, out of the lane
    p.flags['halfcourt'] = True
    return reg(p, end=c + 1.4)


# =========================================================================================================== chapter 10
def m_complain():
    """MISTAKE: after the made basket D3 complains to the referee (stands, facing the sideline) for 1.8 s; the attack runs
    5 on 4 and O3 (his runner) gets an open three on the left wing"""
    p = setup_tr('e2al38-m-complain', 'E2AL-038 MISTAKE: complaining instead of running',
                 off={'O5': (0.9, 28.7), 'O1': (-2.4, 25.6), 'O2': (3.8, 24.2), 'O3': (-3.2, 22.3), 'O4': (1.0, 24.2)},
                 deff={'X1': (-1.6, 24.0), 'X2': (2.6, 22.6), 'X3': (-4.3, 23.1), 'X4': (1.8, 25.6), 'X5': (-0.4, 26.6)}, ball='O5')
    p.change(0.0, 'made basket', by='O5')
    p.move('O1', 0.05, [(-3.4, 26.1)], 'jog')
    c = p.inbound('O5', 'O1', 0.7, step_in=(1.4, 25.8))
    p.recognize(0.0, {'X1': 0.25, 'X2': 0.3, 'X3': 2.0, 'X4': 0.35, 'X5': 0.35})
    face(p, 'X3', 'O5', 0.1, 1.9)
    p.stop('X1', 0.25, 'O1', front=2.0)
    p.sprint('X2', 0.3, (0.6, 4.0))
    p.sprint('X4', 0.35, (2.4, 7.5))
    p.sprint('X5', 0.35, (-0.4, 9.0))
    p.sprint('X3', 2.0, (-2.0, 5.0))
    e = p.drive('O1', c + 0.35, [(-3.6, 20.0), (-2.6, 12.0), (-1.6, 9.4)], vmax=5.2, mark='push')
    p.run('O2', 0.4, [(4.8, 15.0), (4.8, 7.4)], vmax=5.6)
    p.run('O3', 0.3, [(-5.2, 16.0), (-5.2, 7.2)], vmax=5.6)
    p.move('O4', 0.8, [(0.8, 17.0)], 'run')
    p.guard('X4', 'O2', e - 1.0)
    p.act('O3', {'type': 'shotready', 'face': 'rim', 'from': r3(e - 0.2), 'to': r3(e + 1.2)})
    c2 = p.pass_('O1', 'O3', e + 0.1, mark='kick')
    p.shot('O3', c2 + 0.32, make=True, three=True)
    p.flags['mistake'] = 'complaining'
    return reg(p)


def m_chase():
    """MISTAKE: two defenders (D1 and D2) both chase the ball handler; the runner O2 is open: pass, layup"""
    p = setup_tr('e2al38-m-chase', 'E2AL-038 MISTAKE: two defenders chase the ball',
                 off={'O1': (1.4, 18.0), 'O2': (-4.8, 17.4), 'O3': (4.8, 21.4), 'O4': (-1.4, 23.6), 'O5': (1.8, 24.6)},
                 deff={'X1': (0.8, 14.6), 'X2': (-2.8, 14.2), 'X3': (3.0, 22.6), 'X4': (-2.8, 24.4), 'X5': (0.4, 25.6)}, ball='O1')
    p.change(0.0, 'turnover', by='O1')
    p.recognize(0.0, {'X1': 0.1, 'X2': 0.2, 'X3': 0.3, 'X4': 0.3, 'X5': 0.4})
    p.stop('X1', 0.1, 'O1', front=1.7)
    p.mode('X2', 'trapper', 0.2, man='O1', side=1.0, front=True)
    p.mark('double', 1.0)
    e = p.drive('O1', 0.2, [(1.6, 13.4), (1.6, 11.6)], vmax=4.6, mark='push')
    p.run('O2', 0.0, [(-5.0, 11.0), (-3.0, 4.6)], vmax=5.6)
    c = p.lob('O1', 'O2', e + 0.1, arc=3.2, lead=True, mark='pass', speed=10.0)
    p.layup('O2', c)
    p.sprint('X3', 0.3, (2.0, 6.0))
    p.sprint('X4', 0.3, (-1.8, 7.0))
    p.sprint('X5', 0.4, (0.4, 10.0))
    for k, at in (('O3', (4.6, 14.0)), ('O4', (-1.0, 16.0)), ('O5', (1.6, 18.0))):
        p.move(k, 0.4, [at], 'run')
    p.flags['mistake'] = 'two on the ball'
    return reg(p)


def m_norim():
    """MISTAKE: everybody matches up on the perimeter, nobody in the paint; O5 runs straight to the rim: pass, layup"""
    p = setup_tr('e2al38-m-norim', 'E2AL-038 MISTAKE: nobody protects the basket',
                 off={'O1': (3.8, 17.6), 'O2': (-4.8, 16.6), 'O3': (5.4, 20.6), 'O4': (-1.0, 21.2), 'O5': (0.6, 23.0)},
                 deff={'X1': (2.4, 13.2), 'X2': (-3.4, 10.0), 'X3': (5.0, 10.4), 'X4': (-1.2, 11.0), 'X5': (1.6, 24.4)}, ball='O1')
    p.change(0.0, 'turnover', by='O1')
    p.recognize(0.0, {'X1': 0.1, 'X2': 0.2, 'X3': 0.2, 'X4': 0.25, 'X5': 0.4})
    p.stop('X1', 0.1, 'O1', front=1.7)
    p.guard('X2', 'O2', 0.2, deny=0.95)
    p.guard('X3', 'O3', 0.2, deny=0.95)
    p.guard('X4', 'O4', 0.25, deny=0.95)
    p.sprint('X5', 0.4, (1.2, 12.0))
    e = p.drive('O1', 0.2, [(3.8, 12.0), (4.4, 8.6)], vmax=4.6, mark='push')
    p.run('O5', 0.1, [(1.2, 13.0), (0.8, 3.4)], vmax=4.5, tag='rim run')
    p.run('O2', 0.1, [(-5.2, 10.0), (-5.4, 6.8)], vmax=5.6)
    p.run('O3', 0.2, [(6.0, 12.0), (6.3, 6.0)], vmax=5.6)
    p.run('O4', 0.3, [(-1.4, 14.0), (-1.4, 9.4)], vmax=5.0, kind='run')
    c = p.pass_('O1', 'O5', e + 0.05, style='chest', lead=True, mark='pass', fl=0.5)
    p.layup('O5', c)
    p.flags['mistake'] = 'nobody at the rim'
    return reg(p)


PLAYS = [c1_balance, c1_crash, c2_long, c2_dreb, c2_made, p1, lambda: p1('e2al38-m-watch', watch=True), c4_hold, c4_keep, c4_commit,
         p2, c5_tandem, c6_own, c8_cross, p3, lambda: p3('e2al38-m-trailer', 'trailer'), lambda: p3('e2al38-m-closeout', 'closeout'),
         c9_drag, m_complain, m_chase, m_norim]

if __name__ == '__main__':
    for f in PLAYS:
        f()
    ix = os.path.join(HERE, 'plays-index.json')
    old = json.load(open(ix)) if (ONLY and os.path.exists(ix)) else {}
    old.update(ALL)
    json.dump(old, open(ix, 'w'), indent=1)
    print(len(ALL), 'plays:', ', '.join(sorted(ALL)))
