#!/usr/bin/env python3
"""E2AL-012 defensive RULES check: the ONE 3-2 rotation system (plays.py header, learn/lib/zone32.py; same as E2AL-008).

Generic, on every "correct" play, 1.2 s after every catch (zone settled):
  pressure    a defender within 2.0 m of the ball
  rim         a defender within 2.6 m of the rim (3-2: the lows guard the blocks at the top picture)
Specific situations (rot / hp / sc / full): who pressures, who helps, who protects the rim, by name.
Mistake plays (m-*, *-bad, c4-wild/late, c8-slow, c9-nobox, c5-collapse) must SHOW the mistake.

  python3 learn/episodes/E2AL-012/rules.py   (from template/) -> rules-report.json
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
    P = 'e2al12-'
    for k in ['rot', 'c4-good', 'c5-base', 'c6-deny', 'c6-base', 'c6-rev', 'c7-good', 'c8-fast', 'c9-reb', 'c10-32', 'g1', 'g2', 'g3-good']:
        generic(P + k)
    FT = (0.0, 5.8)
    REL = (1.85, 6.0)        # right elbow (X1 on a right-wing ball)
    who(P + 'rot', 'top', 0.5, [('X1 pressures the ball', on_ball('X1', 1.4)), ('X4 on the left block', near('X4', (-1.95, 2.55), 0.4)),
                               ('X5 on the right block', near('X5', (1.95, 2.55), 0.4))])
    who(P + 'rot', 'p_wing_c', 1.3, [('X3 closes out', on_ball('X3')), ('X1 drops to the ball-side elbow', near('X1', REL, 0.6)),
                                     ('X2 sinks to the free-throw line', near('X2', (-0.95, 5.75), 0.6)), ('X5 takes the ball-side post', near('X5', (2.9, 2.45), 0.5)),
                                     ('X4 at the rim', at_rim('X4', 0.8))])
    who(P + 'rot', 'p_corner_c', 1.3, [('X5 (low) takes the corner', on_ball('X5')), ('X4 crosses to the ball-side post', between('X4')),
                                       ('X3 sinks into the gap (cuts off the pass back)', near('X3', (4.3, 4.85), 0.6)), ('X1 holds the high post', near('X1', (1.6, 5.5), 0.6)),
                                       ('X2 drops to the rim', at_rim('X2', 1.1))])
    who(P + 'rot', 'p_rev2_c', 1.3, [('X2 closes out (mirror)', on_ball('X2')), ('X1 at the left elbow', near('X1', (-1.85, 6.0), 0.6)),
                                     ('X3 sinks', near('X3', (0.95, 5.75), 0.6)), ('X4 on the left post', near('X4', (-2.9, 2.45), 0.5)), ('X5 at the rim', at_rim('X5', 0.8))])
    who(P + 'rot', 'p_skip_c', 0.9, [('weak-side wing X3 closes out short', on_ball('X3', 1.6)), ('X1 slid to the right elbow', near('X1', REL, 0.7)),
                                     ('X4 slid to the rim', at_rim('X4', 0.9))])
    who(P + 'c4-good', 'p_corner_c', 1.0, [('X5 closes out', on_ball('X5', 1.4)), ('X4 takes the post', between('X4')), ('X2 at the rim', at_rim('X2', 1.1))])
    who(P + 'c5-base', 'take', 0.0, [('X4 takes the baseline cutter first', lambda Q, b: (d(Q['X4'], Q['O5']) <= 2.0, f"{d(Q['X4'], Q['O5']):.2f} m"))])
    who(P + 'c5-base', 'p_sc_c', 1.0, [('X5 plays the short corner', on_ball('X5', 1.4)), ('X4 inside', between('X4')), ('X2 at the rim', at_rim('X2', 1.7))])
    who(P + 'c6-deny', 'drop', 0.3, [('X1 dropped between the ball and the high post', lambda Q, b: (d(Q['X1'], Q['O5']) <= 1.4, f"{d(Q['X1'], Q['O5']):.2f} m"))])
    for k in ('c6-shot', 'c6-base', 'c6-drive', 'c6-rev'):
        who(P + k, 'p_hp_c', 0.8, [('X1 turns and pressures the high post', on_ball('X1', 1.4)), ('the lows stay home (both inside 3.3 m of the rim)',
             lambda Q, b: (max(d(Q['X4'], RIM), d(Q['X5'], RIM)) <= 3.3, f"{d(Q['X4'], RIM):.2f} / {d(Q['X5'], RIM):.2f} m"))])
    # (20 Dec 2026, owner V4 "3:10") X1 closes the passing line, then pressures from the rim side; wings ready to help
    def rim_side(x, o, r=1.3, off=0.6):
        def f(Q, b):
            vx, vy = RIM[0] - Q[o][0], RIM[1] - Q[o][1]
            L = math.hypot(vx, vy)
            px, py = Q[x][0] - Q[o][0], Q[x][1] - Q[o][1]
            al = (px * vx + py * vy) / L
            of = abs(px * vy - py * vx) / L
            return 0.3 < al <= r and of <= off, f'{x} along {al:.2f} off {of:.2f}'
        return f
    for k in ('c6-shot', 'c6-base', 'c6-drive', 'c6-rev'):
        who(P + k, 'p_hp_c', 0.0, [('X1 closed the passing line (within 1.0 m of the receiver on the catch)', lambda Q, b: (d(Q['X1'], Q['O5']) <= 1.0, f"{d(Q['X1'], Q['O5']):.2f} m"))])
        who(P + k, 'p_hp_c', 0.6, [('X1 pressures between the high post and the rim', rim_side('X1', 'O5')),
                                   ('both wings ready to help (within 3.0 m of the ball)', lambda Q, b: (max(d(Q['X2'], Q['O5']), d(Q['X3'], Q['O5'])) <= 3.0,
                                    f"{d(Q['X2'], Q['O5']):.2f} / {d(Q['X3'], Q['O5']):.2f} m"))])
    who(P + 'c6-drive', 'wall', 0.0, [('advantage: the wing X3 jumps and stops the ball', lambda Q, b: (d(Q['X3'], Q['O5']) <= 1.2, f"{d(Q['X3'], Q['O5']):.2f} m")),
                                      ('the lows stay home', lambda Q, b: (max(d(Q['X4'], RIM), d(Q['X5'], RIM)) <= 2.0, f"{d(Q['X4'], RIM):.2f} / {d(Q['X5'], RIM):.2f} m"))])
    who(P + 'c6-drive', 'p_out_c', 0.9, [('X-out: X1 closes out the kick-out (X3\'s man)', on_ball('X1', 1.5)), ('X3 dropped inside', at_rim('X3', 2.2))])
    # (20 Dec 2026, owner V4 "6:55") corner -> short corner: X4 out, X3 rim, X5 stays with the corner
    who(P + 'g2', 'p_sc_c', 0.9, [('X4 steps out to the short corner', on_ball('X4', 1.4)), ('X3 rotates to protect the rim', at_rim('X3', 1.7)),
                                 ('X5 stays with the corner shooter', lambda Q, b: (d(Q['X5'], Q['O4']) <= 1.4, f"{d(Q['X5'], Q['O4']):.2f} m"))])
    who(P + 'c6-base', 'p_base_c', 1.0, [('the low closes out the baseline pass', on_ball('X5', 1.5))])
    who(P + 'c6-rev', 'p_rev_c', 1.0, [('X2 closes out the reversal', on_ball('X2', 1.6))])
    who(P + 'c6-step', 'step', 0.6, [('variation: X4 steps up', on_ball('X4', 1.4)), ('the rim is still covered (X2 behind it)', at_rim('X2', 1.6))])
    who(P + 'c7-good', 'p_corner_c', 1.0, [('X5 in the corner', on_ball('X5', 1.4)), ('X4 fronts the short corner', lambda Q, b: (d(Q['X4'], Q['O5']) <= 1.1, f"{d(Q['X4'], Q['O5']):.2f} m")),
                                         ('X2 at the rim', at_rim('X2', 1.1))])
    who(P + 'c8-fast', 'arrive', 0.0, [('anticipation: X2 arrives with the catch', on_ball('X2', 2.0))])
    for pid, pairs in ((P + 'c9-reb', [('X2', 'O3'), ('X4', 'O5'), ('X3', 'O2')]), (P + 'g1', [('X4', 'O5'), ('X2', 'O3')]), (P + 'g3-good', [('X2', 'O3'), ('X4', 'O5')])):
        pl = load(pid)
        t = pl['marks']['rim'] + 0.25
        for x, o in pairs:
            px, po = pos(pl, x, t), pos(pl, o, t)
            ck(pid, f'box-out {x} on {o} (rim contact + 0.25 s)', d(px, po) <= 1.0 and d(px, RIM) < d(po, RIM), f'{d(px, po):.2f} m apart')
    for pid in ('c6-shot', 'c9-reb', 'g1', 'g2', 'g3-good'):
        pl = load(P + pid)
        ck(P + pid, 'defensive rebound secured', any(e['type'] == 'reb' and e['player'][0] == 'X' for e in pl['ball']))
    # mistakes must really show the mistake
    def scored(pid):
        pl = load(P + pid)
        return any(e['type'] in ('shot', 'layup') and e.get('make', True) and e['player'][0] == 'O' for e in pl['ball'])
    for k in ('c4-wild', 'c4-late', 'c5-collapse', 'c7-bad', 'c8-slow', 'm-static', 'm-double', 'm-post', 'm-hp', 'm-over', 'm-base', 'g3-bad'):
        ck(P + k, 'MISTAKE shown: the offense scores', scored(k))
    pl = load(P + 'c9-nobox')
    ck(P + 'c9-nobox', 'MISTAKE shown: offensive rebound', any(e['type'] == 'reb' and e['player'][0] == 'O' for e in pl['ball']))
    pl = load(P + 'm-double')
    t = pl['marks']['double']
    ck(P + 'm-double', 'MISTAKE shown: both lows within 1.6 m of the cutter', all(d(pos(pl, x, t), pos(pl, 'O5', t)) <= 1.6 for x in ('X4', 'X5')))
    pl = load(P + 'c10-32'); pl2 = load(P + 'c10-23')
    t = pl['marks']['p_corner_c'] + 1.2
    # who protects the rim with the ball in the corner, and how far it travelled from the wing picture
    t0 = pl['marks']['p_corner']
    r32 = min(['X1', 'X2', 'X3', 'X4', 'X5'], key=lambda x: d(pos(pl, x, t), RIM))
    r23 = min(['X1', 'X2', 'X3', 'X4', 'X5'], key=lambda x: d(pos(pl2, x, t), RIM))
    tr32, tr23 = d(pos(pl, r32, t0), pos(pl, r32, t)), d(pos(pl2, r23, t0), pos(pl2, r23, t))
    ck(P + 'c10', 'comparison: 3-2 rim protector is a WING (X2) that travels further than the 2-3 one',
       r32 == 'X2' and tr32 > tr23 + 1.5, f'3-2 {r32} {tr32:.2f} m, 2-3 {r23} {tr23:.2f} m')
    ck(P + 'c10', 'comparison: ball at the top, 3-2 has more defenders above the free-throw line',
       sum(pos(pl, x, 0.5)[1] > 5.8 for x in ['X1', 'X2', 'X3', 'X4', 'X5']) > sum(pos(pl2, x, 0.5)[1] > 5.8 for x in ['X1', 'X2', 'X3', 'X4', 'X5']), '')
    nf = sum(not r['pass'] for r in R)
    for r in R:
        if not r['pass'] or '-v' in sys.argv:
            print(('PASS ' if r['pass'] else 'FAIL ') + r['play'] + ' | ' + r['check'] + ' | ' + r['info'])
    print(f'{len(R) - nf}/{len(R)} rule checks pass')
    json.dump({'pass': len(R) - nf, 'total': len(R), 'checks': R}, open(os.path.join(HERE, 'rules-report.json'), 'w'), indent=1)
    sys.exit(1 if nf else 0)
