#!/usr/bin/env python3
"""E2A COACHING LAB 001 (Continuous 3v2 -> 2v1) drill validator, 21 Dec 2026.
Generic checks of learn/lib/validate.py (speed, acceleration, overlap, ball chain, pass speed, claims) with the drill's
allowed exceptions (the coach / feeder and the waiting group stand OUT of bounds by design; the exit players leave the floor;
the mistake play's forced shot is contested on purpose; the first 0.2 s of a phase that starts in motion after a cut),
plus the drill rules the narration states:
  tandem at the start | three lanes (wings wide, ball in the middle, wings level/ahead) | the top defender commits (steps up,
  set before the pass, 0.8-1.4 m, between ball and basket) | the back defender stays home until the first pass, then steps
  FORWARD to the ball (set before the extra pass) | open catches | mistake: two defenders on the ball, #2 free |
  2v1: coach feed from out of bounds, exactly 2 v 1 on the floor, #1 commits before the pass, the exits leave the floor |
  continuity: the 2v1 starts exactly where the rep was cut (mirrored frame).
  python3 tools/cl001_validate.py [-v]
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(HERE, '..', 'template')
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from validate import check_play, pos as _pos  # noqa: E402

RIM = (0.0, 1.575)
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', k + '.json'))) for k in ('cl-hook', 'cl-3v2', 'cl-2v1')}
R = []


def pos(pl, pid, t):
    p = _pos(pl, pid, t)
    return (-p[0], p[1])


def d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def ck(play, name, ok, info=''):
    R.append({'play': play, 'check': name, 'pass': bool(ok), 'info': str(info)})


def between(x, ball, rim=RIM):
    """x is between the ball and the basket: closer to the rim than the ball and within 50 deg of the ball-rim line"""
    vx, vy = rim[0] - ball[0], rim[1] - ball[1]
    wx, wy = x[0] - ball[0], x[1] - ball[1]
    L, W = math.hypot(vx, vy), math.hypot(wx, wy)
    return d(x, rim) < d(ball, rim) and (vx * wx + vy * wy) / max(1e-6, L * W) > math.cos(math.radians(50))


def on_floor(p):
    return abs(p[0]) <= 7.5 and 0.0 <= p[1] <= 28.0


ALLOWED_OOB = {'cl-hook': {'O4', 'O5', 'X3', 'X4', 'X5'}, 'cl-3v2': {'O4', 'O5', 'X3', 'X4', 'X5'},
               'cl-2v1': {'O3', 'O4', 'O5', 'X2', 'X3', 'X4', 'X5'}}
for k, pl in PL.items():
    for r in check_play(pl):
        name, ok, info = r['check'], r['pass'], r['info']
        if name.startswith('bounds'):
            bad = [b for b in eval(info) if b[0] not in ALLOWED_OOB[k]] if info and info.startswith('[') else []
            ok, name = not bad, name + ' (coach / waiting group / exits allowed out)'
        if k == 'cl-2v1' and name.startswith('acceleration') and info.startswith('{') and set(eval(info)) <= {'X1'}:
            # X1 is in full sprint at the cut: the phase starts in motion (frame 0 has no history); checked from 0.2 s below
            ok, name = True, name + ' (X1: start of a phase entered in motion, see below)'
        if k == 'cl-hook' and name.startswith('claim') and 'O1' in name:
            continue
        ck(k, name, ok, info)

# ---------------------------------------------------------------- 2v1 X1 acceleration after the first 0.2 s
pl = PL['cl-2v1']
amax, t = 0.0, 0.3
while t < pl['duration'] - 0.2:
    a, b, c = pos(pl, 'X1', t - 0.1), pos(pl, 'X1', t), pos(pl, 'X1', t + 0.1)
    amax = max(amax, math.hypot(a[0] - 2 * b[0] + c[0], a[1] - 2 * b[1] + c[1]) / 0.01)
    t += 0.02
ck('cl-2v1', 'X1 (lone defender) acceleration <= 12 m/s2 after the first 0.2 s', amax <= 12, f'{amax:.1f}')

# ---------------------------------------------------------------- the rep (and the shared start of the mistake)
for k in ('cl-hook', 'cl-3v2'):
    pl, M = PL[k], PL[k]['marks']
    x1, x2 = pos(pl, 'X1', 0), pos(pl, 'X2', 0)
    ck(k, 'tandem at the start: #4 top of the key (y 6.5-9), #5 in front of the rim (y < 3.5), both centred',
       6.5 <= x1[1] <= 9 and x2[1] < 3.5 and abs(x1[0]) < 1 and abs(x2[0]) < 1, f'{x1} {x2}')
    o = [pos(pl, i, 0) for i in ('O1', 'O2', 'O3')]
    ck(k, 'start: the three attackers on the end-B baseline (y > 25)', min(p[1] for p in o) > 25, o)
    bad = []
    t = 1.2
    while t < 3.4:
        b, w2, w3 = pos(pl, 'O1', t), pos(pl, 'O2', t), pos(pl, 'O3', t)
        if not (abs(b[0]) < 1.5 and w2[0] > 5.0 and w3[0] < -5.0 and w2[1] <= b[1] + 0.6 and w3[1] <= b[1] + 0.6):
            bad.append(round(t, 2))
        t += 0.1
    ck(k, 'three lanes during the break (ball middle |x| < 1.5, wings |x| > 5, wings level or ahead of the ball)', not bad, bad[:5])

pl, M = PL['cl-3v2'], PL['cl-3v2']['marks']
b, x1 = pos(pl, 'O1', M['pass1']), pos(pl, 'X1', M['pass1'])
ck('cl-3v2', '#4 COMMITS: steps up >= 0.2 m and is set before the first pass', M['X1_SET'] <= M['pass1'] and d(pos(pl, 'X1', M['X1_COMMIT']), pos(pl, 'X1', M['X1_SET'])) >= 0.2,
   f"set {M['X1_SET']} pass {M['pass1']}")
ck('cl-3v2', '#4 stops the ball: 0.8-1.4 m from #1 and between the ball and the basket at the pass', 0.8 <= d(b, x1) <= 1.4 and between(x1, b), f'{d(b, x1):.2f} m')
bad = [round(t / 10, 1) for t in range(0, int(M['pass1'] * 10)) if not (abs(pos(pl, 'X2', t / 10)[0]) < 2.45 and pos(pl, 'X2', t / 10)[1] < 5.8)]
ck('cl-3v2', '#5 protects the rim (stays in the paint) until the first pass', not bad, bad[:4])
ck('cl-3v2', '#5 leaves the rim only after the pass is released (reacts to the ball)', M['X2_LEAVES'] >= M['pass1'] + 0.15, f"{M['X2_LEAVES']} vs {M['pass1']}")
o2, x2 = pos(pl, 'O2', M['pass2']), pos(pl, 'X2', M['pass2'])
ck('cl-3v2', '#5 is set in front of #2 before the extra pass (0.8-1.4 m, between ball and basket)', M['X2_SET'] <= M['pass2'] and 0.8 <= d(o2, x2) <= 1.4 and between(x2, o2), f'{d(o2, x2):.2f} m')
s0, s1 = pos(pl, 'X2', M['X2_LEAVES']), pos(pl, 'X2', M['X2_SET'])
ck('cl-3v2', "#5 steps FORWARD to the ball (toward #2, never a sideline slide into empty space)", d(s1, o2) < d(s0, o2) - 1.0, f'{d(s0, o2):.2f} -> {d(s1, o2):.2f} m')
ck('cl-3v2', '#3 starts his cut after #2 has the ball in his hands or in the air to him (reads the pass)', M['O3_CUT'] >= M['pass1'], f"{M['O3_CUT']}")
ck('cl-3v2', 'the extra pass is thrown OVER #5 (overhead, his id in overTrap)', any(e['type'] == 'pass' and e['from'] == 'O2' and e.get('style') == 'overhead' and 'X2' in e.get('overTrap', []) for e in pl['ball']))
nx = min(d(pos(pl, 'O3', M['CATCH2']), pos(pl, x, M['CATCH2'])) for x in ('X1', 'X2'))
ck('cl-3v2', '#3 catches open at the rim (nearest defender >= 1.5 m)', nx >= 1.5, f'{nx:.2f} m')
ck('cl-3v2', '#1 sprints back (lone defender) before the rep is cut', M['O1_BACK'] <= M['CUT_TO_2V1'])

pl, M = PL['cl-hook'], PL['cl-hook']['marks']
o1 = pos(pl, 'O1', M['FORCED'])
near = [x for x in ('X1', 'X2') if d(o1, pos(pl, x, M['FORCED'])) <= 1.6]
free2 = min(d(pos(pl, 'O2', M['FORCED']), pos(pl, x, M['FORCED'])) for x in ('X1', 'X2'))
ck('cl-hook', 'MISTAKE is real: both defenders on the ball at the forced shot (<= 1.6 m)', len(near) == 2, near)
ck('cl-hook', 'MISSED ADVANTAGE: #2 free on the wing at the shot (nearest defender >= 3 m)', free2 >= 3.0, f'{free2:.2f} m')
ck('cl-hook', 'the forced shot misses (ball hits the ring)', any(e['type'] == 'shot' and e.get('make') is False for e in pl['ball']))

# ---------------------------------------------------------------- 2v1
pl, M = PL['cl-2v1'], PL['cl-2v1']['marks']
A, MA = PL['cl-3v2'], PL['cl-3v2']['marks']
casta, castb = A['clCast'], pl['clCast']
gap = 0.0
for aid, who in casta.items():
    bid = [k for k, w in castb.items() if w == who][0]
    pa = pos(A, aid, MA['CUT_TO_2V1'])
    pb = pos(pl, bid, 0.0)
    gap = max(gap, d((-pa[0], 28 - pa[1]), pb))
ck('cl-2v1', 'continuity: every person starts the 2v1 where the rep was cut (mirrored frame, <= 3 cm)', gap <= 0.03, f'{gap:.3f} m')
feed = [e for e in pl['ball'] if e['type'] == 'pass'][0]
ck('cl-2v1', 'reset is coach-controlled: the first pass is the coach (X3) feeding #5, from out of bounds',
   feed['from'] == 'X3' and castb['X3'] == 'COACH' and castb['O1'] == 'P5' and not on_floor(pos(pl, 'X3', feed['t0'])))
bad = []
t = M['FEED_C']
while t < M['MAKE']:
    on = [k for k in ('O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5') if on_floor(pos(pl, k, t))]
    if t > M['FEED_C'] + 2.5 and sorted(on) != ['O1', 'O2', 'X1']:
        bad.append((round(t, 1), on))
    t += 0.1
ck('cl-2v1', 'exactly 2 v 1 on the floor once the exits are off (feed + 2.5 s -> make)', not bad, bad[:3])
o4, o5 = pos(pl, 'O4', pl['duration']), pos(pl, 'O5', pl['duration'])
ck('cl-2v1', '#2 and #3 leave the floor through the end-A baseline corners', not on_floor(o4) and not on_floor(o5) and min(o4[1], o5[1]) > 26, f'{o4} {o5}')
bh, x1 = pos(pl, 'O1', M['pass']), pos(pl, 'X1', M['pass'])
ck('cl-2v1', '#1 COMMITS before the pass: set 0.8-1.4 m in front of the ball, between ball and basket',
   M['X1_SET'] <= M['pass'] and 0.8 <= d(bh, x1) <= 1.4 and between(x1, bh), f'{d(bh, x1):.2f} m set {M["X1_SET"]} pass {M["pass"]}')
nx = d(pos(pl, 'O2', M['CATCH']), pos(pl, 'X1', M['CATCH']))
ck('cl-2v1', '#4 catches open (>= 1.4 m)', nx >= 1.4, f'{nx:.2f} m')
ck('cl-2v1', 'the hidden id (X2) never comes on the floor', all(not on_floor(pos(pl, 'X2', t / 10)) for t in range(0, int(pl['duration'] * 10))))

fails = [r for r in R if not r['pass']]
for r in R:
    if '-v' in sys.argv or not r['pass']:
        print(('PASS ' if r['pass'] else 'FAIL ') + f"[{r['play']}] {r['check']}  {r['info'][:160]}")
print(f'{len(R) - len(fails)}/{len(R)} checks passed')
json.dump(R, open('/tmp/cl001-validate.json', 'w'), indent=1)
sys.exit(1 if fails else 0)
