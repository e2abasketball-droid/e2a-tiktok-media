#!/usr/bin/env python3
"""EuroLeague vs NBA rim rule (2026-12-04): rule + contact audit on the SOLVED motion dump (motion-dump-v4.mts).
Checks: ball vs ring (one contact, at the planned frame, no penetration), ball vs backboard, ball vs basket axis at
the touch (inside the cylinder, fully above the ring), defender palm vs ball surface at the touch (contact, not
inside before), defender's arms / hands / head vs ring tube, net and board (no basket contact), touch at the jump apex,
feet (both off the floor at the touch).
  python3 tools/motion/rimrule_audit.py --dump d.json --play play.json --def X9 [--md out.md]"""
import argparse, json, math
BALL_R, RING_R, TUBE_R = 0.121, 0.2286, 0.008
RIM = (0.0, 1.575, 3.05)
BOARD_Y, BOARD_HW, BOARD_Z0, BOARD_Z1 = 1.2, 0.9, 2.9, 3.95
NET_H, NET_R1 = 0.40, 0.15


def ring_dist(p):
    """distance from p to the ring tube centre circle"""
    dx, dy = p[0] - RIM[0], p[1] - RIM[1]
    rr = math.hypot(dx, dy)
    return math.hypot(rr - RING_R, p[2] - RIM[2])


def seg_ring(a, b, n=24):
    return min(ring_dist([a[k] + (b[k] - a[k]) * i / n for k in range(3)]) for i in range(n + 1))


def net_dist(p):
    """distance to the net (cone from the ring down 0.40 m, radius 0.2286 -> 0.15); negative inside the net volume"""
    z = p[2]
    if z > RIM[2] or z < RIM[2] - NET_H:
        return 9.0
    u = (RIM[2] - z) / NET_H
    R = RING_R + (NET_R1 - RING_R) * u
    return math.hypot(p[0] - RIM[0], p[1] - RIM[1]) - R


def board_dist(p):
    if abs(p[0]) <= BOARD_HW and BOARD_Z0 <= p[2] <= BOARD_Z1:
        return abs(p[1] - BOARD_Y) - 0.015
    return 9.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dump', required=True); ap.add_argument('--play', required=True); ap.add_argument('--def', dest='d', default='X9')
    ap.add_argument('--md')
    a = ap.parse_args()
    D, P = json.load(open(a.dump)), json.load(open(a.play))
    M, rr = P['marks'], P['rimrule']
    hz = D['hz']
    balls = D['ball']
    fr = D['players'][a.d]['frames']
    tip = P['v33tip'][a.d]
    hand = 'R' if tip['hand'] == 1 else 'L'
    out, ok = [], True

    def rep(name, val, good, note=''):
        nonlocal ok
        ok &= good
        out.append(f"| {name} | {val} | {'PASS' if good else 'FAIL'} | {note} |")

    # ball vs ring
    dmin = [(ring_dist(b['p']) - BALL_R - TUBE_R, b['t']) for b in balls]
    pen = [x for x in dmin if x[0] < -0.004]
    contact = [x for x in dmin if x[0] < 0.01]
    rep('ball penetrates the ring', f'{len(pen)} frames', not pen, 'tolerance 4 mm')
    ct = [t for _, t in contact]
    rep('ball-ring contact frames', f'{ct[:3]}…' if len(ct) > 3 else str(ct), bool(ct) and all(abs(t - M['rim']) < 0.06 for t in ct), f"planned {M['rim']} s")
    bb = min(board_dist(b['p']) - BALL_R for b in balls)
    rep('ball vs backboard (min gap)', f'{bb:.3f} m', bb > 0.0)
    # ball continuity
    jumps = max(math.dist(balls[i]['p'], balls[i + 1]['p']) for i in range(len(balls) - 1))
    rep('ball max step per frame', f'{jumps:.3f} m', jumps < 0.25, '60 Hz; < 15 m/s')
    # touch frame
    ti = round(M['touch'] * hz)
    B = balls[ti]['p']
    ax = math.hypot(B[0] - RIM[0], B[1] - RIM[1])
    rep('ball centre from the basket axis at the touch', f'{ax:.3f} m', ax + BALL_R < RING_R, 'whole ball inside the cylinder (r 0.2286)')
    rep('ball bottom above the ring at the touch', f'{B[2] - BALL_R - RIM[2]:.3f} m', B[2] - BALL_R - RIM[2] > 0.05)
    J = fr[ti]['J']
    palm = J[f'palm{hand}']
    wr = J[f'wr{hand}']
    hd = [palm[k] - wr[k] for k in range(3)]
    hn = math.sqrt(sum(x * x for x in hd))
    tipP = [palm[k] + hd[k] / hn * 0.085 for k in range(3)]     # finger pads ~8.5 cm past the palm centre
    g = math.dist(tipP, B) - BALL_R
    rep(f'finger pads ({hand}) to ball surface at the touch', f'{g * 1000:.0f} mm', -0.02 <= g <= 0.03, 'estimate: palm + 8.5 cm along wrist->palm')
    gp = math.dist(palm, B) - BALL_R
    rep(f'palm{hand} centre to ball surface at the touch', f'{gp * 1000:.0f} mm', gp > 0.03, 'the palm itself stays outside the ball')
    inside = [round(f['t'], 3) for f, b in zip(fr, balls) if f['t'] < M['touch'] - 0.02 and math.dist(f['J'][f'palm{hand}'], b['p']) < BALL_R - 0.005]
    rep('palm inside the ball before the touch', f'{len(inside)} frames', not inside)
    # basket contact by the defender (whole clip)
    worst = (9, None, None)
    for f in fr:
        j = f['J']
        segs = [('arm' + s, j[f'sh{s}'], j[f'el{s}']) for s in 'LR'] + [('forearm' + s, j[f'el{s}'], j[f'wr{s}']) for s in 'LR'] + \
               [('hand' + s, j[f'wr{s}'], j[f'palm{s}']) for s in 'LR']
        for nm, p0, p1 in segs:
            dd = seg_ring(p0, p1) - TUBE_R - (0.035 if 'hand' in nm else 0.045)
            if dd < worst[0]:
                worst = (dd, nm, f['t'])
        for nm in ('head', 'neck', 'chest', f'palm{"L"}', 'palmR'):
            dd = min(ring_dist(j[nm]) - 0.12, net_dist(j[nm]) - 0.1, board_dist(j[nm]) - 0.1)
            if dd < worst[0]:
                worst = (dd, nm, f['t'])
    rep('defender vs ring / net / board (min clearance)', f'{worst[0]:.3f} m ({worst[1]} at {worst[2]} s)', worst[0] > 0.01, 'limb radii 35-45 mm, head 120 mm')
    # jump apex at the touch, feet off the floor
    pz = [(f['J']['pelvis'][2], f['t']) for f in fr]
    zmax, tmax = max(pz)
    rep('pelvis apex time vs touch', f'{tmax:.3f} s (touch {M["touch"]})', abs(tmax - M['touch']) < 0.06)
    feet = min(J['toeL'][2], J['toeR'][2], J['heelL'][2], J['heelR'][2])
    rep('lowest foot point at the touch', f'{feet:.3f} m', feet > 0.15)
    H = P.get('heightM', 2.24)
    p0 = 0.53 * H
    rep('jump height (pelvis apex over an upright standing pelvis 0.53 x height)', f'{zmax - p0:.3f} m', 0.45 < zmax - p0 < 0.92, f'height {H} m; elite standing vertical ~0.8-0.9 m')
    sh = J[f'sh{hand}']
    out.append(f"| (info) shoulder{hand} to ball centre at the touch | {math.dist(sh, B):.3f} m | | arm {D['players'][a.d]['arm']:.3f} m |")
    txt = '\n'.join(['| check | value | result | note |', '|---|---|---|---|'] + out)
    print(txt)
    print('RESULT', 'PASS' if ok else 'FAIL')
    if a.md:
        open(a.md, 'w').write(f"# Rim rule audit: {P['id']}\n\n{txt}\n\nRESULT: {'PASS' if ok else 'FAIL'}\n")


if __name__ == '__main__':
    main()
