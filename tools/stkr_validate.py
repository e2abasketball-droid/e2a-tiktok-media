#!/usr/bin/env python3
"""E2A tactical validator - STACK PICK-AND-ROLL REMASTERED (owner brief 2026-12-09, sec. 48 tactical QC + sec. 50 ball QC).

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts) for the two reads (stkr-three / stkr-roll) against the
owner's checklist and the original play (16 Nov, _gen-stack.py). Reusable for any "ball screen + one off-ball defender with
two threats -> two reads" play that declares marks scrSet/bump/use/roll/lift/decide/pass/catch/release/make. Exit 1 on FAIL.

  python3 -I tools/stkr_validate.py --plays a.json b.json --dumps da.json db.json --out report.md
Engine frame: +x drawn on the LEFT (yaw 0); "diagram x" below = -engine x (negative = picture LEFT).
"""
import argparse, json, math, sys

ap = argparse.ArgumentParser()
ap.add_argument('--plays', nargs='+', required=True); ap.add_argument('--dumps', nargs='+', required=True); ap.add_argument('--out', required=True)
a = ap.parse_args()
RIM = (0.0, 1.575)
rows, fails = [], 0
OFF, DEF = ['O1', 'O2', 'O5'], ['X1', 'X2', 'X5']


def check(scope, name, ok, val):
    global fails
    rows.append(('PASS' if ok else 'FAIL', scope, name, val))
    fails += 0 if ok else 1


def d(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def seg_dist(p, a_, b_):
    vx, vy = b_[0] - a_[0], b_[1] - a_[1]
    u = max(0.0, min(1.0, ((p[0] - a_[0]) * vx + (p[1] - a_[1]) * vy) / max(1e-9, vx * vx + vy * vy)))
    return d(p, (a_[0] + u * vx, a_[1] + u * vy))


def load(pp, dp):
    P = json.load(open(pp)); D = json.load(open(dp)); F = D['frames']
    fr = lambda t: min(F, key=lambda f: abs(f['t'] - t))
    pos = lambda f, k: (-f['P'][k][0], f['P'][k][1])          # diagram coords
    spd = lambda f, k: math.hypot(f['P'][k][2], f['P'][k][3])
    return P, F, fr, pos, spd


plays = [load(p, q) for p, q in zip(a.plays, a.dumps)]
P0, F0, fr0, pos0, spd0 = plays[0]
M = P0['marks']
sc = 'common'
f = fr0(0.0)
check(sc, 'three attackers and three defenders (no extra players)', sorted(f['P']) == sorted(OFF + DEF), sorted(f['P']))
check(sc, 'O1 starts with the ball', f['h'] == 'O1', f['h'])
g = fr0(M['stack'] + 0.1)
o1, o5, o2 = pos0(g, 'O1'), pos0(g, 'O5'), pos0(g, 'O2')
check(sc, 'STACK: O5 in front of O1 (between O1 and the rim)', o5[1] < o1[1] - 1.5 and abs(o5[0] - o1[0]) < 1.3, [round(c, 2) for c in o5])
check(sc, 'STACK: O2 directly behind O5, closer to the rim (< 1.4 m, same lane)', o2[1] < o5[1] and d(o2, o5) < 1.4 and abs(o2[0] - o5[0]) < 0.6,
      f'{d(o2, o5):.2f} m')
check(sc, 'STACK: the shooter does NOT start in a corner / wing (inside the lane width)', abs(o2[0]) < 2.45, round(o2[0], 2))
# ---------------------------------------------------------------- ball screen
ts, tb = M['scrSet'], M['bump']
still = max(spd0(g, 'O5') for g in F0 if ts + 0.05 <= g['t'] <= tb + 0.2)
check(sc, 'SCREEN: screener stationary from set to contact (legal, no moving screen)', still <= 0.35, f'{still:.2f} m/s')
check(sc, 'SCREEN: set >= 0.3 s before O1 uses it', tb - ts >= 0.3, f'{tb - ts:.2f} s')
dc = d(pos0(fr0(tb + 0.1), 'O5'), pos0(fr0(tb + 0.1), 'X1'))
check(sc, 'SCREEN: body contact distance O5-X1 (legal, no overlap)', 0.5 <= dc <= 0.95, f'{dc:.2f} m')
du = d(pos0(fr0(M['use']), 'O1'), pos0(fr0(M['use']), 'O5'))
check(sc, 'O1 uses the screen shoulder to shoulder (<= 0.95 m from O5)', du <= 0.95, f'{du:.2f} m')
o1x = [pos0(g, 'O1')[0] for g in F0 if M['o1go'] <= g['t'] <= M['decide']]
check(sc, 'O1 turns the corner to the picture LEFT (original direction)', o1x[-1] < -2.0, round(o1x[-1], 2))
x1_detour = sum(d(pos0(F0[i], 'X1'), pos0(F0[i - 1], 'X1')) for i in range(1, len(F0)) if tb <= F0[i]['t'] <= tb + 1.4)
x1_direct = d(pos0(fr0(tb), 'X1'), pos0(fr0(tb + 1.4), 'X1'))
check(sc, 'X1 goes OVER the screen (detour, path longer than the straight line)', x1_detour > x1_direct * 1.08, f'{x1_detour:.2f} vs {x1_direct:.2f} m')
check(sc, 'X1 chases (never frozen: >= 2.5 m in the 1.4 s after the bump)', x1_detour >= 2.5, f'{x1_detour:.2f} m')
# V2 (owner 9 Dec 17:12Z) E2A COMPACT SCREEN RECOVERY: small, temporary advantage; centre-to-centre O1-X1 from the render dump
sep = [(g['t'], d(pos0(g, 'X1'), pos0(g, 'O1'))) for g in F0 if M['o1go'] <= g['t'] <= M['decide'] + 0.5]
smax = max(x for _, x in sep)
check(sc, 'V2 X1 RECOVERY: max O1-X1 separation <= 2.3 m (screen = small advantage, X1 never out of the play)', smax <= 2.3, f'{smax:.2f} m')
sdec = d(pos0(fr0(M['decide']), 'X1'), pos0(fr0(M['decide']), 'O1'))
check(sc, 'V2 X1 RECOVERY: X1 back on the ball handler at the decision (0.8-1.7 m: pressure, advantage kept)', 0.8 <= sdec <= 1.7, f'{sdec:.2f} m')
o2 = sum(1 for _, x in sep if x > 2.0) / 120
check(sc, 'V2 X1 RECOVERY: time with separation > 2 m <= 0.4 s', o2 <= 0.4, f'{o2:.2f} s')
mscr = min(d(pos0(g, 'X1'), pos0(g, 'O5')) for g in F0 if M['scrSet'] <= g['t'] <= M['decide'])
check(sc, 'V2 X1 RECOVERY: never through the screener (centre >= 0.58 m)', mscr >= 0.58, f'{mscr:.2f} m')
frozen = sum(1 for g in F0 if M['o1go'] <= g['t'] <= M.get('o1end', M['decide']) and spd0(g, 'X1') < 0.05) / 120
check(sc, 'V2 X1 RECOVERY: never frozen while the ball handler moves (<= 0.25 s, reaction only)', frozen <= 0.25, f'{frozen:.2f} s')
# ---------------------------------------------------------------- roll + lift simultaneity
check(sc, 'roll and lift start together (<= 0.2 s apart)', abs(M['roll'] - M['lift']) <= 0.2, f"{M['roll']} / {M['lift']}")
g = fr0(M['decide'])
check(sc, 'roller heading to the rim at the decision (moving, y decreasing)', F0[F0.index(g)]['P']['O5'][3] < -1.5,
      round(F0[F0.index(g)]['P']['O5'][3], 2))
check(sc, 'shooter lifting to the picture RIGHT at the decision', pos0(g, 'O2')[0] > 0.3 and F0[F0.index(g)]['P']['O2'][2] < -1.0,
      [round(c, 2) for c in pos0(g, 'O2')])
mind = min(d(pos0(h, 'O2'), pos0(h, 'O5')) for h in F0 if M['lift'] <= h['t'] <= M['decide'] + 0.6)
check(sc, 'roller and shooter never collide / share a lane (min distance)', mind >= 1.0, f'{mind:.2f} m')
x2, o5, o2 = pos0(g, 'X2'), pos0(g, 'O5'), pos0(g, 'O2')
check(sc, 'DECISION STATE: X2 is between both threats (< 3.2 m from each)', d(x2, o5) < 3.2 and d(x2, o2) < 3.2, f'{d(x2, o5):.2f} / {d(x2, o2):.2f} m')
near5 = min(DEF, key=lambda k: d(pos0(g, k), o5)) if False else None
x5 = pos0(g, 'X5')
check(sc, 'DECISION STATE: X5 still on the ball (above / behind his roller) -> X2 is the one who must decide', x5[1] > o5[1] + 0.5 and x5[0] < o5[0], [round(c, 2) for c in x5])
check(sc, 'DECISION STATE: O1 has the ball (live dribble)', g['h'] == 'O1', g['h'])
for k in DEF:
    trv = sum(d(pos0(F0[i], k), pos0(F0[i - 1], k)) for i in range(1, len(F0)) if F0[i]['t'] <= M['decide'])
    check(sc, f'{k} is alive before the decision (moves >= 0.8 m)', trv >= 0.8, f'{trv:.2f} m')
# ---------------------------------------------------------------- common state shared by the reads
for P, F, fr, pos, spd in plays[1:]:
    e = max(d(pos(fr(t), k), pos0(fr0(t), k)) for t in ((M['decide'] - 0.01) * i / 40 for i in range(41)) for k in OFF + DEF)
    check(P['id'], 'identical to the other read up to STACK_PNR_DECISION_STATE (<= 1.5 cm, engine contact solver)', e <= 0.015, f'{e:.3f} m')
    bb = max(d(fr(t)['B'], fr0(t)['B']) for t in ((M['decide'] - 0.01) * i / 40 for i in range(41)))
    check(P['id'], 'same ball up to the decision state', bb <= 0.02, f'{bb:.3f} m')
# ---------------------------------------------------------------- per read
for P, F, fr, pos, spd in plays:
    m, sid = P['marks'], P['id']
    holders = [g['h'] for g in F]
    seq = [h for i, h in enumerate(holders) if h and (i == 0 or h != holders[i - 1])]
    check(sid, 'ball possession sequence', len(seq) == 2 and seq[0] == 'O1', ' -> '.join(seq))
    worst, who = 9.0, ''
    for g in F:
        if g.get('fl') and g['B'][2] < 2.3:
            b = (-g['B'][0], g['B'][1])
            for k in DEF:
                if d(b, pos(g, k)) < worst:
                    worst, who = d(b, pos(g, k)), f"{k} @{g['t']:.2f}"
    check(sid, 'no pass through a defender (min defender distance to the low ball in flight)', worst >= 0.55, f'{worst:.2f} m {who}')
    mn, who = 9.0, ''
    for g in F[::2]:
        for i, p in enumerate(OFF + DEF):
            for q in (OFF + DEF)[i + 1:]:
                dd = d(pos(g, p), pos(g, q))
                if dd < mn:
                    mn, who = dd, f'{p}-{q} @{g["t"]:.2f}'
    check(sid, 'no bodies through each other (min centre distance >= 0.5 m)', mn >= 0.5, f'{mn:.2f} m {who}')
    vmax = max((spd(g, k), k) for g in F for k in OFF + DEF)
    check(sid, 'no teleport / superhuman speed (<= 7.5 m/s)', vmax[0] <= 7.5, f'{vmax[0]:.2f} m/s {vmax[1]}')
    oob = [(k, g['t']) for g in F for k in OFF + DEF if abs(pos(g, k)[0]) > 7.25 or pos(g, k)[1] < 0.3]
    check(sid, 'everyone inside the court', not oob, oob[:2])
    pa, ca = fr(m['pass']), fr(m['catch'])
    check(sid, 'pass leaves O1 and arrives in the receiver\'s hands (holder before / after)',
          fr(m['pass'] - 0.04)['h'] == 'O1' and fr(m['catch'] + 0.04)['h'] in ('O2', 'O5'), (fr(m['pass'] - 0.04)['h'], fr(m['catch'] + 0.04)['h']))
    if sid.endswith('three'):
        check(sid, 'READ A: X2 helps on the roll at the pass (<= 1.6 m from O5)', d(pos(pa, 'X2'), pos(pa, 'O5')) <= 1.6, f"{d(pos(pa, 'X2'), pos(pa, 'O5')):.2f} m")
        check(sid, 'READ A: X2 is between the roller and the rim (real help, not a token step)', pos(pa, 'X2')[1] < pos(pa, 'O5')[1], (round(pos(pa, 'X2')[1], 2), round(pos(pa, 'O5')[1], 2)))
        oo = min(d(pos(ca, k), pos(ca, 'O2')) for k in DEF)
        check(sid, 'READ A: shooter alone at the catch (nearest defender >= 2.5 m)', oo >= 2.5, f'{oo:.2f} m')
        rl = fr(m['release'])
        r_ = d(pos(rl, 'O2'), RIM)
        check(sid, 'READ A: shot released BEHIND the arc (> 6.75 m + 0.15 foot margin)', r_ > 6.9, f'{r_:.2f} m')
        oo = min(d(pos(rl, k), pos(rl, 'O2')) for k in DEF)
        check(sid, 'READ A: closeout late (nearest defender >= 1.4 m at release; label OPEN only if >= 1.4)', oo >= 1.4, f'{oo:.2f} m')
        x2a, x2b = d(pos(pa, 'X2'), pos(pa, 'O2')), d(pos(rl, 'X2'), pos(rl, 'O2'))
        check(sid, 'READ A: X2 recovers to the shooter (closeout, not frozen)', x2b < x2a - 2.0, f'{x2a:.2f} -> {x2b:.2f} m')
        check(sid, 'READ A: X5 takes the roller back after the help', d(pos(rl, 'X5'), pos(rl, 'O5')) < 1.6, f"{d(pos(rl, 'X5'), pos(rl, 'O5')):.2f} m")
        # skip pass lane vs X1 / X5 (2D segment, the ball is chest-high)
        lane = min(seg_dist(pos(pa, k), pos(pa, 'O1'), pos(ca, 'O2')) for k in DEF)
        check(sid, 'READ A: passing window open (defenders >= 0.7 m from the O1-O2 lane)', lane >= 0.7, f'{lane:.2f} m')
    else:
        check(sid, 'READ B: X2 stays home (moves with O2: <= 2.0 m from him at the catch, on his side)', d(pos(ca, 'X2'), pos(ca, 'O2')) <= 2.0 and pos(ca, 'X2')[0] > 0.2,
              f"{d(pos(ca, 'X2'), pos(ca, 'O2')):.2f} m")
        dd_ = [d(pos(g, 'X2'), pos(g, 'O5')) for g in F if g['t'] >= m['decide']]
        check(sid, 'READ B: X2 never steps into the roll (gap to the roller >= 1.0 m after the decision, >= 3 m at the catch)',
              min(dd_) >= 1.0 and d(pos(ca, 'X2'), pos(ca, 'O5')) >= 3.0, f"min {min(dd_):.2f} / catch {d(pos(ca, 'X2'), pos(ca, 'O5')):.2f} m")
        oo = min(d(pos(ca, k), pos(ca, 'O5')) for k in DEF)
        check(sid, 'READ B: interior window at the catch (nearest defender >= 1.3 m)', oo >= 1.3, f'{oo:.2f} m')
        x5c = d(pos(ca, 'X5'), pos(ca, 'O5')); x5r = d(pos(fr(m['release']), 'X5'), pos(fr(m['release']), 'O5'))
        check(sid, 'READ B: X5 recovers (closer at the release than at the catch, never frozen)', x5r < x5c, f'{x5c:.2f} -> {x5r:.2f} m')
        check(sid, 'READ B: X5 recovers LATE (>= 0.8 m at the release, no fabricated block)', x5r >= 0.8, f'{x5r:.2f} m')
        rl = fr(m['release'])
        check(sid, 'READ B: finish at the rim (<= 1.6 m)', d(pos(rl, 'O5'), RIM) <= 1.6, f"{d(pos(rl, 'O5'), RIM):.2f} m")
        # bounce pass physics: the ball touches the floor once between pass and catch, then rises to the hands
        fl = [g for g in F if m['pass'] < g['t'] < m['catch']]
        zmin = min(g['B'][2] for g in fl)
        lo_i = min(range(len(fl)), key=lambda i: fl[i]['B'][2])
        check(sid, 'READ B: BOUNCE PASS touches the floor (ball centre <= radius + 2 cm)', zmin <= 0.141, f'{zmin:.3f} m')
        u = (fl[lo_i]['t'] - m['pass']) / (m['catch'] - m['pass'])
        check(sid, 'READ B: bounce point from physics (COR 0.78, release/catch heights): 30-80 % of the way', 0.3 <= u <= 0.8, f'{u:.2f}')
        zc = fr(m['catch'])['B'][2]
        check(sid, 'READ B: ball rises back to the receiver\'s hands (catch height 0.7-1.3 m)', 0.7 <= zc <= 1.3, f'{zc:.2f} m')
        bp = (-fl[lo_i]['B'][0], fl[lo_i]['B'][1])
        nb = min(d(bp, pos(fl[lo_i], k)) for k in DEF)
        check(sid, 'READ B: bounce point clear of defenders\' feet (>= 0.6 m)', nb >= 0.6, f'{nb:.2f} m')
        lane = min(seg_dist(pos(pa, k), pos(pa, 'O1'), pos(ca, 'O5')) for k in DEF)
        check(sid, 'READ B: interior passing window (defenders >= 0.6 m from the O1-O5 lane at the pass)', lane >= 0.6, f'{lane:.2f} m')

with open(a.out, 'w') as fo:
    fo.write('# Stack Pick-and-Roll Remastered - tactical validator\n\n')
    fo.write(f"{sum(1 for r in rows if r[0] == 'PASS')}/{len(rows)} PASS\n\n| | scope | check | value |\n|---|---|---|---|\n")
    for r in rows:
        fo.write(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]} |\n')
for r in rows:
    if r[0] == 'FAIL':
        print('FAIL', r[1], r[2], r[3])
print(f"{sum(1 for r in rows if r[0] == 'PASS')}/{len(rows)} PASS")
sys.exit(1 if fails else 0)
