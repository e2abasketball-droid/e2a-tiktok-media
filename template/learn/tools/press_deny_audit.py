#!/usr/bin/env python3
"""E2A LEARN - press deny audit (2026-12-16, E2AL-005 V5, owner Error 01: D3 / D4 too far from their attackers).

For every trap of a press play (learnMeta events type 'trap'), over the settled window, measures in the coach frame:
  gap      distance of each non-trapping D3 / D4 (X3 / X4) to the nearest attacker that is neither the ball handler nor the
           inbounder standing out of bounds (|y| > 28)
  lanes    passes from the trapped ball to each attacker within 12 m that no defender guards (no defender within 1.0 m of
           the pass segment, trappers excluded: they only shield the ball) = OPEN LANES
Read-only: prints a table, --json writes it. Teaching-mistake plays are reported but never fail.

  python3 learn/tools/press_deny_audit.py tactical/plays/e2al5-*.json [--max-gap 1.6] [--json out.json]
"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from validate import pos  # noqa: E402

OFF = ['O1', 'O2', 'O3', 'O4', 'O5']
C = lambda p: (-p[0], p[1])


def seg_d(p, a, b):
    ax, ay, bx, by = *a, *b
    L2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-9
    u = max(0.0, min(1.0, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L2))
    return math.dist(p, (ax + u * (bx - ax), ay + u * (by - ay)))


def audit(pl):
    out = []
    mistake = pl.get('learnMeta', {}).get('flags', {}).get('mistake')
    for e in [e for e in pl.get('learnMeta', {}).get('events', []) if e['type'] == 'trap']:
        b, trappers = e['ball'], e['by']
        t0, t1 = e['t'] + e.get('settle', 0.6), e['until']
        rows = []
        t = t0
        while t <= t1 + 1e-6:
            pb = C(pos(pl, b, t))
            att = {o: C(pos(pl, o, t)) for o in OFF if o != b and C(pos(pl, o, t))[1] <= 28.0}
            g = {}
            for x in ('X3', 'X4'):
                if x in trappers:
                    continue
                px = C(pos(pl, x, t))
                o, d = min(((o, math.dist(px, q)) for o, q in att.items()), key=lambda z: z[1])
                g[x] = (o, d)
            opn = [o for o, q in att.items() if math.dist(q, pb) <= 12.0 and
                   min(seg_d(C(pos(pl, x, t)), pb, q) for x in ('X1', 'X2', 'X3', 'X4', 'X5') if x not in trappers) > 1.0]
            rows.append((t, g, opn))
            t += 0.1
        mx = {x: max(r[1][x][1] for r in rows) for x in rows[0][1]} if rows else {}
        mean = {x: sum(r[1][x][1] for r in rows) / len(rows) for x in rows[0][1]} if rows else {}
        who = {x: rows[len(rows) // 2][1][x][0] for x in rows[0][1]} if rows else {}
        lanes = sorted({o for r in rows for o in r[2]})
        out.append({'play': pl['id'], 'trap': f"{'+'.join(trappers)} on {b} @ {e['t']}", 'mistake': mistake,
                    'nearest': who, 'gap_mean': {k: round(v, 2) for k, v in mean.items()}, 'gap_max': {k: round(v, 2) for k, v in mx.items()},
                    'open_lanes': lanes})
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    js = a[a.index('--json') + 1] if '--json' in a else None
    mg = float(a[a.index('--max-gap') + 1]) if '--max-gap' in a else 1.6
    files = [f for f in a if f.endswith('.json') and f != js]
    R, fails = [], 0
    for f in files:
        for r in audit(json.load(open(f))):
            bad = [x for x, v in r['gap_max'].items() if v > mg]
            r['pass'] = not bad
            if bad and not r['mistake']:
                fails += 1
            R.append(r)
            print(f"{'OK  ' if not bad else ('EXP ' if r['mistake'] else 'FAR ')}{r['play']:24s} {r['trap']:22s} "
                  f"D3/D4 gap mean {r['gap_mean']} max {r['gap_max']} on {r['nearest']} open lanes {r['open_lanes']}")
    print(f"{len(R)} traps, {fails} with D3/D4 farther than {mg} m (teaching mistakes excluded)")
    if js:
        json.dump(R, open(js, 'w'), indent=1)
