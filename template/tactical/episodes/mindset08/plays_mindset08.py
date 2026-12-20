#!/usr/bin/env python3
"""E2A MINDSET EP08 - MAKE YOUR TEAMMATES BETTER (owner brief 20 Dec 2026). Three generic plays (no real players):

Roles: O5 = THE BIG (dominant player, gold) | O2 = right wing (the cutter) | O4 = left corner (the shooter) | O1 top | O3 left wing.
SHARED: O5 flashes from the right block to the high post, O1 enters the ball. On the catch three defenders turn their heads
  to the ball: X2 digs off the wing, X3 sinks, X1 sags; X5 stays between O5 and the rim.
m8-fail   (BALL-STOPPER)  O5 holds, attacks into the crowd (X5 + X2 dig + X3), forces a contested shot: miss. Teammates static.
m8-cut    (READ 1)         X2's head turns -> O2 back-cuts behind him -> O5 bounce pass -> layup. X4 stays home.
m8-help   (READ 2)         same cut, but X4 (low man) steps over to stop the cutter -> O5 skips to O4 in the left corner:
                           wide-open three (X4 late closeout).
  python3 tactical/episodes/mindset08/plays_mindset08.py -> tactical/plays/m8-*.json + plays-index.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3  # noqa: E402
from helpkit import HelpPlay, chase, smooth_tracks  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
ALL = {}
OFF = {'O1': (0.6, 8.9), 'O2': (5.25, 6.55), 'O3': (-5.25, 6.55), 'O4': (-6.85, 1.3), 'O5': (2.0, 2.5)}
DEFS = {'X1': (0.5, 7.85), 'X2': (4.6, 6.05), 'X3': (-4.5, 6.0), 'X4': (-5.75, 1.95), 'X5': (1.45, 2.05)}
HP = (0.35, 5.85)          # high post (free-throw line, right of the middle)
ROLES = {'O5': 'THE_BIG', 'O2': 'CUTTER', 'O4': 'SHOOTER', 'O1': 'ENTRY', 'O3': 'WING',
         'X5': 'ON_THE_BIG', 'X2': 'DIG', 'X4': 'LOW_MAN', 'X3': 'SINK', 'X1': 'SAG'}


def reg(p, end=None, taught=(), branch=None):
    p.finish(end=end)
    d = p.to_dict()
    d['learnMeta']['taught'] = list(taught)
    smooth_tracks(d, keep=('O2', 'O5', 'X2', 'X4', 'X5'))
    d['v33pivotRate'] = True
    d['v33faceUp'] = True
    d['m8Roles'] = ROLES
    if branch:
        d['branch'] = branch
    ALL[p.pid] = {'title': p.title, 'duration': d.get('duration', p.END), 'marks': p.marks, 'calls': p.calls}
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def shared(pid, title):
    p = HelpPlay(pid, title, 'TOP')
    p.start(dict(OFF), dict(DEFS), ball='O1')
    p.move('O5', 0.15, [(1.4, 4.0), HP], 'run', tag='flash to the high post')
    p.move('X5', 0.3, [(1.0, 3.6), (0.55, 4.85)], 'run', tag='trails, stays between the big and the rim')
    p.move('O1', 0.0, [(0.3, 8.75)], 'adjust')
    p.mark('FLASH', 0.15)
    c = p.pass_('O1', 'O5', 1.05, style='chest', mark='entry')
    p.mark('HIGH_POST_CATCH', c)
    p.act('O5', {'from': r3(c), 'to': r3(c + 0.6), 'type': 'catchReady', 'face': 'rim'})
    # three defenders turn their heads to the ball
    p.move('X2', r3(c - 0.2), [(3.55, 5.75)], 'shuffle', tag='digs: head turned to the ball')
    p.move('X3', r3(c - 0.1), [(-3.3, 5.35)], 'shuffle', tag='sinks to the ball')
    p.move('X1', r3(c - 0.1), [(0.55, 7.2)], 'adjust', tag='sags to the ball')
    p.act('X2', {'from': r3(c), 'to': r3(c + 0.9), 'type': 'stance', 'face': 'O5', 'width': 1.0})
    p.move('O1', r3(c + 0.1), [(-1.6, 8.6)], 'adjust', tag='relocates')
    p.guard('X5', 'O5', 0.3)
    return p, c


def fail():
    p, c = shared('m8-fail', 'Mindset EP08: ball-stopper - holds, attacks the crowd, contested miss')
    t0 = r3(c + 0.9)
    end = p.dribble('O5', t0, r3(t0 + 1.0), [(0.55, 4.6), (0.65, 3.85)], 'jog', mark='DRIVE_INTO_CROWD')
    p.move('X5', r3(t0 - 0.15), [(0.55, 3.6), (0.55, 2.8)], 'run', tag='gives ground, walls up')
    p.move('X2', r3(t0 + 0.15), [(1.75, 3.9)], 'run', tag='second defender collapses')
    p.move('X3', r3(t0 + 0.2), [(-1.2, 4.0)], 'run', tag='third defender collapses')
    p.act('X5', {'from': r3(end - 0.1), 'to': r3(end + 1.4), 'type': 'contest', 'face': 'O5'})
    p.act('X2', {'from': r3(end - 0.05), 'to': r3(end + 1.4), 'type': 'contest', 'face': 'O5'})
    p.shot('O5', r3(end + 0.2), make=False, three=False)
    return reg(p, branch='M8_BALL_STOPPER',
               taught=[{'x': 'X2', 't0': c, 't1': 30.0, 'why': 'help defender collapses on the forced drive (open teammate left behind)'},
                       {'x': 'X3', 't0': c, 't1': 30.0, 'why': 'help defender collapses on the forced drive'}])


def cut_and(pid, title, help_):
    p, c = shared(pid, title)
    tc = r3(c + 0.25)
    # O2: sell step up, then back-cut behind the digging defender
    p.move('O2', tc, [(5.45, 6.8)], 'adjust', dur=0.45, tag='sell step')
    e = p.move('O2', r3(tc + 0.4), [(4.2, 4.6), (2.4, 3.0), (1.1, 2.1)], 'sprint', vmax=5.2, tag='BACK-CUT behind the dig')
    p.mark('BACKDOOR_CUT', r3(tc + 0.4))
    p.move('X2', r3(tc + 1.15), [(3.85, 5.0), (3.25, 4.0), (2.85, 3.55)], 'run', vmax=4.6, tag='head turned: reacts late, trails the cutter')
    if not help_:
        rel = r3(tc + 1.2)
        cc = p.pass_('O5', 'O2', rel, style='bounce', lead=True, mark='assist')
        p.mark('BOUNCE_PASS', rel)
        p.layup('O2', cc, v_gather=2.3)
        return reg(p, branch='M8_READ_CUT',
                   taught=[{'x': 'X2', 't0': c, 't1': 30.0, 'why': 'the digging defender loses his man: back-cut'}])
    # READ 2: the low man steps over to stop the cutter -> the corner is open
    th = r3(tc + 0.7)
    p.move('X4', th, [(-2.6, 2.1), (-0.6, 2.2)], 'run', vmax=5.6, tag='steps over to stop the cutter')
    p.mark('HELP_STEPS_OVER', th)
    p.call(r3(th + 0.1), 'X4', 'HELP!')
    p.guard('X4', 'O2', r3(th + 0.6))
    rel = r3(tc + 1.5)
    cc = p.pass_('O5', 'O4', rel, style='overhead', arc=3.2, mark='skip')
    p.mark('SKIP_TO_CORNER', rel)
    p.move('O2', r3(e + 0.3), [(0.9, 1.6)], 'adjust', tag='finishes the cut under the rim')
    p.move('X4', r3(rel + 0.15), [(-5.9, 1.75)], 'sprint', vmax=5.8, tag='late closeout')
    p.guard('X4', 'O4', r3(rel + 0.15))
    p.act('O4', {'from': r3(cc - 0.1), 'to': r3(cc + 0.35), 'type': 'catchReady', 'face': 'rim'})
    p.shot('O4', r3(cc + 0.4), three=True, make=True)
    p.claim(type='open', player='O4', at='shot', min=2.0, says='the low man helped on the cutter: open corner three')
    return reg(p, branch='M8_READ_HELP',
               taught=[{'x': 'X2', 't0': c, 't1': 30.0, 'why': 'the digging defender loses his man: back-cut'},
                       {'x': 'X4', 't0': th, 't1': 30.0, 'why': 'help on the cutter leaves the corner shooter'}])


if __name__ == '__main__':
    fail()
    cut_and('m8-cut', 'Mindset EP08: read 1 - back-cut, bounce pass, layup', False)
    cut_and('m8-help', 'Mindset EP08: read 2 - help on the cutter, skip to the open corner three', True)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
