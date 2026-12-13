#!/usr/bin/env python3
"""FIBA Art. 26 three-second audit for a full-court play JSON (coach frame: attacked basket at y=0).

Counts, per offensive player, the continuous time inside the restricted area (|x| <= 2.45, y <= 5.8) while the
offence controls a live ball in its frontcourt (ball y < 14). The clock stops when that player gets the ball (the
'penetrating to score' exception only covers a dwell already under 3 s), so any dwell > 3.0 s fails.

  python3 learn/tools/three_sec_audit.py tactical/plays/e2al19-c11-game.json [...]   (exit 1 on any FAIL)
"""
import json, sys, bisect

HALF_W, DEPTH, CENTRE, LIMIT = 2.45, 5.8, 14.0, 3.0


def track_fn(tr):
    ts = [p[0] for p in tr]

    def f(t):
        i = bisect.bisect_right(ts, t) - 1
        if i < 0:
            return tr[0][1], tr[0][2]
        if i >= len(tr) - 1:
            return tr[-1][1], tr[-1][2]
        a, b = tr[i], tr[i + 1]
        u = (t - a[0]) / max(1e-9, b[0] - a[0])
        return a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])
    return f


def audit(path):
    d = json.load(open(path))
    pos = {k: track_fn(v) for k, v in d['tracks'].items()}
    ball = d['ball']

    def ball_at(t):
        for e in ball:
            if e['type'] == 'hold' and e['from'] <= t <= e['to']:
                return e['player'], pos[e['player']](t)
            if e['type'] in ('pass', 'steal') and e['t0'] <= t <= e['t1']:
                a, b = pos[e['from']](e['t0']), pos[e['to']](e['t1'])
                u = (t - e['t0']) / max(1e-9, e['t1'] - e['t0'])
                return None, (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1]))
        return None, None

    dt, T = 0.02, d['duration']
    shots = [e.get('player') for e in ball if e['type'] in ('shot', 'layup')]
    out = []
    for pid in pos:
        if not pid.startswith('O'):
            continue
        run, start, worst = 0.0, None, (0.0, None, None)
        t = 0.0
        while t <= T + 1e-9:
            x, y = pos[pid](t)
            holder, bp = ball_at(t)
            live_fc = bp is not None and bp[1] < CENTRE
            inside = abs(x) <= HALF_W and y <= DEPTH
            if inside and live_fc and holder != pid:
                if run == 0.0:
                    start = t
                run += dt
            else:
                if run > 0:
                    if run > worst[0]:
                        worst = (run, start, t)
                run = 0.0
            t += dt
        if run > worst[0]:
            worst = (run, start, T)
        out.append((pid, worst))
    bad = [(p, w) for p, w in out if w[0] > LIMIT]
    rep = ', '.join(f'{p} {w[0]:.2f}s@{(w[1] or 0):.2f}' for p, w in sorted(out, key=lambda o: -o[1][0])[:2])
    print(f"{'FAIL' if bad else 'PASS'} {d['id']}: worst {rep}")
    return not bad


if __name__ == '__main__':
    ok = all([audit(p) for p in sys.argv[1:]])
    sys.exit(0 if ok else 1)
