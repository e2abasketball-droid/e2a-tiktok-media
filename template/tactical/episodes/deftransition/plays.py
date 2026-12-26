#!/usr/bin/env python3
"""E2A_DEFENSIVE_TRANSITION_V001 (owner brief 26 Dec 2026, reference WhatsApp 20.38.56): every play of the reel.

Built on the E2A Learn transition kit (template/learn/lib/transition.py on manpress.py, the kit of E2AL-038 "Transition
Defense"): the attack (O = the white team that just got the ball) is scripted, the defence (X = the navy E2A team that
just lost it) runs the kit's transition rules with reaction lags and human speed limits. Both teams share the same speed
ceilings: a defender gets back by reacting sooner or by standing closer, never by running faster.

Kit frame: the attack goes to the y = 0 basket. The engine shoots only at the y = 0 basket, so the two plays that need the
missed shot (dt-watch: number two watches; dt-good: the same play done right) are built in the kit frame from the
rebound on, then MIRRORED (x -> -x, y -> 28 - y) and the shot is put in front of them (`with_shot`): in those two plays the
navy team shoots at the y = 0 basket and the break goes to the y = 28 end. The 3 v 2 plays and the foul play stay in the
kit frame (attack to y = 0).

  python3 template/tactical/episodes/deftransition/plays.py      -> template/tactical/plays/dt-*.json + plays-index.json
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'template', 'learn', 'lib'))
from playkit import r3, PLAYS_DIR  # noqa: E402
from transition import setup_tr  # noqa: E402

ALL = {}
L = 28.0


def reg(p, end=None, **meta):
    p.finish(end=end)
    p.defend()
    d = p.write()
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    return d


def face(p, pid, who, t0, t1):
    p.act(pid, {'type': 'face', 'face': who, 'from': r3(t0), 'to': r3(t1)})


# ------------------------------------------------------------------------------------------- the break after the miss
# kit frame, t = 0 = the rebound is in O5's hands under the far basket (y = 26.4). Navy was attacking there: X2 shot the
# three from the top of the key and is the highest navy player (the natural safety); X1 corner, X3 wing, X4 / X5 crashed.
OFF0 = {'O5': (0.6, 25.3), 'O4': (-2.0, 24.7), 'O3': (-4.6, 22.9), 'O2': (4.4, 22.6), 'O1': (1.6, 20.9)}
DEF0 = {'X2': (-0.3, 18.9), 'X1': (-6.3, 25.4), 'X3': (5.3, 22.0), 'X4': (-1.2, 24.9), 'X5': (-0.5, 26.1)}


def _break(pid, title):
    p = setup_tr(pid, title, off=OFF0, deff=DEF0, ball='O5')
    p.change(0.0, 'defensive rebound', by='O5')
    p.act('O5', {'type': 'chin', 'from': 0.0, 'to': 0.5})
    p.move('O1', 0.05, [(3.8, 22.3)], 'jog')                        # the guard turns and shows for the outlet
    c = p.pass_('O5', 'O1', 0.72, mark='outlet')
    p.run('O3', 0.18, [(-5.2, 18.0), (-5.2, 12.0), (-4.6, 7.4)], vmax=5.6, tag='lane')
    p.move('O4', 0.7, [(-1.0, 21.0), (-0.6, 16.5)], 'run', tag='trailer')
    p.move('O5', 1.1, [(0.4, 22.0)], 'jog')
    return p, c


def dt_watch():
    """MISTAKE: X2 watches his shot (1.35 s, arms up asking for the foul), the other four are behind the ball: the attack
    has the whole floor. O1 pushes, O2 and O3 run the lanes past X2. No finish (the far basket cannot shoot)."""
    p, c = _break('dt-watch-k', 'E2A Defensive Transition: number two watches the miss')
    p.run('O2', 0.12, [(5.4, 18.0), (3.4, 10.0), (1.9, 5.6), (1.2, 3.9)], vmax=5.6, tag='rim run')
    p.recognize(0.0, {'X2': 1.8, 'X1': 0.4, 'X3': 0.3, 'X4': 0.45, 'X5': 0.5})
    p.mode('X2', 'hold', 0.0)
    p.act('X2', {'type': 'call', 'from': 0.1, 'to': 1.5})             # both hands up: 'that was a foul'
    p.rim('X2', 1.8, d=2.2)
    p.stop('X3', 0.3, 'O1', front=2.0)                                  # someone takes the ball, nobody has the rim
    p.sprint('X1', 0.4, (-3.4, 10.0))
    p.sprint('X4', 0.45, (-0.6, 12.0))
    p.sprint('X5', 0.5, (0.8, 13.0))
    p.sprint('X1', 2.75, (-2.4, 6.0))                                   # still running, too late
    p.sprint('X4', 2.85, (-0.4, 7.0))
    p.sprint('X5', 2.95, (0.9, 8.5))
    e = p.drive('O1', c + 0.06, [(3.2, 18.2), (2.9, 16.4)], vmax=5.4, mark='push')
    c2 = p.pass_('O1', 'O2', e + 0.05, style='chest', lead=True, fl=0.95, mark='ahead')
    p.dribble('O2', max(c2 + 0.02, p.m['O2'].t), max(c2 + 0.02, p.m['O2'].t) + 0.8, [(0.8, 2.9)], 'jog')   # one bounce towards the empty rim (no travel)          # one bounce towards the empty rim (no travel)
    p.mark('react.X2', 1.8)
    p.claim_n(c2, 'open rim', 1, 0)
    p.flags['mistake'] = 'watching the shot'
    return reg(p, end=c2 + 0.7), e


def dt_good():
    """CORRECT: same miss, same attack. X2 reacts at once and is the first back (rim), X3 is next to the outlet and stops
    the ball, X1 / X4 / X5 sprint back through the middle and pick up the runners (cross-match), the trailer is found last."""
    p, c = _break('dt-good-k', 'E2A Defensive Transition: the same play, done right')
    p.run('O2', 0.12, [(5.4, 18.0), (3.4, 10.0)], vmax=5.6, tag='rim run')
    p.run('O2', 2.25, [(4.6, 6.6), (5.9, 3.4)], vmax=4.8, tag='fades to the corner: the rim is taken')
    p.recognize(0.0, {'X2': 0.2, 'X3': 0.25, 'X1': 0.3, 'X4': 0.3, 'X5': 0.5})
    p.rim('X2', 0.2, d=2.4)
    p.stop('X3', 0.25, 'O1', front=1.9)
    p.sprint('X1', 0.3, (-1.4, 8.0))
    p.sprint('X4', 0.3, (0.8, 9.5))
    p.sprint('X5', 0.5, (-0.2, 12.0))
    e = p.drive('O1', c + 0.06, [(3.0, 17.0), (2.8, 13.0)], vmax=5.2, mark='push')
    e = p.drive('O1', e + 0.02, [(3.2, 10.6), (3.9, 9.2)], vmax=2.6, mark='slow')
    p.mark('stopped', e)
    p.guard('X1', 'O3', 3.2)
    p.guard('X4', 'O2', 3.0)
    p.guard('X5', 'O4', 3.9)
    p.mark('organized', e + 0.9)
    return p, e


# ------------------------------------------------------------------------------------------- mirror + the missed shot
def mirror_play(d):
    """x -> -x, y -> 28 - y for every track; actions that face an angle turn by pi; the engine flags stay"""
    d = copy.deepcopy(d)
    for k, tr in d['tracks'].items():
        d['tracks'][k] = [[w[0], round(-w[1], 4), round(L - w[2], 4)] + w[3:] for w in tr]
    for k, acts in d.get('actions', {}).items():
        for a in acts:
            if isinstance(a.get('face'), (int, float)):
                a['face'] = round(a['face'] + math.pi, 4)
    d['coords'] = {**d.get('coords', {}), 'mirrored': 'x = -x, y = 28 - y (the break goes to the y = 28 end)'}
    return d


def shift(d, T):
    for k, tr in d['tracks'].items():
        d['tracks'][k] = [[round(w[0] + T, 4)] + w[1:] for w in tr]
    for e in d['ball']:
        for q in ('from', 'to', 't0', 't1'):
            if isinstance(e.get(q), (int, float)):
                e[q] = round(e[q] + T, 4)
    for k, acts in d.get('actions', {}).items():
        for a in acts:
            a['from'], a['to'] = round(a['from'] + T, 4), round(a['to'] + T, 4)
    d['marks'] = {k: round(v + T, 4) for k, v in d['marks'].items()}
    for c in d.get('claims', []):
        if 't' in c:
            c['t'] = round(c['t'] + T, 4)
    d['duration'] = round(d['duration'] + T, 4)


# before the miss (mirrored frame: navy attacks the y = 0 basket): where everybody is when X2 lets the ball go, and a
# few steps while the ball is in the air (bigs crash, the white bigs box out, X2 stays where he landed)
SHOT_T0, SHOT_FL, REB = 0.55, 1.25, 0.55          # X2 rises at 0.55 s, the ball reaches the rim 1.25 s later (48 deg, the refit's own timing), the rebound takes 0.55 s
PRE_OFF = {   # metres added to the mirrored start of the kit play at the release of the shot (the bigs crash, the white bigs box out)
    'X4': (0.5, 1.3), 'X5': (0.4, 0.9), 'O4': (0.3, 0.6), 'O5': (-0.3, 0.6), 'O1': (-0.2, 0.3)}


def with_shot(kit_dict, pid, title):
    d = mirror_play(kit_dict)
    T = round(SHOT_T0 + SHOT_FL + REB, 3)            # the kit play's t = 0 (rebound in O5's hands)
    shift(d, T)
    for k, tr in d['tracks'].items():
        start = [T, tr[0][1], tr[0][2]]
        ox, oy = PRE_OFF.get(k, (0.0, 0.0))
        pre = [[0.0, round(start[1] + ox, 4), round(start[2] + oy, 4)]]
        if ox or oy:
            pre.append([round(SHOT_T0 + 0.25, 4), pre[0][1], pre[0][2]])
        d['tracks'][k] = pre + [start] + [w for w in tr if w[0] > T + 1e-6]
    reb_from = round(SHOT_T0 + SHOT_FL, 4)
    first = d['ball'][0]
    assert first['type'] == 'hold' and first['player'] == 'O5', first
    first['from'] = T
    d['ball'] = [{'type': 'hold', 'player': 'X2', 'from': 0.0, 'to': SHOT_T0},
                 {'type': 'shot', 'player': 'X2', 't0': SHOT_T0, 't1': reb_from, 'make': False, 'hit': 0.12, 'hitLat': -0.25, 'three': True},
                 {'type': 'reb', 'player': 'O5', 't0': reb_from, 't1': T, 'H': 0.45}] + d['ball']
    acts = d.setdefault('actions', {})
    acts.setdefault('X2', []).insert(0, {'type': 'face', 'face': 'rim', 'from': round(SHOT_T0 + 0.6, 3), 'to': round(T + (1.35 if 'watch' in pid else 0.15), 3)})
    for k in ('O4', 'O5'):
        acts.setdefault(k, []).insert(0, {'type': 'boxout', 'face': 'rim', 'from': round(SHOT_T0 + 0.35, 3), 'to': round(reb_from - 0.1, 3)})
    for k in ('X4', 'X5'):
        acts.setdefault(k, []).insert(0, {'type': 'crash', 'face': 'rim', 'from': round(SHOT_T0 + 0.3, 3), 'to': round(reb_from, 3)})
    for k in ('O1', 'O2', 'O3', 'X1', 'X3'):
        acts.setdefault(k, []).insert(0, {'type': 'face', 'face': 'ball', 'from': 0.0, 'to': round(T, 3)})
    d['marks'].update({'shot': SHOT_T0, 'rim': reb_from, 'rebound': T, 'change': T})
    d['id'], d['title'] = pid, title
    d['notes'] = d.get('notes', []) + [f'kit play mirrored and shifted by {T} s; shot by X2 at the y = 0 basket, rebound O5 (with_shot)']
    json.dump(d, open(os.path.join(PLAYS_DIR, pid + '.json'), 'w'), indent=1)
    os.remove(os.path.join(PLAYS_DIR, kit_dict['id'] + '.json'))
    ALL[pid] = {'title': title, 'duration': d['duration'], 'marks': d['marks'], 'mirrored': True, 'shift': T}
    ALL.pop(kit_dict['id'], None)
    return d


# ------------------------------------------------------------------------------------------- 3 v 2 (kit frame)
def _three_on_two(pid, title):
    p = setup_tr(pid, title,
                 off={'O1': (0.4, 18.2), 'O2': (5.0, 17.2), 'O3': (-5.0, 17.6), 'O4': (3.6, 23.0), 'O5': (-3.0, 23.9)},
                 deff={'X1': (0.3, 11.6), 'X2': (0.6, 7.0), 'X3': (-2.0, 21.0), 'X4': (2.6, 21.6), 'X5': (-0.4, 23.8)}, ball='O1')
    p.change(0.0, 'turnover (three on two)', by='O1')
    p.run('O2', 0.1, [(5.1, 10.0), (4.9, 6.6)], vmax=5.6)
    p.run('O3', 0.15, [(-5.0, 10.0), (-4.9, 6.8)], vmax=5.6)
    p.move('O4', 0.4, [(2.6, 14.0)], 'run')
    p.move('O5', 0.5, [(-2.0, 15.0)], 'run')
    return p


def dt_flat(t_gap=None):
    """MISTAKE: the two who got back stand side by side at the free-throw line; O1 attacks the gap between them, both slide
    late and he is through: layup at an empty rim. The trailers are far behind."""
    p = setup_tr('dt-flat', 'E2A Defensive Transition: 3 v 2, two defenders side by side',
                 off={'O1': (0.4, 18.2), 'O2': (5.0, 17.2), 'O3': (-5.0, 17.6), 'O4': (3.6, 23.0), 'O5': (-3.0, 23.9)},
                 deff={'X1': (-1.6, 9.6), 'X2': (1.7, 9.4), 'X3': (-2.0, 21.0), 'X4': (2.6, 21.6), 'X5': (-0.4, 23.8)}, ball='O1')
    p.change(0.0, 'turnover (three on two)', by='O1')
    p.recognize(0.0, {'X1': 0.0, 'X2': 0.0, 'X3': 0.2, 'X4': 0.25, 'X5': 0.35})
    p.spot('X1', 0.0, (-1.45, 7.0), vmax=4.0)                       # both settle on the same line, a bit back
    p.spot('X2', 0.0, (1.5, 6.9), vmax=4.0)
    p.run('O2', 0.1, [(5.1, 10.0), (4.9, 6.6)], vmax=5.6)
    p.run('O3', 0.15, [(-5.0, 10.0), (-4.9, 6.8)], vmax=5.6)
    e2 = p.drive('O1', 0.2, [(0.3, 12.0), (0.15, 8.6), (0.1, 5.8), (0.2, 4.2)], vmax=5.2, mark='push')   # one push, no stop
    tg = t_gap if t_gap is not None else e2 - 1.4             # time O1 reaches y = 9.4 (measured on a first pass)
    p.mark('gap', tg)
    p.mode('X1', 'spot', tg + 0.05, at=(-0.75, 6.4), vmax=3.6, tau=0.22)   # late slides towards the gap: they do not meet
    p.mode('X2', 'spot', tg + 0.05, at=(0.8, 6.3), vmax=3.6, tau=0.22)
    p.mark('split', tg + 0.55)
    p.layup('O1', e2 - 0.05, finish=(0.5, 1.5))
    p.sprint('X3', 0.2, (-1.6, 6.0))
    p.sprint('X4', 0.25, (1.4, 7.2))
    p.sprint('X5', 0.35, (0.2, 11.0))
    p.move('O4', 0.4, [(2.6, 14.0)], 'run')
    p.move('O5', 0.5, [(-2.0, 15.0)], 'run')
    p.claim_n(1.2, '3 v 2', 3, 2)
    p.flags['mistake'] = 'flat'
    return reg(p)


def dt_tandem():
    """CORRECT: one up, one back. X1 (top) stops the ball at the free-throw line, X2 (bottom) protects the rim; on the
    pass to the wing X2 goes out and X1 drops inside; they buy time, the trailers arrive and match up: three on three."""
    p = _three_on_two('dt-tandem', 'E2A Defensive Transition: 3 v 2, one up one back')
    p.recognize(0.0, {'X1': 0.0, 'X2': 0.0, 'X3': 0.15, 'X4': 0.2, 'X5': 0.3})
    p.top('X1', 0.0, 'O1', front=1.9, ymin=5.9)
    p.rim('X2', 0.0, d=2.0)
    e = p.drive('O1', 0.2, [(0.3, 12.0), (0.2, 8.2)], vmax=5.2, mark='push')
    c = p.pass_('O1', 'O2', e + 0.15, mark='wing')
    p.stop('X2', e + 0.3, 'O2', front=1.1)
    p.rim('X1', e + 0.35, d=2.2)
    p.mark('trailers', c + 1.3)
    p.sprint('X3', 0.15, (-3.2, 6.0))
    p.sprint('X4', 0.2, (0.8, 9.2))
    p.sprint('X5', 0.3, (0.0, 12.0))
    p.guard('X3', 'O3', c + 0.9)
    p.guard('X4', 'O1', c + 0.8)
    c2 = p.pass_('O2', 'O1', c + 1.8, mark='back')
    p.guard('X2', 'O2', c2 - 0.2)
    p.claim_n(1.2, '3 v 2', 3, 2)
    return reg(p, end=c2 + 1.4)


# ------------------------------------------------------------------------------------------- the foul (kit frame)
def dt_foul():
    """DISRUPTIVE FOUL (FIBA 2026 Art. 37.1.1): O2 is away on the break with the ball, nobody between him and the basket;
    X4 arrives late from behind on his side and, with no play on the ball, puts his arm across him to stop the break.
    O2 loses his stride and picks the ball up. The whistle: the edit freezes there."""
    p = setup_tr('dt-foul', 'E2A Defensive Transition: grabbing to stop the break (disruptive foul)',
                 off={'O2': (2.6, 17.4), 'O1': (-1.4, 21.5), 'O3': (-5.0, 20.0), 'O4': (3.2, 24.0), 'O5': (-0.6, 25.0)},
                 deff={'X4': (1.0, 19.4), 'X1': (-0.4, 23.4), 'X2': (-3.6, 23.0), 'X3': (4.4, 24.6), 'X5': (0.8, 25.6)}, ball='O2')
    p.change(0.0, 'turnover (break away)', by='O2')
    p.recognize(0.0, {'X1': 0.4, 'X2': 0.4, 'X3': 0.5, 'X4': 99, 'X5': 0.6})
    e = p.drive('O2', 0.05, [(2.2, 13.0), (1.6, 9.6)], vmax=5.2, mark='push')
    p.track('X4', 0.0)
    p.move('X4', 0.0, [(1.6, 16.0), (2.05, 12.2), (2.25, 10.6)], 'sprint', vmax=5.9)
    p.sprint('X1', 0.4, (-0.6, 10.0))
    p.sprint('X2', 0.4, (-3.4, 11.0))
    p.sprint('X3', 0.5, (3.6, 12.0))
    p.sprint('X5', 0.6, (0.4, 14.0))
    p.run('O1', 0.3, [(-2.2, 14.0)], vmax=5.0)
    p.run('O3', 0.3, [(-4.8, 13.0)], vmax=5.0)
    tc = e - 0.25
    p.mark('contact', tc)
    p.act('X4', {'type': 'seal', 'from': r3(tc - 0.12), 'to': r3(tc + 0.5)})      # arm bar across him: no play on the ball
    p.act('O2', {'type': 'bump', 'from': r3(tc - 0.04), 'to': r3(tc + 0.36)})     # knocked off his stride
    p.act('O2', {'type': 'gather', 'from': r3(tc + 0.3), 'to': r3(e + 0.6)})      # picks the ball up
    p.flags['foul'] = 'disruptive (FIBA 2026 Art. 37.1.1)'
    return reg(p, end=e + 0.9)


def main():
    k, _ = dt_watch()
    with_shot(k, 'dt-watch', 'E2A Defensive Transition: number two watches the miss (mistake)')
    pk, _ = dt_good()
    k = reg(pk)
    with_shot(k, 'dt-good', 'E2A Defensive Transition: the same play, done right')
    d = dt_flat()
    tr = d['tracks']['O1']
    dt_flat(t_gap=next(w[0] for w in tr if w[2] <= 9.4))         # second pass with the measured time
    dt_tandem()
    dt_foul()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays:', ', '.join(sorted(ALL)))


if __name__ == '__main__':
    main()
