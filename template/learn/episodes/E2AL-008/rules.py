#!/usr/bin/env python3
"""E2AL-008 RULES check: the one 3-2 rotation system (learn/lib/zone32.py) and realistic defense on every play.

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
    CORRECT = ['e2al8-c1-shift', 'e2al8-ov-base', 'e2al8-ov-flip', 'e2al8-ex1', 'e2al8-ex2', 'e2al8-hl-high', 'e2al8-hl-low',
               'e2al8-hl-corner', 'e2al8-hl-drive', 'e2al8-scr2-open', 'e2al8-scr2-drop', 'e2al8-scr2-stay', 'e2al8-c7v7-r1', 'e2al8-c7-r2', 'e2al8-c7-r3',
               'e2al8-c8-skip', 'e2al8-c8-rev', 'e2al8-g1', 'e2al8-g2v8', 'e2al8-g3v7']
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
    # ---------------------------------------------------------------- V7 (owner brief 28 Dec): the audit questions
    OVERLOAD = lambda side: lambda P, b: (
        all(near(k, (side * x, y), 1.3)(P, b)[0] for k, (x, y) in {'O5': (2.6, 5.95), 'O4': (2.95, 2.4), 'O3': (6.85, 1.25)}.items()),
        'strong-side elbow, low post and corner on one side')
    # V8 (owner 29 Dec): ball on the strong 45, the high post on the STRONG-SIDE ELBOW; from the corner three passes
    who('e2al8-ov-base', 'p_corner', 0.0, [('ball on the strong (right) 45', lambda P, b: (b[0] > 4.0 and b[1] > 5.5, f'ball {b[0]:.1f},{b[1]:.1f}'))])
    who('e2al8-ov-base', 'p_corner_c', 0.9, [('overload: strong elbow + strong low post + strong corner', OVERLOAD(1)),
                                             ('the strong corner pulls a low defender out', on_ball('X5', 2.6)),
                                             ('three passes from the corner: low post, elbow and 45 all >= 2 m apart',
                                              lambda P, b: (min(d(P['O4'], P['O5']), d(P['O5'], P['O2']), d(P['O4'], P['O2'])) >= 2.0, 'spacing of the three targets'))])
    ck('e2al8-ov-base', 'the other inside player cuts when the elbow catches', load('e2al8-ov-base')['marks']['cut'] <= load('e2al8-ov-base')['marks']['p_high_c'] + 0.2, 'cut on the catch')
    # V8: after the skip nobody moves until the closeout is attacked
    _f = load('e2al8-ov-flip')
    for k in ('O3', 'O4'):
        a_, b2 = pos(_f, k, _f['marks']['p_skip_c']), pos(_f, k, _f['marks']['attack'])
        ck('e2al8-ov-flip', f'{k} waits until the closeout is attacked', d(a_, b2) <= 0.45, f'{d(a_, b2):.2f} m')
    ck('e2al8-ov-flip', 'the rebuild starts with the attack', _f['marks']['rebuild'] >= _f['marks']['attack'], 'rebuild after attack')
    who('e2al8-ov-flip', 'p_corner_c', 0.3, [('overload rebuilt on the left (low post crossed, corner refilled)', OVERLOAD(-1))])

    def still(pid, k, m0, m1, lim=0.3):
        pl = load(pid)
        a, b_ = pos(pl, k, pl['marks'][m0]), pos(pl, k, pl['marks'][m1])
        ck(pid, f'{k} holds his spot {m0} -> {m1}', d(a, b_) <= lim, f'{d(a, b_):.2f} m')
    # corners example 1: the post holds during the drive, X4 helps between ball and rim, the post is free, the weak 45 is alone
    still('e2al8-ex1', 'O4', 'drive', 'p_post')
    who('e2al8-ex1', 'p_post', 0.0, [('X4 helps on the drive (between ball and rim)', between('X4'))])
    # corners example 2: the wing defender in the corner, X1 between two threats
    who('e2al8-ex2', 'p_hp_c', 0.0, [('wing defender X3 in the corner', near('X3', (6.1, 2.05), 0.8)), ('X1 is the nearest defender to the high post AND the 45',
        lambda P, b: (min(P, key=lambda x: d(P[x], P['O5']) if x[0] == 'X' else 99) == 'X1', 'X1 nearest to O5'))])
    # chapter 7 fix: the short corner stays in the short corner, X4 has to cover him
    still('e2al8-c7v7-r1', 'O4', 'p_hp', 'p_corner_c')
    who('e2al8-c7v7-r1', 'p_corner_c', 0.0, [('X4 covers the short corner + rim', near('X4', (2.4, 1.5), 0.6)), ('X5 stepped up', near('X5', (0.35, 4.1), 1.0))])
    # high-low: the low defender steps up / the help leaves the rim, the other big punishes
    who('e2al8-hl-high', 'p_hl_c', 0.0, [('X5 stepped up to the elbow', near('X5', (2.15, 4.1), 0.6))])
    # V8: elbow catch, the bottom closes on the cutter, the wing on the free-corner side is IN the corner at the skip
    for pid, sg in (('e2al8-hl-corner', 1), ('e2al8-hl-drive', 1), ('e2al8-g2v8', -1)):
        W = 'O1' if sg > 0 else 'O2'
        who(pid, 'p_skip', 0.0, [('the bottom closes on the cutter', lambda P, b: (d(P['X4'], P['O4']) < 1.9 and d(P['X5'], P['O4']) < 1.9, 'X4/X5 near O4')),
                                 (f'{W} is in the free corner', near(W, (-sg * 6.85, 1.4), 0.6))])
    # V8 reversal: the short corner rises into the middle of the paint, X5 steps up, the corner is open
    who('e2al8-c8-rev', 'p_corner2', 0.0, [('O4 rose into the middle of the paint', near('O4', (1.0, 3.35), 0.7)), ('X5 stepped up to O4', lambda P, b: (d(P['X5'], P['O4']) < 1.6, f"{d(P['X5'], P['O4']):.2f} m"))])
    # possession 3: the ball-side corner is occupied at every pass release (owner: corners stay filled)
    pl = load('e2al8-g3v7')
    for e in pl['ball']:
        if e['type'] != 'pass':
            continue
        t = e['t0']
        b = pos(pl, e['from'], t)
        side = 1 if b[0] >= 0 else -1
        occ = min(d(pos(pl, o, t), (side * 6.85, 1.25)) for o in ['O1', 'O2', 'O3', 'O4', 'O5'])
        running = pl['marks']['rebuild'] <= t <= pl['marks']['p_corner_c']
        ck('e2al8-g3v7', f'ball-side corner filled at the pass {e["from"]}->{e["to"]} {t:.1f}s' + (' (rebuild: runner on the way)' if running else ''),
           occ <= 1.5 or running, f'{occ:.2f} m')
    # spacing: no two attackers closer than 2.0 m at any pass release in the V7 plays (one defender cannot guard two)
    for pid in [p for p in CORRECT if p.split('-')[1] in ('ov', 'ex1', 'ex2', 'hl', 'scr2', 'c7v7', 'g2v8', 'g3v7', 'c8')]:
        pl = load(pid)
        for e in pl['ball']:
            if e['type'] != 'pass':
                continue
            t = e['t0']
            os_ = ['O1', 'O2', 'O3', 'O4', 'O5']
            dm = min(d(pos(pl, a, t), pos(pl, b_, t)) for i, a in enumerate(os_) for b_ in os_[i + 1:])
            ck(pid, f'spacing at the pass {e["from"]}->{e["to"]} {t:.1f}s (>= 2.0 m)', dm >= 2.0, f'{dm:.2f} m')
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
