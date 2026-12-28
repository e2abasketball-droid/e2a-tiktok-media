#!/usr/bin/env python3
"""E2A LEARN - 2-2-1 PRESS validator (2026-12-08, E2AL-010; reusable for E2AL-011). Engine-frame play JSON in.

All checks of validate_press.py (safety deepest, trap legal 0.75-1.6 m / no gap / middle owned, basket protected) plus
the 2-2-1 line rules, sampled at 50 Hz (coach frame sx = -x), while the ball is in the backcourt and before the marks
'middle', 'long', 'broken' or 'zone23':
  front connected   X1-X2 never more than 6.5 m apart (two front-liners close enough to help each other)
  lines             no second-liner (X3, X4) higher up the floor than BOTH front-liners (+0.5 m) unless he is a trapper
  trap timing       the second-line trapper is not within 2.2 m of the ball handler earlier than 0.9 s before the trap
                    (arrive with the dribble, not before)
Plays flagged learnMeta.flags.mistake are TEACHING MISTAKES: their failures are listed as expected, not as errors.
  python3 learn/lib/validate_press221.py tactical/plays/e2al10-*.json [--json report.json]
"""
import json, math, sys
from validate import pos, holder_at
from validate_press import check as check_press, coach


def check(pl):
    # V9: D5 now plays close to the 5; after a FORWARD pass the safety is the stopper by rule (the weak second-liner takes
    # the basket), so 'safety deepest' ends at that release too
    R = check_press(pl, stops=('long', 'broken', 'beat', 'forward'))
    mistake = pl.get('learnMeta', {}).get('flags', {}).get('mistake')
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'expected_fail': bool(mistake) and not ok, 'info': info})
    D = pl['duration']
    marks = pl.get('marks', {})
    stop = min([marks[k] for k in ('middle', 'long', 'broken', 'zone23', 'beat', 'steal') if k in marks] + [D])
    ev = pl.get('learnMeta', {}).get('events', [])
    traps = [e for e in ev if e['type'] == 'trap']
    wide, high = [], []
    t = 0.0
    while t <= stop:
        h = holder_at(pl, t)
        if h and pos(pl, h, t)[1] < 14.0:
            break
        X = {x: coach(pos(pl, x, t)) for x in ['X1', 'X2', 'X3', 'X4', 'X5']}
        if math.dist(X['X1'], X['X2']) > 6.5:
            wide.append((round(t, 2), round(math.dist(X['X1'], X['X2']), 2)))
        trappers = {x for e in traps if e['t'] - 1.0 <= t <= e['until'] + 0.6 for x in e['by']}
        for s in ('X3', 'X4'):
            if s not in trappers and X[s][1] > max(X['X1'][1], X['X2'][1]) + 0.5:
                high.append((round(t, 2), s))
        t += 0.02
    ck('2-2-1: front line connected (X1-X2 <= 6.5 m)', not wide, str(wide[:2]))
    ck('2-2-1: second line stays behind the front line', not high, str(high[:2]))
    for e in traps:
        sec = [x for x in e['by'] if x in ('X3', 'X4', 'X5')]
        if not sec:
            continue
        s = sec[0]
        early = []
        t = max(0.0, e['t'] - 3.0)
        while t < e['t'] - 0.9:
            if math.dist(coach(pos(pl, s, t)), coach(pos(pl, e['ball'], t))) < 2.2:
                early.append(round(t, 2))
            t += 0.02
        ck(f"2-2-1: trap {'+'.join(e['by'])} @ {e['t']}: arrives with the dribble (not early)", not early, str(early[:2]))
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
    print(f"{len(allr) - nf - ne}/{len(allr)} 2-2-1 checks pass, {ne} expected fails in teaching-mistake plays, {nf} real fails")
    if out:
        json.dump({'pass': len(allr) - nf - ne, 'expected': ne, 'fail': nf, 'total': len(allr), 'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if nf else 0)
