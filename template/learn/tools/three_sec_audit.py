#!/usr/bin/env python3
"""E2A LEARN - offensive three-second audit (2026-12-13, E2AL-008 V3, audit finding S-3SEC / SYS-1).

FIBA art. 26: an attacker may not stay more than 3 consecutive seconds in the opponents' restricted area (the lane)
while his team controls a live ball in the frontcourt. E2A Learn target: every stay ends before 2.8 s (margin).

Measured in PLAY time (game speed; slow motion and freezes in the edit do not run the game clock), from t = 0.
  in the lane  = any part of the player inside: |x| < 2.45 + FOOT and y < 5.8 + FOOT  (FOOT = 0.15 m, so a player
                 is "out with both feet" at |x| >= 2.6 or y >= 5.95, the values of the audit brief)
  team control = from t = 0 until the first shot / layup release, or until a pass to a defender (steal) is caught
  exceptions   = (FIBA 26.2) the player catches and then shoots / lays up without passing (act of shooting, dribbling
                 to shoot): his count freezes at the catch when it was below the limit then.
Output: one row per stay longer than --report (default 1.5 s); exit 1 when any stay exceeds --limit (default 2.8 s).

  python3 learn/tools/three_sec_audit.py 'tactical/plays/e2al8-*.json' [--limit 2.8] [--json out.json]
"""
import argparse, glob, json, math, sys

LANE_X, LANE_Y, FOOT = 2.45, 5.8, 0.15
DT = 0.01


def pos(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])
    return tr[-1][1], tr[-1][2]


def in_lane(p):
    return abs(p[0]) < LANE_X + FOOT and -0.5 < p[1] < LANE_Y + FOOT


def control_end(play):
    end = play['duration']
    for e in play['ball']:
        if e['type'] in ('shot', 'layup', 'miss'):
            return min(end, e.get('t0', e.get('from', end)))
        if e['type'] == 'pass' and str(e['to']).startswith('X'):
            return min(end, e['t1'])
    return end


def shooting_catch(play, pid):
    """catch time of pid's last possession when it ends in his own shot / layup (no pass in between), else None"""
    ev = play['ball']
    for i, e in enumerate(ev):
        if e['type'] in ('shot', 'layup', 'miss') and e.get('player') == pid:
            for f in reversed(ev[:i]):
                if f['type'] == 'pass':
                    return f['t1'] if f['to'] == pid else None
            return 0.0
    return None


def audit(play, limit, report):
    rows = []
    tc = control_end(play)
    for pl in play['players']:
        if pl['team'] != 'O':
            continue
        pid = pl['id']
        tr = play['tracks'][pid]
        sc = shooting_catch(play, pid)
        t, start, ys = 0.0, None, []
        n = int(math.ceil(tc / DT))
        for i in range(n + 1):
            t = min(tc, i * DT)
            p = pos(tr, t)
            inside = in_lane(p)
            if inside and start is None:
                start, ys, xs = t, [], []
            if inside:
                ys.append(p[1]); xs.append(abs(p[0]))
            if start is not None and (not inside or i == n):
                stop = t
                dur = stop - start
                exempt = False
                if sc is not None and start <= sc + 1e-6 <= stop + 1e-6 and sc - start < limit:
                    exempt = dur >= limit       # frozen at the catch (act of shooting)
                    counted = sc - start
                else:
                    counted = dur
                if dur >= report:
                    rows.append({'play': play['id'], 'player': pid, 'from': round(start, 2), 'to': round(stop, 2),
                                 'dwell': round(dur, 2), 'counted': round(counted, 2), 'exempt_shooting': exempt,
                                 'y': [round(min(ys), 2), round(max(ys), 2)], 'absx_max': round(max(xs), 2),
                                 'fail': counted > limit})
                start = None
    return rows, tc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('globs', nargs='+')
    ap.add_argument('--limit', type=float, default=2.8)
    ap.add_argument('--report', type=float, default=1.5)
    ap.add_argument('--json')
    a = ap.parse_args()
    files = sorted({f for g in a.globs for f in glob.glob(g)})
    allrows, bad = [], 0
    for f in files:
        play = json.load(open(f))
        rows, tc = audit(play, a.limit, a.report)
        worst = max([r['counted'] for r in rows] or [0.0])
        st = 'FAIL' if any(r['fail'] for r in rows) else 'ok'
        bad += st == 'FAIL'
        print(f"{st:4s} {play['id']:24s} control {tc:5.2f} s  longest counted stay {worst:4.2f} s")
        for r in rows:
            print(f"     {r['player']} {r['from']:5.2f}-{r['to']:5.2f} dwell {r['dwell']:4.2f} counted {r['counted']:4.2f}"
                  f" y {r['y'][0]:.2f}-{r['y'][1]:.2f} |x|max {r['absx_max']:.2f}{'  (shooting exception)' if r['exempt_shooting'] else ''}"
                  f"{'  <-- over ' + str(a.limit) if r['fail'] else ''}")
        allrows += rows
    print(f"\n{len(files)} plays, {bad} over {a.limit} s")
    if a.json:
        json.dump({'limit': a.limit, 'lane': {'x': LANE_X, 'y': LANE_Y, 'foot': FOOT}, 'plays': len(files), 'fail': bad,
                   'max_counted': max([r['counted'] for r in allrows] or [0.0]), 'stays': allrows}, open(a.json, 'w'), indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
