#!/usr/bin/env python3
"""E2A LEARN N05 - TRIPLE THREAT AND THE CATCH: READY TO SHOOT, DRIVE OR PASS (Level 1). V005 wave 2 (lessons2).

New plays:
  learn-n05-poor     the poor catch: O2 catches standing straight up, turned to the passer (no catch-ready, no square-up);
                     X2 steps up into him and reaches; no shot, no drive: the only option is the safe pass back to the top.
  learn-n05-travel   FIBA Art. 25 demonstration in a 5 v 5 picture: the rules4-travel footwork (catch, legal front pivot on
                     the left foot, then the pivot foot is lifted and put down again with the ball in both hands = TRAVEL),
                     with the eight other players standing in a five-out / man-to-man shell (the original is a 2-player
                     rules demo that the generic 5 v 5 validator rejects). Footwork keys (v33extra) are unchanged.
NEW -v005 copies (originals untouched):
  learn-n05-fake-v005   e2al20-fake: ball jump 28.3 m/s at the pull-up gather (the shooter turned from 'face ball' to 'face
                        rim' 0.25 s before the release) -> he faces the rim from 5.40 s; the pull-up was contested at
                        1.63 m -> X4 stays 0.55 m closer to his corner man, X3 trails 0.35 m further (both blended in).
  learn-n05-ex3-v005    e2al20-ex3: O3 open 1.74 m (limit 1.8) at the pull-up -> the nearest defender ends 0.15 m further.
  python3 learn/episodes/E2AL-N05/plays.py   (from template/)
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'E2AL-N03'))
from _kit5 import Registry, reg, copy5, blend_offset, r3  # noqa: E402
from helpkit import setup, spots  # noqa: E402

R = Registry()


def place(p, pos):
    for k, v in pos.items():
        p.m[k].wp = [[0.0, v[0], v[1]]]
        p.m[k].pos = v


def poor(pid='learn-n05-poor', title='E2AL-N05 mistake: a poor catch - standing straight, turned to the passer; the defender steps up and reaches, only a pass back'):
    p = setup(pid, title, ball='O1', key='TOP')
    place(p, spots('TOP'))
    t_sw = 0.9
    c = p.pass_('O1', 'O2', t_sw, mark='swing')
    p.shift(t_sw, 'R_WING', skip=('X2',))
    # no catch-ready: he waits upright, facing the passer, and keeps facing him after the catch
    p.act('O2', {'type': 'relax', 'face': 'O1', 'from': 0.0, 'to': r3(c + 1.3)})
    p.move('X2', r3(t_sw + 0.15), [(4.65, 6.0)], 'closeout', tag='steps up into him')
    p.act('X2', {'type': 'contest', 'face': 'O2', 'from': r3(c + 0.35), 'to': r3(c + 1.05)})
    p.mark('catch', c)
    p.mark('reach', r3(c + 0.35))
    rel = r3(c + 1.15)
    c2 = p.pass_('O2', 'O1', rel, mark='back', min_hold=1.0)
    p.shift(rel, 'TOP', skip=('X2',))
    p.move('X2', r3(rel + 0.15), [(4.0, 6.05)], 'shuffle', tag='back to his spot')
    p.claim(type='near', a='O2', b='X2', at='reach', max=1.0, says='his defender steps up and reaches')
    return reg(R, p, end=c2 + 1.0, lesson='E2AL-N05 triple threat')


def travel(d):
    d['branch'] = {'group': 'learn-n05'}
    d['players'] = [
        {'id': 'O1', 'team': 'O', 'role': 'Catches, pivots legally, then lifts and re-plants the pivot foot (travel)'},
        {'id': 'O2', 'team': 'O', 'role': 'Passer (top)'},
        {'id': 'O3', 'team': 'O', 'role': 'Right wing'},
        {'id': 'O4', 'team': 'O', 'role': 'Left corner'},
        {'id': 'O5', 'team': 'O', 'role': 'Right corner'},
        {'id': 'X1', 'team': 'X', 'role': 'Guards the catch (cushion)', 'guards': 'O1'},
        {'id': 'X2', 'team': 'X', 'role': 'Guards the passer', 'guards': 'O2'},
        {'id': 'X3', 'team': 'X', 'role': 'Gap', 'guards': 'O3'},
        {'id': 'X4', 'team': 'X', 'role': 'Help side', 'guards': 'O4'},
        {'id': 'X5', 'team': 'X', 'role': 'Help side', 'guards': 'O5'}]
    T = d['duration']
    # engine frame (x = -sx): O1 is the LEFT wing (sx -3.4), O2 the top
    static = {'O3': (-5.25, 6.55), 'O4': (6.85, 1.3), 'O5': (-6.85, 1.3),
              'X1': (2.45, 5.95), 'X2': (-0.35, 8.15), 'X3': (-3.85, 6.0), 'X4': (2.9, 2.6), 'X5': (-2.9, 2.6)}
    for k, (x, y) in static.items():
        d['tracks'][k] = [[0.0, x, y], [T, x, y]]
    for k in static:
        d['actions'][k] = [{'type': 'stance' if k.startswith('X') else 'face', 'face': 'ball', 'from': 0.0, 'to': T}]
    # the E2A Learn look of the other lesson plays (light attack kits): visual only, the footwork keys are unchanged
    d.update({'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2, 'courtLook': {'matte': 1.0, 'logoFlip': True, 'paint': 'rgba(11,28,61,0.45)'}, 'noCeiling': True})
    d['source'] = d.get('source', '') + ' | V005: placed in a 5 v 5 picture (eight static players added), footwork unchanged.'


def fake(d):
    for a in d['actions']['O3']:
        if a['type'] == 'face' and abs(a['from'] - 3.72) < 1e-6:
            a['to'] = 5.4
        if a['type'] == 'face' and abs(a['from'] - 5.64) < 1e-6:
            a['from'] = 5.4
    blend_offset(d, 'X4', 3.3, 4.3, 0.4, -0.4)      # stays closer to his corner man (engine frame)
    blend_offset(d, 'X3', 5.0, 5.8, 0.2, 0.3)       # trails further behind the pull-up


def ex3(d):
    t = d['marks']['shot']
    o = pos(d['tracks']['O3'], t)
    near = min((k for k in d['tracks'] if k.startswith('X')), key=lambda k: math.dist(o, pos(d['tracks'][k], t)))
    q = pos(d['tracks'][near], t)
    L = math.dist(o, q)
    blend_offset(d, near, t - 0.8, t - 0.2, (q[0] - o[0]) / L * 0.15, (q[1] - o[1]) / L * 0.15)
    d['v005']['moved'] = near


def pos(tr, t):
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
    return tr[-1][1], tr[-1][2]


def build():
    poor()
    copy5(R, 'rules4-travel', 'learn-n05-travel', 'E2AL-N05 travelling (FIBA Art. 25): legal front pivot, then the pivot foot is lifted and put back down (5 v 5 picture)',
          travel, 'the 2-player rules demo placed in a 5 v 5 shell so the generic validator applies; footwork keys unchanged')
    copy5(R, 'e2al20-fake', 'learn-n05-fake-v005', 'E2AL-N05 shot fake: the hard closeout bites, one strong first step, drive, pull-up',
          fake, 'ball 28.3 m/s at the pull-up gather -> faces the rim from 5.40 s; pull-up contested at 1.63 m -> X4 / X3 kept further (open)')
    d = copy5(R, 'e2al20-ex3', 'learn-n05-ex3-v005', 'E2AL-N05 controlled closeout takes the drive away: side step and pull-up',
              lambda d: d.setdefault('v005', {}), 'pending')
    ex3(d)
    d['v005']['fix'] = f"O3 open 1.74 m (limit 1.8) at the pull-up -> {d['v005']['moved']} ends 0.15 m further"
    d['notes'][-1] = d['notes'][-1].replace('pending', d['v005']['fix'])
    import json
    json.dump(d, open(os.path.join(HERE, '..', '..', '..', 'tactical', 'plays', d['id'] + '.json'), 'w'), indent=1)
    R.ALL[d['id']]['fix'] = d['v005']['fix']
    R.dump(os.path.join(HERE, 'plays-index.json'))
    return R.ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
