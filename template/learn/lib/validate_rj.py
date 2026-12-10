#!/usr/bin/env python3
"""E2A LEARN - RUN AND JUMP validator (2026-12-09, E2AL-018; rules of learn/lib/runjump.py). Engine-frame play JSON in.

Sampled at 50 Hz, coach frame (sx = -x):
  no teleport     no body moves more than 0.16 m between two 50 Hz samples (8 m/s) - defenders appear nowhere
  jump timing     each jump: travel 0.45-1.4 s; the jumper is SET (< 0.6 m/s) before the dribbler stops / reaches him;
                  at the dribbler's closest approach the jumper is IN FRONT of his path (heading . (J - D) > 0) and
                  0.85-1.6 m away (legal guarding position, no contact)
  trap legal      during each trap: both trappers 0.75-1.6 m from the ball handler once set, trappers <= 1.75 m apart
  rotation        during each trap: a non-trapper owns the middle lane (|sx| <= 2.6, ball y - 6.5 .. ball y + 1) and a
                  non-trapper is deeper than the deepest attacker (the basket)
  basket          a defender is always nearer the attacked basket than every attacker, until the offense beats the press
                  (marks 'beat' / 'long' / 'steal'); from the 'settle' mark on it holds again (half court)
  coverage        after each switch / rotate (+1.6 s): every attacker ahead of the ball or level with it (y <= ball y + 1)
                  has a defender within 3.0 m (behind the ball = conceded)
Plays flagged learnMeta.flags.mistake are TEACHING MISTAKES: their failures are listed as expected, not as errors.
  python3 learn/lib/validate_rj.py tactical/plays/e2al18-*.json [--json report.json]
"""
import json, math, sys
from validate import pos, holder_at

OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
RIM = (0.0, 1.575)
C = lambda p: (-p[0], p[1])


def check(pl):
    R = []
    meta = pl.get('learnMeta', {})
    mistake = meta.get('flags', {}).get('mistake')
    ck = lambda name, ok, info='': R.append({'play': pl['id'], 'check': name, 'pass': bool(ok), 'expected_fail': bool(mistake) and not ok, 'info': info})
    D = pl['duration']
    ts = [i * 0.02 for i in range(int(D / 0.02) + 1)]
    P = {k: [C(pos(pl, k, t)) for t in ts] for k in OFF + DEF}
    marks = pl.get('marks', {})
    # teleport
    tp = [(k, round(ts[i], 2)) for k in P for i in range(1, len(ts)) if math.dist(P[k][i], P[k][i - 1]) > 0.16]
    ck('no teleport (<= 8 m/s between samples)', not tp, str(tp[:3]))
    rj = meta.get('runjump', [])
    ev = meta.get('events', [])
    # jumps
    for j in [e for e in rj if e['type'] == 'jump']:
        x, o, J = j['by'], j['on'], tuple(j['spot'])
        st = j.get('set')
        i0 = int(round(j['t'] / 0.02))
        # dribbler closest approach to the jump spot after the jump
        ia = min(range(i0, len(ts)), key=lambda i: math.dist(P[o][i], J))
        travel = (st - j['t']) if st else None
        if j.get('beaten'):
            mind = min(math.dist(P[x][i], P[o][i]) for i in range(i0, len(ts)))
            ck(f"jump {x} @ {j['t']} (beaten by a quick pass): never closer than 0.8 m to the dribbler", mind >= 0.8, f'min {round(mind, 2)}')
            continue
        ck(f"jump {x} @ {j['t']}: travel 0.45-1.4 s, arrives set", travel is not None and 0.45 <= travel <= 1.4, f'travel {travel}')
        ck(f"jump {x} @ {j['t']}: set before the dribbler arrives", st is not None and st <= ts[ia] + 0.05, f'set {st} dribbler {round(ts[ia], 2)}')
        a, b = P[o][max(0, ia - 15)], P[o][ia]
        h = (b[0] - a[0], b[1] - a[1])
        dd = math.dist(P[x][ia], P[o][ia])
        front = h[0] * (P[x][ia][0] - b[0]) + h[1] * (P[x][ia][1] - b[1]) > 0
        ck(f"jump {x} @ {j['t']}: in front of the dribbler's path, 0.85-1.6 m (no contact)", front and 0.85 <= dd <= 1.6, f'front {front} d {round(dd, 2)}')
        mind = min(math.dist(P[x][i], P[o][i]) for i in range(i0, len(ts)))
        ck(f"jump {x} @ {j['t']}: never closer than 0.8 m to the dribbler", mind >= 0.8, f'min {round(mind, 2)}')
    # traps + rotation behind them
    for e in [e for e in ev if e['type'] == 'trap']:
        b, (d1, d2) = e['ball'], e['by']
        far, gap, mid, deep = [], [], [], []
        for i, t in enumerate(ts):
            if not (e['t'] + e.get('settle', 0.6) <= t <= e['until']):
                continue
            pb = P[b][i]
            for d in (d1, d2):
                dd = math.dist(P[d][i], pb)
                if not 0.75 <= dd <= 1.6:
                    far.append((round(t, 2), d, round(dd, 2)))
            if math.dist(P[d1][i], P[d2][i]) > 1.75:
                gap.append(round(t, 2))
            rest = [x for x in DEF if x not in (d1, d2)]
            if not any(abs(P[x][i][0]) <= 2.6 and pb[1] - 6.5 <= P[x][i][1] <= pb[1] + 1.0 for x in rest):
                mid.append(round(t, 2))
            if not min(P[x][i][1] for x in rest) <= min(P[o][i][1] for o in OFF) + 0.3:
                deep.append(round(t, 2))
        ck(f"trap {d1}+{d2} @ {e['t']}: pressure without contact (0.75-1.6 m)", not far, str(far[:2]))
        ck(f"trap {d1}+{d2} @ {e['t']}: no gap to split (<= 1.75 m)", not gap, str(gap[:2]))
        ck(f"trap {d1}+{d2} @ {e['t']}: the middle lane is owned", not mid, str(mid[:3]))
        ck(f"trap {d1}+{d2} @ {e['t']}: a defender deeper than the deepest attacker", not deep, str(deep[:3]))
    # basket
    stop = min([marks[k] for k in ('beat', 'long', 'steal') if k in marks] + [D])
    again = marks.get('settle', D + 1)
    shots = [e for e in pl['ball'] if e['type'] in ('shot', 'layup')]
    inb = pl.get('inbound', {}).get('player')
    bad = []
    for i, t in enumerate(ts):
        if any(s['t0'] - 2.2 <= t for s in shots):
            break
        if stop < t < again:
            continue
        dx = min(math.dist(P[x][i], RIM) for x in DEF)
        do = min(math.dist(P[o][i], RIM) for o in OFF if o != inb or t > 3)
        if dx > do + 0.3:
            bad.append(round(t, 2))
    ck('basket: a defender always nearer the basket than every attacker', not bad, str(bad[:3]))
    # coverage after switch / rotate
    for e in [e for e in rj if e['type'] in ('switch', 'rotate')]:
        t = e['t'] + 1.6
        if t > D:
            continue
        if 'beat' in marks and t > marks['beat']:
            # (2026-12-10, E2AL-046 offence view) the offence already beat the action with a pass: the coverage after the
            # switch is not a defensive rule any more (same exemption as the basket check). Plays without 'beat' unchanged.
            ck(f"{e['type']} @ {e['t']}: every attacker ahead of the ball is guarded (<= 3 m)", True, f"n/a: beaten by the pass at {marks['beat']}")
            continue
        i = int(round(t / 0.02))
        h = holder_at(pl, t)
        by = P[h][i][1] if h else 99
        open_ = [o for o in OFF if o != h and P[o][i][1] <= by + 1.0 and min(math.dist(P[o][i], P[x][i]) for x in DEF) > 3.0]
        ck(f"{e['type']} @ {e['t']}: every attacker ahead of the ball is guarded (<= 3 m)", not open_, str(open_))
    return R


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    args = [a for a in args if a != out]
    allr = []
    for f in args:
        allr += check(json.load(open(f)))
    nf = sum(1 for r in allr if not r['pass'] and not r['expected_fail'])
    ne = sum(1 for r in allr if r['expected_fail'])
    for r in allr:
        if not r['pass']:
            print(('EXPECTED (teaching mistake) ' if r['expected_fail'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f"{len(allr) - nf - ne}/{len(allr)} run-and-jump checks pass, {ne} expected fails in teaching-mistake plays, {nf} real fails")
    if out:
        json.dump({'pass': len(allr) - nf - ne, 'expected': ne, 'fail': nf, 'total': len(allr), 'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if nf else 0)
