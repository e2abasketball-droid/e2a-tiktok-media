#!/usr/bin/env python3
"""THE 1-3-1 ZONE EXPLAINED - tactical validator (owner brief 2026-12-08, sec. tactical QC). Run from template/:
  python3 tools/z131x_validate.py [--json out.json]
Every claim the edit makes on screen ("2 ON 1 TRAP", "DENY THE ESCAPE PASSES", "4 VS 3 AWAY", "OPEN MIDDLE", "OPEN CORNER THREE",
"BEHIND THE TAIL") is checked here on the real play tracks, never deduced from the graphics. Distances in metres.
"""
import argparse, json, math, os, sys

T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'z131x-{k}.json'))) for k in ('form', 'traps', 'corner', 'tail')}
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']; DEF = ['X1', 'X2', 'X3', 'X4', 'X5']
RIM = (0.0, 1.575)          # FIBA: rim centre 1.575 m from the baseline (x is flipped in engine coords, distances unchanged)
R3 = 6.75; CORNER3 = 6.6
RES = []


def pos(play, pid, t):
    w = PL[play]['tracks'][pid]
    t = max(0.0, min(PL[play]['duration'], t))
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]))
    return tuple(w[-1][1:3]) if t > w[0][0] else tuple(w[0][1:3])


d = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1])


def seg_d(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    u = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / max(1e-9, ax * ax + ay * ay)))
    return d(p, (a[0] + u * ax, a[1] + u * ay))


def check(name, ok, value):
    RES.append({'check': name, 'ok': bool(ok), 'value': value})


def nearest_def(play, pid, t, excl=()):
    p = pos(play, pid, t)
    return min((d(p, pos(play, x, t)), x) for x in DEF if x not in excl)


def three_pt(p):
    return abs(p[0]) >= CORNER3 if p[1] <= 2.99 else d(p, RIM) >= R3


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--json'); a = ap.parse_args()
    MT, MC, MI = PL['traps']['marks'], PL['corner']['marks'], PL['tail']['marks']
    # 1 spacing: no two bodies closer than 0.55 m (no intersections), all plays, every 1/30 s
    for k, p in PL.items():
        worst = (9, '', 0)
        ids = OFF + DEF
        for i in range(int(p['duration'] * 30) + 1):
            t = i / 30
            for x in range(len(ids)):
                for y in range(x + 1, len(ids)):
                    dd = d(pos(k, ids[x], t), pos(k, ids[y], t))
                    if dd < worst[0]:
                        worst = (dd, f'{ids[x]}-{ids[y]}', round(t, 2))
        check(f'{k}: min body distance >= 0.55', worst[0] >= 0.55, [round(worst[0], 2), worst[1], worst[2]])
        # 2 speed: nobody faster than 8.5 m/s (sprint ceiling), 0.1 s windows
        vmax = (0, '', 0)
        for pid in ids:
            for i in range(int(p['duration'] * 10)):
                v = d(pos(k, pid, i / 10), pos(k, pid, i / 10 + 0.1)) / 0.1
                vmax = max(vmax, (v, pid, round(i / 10, 1)))
        check(f'{k}: max speed <= 8.5 m/s', vmax[0] <= 8.5, [round(vmax[0], 2), vmax[1], vmax[2]])
    # 3 the 1-3-1 shape at the start (chaser top, three across, tail under the rim)
    f = lambda pid: pos('form', pid, 0.0)
    check('form: chaser is the highest defender', f('X1')[1] == max(f(x)[1] for x in DEF), [round(f('X1')[1], 2)])
    check('form: tail is the lowest defender, near the rim line', f('X5')[1] == min(f(x)[1] for x in DEF) and f('X5')[1] < 3.0, [round(f('X5')[1], 2)])
    check('form: wings on both sides, middle between them', f('X2')[0] * f('X4')[0] < 0 and abs(f('X3')[0]) < 1.0, [round(f('X2')[0], 2), round(f('X4')[0], 2), round(f('X3')[0], 2)])
    # 4 SIDELINE TRAP: chaser + right wing on the ball (2 on 1), near the sideline
    t = MT['trap1']
    b = pos('traps', 'O2', t)
    ds = [round(d(b, pos('traps', x, t)), 2) for x in ('X1', 'X4')]
    check('sideline trap: X1 and X4 within 1.6 m of O2', max(ds) <= 1.6, ds)
    check('sideline trap: ball within 2.2 m of the sideline (|x| >= 5.3)', abs(b[0]) >= 5.3, round(abs(b[0]), 2))
    # 5 CORNER TRAP: tail + right wing on O3, chaser released
    t = MT['trap2']
    b = pos('traps', 'O3', t)
    ds = [round(d(b, pos('traps', x, t)), 2) for x in ('X5', 'X4')]
    check('corner trap: X5 and X4 within 1.6 m of O3', max(ds) <= 1.6, ds)
    check('corner trap: chaser no longer trapping (> 2.5 m from the ball)', d(b, pos('traps', 'X1', t)) > 2.5, round(d(b, pos('traps', 'X1', t)), 2))
    # 6 LANE DENIAL (same lanes and reach as the laneDeny overlay)
    for to, by, reach in (('O2', 'X1', 1.4), ('O1', 'X3', 1.4), ('O4', 'X2', 1.5)):
        dd = seg_d(pos('traps', by, t), b, pos('traps', to, t))
        check(f'corner trap: {by} within {reach} m of lane O3->{to}', dd <= reach, round(dd, 2))
    # 7 WEAKNESS at the trap state: 2 on the ball, 4 vs 3 away, open middle
    tc = 0.0
    b = pos('corner', 'O2', tc)
    on_ball = [x for x in DEF if d(b, pos('corner', x, tc)) <= 1.8]
    check('trap state: exactly 2 defenders on the ball', sorted(on_ball) == ['X1', 'X4'], on_ball)
    check('trap state: 4 offense vs 3 defenders away from the ball', len([o for o in OFF if o != 'O2']) == 4 and len(DEF) - len(on_ball) == 3, [4, len(DEF) - len(on_ball)])
    fl = pos('corner', 'O5', MC['catch'])
    nd = nearest_def('corner', 'O5', MC['catch'])
    check('flash middle: O5 catches with nearest defender >= 1.5 m', nd[0] >= 1.5, [round(nd[0], 2), nd[1], [round(fl[0], 2), round(fl[1], 2)]])
    check('flash middle: catch is in the middle (|x| <= 1.5, 4.5 <= y <= 7.5)', abs(fl[0]) <= 1.5 and 4.5 <= fl[1] <= 7.5, [round(fl[0], 2), round(fl[1], 2)])
    # 8 two reads from one decision state
    worst = 0.0
    for pid in OFF + DEF:
        for i in range(int(MC['decide'] * 30) + 1):
            worst = max(worst, d(pos('corner', pid, i / 30), pos('tail', pid, i / 30)))
    check('reads identical up to decide', worst < 1e-3, round(worst, 5))
    # 9 READ 1: tail stays home -> opposite corner three, open, behind the arc
    p4 = pos('corner', 'O4', MC['release'])
    nd = nearest_def('corner', 'O4', MC['release'])
    check('read 1: O4 shoots behind the three-point line', three_pt(p4), [round(p4[0], 2), round(p4[1], 2)])
    check('read 1: O4 open at release (nearest defender >= 2.5 m)', nd[0] >= 2.5, [round(nd[0], 2), nd[1]])
    check('read 1: tail stays near the rim on the pass (y <= 3)', pos('corner', 'X5', MC['pass2'])[1] <= 3.0, round(pos('corner', 'X5', MC['pass2'])[1], 2))
    # 10 READ 2: tail flies out -> catch behind him, layup
    p3 = pos('tail', 'O3', MI['catch2']); x5 = pos('tail', 'X5', MI['catch2'])
    nd = nearest_def('tail', 'O3', MI['catch2'])
    check('read 2: O3 catches with nearest defender >= 1.5 m', nd[0] >= 1.5, [round(nd[0], 2), nd[1]])
    check('read 2: O3 is behind the tail (closer to the baseline/rim than X5)', d(p3, RIM) < d(x5, RIM), [round(d(p3, RIM), 2), round(d(x5, RIM), 2)])
    check('read 2: tail left the rim area at the pass (dist to rim >= 2.5 m)', d(pos('tail', 'X5', MI['pass2']), RIM) >= 2.5, round(d(pos('tail', 'X5', MI['pass2']), RIM), 2))
    ok = sum(r['ok'] for r in RES)
    for r in RES:
        print(('PASS ' if r['ok'] else 'FAIL ') + r['check'], r['value'])
    print(f'{ok}/{len(RES)}')
    if a.json:
        json.dump({'passed': ok, 'total': len(RES), 'checks': RES}, open(a.json, 'w'), indent=1)
    sys.exit(0 if ok == len(RES) else 1)


if __name__ == '__main__':
    main()
