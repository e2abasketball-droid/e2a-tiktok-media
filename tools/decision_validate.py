#!/usr/bin/env python3
"""E2A Basketball Decision Engine validator (N-way branches from one shared possession state).

Usage: python3 tools/decision_validate.py template/tactical/plays/tri-stay.json tri-help.json tri-back.json [--json out.json]

Checks (all plays must come from learn/lib/decisionkit.py, i.e. carry `branch` + `decision`):
  1. same decision group and same fork time on every branch
  2. SHARED STATE: every player and the ball are identical (<= 3 mm) on all branches up to the fork
     (offence up to max(fork, offenceSharedUntil)); ball events before the fork identical
  3. DIVERGENCE: every pair of branches differs by > 0.5 m for some player within 2.5 s after the fork
  4. CAUSALITY: defence_t < opportunity_t, advantage_t <= opportunity_t, defence_t >= fork
  5. LANES: at release time, every defender (not in `ignore`, e.g. under an overhead skip) is >= clear from the pass
     segment, measured from the release point `release_m` (default 0.6 m) in front of the passer to the receiver
  6. CORRIDORS: over [t0, t1] every defender not in `ignore` stays >= clear from the player
  7. RESULT: declared result matches the ball events (drive_finish = layup/finish, three_point_shot = shot three,
     jumper = shot not three)
  8. LIVE DEFENCE (warn only): no defender fully static > 2.5 s after the fork while the ball is live, unless frozenOk
Exit 1 on any FAIL.
"""
import json, math, sys, itertools


def load(p):
    return json.load(open(p))


def pos(track, t):
    if t <= track[0][0]:
        return track[0][1], track[0][2]
    for a, b in zip(track, track[1:]):
        if a[0] <= t <= b[0]:
            u = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
    return track[-1][1], track[-1][2]


def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + u * dx), py - (ay + u * dy))


def main(paths, out=None):
    plays = {}
    for p in paths:
        d = load(p)
        plays[d['branch']['read']] = d
    res = []

    def chk(ok, name, detail='', warn=False):
        res.append({'ok': bool(ok), 'warn': warn and not ok, 'name': name, 'detail': detail})

    keys = list(plays)
    groups = {plays[k]['branch']['group'] for k in keys}
    forks = {round(plays[k]['branch']['fork'], 3) for k in keys}
    chk(len(groups) == 1, 'same decision group', str(groups))
    chk(len(forks) == 1, 'same fork time', str(forks))
    fork = min(forks)
    # 2 shared state
    worst = (0, '')
    for a, b in itertools.combinations(keys, 2):
        A, B = plays[a], plays[b]
        for pid in A['tracks']:
            team = pid[0]
            lim = fork
            if team == 'O':
                lim = max(fork, min(A['branch'].get('offenceSharedUntil', fork), B['branch'].get('offenceSharedUntil', fork)))
            t = 0.0
            while t <= lim + 1e-9:
                pa, pb = pos(A['tracks'][pid], t), pos(B['tracks'][pid], t)
                e = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
                if e > worst[0]:
                    worst = (e, f'{a}/{b} {pid}@{t:.2f}')
                t += 0.02
        ba = [e for e in A['ball'] if e.get('t0', e.get('from', 0)) < fork]
        bb = [e for e in B['ball'] if e.get('t0', e.get('from', 0)) < fork]
        norm = lambda L: [{k: v for k, v in e.items() if k not in ('to',) or e['type'] != 'hold'} for e in L]
        chk(norm(ba) == norm(bb), f'ball events before fork identical ({a}/{b})')
    chk(worst[0] <= 0.003, 'shared possession state up to the fork (<= 3 mm)', f'max {worst[0] * 1000:.1f} mm {worst[1]}')
    # 3 divergence
    for a, b in itertools.combinations(keys, 2):
        A, B = plays[a], plays[b]
        mx = 0
        t = fork
        while t <= fork + 2.5:
            for pid in A['tracks']:
                pa, pb = pos(A['tracks'][pid], t), pos(B['tracks'][pid], t)
                mx = max(mx, math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
            t += 0.05
        chk(mx > 0.5, f'branches diverge after the fork ({a}/{b})', f'max {mx:.2f} m in 2.5 s')
    for k in keys:
        d = plays[k]
        dec, ev = d['decision'], d['decision']['events']
        # 4 causality
        chk(ev['defence_t'] >= fork - 1e-6 and ev['defence_t'] < ev['opportunity_t'] and ev['advantage_t'] <= ev['opportunity_t'],
            f'[{k}] causality: defensive decision -> advantage -> opportunity', json.dumps(ev))
        defs = [pid for pid in d['tracks'] if pid.startswith('X')]
        # 5 lanes
        for ln in dec.get('lanes', []):
            a, b = pos(d['tracks'][ln['src']], ln['t']), pos(d['tracks'][ln['dst']], ln['t'])
            L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            off = min(ln.get('release_m', 0.6), L / 3)   # the ball leaves the hands ~0.6 m in front of the passer
            a = (a[0] + (b[0] - a[0]) * off / L, a[1] + (b[1] - a[1]) * off / L)
            m = min((seg_dist(pos(d['tracks'][x], ln['t']), a, b), x) for x in defs if x not in ln.get('ignore', []))
            chk(m[0] >= ln['clear'], f'[{k}] lane {ln["src"]}->{ln["dst"]} clear at release (>= {ln["clear"]} m)', f'{m[0]:.2f} m ({m[1]})')
        # 6 corridors
        for c in dec.get('corridors', []):
            m = (99, '')
            t = c['t0']
            while t <= c['t1'] + 1e-9:
                pp = pos(d['tracks'][c['player']], t)
                for x in defs:
                    if x in c.get('ignore', []):
                        continue
                    q = pos(d['tracks'][x], t)
                    m = min(m, (math.hypot(pp[0] - q[0], pp[1] - q[1]), f'{x}@{t:.2f}'))
                t += 0.04
            chk(m[0] >= c['clear'], f'[{k}] corridor of {c["player"]} clear (>= {c["clear"]} m)', f'{m[0]:.2f} m {m[1]}')
        # 7 result
        r = d['branch']['result']
        evs = [e for e in d['ball'] if e['type'] in ('shot', 'layup', 'finish', 'dunk')]
        ok = bool(evs)
        if r == 'drive_finish':
            ok = any(e['type'] in ('layup', 'finish', 'dunk') for e in evs)
        elif r == 'three_point_shot':
            ok = any(e['type'] == 'shot' and e.get('three') for e in evs)
        elif r == 'jumper':
            ok = any(e['type'] == 'shot' and not e.get('three') for e in evs)
        chk(ok, f'[{k}] declared result "{r}" matches the ball events', str([e['type'] for e in evs]))
        # 8 live defence
        live_end = min([e['t0'] for e in evs] or [d['duration']])
        for x in defs:
            if x in dec.get('frozenOk', []):
                continue
            tr = d['tracks'][x]
            still, worst_still = 0.0, 0.0
            prev = pos(tr, fork)
            t = fork + 0.1
            while t <= live_end:
                q = pos(tr, t)
                still = still + 0.1 if math.hypot(q[0] - prev[0], q[1] - prev[1]) < 0.002 else 0.0
                worst_still = max(worst_still, still)
                prev = q
                t += 0.1
            chk(worst_still <= 2.5, f'[{k}] {x} not frozen while the ball is live', f'static {worst_still:.1f} s', warn=True)
    fails = [r for r in res if not r['ok'] and not r['warn']]
    for r in res:
        tag = 'PASS' if r['ok'] else ('WARN' if r['warn'] else 'FAIL')
        print(f'{tag:5} {r["name"]} {("- " + r["detail"]) if r["detail"] else ""}')
    print(f'{sum(r["ok"] for r in res)}/{len(res)} decision checks passed, {len(fails)} fail, {sum(r["warn"] for r in res)} warn')
    if out:
        json.dump({'plays': paths, 'fork': fork, 'checks': res}, open(out, 'w'), indent=1)
    return 1 if fails else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    out = None
    if '--json' in a:
        i = a.index('--json'); out = a[i + 1]; a = a[:i] + a[i + 2:]
    sys.exit(main(a, out))
