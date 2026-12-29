#!/usr/bin/env python3
"""E2AL-006 V7 build (owner review 29 Dec 2026; V6 = owner review 28 Dec), deterministic, from template/:
  1. the plays the owner corrected are rebuilt with plays.py (c5-r1 READ 1 right side, c7-reverse / c7-passive rotation
     + quick reversal, NEW c9-two-one chapter 9, p1-middle, p2-reversal); every other play is taken unchanged from the V5
     commit (V4 plays: shared-lib drift makes a full plays.py re-run change plays nobody asked to change);
  2. _v6_alive.py on ALL plays (owner rule: nobody freezes after a pass);
  3. plays-index.json updated.
  python3 learn/episodes/E2AL-006/_v6_build.py
"""
import importlib.util, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
V5 = 'ea5629dd'
sys.argv = ['x']
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location('plays6', os.path.join(HERE, 'plays.py'))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
idx = json.loads(subprocess.check_output(['git', 'show', f'{V5}:template/learn/episodes/E2AL-006/plays-index.json'], cwd=T))
for k in idx:
    js = subprocess.check_output(['git', 'show', f'{V5}:template/tactical/plays/{k}.json'], cwd=T)
    open(os.path.join(T, 'tactical', 'plays', k + '.json'), 'wb').write(js)
P.middle_play('e2al6-c5-r1', 'E2AL-006 middle read 1: advance the ball ahead (right sideline)', 'r1')
P.c7_reverse()
P.c7_reverse('e2al6-c7-passive', 'E2AL-006 mistake: side-to-side passing without purpose (8 seconds)', passive=True)
P.c9_two_one()
P.p1_middle()
P.p2_reversal()
# V7 (owner 29 Dec): the right trapper does NOT always jump the middle (reads 2 and 3 keep him on his side)
P.middle_play('e2al6-c5-r2', 'E2AL-006 middle read 2: space in front, attack with the dribble', 'r2')
P.middle_play('e2al6-c5-r3', 'E2AL-006 middle read 3: the defense collapses, reverse the ball', 'r3')
# p3 (V5 play, gate SAME_SPOT 6:25): O4 ran the same lane as O2 for 0.8 s -> O4 takes a lane 1.6 m wider toward the middle
# from 6.3 s (smooth min-jerk blend), same timing (engine x = -coach sx: +1.6 m coach = -1.6 engine)
f3 = os.path.join(T, 'tactical', 'plays', 'e2al6-p3-trap.json')
d3 = json.load(open(f3))
mj = lambda u: 0.0 if u <= 0 else 1.0 if u >= 1 else u ** 3 * (10 - 15 * u + 6 * u * u)
tr4 = d3['tracks']['O4']
def _at(t):
    for a_, b_ in zip(tr4, tr4[1:]):
        if a_[0] <= t <= b_[0]:
            f = (t - a_[0]) / max(1e-9, b_[0] - a_[0])
            return a_[1] + (b_[1] - a_[1]) * f, a_[2] + (b_[2] - a_[2]) * f
    return (tr4[0][1], tr4[0][2]) if t < tr4[0][0] else (tr4[-1][1], tr4[-1][2])
# O4 trails O2 by 0.7 s instead (delay blended in over 5.6-8.6 s): the two never share the lane, same route
d3['tracks']['O4'] = [[round(t, 4), *[round(v, 4) for v in _at(t - 0.7 * mj((t - 5.6) / 3.0))]] for t in [i * 0.04 for i in range(int(d3['duration'] / 0.04) + 1)]]
json.dump(d3, open(f3, 'w'), indent=1)
idx.update(P.ALL)
json.dump(idx, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
import _v6_alive, _v7_post  # noqa: E402
for k in idx:
    lg = _v6_alive.process(k)
    lp = _v7_post.process(k)
    print(f'{k:22s} rebuilt={k in P.ALL!s:5s} alive fixes {len(lg)}  v7 post: {"; ".join(lp)}')
