#!/usr/bin/env python3
"""E2A LEARN - 1-2-1-1 DIAMOND PRESS validator (2026-12-08, E2AL-005; reusable for E2AL-006). Engine-frame play JSON in.

Tactical rules of learn/lib/press.py, sampled at 50 Hz (coach frame sx = -x):
  safety deep     D5 (X5) is the deepest defender and deeper than the deepest attacker until a long pass / the press is
                  broken (marks 'long' or 'broken'), or until the ball reaches the frontcourt
  trap legal      during each trap: both trappers 0.75-1.6 m from the ball handler (pressure without contact) once set
                  (settle, default 0.6 s, after the trap starts), and the trappers within 1.7 m of each other (no gap to split)
  middle owned    during each trap, a non-trapping defender is in the middle lane (|sx| <= 2.6 m, from level with the ball
                  (+1 m) to 6.5 m down-court of it)
  basket          a defender is always closer to the attacked basket than every attacker except during a layup
Plays flagged learnMeta.flags.mistake are TEACHING MISTAKES: their failures are listed as expected, not as errors.
  python3 learn/lib/validate_press.py tactical/plays/e2al5-*.json [--json report.json]
"""
import json, math, sys
from validate import pos, holder_at

OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
RIM = (0.0, 1.575)


def coach(p):
    return (-p[0], p[1])


def check(pl, stops=('long', 'broken', 'beat')):
    R = []
    mistake = pl.get('learnMeta', {}).get('flags', {}).get('mistake')
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'expected_fail': bool(mistake) and not ok,
                                             'info': info})
    D = pl['duration']
    ts = [i * 0.02 for i in range(int(D / 0.02) + 1)]
    marks = pl.get('marks', {})
    stop = min([marks[k] for k in stops if k in marks] + [D])
    ev = pl.get('learnMeta', {}).get('events', [])
    inb = pl.get('inbound', {}).get('player')
    bad = []
    for t in ts:
        if t > stop:
            break
        h = holder_at(pl, t)
        if h and pos(pl, h, t)[1] < 14.0:
            break
        X = {x: coach(pos(pl, x, t)) for x in DEF}
        O = {o: coach(pos(pl, o, t)) for o in OFF}
        if X['X5'][1] > min(v[1] for k, v in X.items() if k != 'X5') + 0.3 or X['X5'][1] > min(v[1] for v in O.values()) + 0.3:
            bad.append(round(t, 2))
    ck('safety: D5 deepest defender and deeper than the deepest attacker', not bad, str(bad[:3]))
    for e in [e for e in ev if e['type'] == 'trap']:
        b, (d1, d2) = e['ball'], e['by']
        far, gap, mid = [], [], []
        for t in ts:
            if not (e['t'] + e.get('settle', 0.6) <= t <= e['until']):
                continue
            pb = coach(pos(pl, b, t))
            p1, p2 = coach(pos(pl, d1, t)), coach(pos(pl, d2, t))
            for p in (p1, p2):
                dd = math.dist(p, pb)
                if not 0.75 <= dd <= 1.6:
                    far.append((round(t, 2), round(dd, 2)))
            if math.dist(p1, p2) > 1.7:
                gap.append((round(t, 2), round(math.dist(p1, p2), 2)))
            if not any(abs(coach(pos(pl, x, t))[0]) <= 2.6 and pb[1] - 6.5 <= coach(pos(pl, x, t))[1] <= pb[1] + 1.0
                       for x in DEF if x not in (d1, d2)):
                mid.append(round(t, 2))
        ck(f"trap {d1}+{d2} on {b} @ {e['t']}: pressure without contact (0.75-1.6 m)", not far, str(far[:2]))
        ck(f"trap {d1}+{d2} on {b} @ {e['t']}: no gap to split (<= 1.7 m)", not gap, str(gap[:2]))
        ck(f"trap {d1}+{d2} on {b} @ {e['t']}: the middle lane is owned", not mid, str(mid[:3]))
    shots = [e for e in pl['ball'] if e['type'] in ('shot', 'layup')]
    bad = []
    for t in ts:
        if any(s['t0'] - 2.2 <= t for s in shots):
            break
        dx = min(math.dist(coach(pos(pl, x, t)), RIM) for x in DEF)
        do = min(math.dist(coach(pos(pl, o, t)), RIM) for o in OFF if o != inb or t > 3)
        if dx > do + 0.3:
            bad.append(round(t, 2))
    ck('basket: a defender is always nearer the basket than every attacker', not bad, str(bad[:3]))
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
    print(f"{len(allr) - nf - ne}/{len(allr)} press checks pass, {ne} expected fails in teaching-mistake plays, {nf} real fails")
    if out:
        json.dump({'pass': len(allr) - nf - ne, 'expected': ne, 'fail': nf, 'total': len(allr), 'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if nf else 0)
