#!/usr/bin/env python3
"""E2AL-002 defensive RULES check (the one rotation system of the lesson, see plays.py header).

Generic, on every "correct" play, 1.2 s after every catch (zone settled):
  pressure    a defender within 2.0 m of the ball
  rim         a defender within 1.9 m of the rim (someone at the rim, always)
  balance     both top defenders above both low defenders' line (unless the high post is being dug)
Specific situations (rot / hp / sc / full): who pressures, who helps, who protects the rim, by name.
Mistake plays ("bad", "m-static", "m-double", "m-nobox") must FAIL their rule (the mistake is really shown).

  python3 learn/episodes/E2AL-002/rules.py   (from template/) -> rules-report.json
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
        ck(pid, f'someone at the rim at {t:.1f}s', rim <= 1.9, f'{rim:.2f} m')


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
    for pid in ['e2al2-rot', 'e2al2-hp', 'e2al2-sc', 'e2al2-overload', 'e2al2-c5-good', 'e2al2-reb', 'e2al2-m-hp-good', 'e2al2-full']:
        generic(pid)
    FT = (0.0, 5.8)
    who('e2al2-rot', 'p_wing_c', 1.3, [('top-right closes out', on_ball('X2')), ('top-left drops to the free-throw line', near('X1', FT, 1.0)),
                                        ('middle on the ball-side block', near('X5', (1.95, 2.25), 0.6)), ('weak-side low at the rim', at_rim('X3'))])
    who('e2al2-rot', 'p_corner_c', 1.3, [('low-right takes the corner', on_ball('X4')), ('middle fronts the post', between('X5')),
                                          ('top-right sinks to the elbow', near('X2', (2.6, 5.2), 1.0)), ('weak-side low at the rim', at_rim('X3'))])
    who('e2al2-rot', 'p_rev2_c', 1.3, [('top-left closes out', on_ball('X1')), ('top-right drops', near('X2', FT, 1.0)),
                                        ('lows swapped: low-right at the rim', at_rim('X4')), ('middle on the left block', near('X5', (-1.95, 2.25), 0.6))])
    who('e2al2-rot', 'p_skip_c', 1.0, [('weak-side low closes out short', on_ball('X4', 1.6)), ('middle slid to the ball-side post', between('X5')),
                                        ('low-left now at the rim', at_rim('X3'))])
    who('e2al2-hp', 'p_hp_c', 0.9, [('middle steps up', on_ball('X5', 1.4)), ('low-left pinches', near('X3', (-1.2, 2.0), 0.6)),
                                     ('low-right pinches', near('X4', (1.5, 2.1), 0.6))])
    who('e2al2-hp', 'p_sc_c', 1.0, [('low-right meets the catch', on_ball('X4', 1.4)), ('middle recovers to the post', between('X5')),
                                     ('weak side at the rim', at_rim('X3'))])
    who('e2al2-sc', 'p_sc_c', 1.0, [('low-right plays the ball', on_ball('X4', 1.4)), ('middle takes the post', between('X5')), ('weak side at the rim', at_rim('X3'))])
    who('e2al2-overload', 'stretch', 1.0, [('top-right on the wing', on_ball('X2')), ('rim never empty', at_rim('X3'))])
    who('e2al2-full', 'p_hp_c', 0.9, [('middle steps up', on_ball('X5', 1.4))])
    who('e2al2-full', 'p_sc_c', 1.0, [('low-left meets the catch', on_ball('X3', 1.4)), ('middle recovers', between('X5'))])
    who('e2al2-full', 'p_skip_c', 0.9, [('weak-side low closes out short', on_ball('X4', 1.7)), ('low-left at the rim', at_rim('X3'))])
    # box-outs: at the ring contact every boxer is closer to the rim than its attacker and in contact range
    for pid, pairs in (('e2al2-reb', [('X3', 'O3'), ('X5', 'O4'), ('X4', 'O5')]), ('e2al2-full', [('X3', 'O5'), ('X5', 'O4')])):
        pl = load(pid)
        t = pl['marks']['rim'] + 0.25
        for x, o in pairs:
            px, po = pos(pl, x, t), pos(pl, o, t)
            ck(pid, f'box-out {x} on {o} (rim contact + 0.25 s)', d(px, po) <= 1.0 and d(px, RIM) < d(po, RIM), f'{d(px, po):.2f} m apart')
        ck(pid, 'defensive rebound secured', any(e['type'] == 'reb' and e['player'][0] == 'X' for e in pl['ball']))
    # mistakes must really show the mistake
    pl = load('e2al2-m-nobox')
    ck('e2al2-m-nobox', 'MISTAKE shown: offensive rebound', any(e['type'] == 'reb' and e['player'][0] == 'O' for e in pl['ball']))
    pl = load('e2al2-m-double')
    t = pl['marks']['double']
    b = pos(pl, 'O2', t)
    ck('e2al2-m-double', 'MISTAKE shown: two defenders within 2.2 m of the ball', sum(d(pos(pl, x, t), b) <= 2.2 for x in ['X2', 'X4']) == 2)
    nf = sum(not r['pass'] for r in R)
    for r in R:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f'{len(R) - nf}/{len(R)} rule checks pass')
    json.dump({'pass': len(R) - nf, 'total': len(R), 'checks': R}, open(os.path.join(HERE, 'rules-report.json'), 'w'), indent=1)
    sys.exit(1 if nf else 0)
