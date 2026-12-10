#!/usr/bin/env python3
"""E2A LEARN - 1-3-1 HALF-COURT TRAP validator (2026-12-10, E2AL-035; reusable by E2AL-036). Engine-frame play JSON in.
Rules = learn/lib/trap131.py (coach frame sx = -x, centre line y = 14, rim (0, 1.575)). Sampled at 50 Hz.

  frontcourt   every trap (learnMeta.events type 'trap') happens on a ball handler in the frontcourt (y < 14): the centre
               line is the extra defender (FIBA 30), never a backcourt trap in this lesson
  steer        (marks 'steer' .. 'trigger') the chaser X1 is on the ball's MIDDLE side (|sx| smaller than the ball's) and
               0.8-2.2 m from it: he turns the ball to the sideline, he does not trap or reach
  trap legal   from trap start + settle to its end: both trappers 0.75-1.6 m from the ball (pressure, no contact) and
               <= 1.7 m apart (no gap to split)
  support      SIDE trap: X3 owns the middle lane (closer to the middle than the ball by >= 1.8 m, y within -5.5 .. +0.8 m
               of the ball); X5 takes the pass DOWN THE LINE (ball side, |sx| >= 3.4, below the ball by >= 1.5 m);
               somebody within 3.0 m of the rim.
               CORNER trap: X3 within 2.2 m of the ball-side block (2.0, 1.9) (fronts the post); X1 on the ball side
               between the wing and the corner (|sx| >= 2.3, 3.4 <= y <= 8.2: denies the pass back out); someone within
               3.0 m of the rim (the weak wing).
  rim          while the ball is held by the offence in the frontcourt (before a steal / shot), the rim is never empty
               (defender <= 3.0 m) for more than 0.8 s, except for 1.8 s after a skip / reversal release (the long
               rotation the trap concedes; mark 'skip' or 'reverse')
Plays flagged learnMeta.flags.mistake are TEACHING MISTAKES: their failures are expected, listed, not errors.
  python3 learn/lib/validate_trap131.py tactical/plays/e2al35-*.json [--json report.json]
"""
import json, math, sys
from validate import pos, holder_at

OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
RIM = (0.0, 1.575)


def coach(p):
    return (-p[0], p[1])


def check(pl):
    R = []
    mistake = pl.get('learnMeta', {}).get('flags', {}).get('mistake')
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'expected_fail': bool(mistake) and not ok,
                                             'info': info})
    D = pl['duration']
    ts = [i * 0.02 for i in range(int(D / 0.02) + 1)]
    marks = pl.get('marks', {})
    ev = pl.get('learnMeta', {}).get('events', [])
    C = lambda k, t: coach(pos(pl, k, t))
    # steer
    if 'steer' in marks and 'trigger' in marks:
        bad = []
        for t in ts:
            if not marks['steer'] <= t <= marks['trigger']:
                continue
            h = holder_at(pl, t)
            if not h or h[0] != 'O':
                continue
            b, x1 = C(h, t), C('X1', t)
            if not (abs(x1[0]) <= abs(b[0]) + 0.05 and 0.8 <= math.dist(b, x1) <= 2.2):
                bad.append((round(t, 2), round(math.dist(b, x1), 2)))
        ck('steer: X1 on the middle side of the ball, 0.8-2.2 m (turns it, no reach)', not bad, str(bad[:3]))
    for e in [e for e in ev if e['type'] == 'trap']:
        b, (d1, d2) = e['ball'], e['by']
        kind = e.get('kind', 'R_SIDE')
        s = 1 if kind.startswith('R') else -1
        pb0 = C(b, e['t'] + e.get('settle', 0.6))
        ck(f"trap {d1}+{d2} @ {e['t']}: in the frontcourt (y < 14)", pb0[1] < 14.0, f'ball y {pb0[1]:.2f}')
        far, gap, sup = [], [], []
        for t in ts:
            if not (e['t'] + e.get('settle', 0.6) <= t <= e['until']):
                continue
            pb = C(b, t)
            p1, p2 = C(d1, t), C(d2, t)
            for p in (p1, p2):
                dd = math.dist(p, pb)
                if not 0.75 <= dd <= 1.6:
                    far.append((round(t, 2), round(dd, 2)))
            if math.dist(p1, p2) > 1.7:
                gap.append((round(t, 2), round(math.dist(p1, p2), 2)))
            rim = min(math.dist(C(x, t), RIM) for x in DEF) <= 3.0
            if 'SIDE' in kind:
                x3, x5 = C('X3', t), C('X5', t)
                mid = abs(x3[0]) <= abs(pb[0]) - 1.8 and pb[1] - 5.5 <= x3[1] <= pb[1] + 0.8
                line = x5[0] * s >= 3.4 and x5[1] <= pb[1] - 1.5
                if not (mid and line and rim):
                    sup.append((round(t, 2), 'mid' if not mid else ('line' if not line else 'rim')))
            else:
                x3, x1 = C('X3', t), C('X1', t)
                post = math.dist(x3, (2.0 * s, 1.9)) <= 2.2
                back = x1[0] * s >= 2.3 and 3.4 <= x1[1] <= 8.2
                if not (post and back and rim):
                    sup.append((round(t, 2), 'post' if not post else ('back' if not back else 'rim')))
        ck(f"trap {d1}+{d2} on {b} @ {e['t']}: pressure without contact (0.75-1.6 m)", not far, str(far[:2]))
        ck(f"trap {d1}+{d2} on {b} @ {e['t']}: no gap to split (<= 1.7 m)", not gap, str(gap[:2]))
        ck(f"trap {d1}+{d2} on {b} @ {e['t']}: support behind the trap ({'middle, line, rim' if 'SIDE' in kind else 'post, back, rim'})",
           not sup, str(sup[:3]))
    # rim
    stop = min([e['t0'] for e in pl['ball'] if e['type'] in ('shot', 'layup') or (e['type'] == 'pass' and e.get('intercept'))] + [D])
    rel = [marks[k] for k in marks if k.startswith('skip') or k.startswith('reverse')]
    run, worst = 0.0, (0.0, None)
    for t in ts:
        if t > stop:
            break
        h = holder_at(pl, t)
        hb = C(h, t) if h else None
        if any(r <= t <= r + 1.8 for r in rel) or (hb and hb[1] >= 14.0):
            run = 0.0
            continue
        if min(math.dist(C(x, t), RIM) for x in DEF) > 3.0:
            run += 0.02
            if run > worst[0]:
                worst = (run, round(t, 2))
        else:
            run = 0.0
    ck('rim: never empty for more than 0.8 s (defender <= 3.0 m; skip / reversal rotation 1.8 s)', worst[0] <= 0.8,
       f'longest gap {worst[0]:.2f} s ending {worst[1]}')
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
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'EXPECTED (teaching mistake) ' if r['expected_fail'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f"{len(allr) - nf - ne}/{len(allr)} trap checks pass, {ne} expected fails in teaching-mistake plays, {nf} real fails")
    if out:
        json.dump({'pass': len(allr) - nf - ne, 'expected': ne, 'fail': nf, 'total': len(allr), 'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if nf else 0)
