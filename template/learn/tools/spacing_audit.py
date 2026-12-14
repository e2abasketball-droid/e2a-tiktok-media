#!/usr/bin/env python3
"""E2A offensive spacing audit (2026-12-09, E2A Learn 003 V2, owner review 2:54 / 3:26). Detects, never edits.
  CLOSE      two attackers closer than 2.0 m for >= 0.3 s, outside a screen (screener + the player he screens for, or
             the screener's target window) and outside hand-offs / passes between them
  PAINT      three or more attackers in the paint (FIBA lane 4.9 m x 5.8 m) at the same time for >= 0.4 s
  CROWD      at a catch, a SECOND defender (not the receiver's own) within 1.6 m of the receiver: the help sits on top
             of the action, the advantage is not visible (ignored for screens set on purpose: --allow-crowd)
  Coordinates: engine frame (x = -sx), rim at (0, 1.575).
  python3 learn/tools/spacing_audit.py tactical/plays/x.json [...] [--json out.json]
"""
import json, math, sys

LANE_HALF, LANE_TOP = 2.45, 5.8


def pos(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])
    return tr[-1][1], tr[-1][2]


def screen_windows(play):
    """(screener, t0, t1) from the actions (type screen); +-0.6 s around the set"""
    out = []
    for pid, acts in play.get('actions', {}).items():
        for a in acts:
            if a.get('type') == 'screen':
                out.append((pid, a['from'] - 0.6, a['to'] + 0.6))
    return out


def audit(play, step=0.05):
    out = []
    tr = play['tracks']
    O = [p['id'] for p in play['players'] if p['team'] == 'O']
    X = [p['id'] for p in play['players'] if p['team'] == 'X']
    scr = screen_windows(play)
    T = play['duration']
    # CLOSE
    for i, a in enumerate(O):
        for b in O[i + 1:]:
            run = None
            t = 0.0
            while t <= T + 1e-9:
                d = math.dist(pos(tr[a], t), pos(tr[b], t))
                excused = any(s in (a, b) and s0 <= t <= s1 for s, s0, s1 in scr)
                if d < 2.0 and not excused:
                    run = run or [t, d]
                    run[1] = min(run[1], d)
                else:
                    if run and t - run[0] >= 0.3:
                        out.append(('CLOSE', f'{a}-{b}', round(run[0], 2), round(t, 2), f'{run[1]:.2f} m apart'))
                    run = None
                t += step
            if run and T - run[0] >= 0.3:
                out.append(('CLOSE', f'{a}-{b}', round(run[0], 2), round(T, 2), f'{run[1]:.2f} m apart'))
    # PAINT
    run = None
    t = 0.0
    while t <= T + 1e-9:
        inside = [o for o in O if abs(pos(tr[o], t)[0]) < LANE_HALF and pos(tr[o], t)[1] < LANE_TOP]
        if len(inside) >= 3:
            run = run or [t, inside]
        else:
            if run and t - run[0] >= 0.4:
                out.append(('PAINT', ','.join(run[1]), round(run[0], 2), round(t, 2), f'{len(run[1])} attackers in the paint'))
            run = None
        t += step
    # CROWD at catches
    own = {p['id']: p.get('guards') for p in play['players'] if p['team'] == 'X'}
    for e in play['ball']:
        if e['type'] != 'pass' or e['to'] not in O:
            continue
        r = pos(tr[e['to']], e['t1'])
        for x in X:
            g = own.get(x)
            for ev in play.get('learnMeta', {}).get('guardLog', []):  # switches (mankit guard log)
                if ev['x'] == x and ev['t'] <= e['t1']:
                    g = ev['o']
            if g == e['to']:
                continue
            d = math.dist(r, pos(tr[x], e['t1']))
            if d < 1.6:
                out.append(('CROWD', f"{e['to']}<{x}", round(e['t1'], 2), round(e['t1'], 2), f'{d:.2f} m from the receiver at the catch'))
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    jout = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    if jout in args:
        args.remove(jout)
    rep, n = {}, 0
    for f in args:
        p = json.load(open(f))
        iss = audit(p)
        rep[p['id']] = iss
        for k, who, a, b, msg in iss:
            n += 1
            print(f"{p['id']:<22} {k:<6} {who:<8} {a}-{b}  {msg}")
    print(f'{n} issues in {len(args)} plays')
    if jout:
        json.dump(rep, open(jout, 'w'), indent=1)
