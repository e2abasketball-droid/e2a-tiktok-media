#!/usr/bin/env python3
"""E2A COACHING LAB 001 V002: does the animation show the drill that the voice and the drill guide describe?

    python3 tools/cl001v2_validate.py [-v]        exit code 1 when a rule fails

Reads the five plays (template/tactical/plays/cl2-*.json), not the bodies: feet, hands and ball are judged by tools/gev2/qc/run.py."""
import json, math, os, sys

T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'template')
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from validate import pos as _pos  # noqa: E402

RIM = (0.0, 1.575)
P = {k: json.load(open(f'{T}/tactical/plays/cl2-{k}.json')) for k in ('hook', 'space', 'early', 'rep', '2v1')}
M = {k: p['marks'] for k, p in P.items()}
R = []
at = lambda k, i, t: _pos(P[k], i, t)
d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
near = lambda k, i, t, ds: min(d(at(k, i, t), at(k, x, t)) for x in ds)


def ck(play, rule, ok, info=''):
    R.append((play, rule, bool(ok), str(info)))


def between(x, b):
    v, w = (RIM[0] - b[0], RIM[1] - b[1]), (x[0] - b[0], x[1] - b[1])
    return d(x, RIM) < d(b, RIM) and (v[0] * w[0] + v[1] * w[1]) / max(1e-6, math.hypot(*v) * math.hypot(*w)) > math.cos(math.radians(50))


frange = lambda a, z, s=0.1: [a + s * i for i in range(int((z - a) / s) + 1)]
TANDEM = ('X2', 'X5')

for k in ('hook', 'space', 'early', 'rep'):
    s = M[k]['start']
    o = {i: at(k, i, s - 0.3) for i in ('O1', 'O2', 'O3')}
    ck(k, 'the three start on the half-court line (y 13-15.5), ball in the middle, wings wide (|x| > 5)', all(13 <= q[1] <= 15.5 for q in o.values()) and abs(o['O1'][0]) < 1.5 and o['O2'][0] * o['O3'][0] < 0 and min(abs(o['O2'][0]), abs(o['O3'][0])) > 5, o)
    a, b = at(k, 'X2', s - 0.3), at(k, 'X5', s - 0.3)
    ck(k, 'tandem: #4 at the top (y 6-9.5), #5 in front of the rim (y < 4), both in the middle', 6 <= a[1] <= 9.5 and b[1] < 4 and abs(a[0]) < 1.2 and abs(b[0]) < 1.2, (a, b))
for k in ('early', 'rep'):
    gap = max(d(at(k, i, t), at('rep', i, t)) for i in ('O1', 'O2', 'O3', 'X2', 'X5') for t in frange(4.4, 5.4))
    ck(k, 'error and correction begin the same way (first 0.8 s within 0.6 m)', gap <= 0.6, f'{gap:.2f} m')

m = M['hook']
ck('hook', 'the mistake is real: both defenders within 1.7 m of the shooter', all(d(at('hook', 'O1', m['FORCED']), at('hook', x, m['FORCED'])) <= 1.7 for x in TANDEM), [round(d(at('hook', 'O1', m['FORCED']), at('hook', x, m['FORCED'])), 2) for x in TANDEM])
ck('hook', 'the advantage is wasted: #2 has nobody within 2.5 m', near('hook', 'O2', m['FORCED'], TANDEM) >= 2.5, round(near('hook', 'O2', m['FORCED'], TANDEM), 2))

t = M['space']['tight']
g = d(at('space', 'O1', t), at('space', 'O2', t))
ck('space', 'TOO CLOSE: wing and ball less than 3 m apart, #4 can guard both (within 2.6 m of each)', g < 3 and max(d(at('space', 'X2', t), at('space', i, t)) for i in ('O1', 'O2')) < 2.6, f'{g:.2f} m')
bad = [round(t, 1) for t in frange(M['rep']['start'], M['rep']['pass1']) for i in ('O2', 'O3') if abs(at('rep', i, t)[0]) < 4]
ck('rep', 'the wings keep their lanes until the first pass (|x| > 4)', not bad, bad)

e, r = M['early'], M['rep']
ge, gr = d(at('early', 'O1', e['pass1']), at('early', 'X2', e['pass1'])), d(at('rep', 'O1', r['pass1']), at('rep', 'X2', r['pass1']))
ck('early', 'TOO EARLY: at the pass #4 is not on the ball (over 1.7 m, and at least 0.5 m further than in the right rep)', ge > 1.7 and ge - gr > 0.5, f'{ge:.2f} m against {gr:.2f} m')
ck('early', 'the defence recovers: #5 stands in front of #2, #4 is back in the paint', near('early', 'O2', e['X5_SET'], ['X5']) <= 1.7 and between(at('early', 'X5', e['X5_SET']), at('early', 'O2', e['X5_SET'])) and d(at('early', 'X2', e['X5_SET']), RIM) < 3.5, (at('early', 'X5', e['X5_SET']), at('early', 'X2', e['X5_SET'])))
ck('rep', 'COMMIT: #4 is set 0.8-1.5 m from the ball, between ball and basket, BEFORE the pass', r['X4_SET'] <= r['pass1'] and 0.8 <= gr <= 1.5 and between(at('rep', 'X2', r['pass1']), at('rep', 'O1', r['pass1'])), f'{gr:.2f} m')
ck('rep', 'he came to the ball himself (at least 0.2 m forward)', d(at('rep', 'X2', r['X4_COMMIT']), RIM) + 0.2 <= d(at('rep', 'X2', r['X4_SET']), RIM), f"{d(at('rep', 'X2', r['X4_COMMIT']), RIM):.2f} -> {d(at('rep', 'X2', r['X4_SET']), RIM):.2f} m from the rim")
ck('rep', '#5 leaves the rim only after the pass has left', r['X5_LEAVES'] > r['pass1'], (r['X5_LEAVES'], r['pass1']))
ck('rep', '#5 is on the new ball before the second pass', r['X5_SET'] <= r['pass2'] and near('rep', 'O2', r['pass2'], ['X5']) <= 1.7, round(near('rep', 'O2', r['pass2'], ['X5']), 2))
ck('rep', '#2 catches open (over 2 m)', near('rep', 'O2', r['CATCH1'], TANDEM) >= 2, round(near('rep', 'O2', r['CATCH1'], TANDEM), 2))
ck('rep', '#3 cuts after the first pass and catches open (over 1.4 m)', r['O3_CUT'] >= r['pass1'] and near('rep', 'O3', r['CATCH2'], TANDEM) >= 1.4, round(near('rep', 'O3', r['CATCH2'], TANDEM), 2))

c, who = M['2v1'], {v: k for k, v in P['2v1']['clCast'].items()}
ck('2v1', 'the same people: #4 and #5 (the old defenders) attack, #1 (the passer) defends', (P['rep']['clCast']['X2'], P['rep']['clCast']['X5'], P['rep']['clCast']['O1']) == (P['2v1']['clCast']['O2'], P['2v1']['clCast']['O5'], P['2v1']['clCast']['X1']), P['2v1']['clCast'])
on = lambda q: abs(q[0]) <= 7.5 and 0 <= q[1] <= 14
bad = [(round(t, 1), i) for t in frange(c['BH_STOP'] - 0.8, c['MAKE']) for i in who.values() if i not in ('O2', 'O5', 'X1') and i not in P['2v1'].get('clHidden', []) and on(at('2v1', i, t)) and near('2v1', i, t, ['O2', 'O5', 'X1']) < 2]
ck('2v1', 'two against one: nobody else within 2 m of the play', not bad, bad[:4])
ck('2v1', '#1 runs back ahead of the ball', all(at('2v1', 'X1', t)[1] < at('2v1', 'O2', t)[1] for t in frange(c['start'], c['pass'])))
g = d(at('2v1', 'O2', c['pass']), at('2v1', 'X1', c['pass']))
ck('2v1', 'COMMIT again: #1 is set 0.8-1.5 m from the ball, between ball and basket, before the pass', c['X1_SET'] <= c['pass'] and 0.8 <= g <= 1.5 and between(at('2v1', 'X1', c['pass']), at('2v1', 'O2', c['pass'])), f'{g:.2f} m')
ck('2v1', '#5 catches open (over 1.8 m)', near('2v1', 'O5', c['CATCH'], ['X1']) >= 1.8, round(near('2v1', 'O5', c['CATCH'], ['X1']), 2))

for p, rule, ok, info in R:
    if not ok or '-v' in sys.argv:
        print('PASS' if ok else 'FAIL', f'[{p}] {rule}  {info[:170]}')
print(f'{sum(x[2] for x in R)}/{len(R)} rules')
sys.exit(any(not x[2] for x in R))
