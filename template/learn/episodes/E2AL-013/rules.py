#!/usr/bin/env python3
"""E2AL-013 defensive RULES check: the 1-3-1 rotation system (learn/lib/zone131.py, shared with E2AL-014).

Generic, on every "correct" play, 1.2 s after every offensive catch (zone settled):
  pressure    a defender within 2.0 m of the ball
  rim         a defender within 3.0 m of the rim (1-3-1: X5 guards the rim, but slides with the ball side)
Specific situations: who pressures, who traps, who protects the rim, by name (X1 chaser, X2 left wing,
X3 middle, X4 right wing, X5 baseline). Mistake plays (static, trapsoft, hpbad, skipclate, rebbad) must SHOW the mistake.

  python3 learn/episodes/E2AL-013/rules.py   (from template/) -> rules-report.json
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PL = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')
RIM = (0.0, 1.575)


def load(pid):
    return json.load(open(os.path.join(PL, pid + '.json')))


def pos(pl, k, t):
    w = pl['tracks'][k]
    if t <= w[0][0]:
        x, y = w[0][1:3]
    else:
        x, y = w[-1][1:3]
        for a, b in zip(w, w[1:]):
            if a[0] <= t <= b[0]:
                f = (t - a[0]) / max(1e-9, b[0] - a[0])
                x, y = a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])
                break
    return (-x, y)          # coach frame


def d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def ball_holder(pl, t):
    for e in pl['ball']:
        if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
            return e['player']
    return None


R = []


def ck(play, name, ok, info=''):
    R.append({'play': play, 'check': name, 'pass': bool(ok), 'info': info})


def generic(pid):
    pl = load(pid)
    ends = [e['t1'] for e in pl['ball'] if e['type'] == 'pass' and e['from'][0] == 'O']
    for tc in ends:
        t = tc + 1.2
        if t > pl['duration']:
            continue
        h = ball_holder(pl, t)
        if not h or h[0] != 'O':
            continue
        b = pos(pl, h, t)
        near = min(d(b, pos(pl, x, t)) for x in ['X1', 'X2', 'X3', 'X4', 'X5'])
        ck(pid, f'pressure on the ball at {t:.1f}s ({h})', near <= 2.0, f'{near:.2f} m')
        rim = min(d(RIM, pos(pl, x, t)) for x in ['X1', 'X2', 'X3', 'X4', 'X5'])
        ck(pid, f'someone within 3.0 m of the rim at {t:.1f}s', rim <= 3.0, f'{rim:.2f} m')


def who(pid, mark, dt, checks):
    pl = load(pid)
    t = pl['marks'][mark] + dt
    h = ball_holder(pl, t) or pl['ball'][-1].get('player')
    b = pos(pl, h, t)
    P = {k: pos(pl, k, t) for k in ['X1', 'X2', 'X3', 'X4', 'X5', 'O1', 'O2', 'O3', 'O4', 'O5']}
    for name, f in checks:
        ok, info = f(P, b)
        ck(pid, f'{mark}+{dt}: {name}', ok, info)


def on_ball(x, lim=1.7):
    return lambda P, b: (d(P[x], b) <= lim and all(d(P[x], b) <= d(P[o], b) + 1e-6 for o in P if o[0] == 'X'), f'{x} {d(P[x], b):.2f} m')


def at_rim(x, lim=1.75):
    return lambda P, b: (d(P[x], RIM) <= lim, f'{x} {d(P[x], RIM):.2f} m from the rim')


def near(x, spot, lim=1.2):
    return lambda P, b: (d(P[x], spot) <= lim, f'{x} {d(P[x], spot):.2f} m from {spot}')


def between(x):
    """x is closer to the rim than the ball and within 1.5 m of the ball-rim line (help behind the ball)"""
    def f(P, b):
        vx, vy = RIM[0] - b[0], RIM[1] - b[1]
        L = math.hypot(vx, vy)
        px, py = P[x][0] - b[0], P[x][1] - b[1]
        along = (px * vx + py * vy) / L
        off = abs(px * vy - py * vx) / L
        return 0 < along < L + 0.5 and off <= 1.5, f'{x} along {along:.2f} off {off:.2f}'
    return f


if __name__ == '__main__':
    P = 'e2al13-'
    X = ['X1', 'X2', 'X3', 'X4', 'X5']

    def lane(x, o, lim):
        """x stands inside the passing lane ball -> o: between them and within lim m of the line"""
        def f(Q, b):
            vx, vy = Q[o][0] - b[0], Q[o][1] - b[1]
            L = math.hypot(vx, vy)
            px, py = Q[x][0] - b[0], Q[x][1] - b[1]
            along = (px * vx + py * vy) / L
            off = abs(px * vy - py * vx) / L
            return 0.5 < along < L and off <= lim, f'{x} along {along:.2f}/{L:.2f} off {off:.2f}'
        return f
    for k in ['rot', 'ctrap', 'wtrap', 'hpin', 'skipw', 'skipcgood', 'reb']:
        generic(P + k)
    dd = lambda a, b, lim, txt: (txt, lambda Q, _b: (d(Q[a], Q[b]) <= lim, f"{a}-{b} {d(Q[a], Q[b]):.2f} m"))
    # the base rotation (ball top -> wing -> corner -> wing -> top -> left wing)
    who(P + 'rot', 'p_wing_c', 1.2, [('X4 (right wing) on the ball', on_ball('X4', 1.6)), ('X1 cuts off the pass back to the top', near('X1', (2.4, 7.75), 0.8)),
                                     ('X3 in the middle, ball side', near('X3', (1.65, 5.15), 0.8)), ('X5 ball-side block', near('X5', (3.75, 2.15), 0.8)),
                                     ('X2 (weak wing) drops to the weak side of the rim', near('X2', (-1.35, 3.6), 0.8))])
    who(P + 'rot', 'p_corner_c', 1.2, [('X5 (baseline) takes the corner', on_ball('X5', 1.6)), ('X4 cuts off the pass back to the wing', near('X4', (4.85, 4.05), 0.8)),
                                       ('X3 drops to the ball-side post', near('X3', (2.6, 2.75), 0.8)), ('X2 protects the rim', at_rim('X2', 1.6)),
                                       ('X1 sinks to the ball-side elbow', near('X1', (2.05, 5.85), 0.9))])
    who(P + 'rot', 'p_left_c', 1.2, [('X2 (left wing) on the ball', on_ball('X2', 1.6)), ('X5 slid to the left block', near('X5', (-3.75, 2.15), 0.8)),
                                     ('X4 (weak wing) drops to the rim', near('X4', (1.35, 3.6), 0.8)), ('X1 cuts off the pass back', near('X1', (-2.4, 7.75), 0.8))])
    # all five moved on every pass (the zone is never static): each defender travels >= 0.8 m between catch and catch + 1.2 s on at least 4 of 5 passes
    pl = load(P + 'rot')
    for mk in ('p_wing', 'p_corner', 'p_back', 'p_top', 'p_left'):
        t0, t1 = pl['marks'][mk], pl['marks'][mk + '_c'] + 1.2
        mv = {x: d(pos(pl, x, t0), pos(pl, x, t1)) for x in X}
        ck(P + 'rot', f'{mk}: at least four defenders move >= 0.8 m with the pass', sum(v >= 0.8 for v in mv.values()) >= 4,
           ' '.join(f'{x} {v:.1f}' for x, v in mv.items()))
    # traps
    who(P + 'ctrap', 'trap', 0.2, [dd('X5', 'O4', 1.6, 'corner trap: X5 on O4'), dd('X4', 'O4', 1.6, 'corner trap: X4 on O4'),
                                   ('X3 fronts the post', lambda Q, b: (d(Q['X3'], Q['O5']) <= 1.4, f"{d(Q['X3'], Q['O5']):.2f} m")),
                                   ('the rim is covered (X2)', at_rim('X2', 1.9))])
    ck(P + 'ctrap', 'trap ends in a steal by the chaser', any(e['type'] == 'pass' and e['to'] == 'X1' for e in load(P + 'ctrap')['ball']))
    who(P + 'wtrap', 'trap', 0.2, [dd('X1', 'O2', 1.6, 'wing trap: X1 on O2'), dd('X4', 'O2', 1.6, 'wing trap: X4 on O2'),
                                   ('X3 denies the flash: inside the O2-O5 passing lane', lane('X3', 'O5', 0.8)),
                                   ('X5 ball-side low, covers the corner', near('X5', (4.6, 2.55), 0.6)), ('the rim is covered (X2 drops)', at_rim('X2', 2.4))])
    ck(P + 'wtrap', 'skip read and stolen by the weak-side wing X2', any(e['type'] == 'pass' and e['to'] == 'X2' for e in load(P + 'wtrap')['ball']))
    # high post
    who(P + 'hpgood', 'out', 0.0, [('X3 denies the flash: inside the passing lane', lane('X3', 'O5', 0.8)),
                                   ('X3 close to the flash', lambda Q, b: (d(Q['X3'], Q['O5']) <= 1.7, f"{d(Q['X3'], Q['O5']):.2f} m"))])
    ck(P + 'hpgood', 'no entry pass into the high post', not any(e['type'] == 'pass' and e['to'] == 'O5' for e in load(P + 'hpgood')['ball']))
    who(P + 'hpin', 'p_in_c', 0.8, [('X3 plays the high post', on_ball('X3', 1.6)), ('X1 digs from behind', lambda Q, b: (d(Q['X1'], b) <= 2.0, f"{d(Q['X1'], b):.2f} m")),
                                    ('X5 holds the rim', at_rim('X5', 1.6))])
    # skip passes
    who(P + 'skipw', 'p_skip_c', 0.6, [('weak wing X2 closes out short', on_ball('X2', 1.8))])
    who(P + 'skipcgood', 'p_skip_c', 0.3, [('X5 arrives with the catch in the corner', on_ball('X5', 2.0))])
    # rebounding
    pl = load(P + 'reb')
    t = pl['marks']['reb'] - 0.05
    for x, o in (('X5', 'O5'), ('X3', 'O2'), ('X4', 'O4'), ('X2', 'O3')):
        px, po = pos(pl, x, t), pos(pl, o, t)
        ck(P + 'reb', f'box-out {x} on {o} (at the rebound)', d(px, po) <= 1.2 and d(px, RIM) < d(po, RIM), f'{d(px, po):.2f} m apart')
    ck(P + 'reb', 'defensive rebound secured', any(e['type'] == 'reb' and e['player'][0] == 'X' for e in pl['ball']))
    ck(P + 'reb', 'outlet pass after the rebound', any(e['type'] == 'pass' and e['from'][0] == 'X' for e in pl['ball']))
    # mistakes must really show the mistake
    def scored(pid):
        pl = load(P + pid)
        return any(e['type'] in ('shot', 'layup') and e.get('make', True) and e['player'][0] == 'O' for e in pl['ball'])
    for k in ('static', 'trapsoft', 'hpbad', 'skipclate', 'rebbad'):
        ck(P + k, 'MISTAKE shown: the offense scores', scored(k))
    ck(P + 'rebbad', 'MISTAKE shown: offensive rebound', any(e['type'] == 'reb' and e['player'][0] == 'O' for e in load(P + 'rebbad')['ball']))
    pl = load(P + 'static')
    t0, t1 = pl['marks']['p_wing'], pl['marks']['shot']
    ck(P + 'static', 'MISTAKE shown: X4 still > 1.7 m from the shooter at the release (no contest)', d(pos(pl, 'X4', t1), pos(pl, 'O2', t1)) > 1.7, f"{d(pos(pl, 'X4', t1), pos(pl, 'O2', t1)):.2f} m")
    pl = load(P + 'hpbad')
    t = pl['marks']['p_flash_c']
    ck(P + 'hpbad', 'MISTAKE shown: X3 > 2.0 m from the flash at the catch', d(pos(pl, 'X3', t), pos(pl, 'O5', t)) > 2.0, f"{d(pos(pl, 'X3', t), pos(pl, 'O5', t)):.2f} m")
    pl = load(P + 'skipclate')
    t = pl['marks']['shot']
    ck(P + 'skipclate', 'MISTAKE shown: X5 > 2.0 m from the corner shooter at the release', d(pos(pl, 'X5', t), pos(pl, 'O5', t)) > 2.0, f"{d(pos(pl, 'X5', t), pos(pl, 'O5', t)):.2f} m")
    nf = sum(not r['pass'] for r in R)
    for r in R:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f'{len(R) - nf}/{len(R)} rule checks pass')
    json.dump({'pass': len(R) - nf, 'total': len(R), 'checks': R}, open(os.path.join(HERE, 'rules-report.json'), 'w'), indent=1)
    sys.exit(1 if nf else 0)
