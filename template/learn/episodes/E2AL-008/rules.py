#!/usr/bin/env python3
"""E2AL-008 RULES check: the one 3-2 rotation system (learn/lib/zone32.py) and realistic defence on every play.

Generic, on every "correct" play, 1.2 s after every offensive catch: a defender on the ball (<= 2.3 m: a
closing-out defender after a reversal is allowed a step) and someone
at the rim (<= 2.6 m, same as the 3-2 check in validate.py: the 3-2 has no middle
defender, the weak low protects the rim). Specific: the rotation by name on the shift play (wing / corner, both sides), the corner
reads, the high-post step-up. Mistake plays must really show the mistake (interception, two attackers on one spot).

  python3 learn/episodes/E2AL-008/rules.py   (from template/) -> rules-report.json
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
        ck(pid, f'pressure on the ball at {t:.1f}s ({h})', near <= 2.3, f'{near:.2f} m')
        rim = min(d(RIM, pos(pl, x, t)) for x in ['X1', 'X2', 'X3', 'X4', 'X5'])
        ck(pid, f'someone at the rim at {t:.1f}s', rim <= 2.6, f'{rim:.2f} m')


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
    X = ['X1', 'X2', 'X3', 'X4', 'X5']
    CORRECT = ['e2al8-c1-shift', 'e2al8-c3-good', 'e2al8-c4-r1', 'e2al8-c4-r2', 'e2al8-c4-r3', 'e2al8-c5-baseline',
               'e2al8-c6-a-short', 'e2al8-c6-b-wing', 'e2al8-c6-c-reverse', 'e2al8-c7-r1', 'e2al8-c7-r2', 'e2al8-c8-skip',
               'e2al8-g1', 'e2al8-g2', 'e2al8-g3']
    for pid in CORRECT:
        generic(pid)
    FT = (0.0, 5.8)
    # the ONE rotation system of the lesson (learn/lib/zone32.py), by name, on the shift play
    who('e2al8-c1-shift', 'p_wing_c', 1.2, [('right wing X3 closes out', on_ball('X3')), ('top X1 sinks to the ball-side elbow', near('X1', (1.85, 6.0), 1.0)),
                                             ('weak wing X2 drops to the free-throw line', near('X2', (-0.95, 5.75), 1.0)),
                                             ('right low X5 on the ball-side block', near('X5', (2.9, 2.45), 0.8)), ('weak low X4 at the rim', at_rim('X4', 2.1))])
    who('e2al8-c1-shift', 'p_corner_c', 1.2, [('right low X5 closes out the corner', on_ball('X5')), ('left low X4 slides across to front the post', near('X4', (2.35, 1.9), 0.9)),
                                               ('weak wing X2 drops to the rim', at_rim('X2', 2.1)), ('right wing X3 sinks', near('X3', (4.3, 4.85), 1.0))])
    who('e2al8-c1-shift', 'p_lwing_c', 1.2, [('left wing X2 closes out', on_ball('X2')), ('top X1 sinks to the ball-side elbow', near('X1', (-1.85, 6.0), 1.0)),
                                              ('weak wing X3 drops to the free-throw line', near('X3', (0.95, 5.75), 1.0)), ('left low X4 on the block', near('X4', (-2.9, 2.45), 0.8)),
                                              ('weak low X5 at the rim', at_rim('X5', 2.1))])
    who('e2al8-c1-shift', 'p_lcorner_c', 1.2, [('left low X4 closes out the corner', on_ball('X4')), ('right low X5 slides across', near('X5', (-2.35, 1.9), 0.9)),
                                                ('weak wing X3 drops to the rim', at_rim('X3', 2.1))])
    # chapter 4: same corner rule, then each read follows what the defence really did
    who('e2al8-c4-r1', 'p_corner_c', 0.25, [('low defender closing out the corner', on_ball('X5', 2.6))])
    who('e2al8-c4-r3', 'shot', 0.0, [('nobody arrives: corner shooter has space', lambda P, b: (min(d(P[x], b) for x in X) > 1.6, f'{min(d(P[x], b) for x in X):.2f} m'))])
    # high post: step-up variation punished behind, deny variation leaves the perimeter
    who('e2al8-c7-r1', 'p_hp_c', 0.3, [('right low X5 steps up to the high post', on_ball('X5', 1.8))])
    # mistakes must really show the mistake
    for pid, mk in (('e2al8-c8-late', 'steal'), ('e2al8-c9-forced', 'steal')):
        pl = load(pid)
        t = pl['marks'][mk] + 0.2
        h = ball_holder(pl, t)
        ck(pid, 'MISTAKE shown: pass intercepted by the zone', bool(h) and h[0] == 'X', str(h))
    pl = load('e2al8-c9-congest')
    t = pl['marks']['crowd']
    os_ = [k for k in ['O1', 'O2', 'O3', 'O4', 'O5']]
    dm = min(d(pos(pl, a, t), pos(pl, b, t)) for i, a in enumerate(os_) for b in os_[i + 1:])
    ck('e2al8-c9-congest', 'MISTAKE shown: two attackers on the same spot (< 2.0 m)', dm < 2.0, f'{dm:.2f} m')
    nf = sum(not r['pass'] for r in R)
    for r in R:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f'{len(R) - nf}/{len(R)} rule checks pass')
    json.dump({'pass': len(R) - nf, 'total': len(R), 'checks': R}, open(os.path.join(HERE, 'rules-report.json'), 'w'), indent=1)
    sys.exit(1 if nf else 0)
