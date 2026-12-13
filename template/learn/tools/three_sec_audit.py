#!/usr/bin/env python3
"""E2A three-second audit (2026-12-13, E2AL-011 V3, audit finding S-3SEC / rule SYS-1). Detects, never edits.

An attacker may not stay in the opponents' restricted area (FIBA lane: |x| < 2.45, y < 5.8 from the attacked baseline)
for more than 3 s while his team controls a live ball in the FRONT court. The count only runs while the ball is in the
front court (the ball's position, holder or pass line, is past the half line, y < 14); it stops when a shot / layup is
released (the ball is no longer controlled) and when the ball goes back over the half line.

  python3 learn/tools/three_sec_audit.py tactical/plays/x.json [...] [--json out.json]
  exit 1 if any FAIL (> 2.8 s, SYS-1); WARN from 2.5 s. Lane = |x| <= 2.60, y <= 5.95 (SYS-1 margin for the feet).
"""
import json, math, sys

HALF = 14.0
LANE_X, LANE_Y = 2.60, 5.95   # SYS-1: FIBA lane |x| <= 2.45, y <= 5.80 (lines belong to it) + 0.15 m for the feet
DT = 0.02
FAIL, WARN = 2.8, 2.5          # SYS-1: FAIL above 2.8 s (margin on the 3.0 s rule)


def pos(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])
    return tr[-1][1], tr[-1][2]


def ball_state(play, t):
    """(ball xy or None, controlled) at t"""
    for ev in play['ball']:
        if ev['type'] == 'hold' and ev['from'] <= t < ev['to']:
            return pos(play['tracks'][ev['player']], t), True
        if ev['type'] == 'pass' and ev['t0'] <= t < ev['t1']:
            a = pos(play['tracks'][ev['from']], ev['t0'])
            b = pos(play['tracks'][ev['to']], ev['t1'])
            u = (t - ev['t0']) / max(1e-9, ev['t1'] - ev['t0'])
            return (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])), not ev.get('intercept')
        if ev['type'] in ('shot', 'layup', 'reb') and ev.get('t0', ev.get('from', 0)) <= t < ev.get('t1', ev.get('to', 0)):
            return None, False
    return None, False


def audit(path):
    play = json.load(open(path))
    off = [p['id'] for p in play['players'] if p['team'] == 'O']
    holders = {ev.get('player') for ev in play['ball'] if ev['type'] == 'hold'}
    if not off or not (holders & set(off)):
        return []
    out, run = [], {p: None for p in off}
    t, end = 0.0, play['duration']
    while t <= end + 1e-9:
        b, ctl = ball_state(play, t)
        live = ctl and b is not None and b[1] < HALF
        for p in off:
            x, y = pos(play['tracks'][p], t)
            inside = abs(x) <= LANE_X and y <= LANE_Y
            if live and inside:
                if run[p] is None:
                    run[p] = [t, t]
                run[p][1] = t
            else:
                if run[p] is not None:
                    out.append((p, run[p][0], run[p][1]))
                run[p] = None
        t = round(t + DT, 4)
    for p in off:
        if run[p] is not None:
            out.append((p, run[p][0], run[p][1]))
    res = []
    for p, a, b in out:
        d = b - a
        if d >= WARN:
            res.append({'play': play['id'], 'player': p, 't0': round(a, 2), 't1': round(b, 2), 'dur': round(d, 2),
                        'level': 'FAIL' if d > FAIL else 'WARN'})
    return res


def main(argv):
    js = None
    if '--json' in argv:
        i = argv.index('--json')
        js = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    allr, n = [], 0
    for f in argv:
        r = audit(f)
        n += 1
        allr += r
        for x in r:
            print(f"{x['level']} {x['play']} {x['player']} in the lane {x['t0']:.2f}-{x['t1']:.2f} s = {x['dur']:.2f} s")
    fails = sum(1 for x in allr if x['level'] == 'FAIL')
    print(f'three_sec_audit: {n} plays, {fails} FAIL, {len(allr) - fails} WARN')
    if js:
        json.dump(allr, open(js, 'w'), indent=1)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
