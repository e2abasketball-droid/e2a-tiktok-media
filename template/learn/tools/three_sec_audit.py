#!/usr/bin/env python3
"""Offensive 3-second audit (FIBA Art. 26) for E2A Learn plays (2026-12-13, E2AL-013 audit C-013-1 / SYS-1).

An attacker may not stay more than 3 consecutive seconds in the opponents' restricted area (the lane: |x| <= 2.45 m,
y <= 5.8 m from the baseline, lines included) while his team controls a live ball in the frontcourt. The count stops on
a shot release (and restarts on the rebound), on a steal, and is not checked during the act of shooting (layup gather).
The body is ~0.25 m around the track centre, so a centre within LANE_X / LANE_Y means a foot on or inside the line.
E2A target: every stay < 2.8 s (0.2 s margin under the rule).

  python3 learn/tools/three_sec_audit.py e2al13-        -> table + exit 1 when any stay >= LIMIT
"""
import glob, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', '..', 'tactical', 'plays')
LANE_X, LANE_Y = 2.45 + 0.15, 5.8 + 0.15          # centre limits = line + foot
LIMIT = 2.8
DT = 1 / 120


def pos(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])
    return tr[-1][1], tr[-1][2]


def windows(play):
    """[(t0, t1)] where the offence controls a live ball (shots / misses / steals end a window; a rebound or catch by
    an attacker starts one)"""
    out, start = [], 0.0
    for e in play['ball']:
        ty = e['type']
        if ty in ('shot', 'miss', 'layup', 'dunk') and start is not None:
            out.append((start, e['t0'])); start = None
        elif ty == 'pass' and e.get('intercept') and start is not None:
            out.append((start, e['t0'])); start = None
        elif start is None:
            who = e.get('player') or e.get('to')
            if ty in ('hold', 'rebound', 'reb') and who and who[0] == 'O':
                start = e.get('from', e.get('t0', 0.0))
    if start is not None:
        out.append((start, play['duration']))
    return out


def audit(play):
    res = []
    W = windows(play)
    for pid, tr in play['tracks'].items():
        if pid[0] != 'O':
            continue
        best = (0.0, None, None, 9, -9)
        for w0, w1 in W:
            run, t = 0.0, w0
            ys = []
            while t <= w1 + 1e-9:
                x, y = pos(tr, t)
                if abs(x) < LANE_X and y < LANE_Y:
                    run += DT; ys.append(y)
                    if run > best[0]:
                        best = (run, r(t - run), r(t), min(ys), max(ys))
                else:
                    run, ys = 0.0, []
                t += DT
        res.append((pid, *best))
    return res


def r(v):
    return round(v, 2)


if __name__ == '__main__':
    pre = sys.argv[1] if len(sys.argv) > 1 else 'e2al13-'
    bad = 0
    for f in sorted(glob.glob(os.path.join(PLAYS, pre + '*.json'))):
        p = json.load(open(f))
        worst = max(audit(p), key=lambda a: a[1])
        flag = 'FAIL' if worst[1] >= LIMIT else 'ok'
        bad += flag == 'FAIL'
        y = f'y {worst[4]:.2f}-{worst[5]:.2f}' if worst[2] is not None else ''
        print(f"{flag:4} {p['id']:24} {worst[0]} {worst[1]:.2f} s  t {worst[2]}-{worst[3]}  {y}")
    print('3-second audit:', 'PASS' if not bad else f'{bad} FAIL', f'(limit {LIMIT} s, lane |x|<{LANE_X} y<{LANE_Y})')
    sys.exit(1 if bad else 0)
