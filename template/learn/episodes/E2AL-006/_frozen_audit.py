#!/usr/bin/env python3
"""E2AL-006 V6 owner rule (28 Dec 2026): "DESPUES DE UN PASE, LOS JUGADORES NO SE QUEDAN CONGELADOS".

For every play: from the inbound touch to the end of live action, every player that is not the ball holder must not
stand still (speed < 0.25 m/s) for more than MAX_STILL seconds. Holders, the thrower-in before the release and the
players of a set trap are exempt (a trap is a tactical hold). Prints one line per frozen run.

  python3 learn/episodes/E2AL-006/_frozen_audit.py [play ...]      (from template/)
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
IDX = json.load(open(os.path.join(HERE, 'plays-index.json')))
MAX_STILL = 1.0
V_STILL = 0.25
DT = 0.05


def track_xy(tr, ts):
    a = np.array(tr, float)
    return np.interp(ts, a[:, 0], a[:, 1]), np.interp(ts, a[:, 0], a[:, 2])


def holder_spans(ball):
    return [(b['player'], b['from'], b['to']) for b in ball if b['type'] in ('hold', 'dribble') and 'player' in b] + \
           [(b.get('player'), b['t0'], b['t1']) for b in ball if b['type'] == 'dribble' and 't0' in b]


def audit_old(pid, window=None):
    p = json.load(open(os.path.join(T, 'tactical', 'plays', pid + '.json')))
    ib = (p.get('inbound') or {}).get('release', 0.0)
    marks = p.get('marks', {})
    t0 = marks.get('inbound_c', ib) if p.get('inbound') else 0.0
    end = p['duration']
    for k in ('layup_in', 'shot_in', 'turnover', 'halfcourt'):
        if k in marks:
            end = min(end, marks[k])
    if window:
        t0, end = max(t0, window[0]), min(end, window[1])
    ts = np.arange(t0, end, DT)
    if len(ts) < 3:
        return []
    hold = holder_spans(p['ball'])
    traps = [(a.get('players') or [], a['from'], a['to']) for v in p.get('actions', {}).values() for a in v if a.get('type') == 'trap']
    trap_pl = {}
    for pl, acts in p.get('actions', {}).items():
        for a in acts:
            if a.get('type') in ('trap', 'screen'):
                trap_pl.setdefault(pl, []).append((a['from'], a['to']))
    out = []
    for pl, tr in p['tracks'].items():
        x, y = track_xy(tr, ts)
        v = np.hypot(np.gradient(x, DT), np.gradient(y, DT))
        ex = np.zeros(len(ts), bool)
        for h, a, b in hold:
            if h == pl:
                ex |= (ts >= a - 0.05) & (ts <= b + 0.05)
        for a, b in trap_pl.get(pl, []):
            ex |= (ts >= a) & (ts <= b)
        still = (v < V_STILL) & ~ex
        i = 0
        while i < len(ts):
            if still[i]:
                j = i
                while j + 1 < len(ts) and still[j + 1]:
                    j += 1
                if ts[j] - ts[i] > MAX_STILL:
                    out.append((pl, round(float(ts[i]), 2), round(float(ts[j]), 2)))
                i = j + 1
            else:
                i += 1
    return out


def audit(pid):
    sys.path.insert(0, HERE)
    import _v6_alive as A
    p = json.load(open(os.path.join(T, 'tactical', 'plays', pid + '.json')))
    t0, t1 = A.live_window(p)
    return [(pl, round(a, 2), round(b, 2)) for pl in sorted(p['tracks']) for a, b in A.still_runs(p, pl, t0, t1)]


if __name__ == '__main__':
    ids = ['e2al6-' + a.replace('e2al6-', '') for a in sys.argv[1:]] or list(IDX)
    tot = 0
    for pid in ids:
        r = audit(pid)
        tot += len(r)
        print(f"{pid:22s} {len(r):2d}  " + ' '.join(f"{a}@{b}-{c}" for a, b, c in r))
    print('frozen runs:', tot)
