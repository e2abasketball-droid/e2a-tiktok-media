#!/usr/bin/env python3
"""3-second rule audit (FIBA) on learn play JSONs (coach frame: x sideways, y up from the baseline, rim (0, 1.575)).

An attacker may not stay > 3.0 s in the restricted area (the painted lane, 4.90 x 5.80 m) while his team controls the
ball in the frontcourt. The count stops when a shot or layup starts (shot in the air / act of shooting) and resets every
time the player leaves the lane. A foot counts as in the lane: body center within the lane + FOOT m.
E2A target (owner audit 13 Dec): every streak <= 2.8 s; > 3.0 s is a FAIL.

  python3 learn/tools/three_sec_audit.py 'tactical/plays/e2al9-*.json' [--json out.json]
"""
import glob, json, sys

HALF_W, DEPTH, FOOT = 2.45, 5.80, 0.15
TARGET, LIMIT = 2.8, 3.0


def in_lane(x, y):
    return abs(x) <= HALF_W + FOOT and y <= DEPTH + FOOT


def control_end(d):
    """time the offense stops 'controlling' the ball: first shot / layup"""
    ts = [e.get('t0', e.get('from', 1e9)) for e in d['ball'] if e['type'] in ('shot', 'layup', 'dunk', 'miss')]   # 'miss' = a missed shot (13 Dec, E2AL-033)
    return min(ts) if ts else d['duration']


def audit(path):
    d = json.load(open(path))
    end = control_end(d)
    out = []
    for p in d['players']:
        if p['team'] != 'O':
            continue
        tr = d['tracks'][p['id']]
        start = None
        best = (0.0, None, None)
        for t, x, y in tr:
            inside = in_lane(x, y) and t <= end
            if inside and start is None:
                start = t
            if (not inside) and start is not None:
                t = min(t, end)   # 13 Dec (E2AL-044 V2): a streak still open at the shot ends AT the shot, not at the next waypoint
                if t - start > best[0]:
                    best = (round(t - start, 2), start, t)
                start = None
        if start is not None:
            t = min(tr[-1][0], end)
            if t - start > best[0]:
                best = (round(t - start, 2), start, t)
        if best[0] > 0:
            out.append({'player': p['id'], 'dwell': best[0], 'from': best[1], 'to': best[2]})
    return d['id'], out


def main():
    paths = sorted(glob.glob(sys.argv[1]))
    rep, bad = {}, 0
    for f in paths:
        pid, rows = audit(f)
        rep[pid] = rows
        for r in rows:
            flag = 'FAIL' if r['dwell'] > LIMIT else ('warn' if r['dwell'] > TARGET else '')
            if flag:
                print(f"{flag:4} {pid:24} {r['player']} {r['dwell']:.2f}s  {r['from']:.2f}-{r['to']:.2f}")
            bad += r['dwell'] > LIMIT
    print(f'{len(paths)} plays, {bad} streaks > {LIMIT} s')
    if '--json' in sys.argv:
        json.dump({'limit': LIMIT, 'target': TARGET, 'plays': rep}, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
