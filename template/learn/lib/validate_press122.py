#!/usr/bin/env python3
"""E2A LEARN - 1-2-2 PRESS validator (2026-12-09, E2AL-025; reusable for E2AL-026). Engine-frame play JSON in.

The checks of validate_press.py that apply to every zone press (trap legal 0.75-1.6 m / no gap / middle owned, basket
protected; its 'D5 deepest' check is replaced: in the 1-2-2 either back-liner can be the safety) plus the 1-2-2 rules,
sampled at 50 Hz (coach frame sx = -x) while the ball is in the backcourt, before the marks 'long', 'broken', 'zone32',
'beat', 'steal':
  safety       the deepest defender is a back-liner (X4 / X5) and he is deeper than the deepest attacker (+0.3 m)
  stagger      the back line is never flat: |y(X4) - y(X5)| >= 1.5 m (a diagonal swap passes level for < 0.6 s: allowed)
  lines        no back-liner higher up the floor than BOTH wings (+0.3 m) unless the ball is caught in the middle
               (mark 'middle': the nearest back steps up by rule)
  middle       from the first catch, a defender who is not guarding the ball (> 2.2 m from it) is in the middle lane
               (|sx| <= 2.6 m, from 1 m above the ball to 6.5 m below it); a ball caught IN the middle lane needs a
               defender in front of it (<= 2.5 m) instead
  8 s          (plays where the offence crosses) the ball is in the frontcourt <= 8 s after the inbound catch (FIBA)
  trap timing  the wing trapper is not within 2.2 m of the ball handler earlier than 0.9 s before the trap
Plays flagged learnMeta.flags.mistake are TEACHING MISTAKES: their failures are listed as expected, not as errors.
  python3 learn/lib/validate_press122.py tactical/plays/e2al25-*.json [--json report.json]
"""
import json, math, sys
from validate import pos, holder_at
from validate_press import check as check_press, coach

DEF = ['X1', 'X2', 'X3', 'X4', 'X5']
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']


def check(pl):
    R = [r for r in check_press(pl) if not r['check'].startswith('safety')]
    mistake = pl.get('learnMeta', {}).get('flags', {}).get('mistake')
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'expected_fail': bool(mistake) and not ok, 'info': info})
    D = pl['duration']
    marks = pl.get('marks', {})
    stop = min([marks[k] for k in ('long', 'broken', 'zone32', 'beat', 'steal') if k in marks] + [D])
    tmid = marks.get('middle', 1e9)
    tcatch = marks.get('inbound_c', marks.get('catch', 1e9))
    ev = pl.get('learnMeta', {}).get('events', [])
    traps = [e for e in ev if e['type'] == 'trap']
    deep, flat, high, mid = [], [], [], []
    t = 0.0
    while t <= stop:
        h = holder_at(pl, t)
        if h and pos(pl, h, t)[1] < 14.0:
            break
        X = {x: coach(pos(pl, x, t)) for x in DEF}
        O = {o: coach(pos(pl, o, t)) for o in OFF}
        dx = min(DEF, key=lambda x: X[x][1])
        if dx not in ('X4', 'X5') or X[dx][1] > min(v[1] for v in O.values()) + 0.3:
            deep.append((round(t, 2), dx))
        if abs(X['X4'][1] - X['X5'][1]) < 1.5:
            flat.append((round(t, 2), round(abs(X['X4'][1] - X['X5'][1]), 2)))
        elif flat and len(flat) * 0.02 < 0.6 and flat[-1][0] > t - 0.05:
            flat = []                     # a short level moment of a diagonal swap (in transit), not a flat back line
        if t < tmid:
            for b in ('X4', 'X5'):
                if X[b][1] > max(X['X2'][1], X['X3'][1]) + 0.3:
                    high.append((round(t, 2), b))
        if h and t >= tcatch + 0.6 and pos(pl, h, t)[1] < 28.0 and h in OFF:
            pb = coach(pos(pl, h, t))
            stopper = abs(pb[0]) <= 2.6 and any(X[x][1] < pb[1] and math.dist(X[x], pb) <= 2.5 for x in DEF)  # ball IN the middle, stopped in front
            if not stopper and not any(abs(X[x][0]) <= 2.6 and pb[1] - 6.5 <= X[x][1] <= pb[1] + 1.0 and math.dist(X[x], pb) > 2.2 for x in DEF):
                mid.append(round(t, 2))
        t += 0.02
    # FIBA 8 s: from the first control in the backcourt (the inbound catch) to the ball in the frontcourt
    t0c = marks.get('inbound_c')
    if t0c is not None:
        tx, t = None, t0c
        while t <= D:
            h = holder_at(pl, t)
            if h in OFF and pos(pl, h, t)[1] < 14.0:
                tx = t
                break
            t += 0.02
        if tx is not None:
            ck('FIBA 8 s: the ball reaches the frontcourt within 8 s of the inbound catch', tx - t0c <= 8.0, f'{tx - t0c:.2f} s')
    ck('1-2-2: the deepest defender is a back-liner, deeper than every attacker', not deep, str(deep[:2]))
    ck('1-2-2: back line staggered (never flat, |dy| >= 1.5 m)', not flat, str(flat[:2]))
    ck('1-2-2: back line stays behind the wings', not high, str(high[:2]))
    ck('1-2-2: the middle lane is owned from the first catch', not mid, str(mid[:3]))
    for e in traps:
        sec = [x for x in e['by'] if x in ('X2', 'X3', 'X4', 'X5')]
        if not sec:
            continue
        s = sec[0]
        early = []
        t = max(0.0, e['t'] - 3.0)
        while t < e['t'] - 0.9:
            if math.dist(coach(pos(pl, s, t)), coach(pos(pl, e['ball'], t))) < 2.2:
                early.append(round(t, 2))
            t += 0.02
        ck(f"1-2-2: trap {'+'.join(e['by'])} @ {e['t']}: arrives with the dribble (not early)", not early, str(early[:2]))
    return R


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    args = [a for a in args if a != out]
    allr = []
    for f in args:
        allr += check(json.load(open(f)))
    nf = sum(1 for r in allr if not r['pass'] and not r['expected_fail'])
    ne = sum(1 for r in allr if r['expected_fail'])
    for r in allr:
        if not r['pass']:
            print(('EXPECTED (teaching mistake) ' if r['expected_fail'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f"{len(allr) - nf - ne}/{len(allr)} 1-2-2 checks pass, {ne} expected fails in teaching-mistake plays, {nf} real fails")
    if out:
        json.dump({'pass': len(allr) - nf - ne, 'expected': ne, 'fail': nf, 'total': len(allr), 'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if nf else 0)
