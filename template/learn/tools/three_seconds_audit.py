#!/usr/bin/env python3
"""E2A Learn: offensive THREE SECONDS audit (FIBA OBR 2026 art. 26), definition of 00_SISTEMICOS.md SYS-1 (13 Dec 2026).
Detects only; the episode's plays.py fixes. Half-court plays (attacking basket at y = 0).
  - "in the lane": player centre within 0.15 m of the restricted area (|x| <= 2.60, y <= 5.95; the lines belong to it)
  - the count runs only while the offence controls a live ball (from its first hold until a shot release or the ball
    going to a defender) and restarts when the player leaves the lane completely or on a shot
  - exceptions that pause it: the player or a team-mate is in the act of shooting (0.6 s before the release until the
    release), or the player himself is dribbling to the basket to shoot (a dribble that ends in his shot/layup)
  - FAIL when one stay exceeds 2.8 s (margin under 3.0 s)
  python3 learn/tools/three_seconds_audit.py tactical/plays/e2al12-*.json [--json out.json] [--limit 2.8]"""
import json, sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from playkit import _ppos  # noqa: E402

LANE_X, LANE_Y = 2.60, 5.95
DT = 0.02


def control_windows(p):
    """[(t0, t1)] while an attacker holds / passes / dribbles a live ball"""
    wins, start = [], None
    for e in p['ball']:
        if e['type'] == 'hold':
            who = e.get('player') or ''
            if who.startswith('O') and start is None:
                start = e['from']
            if not who.startswith('O') and start is not None:
                wins.append((start, e['from'])); start = None
        elif e['type'] == 'pass':
            if start is None and e['from'].startswith('O'):
                start = e['t0']
            if not e['to'].startswith('O') and start is not None:
                wins.append((start, e['t1'])); start = None
        elif e['type'] in ('shot', 'layup', 'miss'):
            if start is not None:
                wins.append((start, e['t0'])); start = None
        elif e['type'] == 'reb':
            if start is not None:
                wins.append((start, e['t0'])); start = None
    if start is not None:
        wins.append((start, p['duration']))
    return wins


def shooting(p):
    """[(a, b, shooter)] act-of-shooting windows and dribbles-to-score of the shooter"""
    out = []
    shots = [e for e in p['ball'] if e['type'] in ('shot', 'layup', 'miss')]
    for e in shots:
        out.append((e['t0'] - 0.6, e['t0'], None))          # anybody: a team-mate is shooting
    for d in (p.get('learnMeta') or {}).get('dribbles', []):
        pid, a, b = d[0], d[1], d[2]
        for e in shots:
            if e.get('player') == pid and 0 <= e['t0'] - b <= 1.2:
                out.append((a, e['t0'], pid))
    return out


def audit(p, limit=2.8):
    wins, sh = control_windows(p), shooting(p)
    res = []
    for o in [x['id'] for x in p['players'] if x['team'] == 'O']:
        cnt, since, worst = 0.0, None, (0.0, None, None)
        t = 0.0
        while t <= p['duration'] + 1e-9:
            x, y = _ppos(p['tracks'][o], t)
            inl = abs(x) <= LANE_X and y <= LANE_Y
            live = any(a <= t < b for a, b in wins)
            pause = any(a <= t < b and (who is None or who == o) for a, b, who in sh)
            if not inl or not live:
                cnt, since = 0.0, None
            elif not pause:
                if since is None:
                    since = t
                cnt += DT
                if cnt > worst[0]:
                    worst = (cnt, since, t)
            t += DT
        if worst[0] > 0:
            res.append({'player': o, 'max': round(worst[0], 2), 'from': round(worst[1], 2), 'to': round(worst[2], 2),
                        'fail': worst[0] > limit})
    return res


def main(argv):
    js = argv[argv.index('--json') + 1] if '--json' in argv else None
    limit = float(argv[argv.index('--limit') + 1]) if '--limit' in argv else 2.8
    files = [f for f in argv if f.endswith('.json') and f != js]
    rep, nf = {}, 0
    for f in files:
        p = json.load(open(f))
        r = audit(p, limit)
        rep[p['id']] = r
        for x in r:
            if x['fail']:
                nf += 1
                print(f"FAIL  [{p['id']}] {x['player']} {x['max']} s in the lane ({x['from']}-{x['to']})")
    if js:
        json.dump(rep, open(js, 'w'), indent=1)
    print(f'{len(files)} plays, {nf} three-second violations (> {limit} s)')
    return 1 if nf else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
