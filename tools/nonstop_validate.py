#!/usr/bin/env python3
"""E2A NONSTOP 3v2 -> 2v1 (26 Dec 2026): does the animation show the drill the voice describes?
    python3 tools/nonstop_validate.py [-v]      exit 1 when a rule fails
The 3v2 rep is cl2-rep (checked by tools/cl001v2_validate.py); this file checks the two continuations ns-2v1 and ns-lazy."""
import json, math, os, sys

T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'template')
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from validate import pos as _pos  # noqa: E402

RIM = (0.0, 1.575)
P = {k: json.load(open(f'{T}/tactical/plays/{k}.json')) for k in ('cl2-rep', 'ns-2v1', 'ns-lazy')}
M = {k: p['marks'] for k, p in P.items()}
R = []
at = lambda k, i, t: _pos(P[k], i, t)
d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
frange = lambda a, z, s=0.1: [a + s * i for i in range(int((z - a) / s) + 1)]


def ck(play, rule, ok, info=''):
    R.append((play, rule, bool(ok), str(info)))


def between(x, b):
    v, w = (RIM[0] - b[0], RIM[1] - b[1]), (x[0] - b[0], x[1] - b[1])
    return d(x, RIM) < d(b, RIM) and (v[0] * w[0] + v[1] * w[1]) / max(1e-6, math.hypot(*v) * math.hypot(*w)) > math.cos(math.radians(50))


rep, k = P['cl2-rep'], 'ns-2v1'
for k in ('ns-2v1', 'ns-lazy'):
    c = P[k]['clCast']
    ck(k, 'the shooter of the rep (#3) is the only defender; #4 and #5 (the old tandem) attack', c['X3'] == 3 and (c['O2'], c['O5']) == (rep['clCast']['X2'], rep['clCast']['X5']), c)
    s = M[k]['start']
    sh = at(k, 'X3', 0.05)
    ck(k, 'the shooter starts where his lay-up ended (under basket A, y > 24)', sh[1] > 24, sh)
    ck(k, 'the two who did not shoot (#1, #2) stay at basket A (y > 19 all play)', all(at(k, i, t)[1] > 19 for i in ('X1', 'X2') for t in frange(0, P[k]['duration'] - 0.05)))
m = M['ns-2v1']
ck('ns-2v1', 'the shooter gets back ahead of the ball before the pass', at('ns-2v1', 'X3', m['pass'] - 0.3)[1] < at('ns-2v1', 'O2', m['pass'] - 0.3)[1])
top = max(d(at('ns-2v1', 'X3', t), at('ns-2v1', 'X3', t + 0.1)) / 0.1 for t in frange(m['SPRINT'], m['X3_BACK'] - 0.1))
ck('ns-2v1', 'he SPRINTS (top speed 6-8 m/s)', 6.0 <= top <= 8.2, f'{top:.1f} m/s')
g = d(at('ns-2v1', 'O2', m['pass']), at('ns-2v1', 'X3', m['pass']))
ck('ns-2v1', 'COMMIT: the shooter is set 0.8-1.6 m from the ball, between ball and basket, before the pass', m['X3_SET'] <= m['pass'] + 0.05 and 0.8 <= g <= 1.6 and between(at('ns-2v1', 'X3', m['pass']), at('ns-2v1', 'O2', m['pass'])), f"set {m['X3_SET']} pass {m['pass']} gap {g:.2f} m")
ck('ns-2v1', '#5 catches open (over 1.8 m)', d(at('ns-2v1', 'O5', m['CATCH']), at('ns-2v1', 'X3', m['CATCH'])) >= 1.8, round(d(at('ns-2v1', 'O5', m['CATCH']), at('ns-2v1', 'X3', m['CATCH'])), 2))
ml = M['ns-lazy']
gap = d(at('ns-lazy', 'X3', ml['MAKE']), at('ns-lazy', 'O2', ml['MAKE']))
ck('ns-lazy', 'MISTAKE: at the lay-up the shooter is still beyond half court (over 12 m away)', gap > 12, f'{gap:.1f} m')
for p, rule, ok, info in R:
    if not ok or '-v' in sys.argv:
        print('PASS' if ok else 'FAIL', f'[{p}] {rule}  {info[:170]}')
print(f'{sum(x[2] for x in R)}/{len(R)} rules')
sys.exit(any(not x[2] for x in R))
