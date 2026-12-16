#!/usr/bin/env python3
"""E2A BASKETBALL - THE X-OUT (reel, 16 Dec 2026, from an owner Instagram reference: same concept, original E2A play).

Five-out, ball on the right wing (O2). O2 beats X2 baseline. X4 (the LOW MAN, guarding O4 in the LEFT corner) slides over
and meets the drive outside the restricted area: the layup is gone. O2 picks up and skips the ball to O4 in the left corner.

  xout-fault  (hook)  X3 stays glued to O3 on the wing (nobody rotates): O4 catches in the left corner, X4 is 6 m away ->
                       open corner three, make. "I stopped the layup... how is that three my fault?"
  xout        (lesson) X3 SINKS between O3 (wing) and O4 (corner) while the ball is still in O2's hands; the moment the pass
                       leaves, X3 closes out DOWN to the corner and X4 (who helped) sprints UP to the wing: the two paths
                       cross = the X. O4 swings to O3: X4 is already there (controlled closeout). X2 takes the driver.
  xout-read   (quiz)  same drive (X-out defence), held at the pick-up for the "what's your read?" freeze.

Built on learn/lib/helpkit.py (E2A Learn 009 help system: trap the box, sink, X-out, controlled closeouts).
Coach frame: x metres right of the basket line seen from half court, y from the baseline, rim (0, 1.575).
  python3 tactical/episodes/xout/plays_xout.py -> tactical/plays/xout-*.json + plays-index.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3  # noqa: E402
from helpkit import setup, drive_baseline, trap_box, closeout, smooth_tracks  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
ALL = {}
SPLIT = (-3.05, 5.0)          # X3 between the wing (O3) and the corner (O4)
CORNER_CO = (-5.85, 1.75)     # X3's closeout spot on O4 (left corner)
WING_CO = (-4.55, 5.95)       # X4's closeout spot on O3 (left wing)


def reg(p, end=None, taught=(), **meta):
    p.finish(end=end)
    d = p.to_dict()
    d['learnMeta']['taught'] = list(taught)
    keep = [e['player'] for e in d['ball'] if e['type'] == 'layup']
    smooth_tracks(d, keep=keep)
    ALL[p.pid] = {'title': p.title, 'duration': d.get('duration', p.END), 'marks': p.marks, 'calls': p.calls, **meta}
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def base(pid, title):
    p = setup(pid, title)
    p.hold_to(0.8)
    end = drive_baseline(p)
    trap_box(p, 1.05)                     # the low man stops the ball ("I stopped the layup")
    p.guard('X4', 'O2', 2.0)
    p.move('X1', 1.25, [(0.9, 7.05)], 'adjust', tag='stays home on his shooter')
    p.move('X5', 1.3, [(5.95, 2.0)], 'adjust', tag='stays home')
    return p, end


def fault():
    p, end = base('xout-fault', 'X-out hook: the low man helps, nobody rotates, open corner three')
    p.move('X3', 1.2, [(-4.65, 6.0)], 'adjust', tag='glued to the wing: no sink')
    t = r3(end + 0.2)
    c = p.pass_('O2', 'O4', t, style='overhead', arc=4.2, mark='kick')
    p.move('X4', t + 0.45, [(-3.4, 2.2)], 'sprint', vmax=5.6, tag='too late: 6 m to cover')
    p.guard('X4', 'O4', t + 0.45)
    p.guard('X2', 'O2', t + 0.55)
    p.move('X2', t + 0.55, [(2.45, 3.25), (2.0, 2.6)], 'shuffle', tag='takes the driver')
    p.shot('O4', r3(c + 0.55), three=True, make=True)
    p.claim(type='open', player='O4', at='shot', min=2.5, says='nobody rotated: the corner three is open')
    return reg(p, taught=[{'x': 'X4', 't0': r3(t), 't1': 30.0, 'why': 'the mistake the reel teaches: nobody rotated, the helper is 6 m from the corner'}])


def good(pid='xout', title='X-out: the wing defender takes the corner, the low man runs out to the wing', hold=None):
    p, end = base(pid, title)
    p.move('X3', 1.2, [SPLIT], 'shuffle', tag='sinks between two: wing and corner')
    p.mark('sink', 1.2)
    if hold:                               # quiz: the possession is held at the pick-up
        return reg(p, end=end + hold)
    t = r3(end + 0.2)
    c = p.pass_('O2', 'O4', t, style='overhead', arc=4.2, mark='kick')
    p.call(t - 0.3, 'X4', 'X-OUT!')
    closeout(p, 'X3', t + 0.05, CORNER_CO, chop=1.3)           # leaves on the pass: ball in the air
    p.move('X2', t + 0.55, [(2.45, 3.25), (2.0, 2.6)], 'shuffle', tag='takes the driver')
    p.move('X4', t + 0.3, [(-3.95, 5.55)], 'sprint', vmax=5.6, tag='X-out: low man to the wing')
    p.guard('X3', 'O4', t + 0.3)
    p.guard('X4', 'O3', t + 1.9)
    p.guard('X2', 'O2', t + 0.4)
    p.mark('xleave', t)
    t2 = r3(c + 1.1)
    c2 = p.pass_('O4', 'O3', t2, mark='swing')
    p.move('X4', max(t2 + 0.05, p.m['X4'].t + 0.02), [WING_CO], 'adjust', tag='closeout: chop steps')
    p.move('X3', t2 + 0.15, [(-4.6, 3.1)], 'shuffle', tag='jump to the ball')
    p.mark('covered', c2)
    return reg(p, end=c2 + 1.4)


if __name__ == '__main__':
    fault()
    good()
    good('xout-read', 'X-out quiz: the driver picks up, what is the read?', hold=1.6)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
