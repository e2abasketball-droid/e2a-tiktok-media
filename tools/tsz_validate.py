#!/usr/bin/env python3
"""E2A tactical validator - TRIPLE SCREEN ZONE OVERLOAD (owner brief 2026-12-08, sec. 50 "QC táctico obligatorio").

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts) for the three reads (tsz-shoot / tsz-kick / tsz-cut)
against the owner's checklist and the reference reading. Reusable for any "three screens -> 2 vs 1 -> N reads" play that
declares marks pass1/catch1/scr1Set/scr2Set/scr3Set/use1/use2/bump1..3/decide and screenRef. Exit 1 on any FAIL.

  python3 -I tools/tsz_validate.py --plays a.json b.json c.json --dumps da.json db.json dc.json --out report.md
Engine frame: +x drawn on the LEFT (yaw 0); "diagram x" below = -engine x (negative = picture LEFT).
"""
import argparse, json, math, sys

ap = argparse.ArgumentParser()
ap.add_argument('--plays', nargs='+', required=True); ap.add_argument('--dumps', nargs='+', required=True); ap.add_argument('--out', required=True)
a = ap.parse_args()
RIM = (0.0, 1.575)
rows, fails = [], 0
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']


def check(scope, name, ok, val):
    global fails
    rows.append(('PASS' if ok else 'FAIL', scope, name, val))
    fails += 0 if ok else 1


def d(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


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
# ---------------------------------------------------------------- formation (reference spots, +/- 0.7 m)
REF0 = {'O1': (-0.3, 9.6), 'O2': (5.7, 6.9), 'O3': (-5.7, 7.4), 'O4': (6.1, 1.4), 'O5': (-2.65, 0.8),
        'X1': (-2.2, 7.15), 'X2': (1.7, 7.2), 'X3': (3.75, 2.95), 'X4': (-3.85, 2.4), 'X5': (0.0, 3.9)}
f = fr0(0.0)
check(sc, 'five attackers and five defenders', len(f['P']) == 10 and all(k in f['P'] for k in OFF + DEF), sorted(f['P']))
for k, r in REF0.items():
    e = d(pos0(f, k), r)
    check(sc, f'start spot {k} vs reference', e <= 0.7, f'{e:.2f} m')
check(sc, 'O5 starts in the LEFT dunker spot (not the corner)', pos0(f, 'O5')[0] < -2.2 and pos0(f, 'O5')[1] < 1.6 and abs(pos0(f, 'O5')[0]) < 3.5, pos0(f, 'O5'))
check(sc, 'O1 starts with the ball', f['h'] == 'O1', f['h'])
# ---------------------------------------------------------------- phase A
f = fr0(M['catch1'] + 0.05)
check(sc, 'O1 passes to O3 (left wing)', f['h'] == 'O3' and pos0(f, 'O3')[0] < -4.5, (f['h'], [round(c, 2) for c in pos0(f, 'O3')]))
mind = min(d(pos0(g, 'O2'), pos0(g, 'O4')) for g in F0 if g['t'] <= M['scr2Set'])
check(sc, 'O2/O4 exchange without sharing a spot (min distance)', mind >= 1.2, f'{mind:.2f} m')
g = fr0(M['decide'])
check(sc, 'O2 ends in the RIGHT corner behind the arc', pos0(g, 'O2')[0] > 6.6 and pos0(g, 'O2')[1] < 2.6, [round(c, 2) for c in pos0(g, 'O2')])
x1m = d(pos0(fr0(0), 'X1'), pos0(fr0(M['catch1'] + 0.6), 'X1'))
check(sc, 'X1 steps out to the ball on the first pass (zone shift)', x1m >= 1.2, f'{x1m:.2f} m')
movers = sum(1 for k in DEF if d(pos0(fr0(0), k), pos0(fr0(M['catch1'] + 0.8), k)) > 0.4)
check(sc, 'zone adjusts as a unit (>= 3 defenders move on the pass)', movers >= 3, movers)
# ---------------------------------------------------------------- screens
for n, (s, x, kset, kbump) in enumerate([('O1', 'X1', 'scr1Set', 'bump1'), ('O4', 'X2', 'scr2Set', 'bump2'), ('O5', 'X5', 'scr3Set', 'bump3')], 1):
    ts, tb = M[kset], M[kbump]
    still = max(spd0(g, s) for g in F0 if ts + 0.05 <= g['t'] <= tb + 0.2)
    check(sc, f'SCREEN {n} {s} on {x}: screener stationary from set to contact', still <= 0.35, f'{still:.2f} m/s')
    check(sc, f'SCREEN {n}: set >= 0.3 s before the contact (no moving screen)', tb - ts >= 0.3, f'{tb - ts:.2f} s')
    dc = d(pos0(fr0(tb + 0.1), s), pos0(fr0(tb + 0.1), x))
    check(sc, f'SCREEN {n}: body contact distance (legal, no overlap)', 0.5 <= dc <= 0.95, f'{dc:.2f} m')
    if n == 3:
        ds = d(pos0(fr0(ts), s), pos0(fr0(ts), x))
        check(sc, 'SCREEN 3 is blind: >= 1 normal step (0.9 m) from X5 when set', ds >= 0.9, f'{ds:.2f} m')
        ball = pos0(fr0(ts), 'O3'); x5 = pos0(fr0(ts), 'X5'); o5 = pos0(fr0(ts), 'O5')
        vb = (ball[0] - x5[0], ball[1] - x5[1]); vs = (o5[0] - x5[0], o5[1] - x5[1])
        ang = math.degrees(math.acos((vb[0] * vs[0] + vb[1] * vs[1]) / (math.hypot(*vb) * math.hypot(*vs))))
        check(sc, 'SCREEN 3 outside X5\'s field of vision (angle ball-X5-screener > 100 deg)', ang > 100, f'{ang:.0f} deg')
for n, (s, k) in enumerate([('O1', 'use1'), ('O4', 'use2')], 1):
    du = d(pos0(fr0(M[k]), 'O3'), pos0(fr0(M[k]), s))
    check(sc, f'O3 uses screen {n} (passes within 1.25 m of {s})', du <= 1.25, f'{du:.2f} m')
check(sc, 'O3 uses BOTH screens in order (1 then 2) with the ball', M['use1'] < M['use2'] and fr0(M['use1'])['h'] == 'O3' and fr0(M['use2'])['h'] == 'O3',
      (M['use1'], M['use2']))
check(sc, 'no pass between the screens (O3 keeps the ball to the decision)', all(g['h'] == 'O3' for g in F0 if M['catch1'] + 0.05 <= g['t'] <= M['decide']), '')
check(sc, 'screen 3 timed between the two ball screens / before O3 reaches the right side',
      M['use1'] <= M['scr3Set'] <= M['use2'] and M['bump3'] < M['decide'], (M['use1'], M['scr3Set'], M['use2'], M['bump3'], M['decide']))
o3x = [pos0(g, 'O3')[0] for g in F0 if M['o3go'] <= g['t'] <= M['decide']]
check(sc, 'O3 path LEFT WING -> TOP -> RIGHT (no mirror)', o3x[0] < -4 and min(abs(x) for x in o3x) < 1.0 and o3x[-1] > 3.5, (round(o3x[0], 2), round(o3x[-1], 2)))
# defenders are never frozen: every defender moves during the action
for k in DEF:
    tr = sum(d(pos0(F0[i], k), pos0(F0[i - 1], k)) for i in range(1, len(F0)) if F0[i]['t'] <= M['decide'])
    check(sc, f'{k} is alive (moves >= 0.8 m before the decision)', tr >= 0.8, f'{tr:.2f} m')
# ---------------------------------------------------------------- 2 vs 1 at the decision state
g = fr0(M['decide'])
o3, o2, x3 = pos0(g, 'O3'), pos0(g, 'O2'), pos0(g, 'X3')
near3 = min(DEF, key=lambda k: d(pos0(g, k), o3)); near2 = min(DEF, key=lambda k: d(pos0(g, k), o2))
check(sc, 'X3 is the nearest defender to BOTH O3 and O2 (one defender, two threats)', near3 == 'X3' and near2 == 'X3', (near3, near2))
oth3 = min(d(pos0(g, k), o3) for k in DEF if k != 'X3'); oth2 = min(d(pos0(g, k), o2) for k in DEF if k != 'X3')
check(sc, 'other defenders late to O3 (>= 2.0 m) and to O2 (>= 3.2 m): local, temporary 2 vs 1', oth3 >= 2.0 and oth2 >= 3.2, f'{oth3:.2f} / {oth2:.2f} m')
check(sc, 'X3 between the threats (< 3.6 m from each)', d(x3, o3) < 3.6 and d(x3, o2) < 3.6, f'{d(x3, o3):.2f} / {d(x3, o2):.2f} m')
r3d = d(o3, RIM)
check(sc, 'O3 arrival spot = reference (inside the arc: long two, no +3)', r3d < 6.75, f'{r3d:.2f} m from the rim')
# ---------------------------------------------------------------- common state shared by the reads
for P, F, fr, pos, spd in plays[1:]:
    e = max(d(pos(fr(t), k), pos0(fr0(t), k)) for t in (M['decide'] * i / 20 for i in range(21)) for k in OFF + DEF)
    check(P['id'], 'identical to the other reads up to the decision state', e <= 0.01, f'{e:.3f} m')
# ---------------------------------------------------------------- per read
for P, F, fr, pos, spd in plays:
    m, sid = P['marks'], P['id']
    holders = [g['h'] for g in F]
    seq = [h for i, h in enumerate(holders) if h and (i == 0 or h != holders[i - 1])]
    check(sid, 'ball possession sequence', True, ' -> '.join(seq))
    # passes never go through a defender (low ball in flight)
    worst = 9.0
    for g in F:
        if g.get('fl') and g['B'][2] < 2.3:
            b = (-g['B'][0], g['B'][1])
            worst = min(worst, min(d(b, pos(g, k)) for k in DEF))
    check(sid, 'no pass through a defender (min defender distance to the low ball in flight)', worst >= 0.55, f'{worst:.2f} m')
    # no bodies through each other
    mn, who = 9.0, ''
    for g in F[::4]:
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
    if sid.endswith('shoot'):
        g = fr(m['release'])
        check(sid, 'READ 1: X3 stays with the corner (>= 2.4 m from the shooter at release)', d(pos(g, 'X3'), pos(g, 'O3')) >= 2.4, f"{d(pos(g, 'X3'), pos(g, 'O3')):.2f} m")
        oo = min(d(pos(g, k), pos(g, 'O3')) for k in DEF)
        check(sid, 'READ 1: shot window (nearest defender >= 1.6 m at release)', oo >= 1.6, f'{oo:.2f} m')
        check(sid, 'READ 1: shot is a LONG TWO (inside the arc) -> no +3 graphic', d(pos(g, 'O3'), RIM) < 6.75, f"{d(pos(g, 'O3'), RIM):.2f} m")
    elif sid.endswith('kick'):
        g = fr(m['pass'])
        check(sid, 'READ 2: X3 committed to O3 at the pass (<= 1.7 m)', d(pos(g, 'X3'), pos(g, 'O3')) <= 1.7, f"{d(pos(g, 'X3'), pos(g, 'O3')):.2f} m")
        g = fr(m['catch'])
        oo = min(d(pos(g, k), pos(g, 'O2')) for k in DEF)
        check(sid, 'READ 2: corner open at the catch (nearest defender >= 2.3 m)', oo >= 2.3, f'{oo:.2f} m')
        g = fr(m['release'])
        check(sid, 'READ 2: corner three (behind the line)', pos(g, 'O2')[0] > 6.6, round(pos(g, 'O2')[0], 2))
        check(sid, 'READ 2: X3 recovers (closeout) instead of freezing', d(pos(g, 'X3'), pos(g, 'O2')) < d(pos(fr(m['pass']), 'X3'), pos(fr(m['pass']), 'O2')) - 1.0, '')
    else:
        g = fr(m['pass'])
        check(sid, 'READ 3: X3 jumps the ball (<= 1.7 m from O3 at the pass)', d(pos(g, 'X3'), pos(g, 'O3')) <= 1.7, f"{d(pos(g, 'X3'), pos(g, 'O3')):.2f} m")
        g = fr(m['catch'])
        oo = min(d(pos(g, k), pos(g, 'O2')) for k in DEF)
        check(sid, 'READ 3: cutter open at the catch (nearest defender >= 1.4 m)', oo >= 1.4, f'{oo:.2f} m')
        c = pos(g, 'O2')
        check(sid, 'READ 3: cut ends in the short baseline area RIGHT of the lane (reference), not across the baseline', 1.2 < c[0] < 3.6 and c[1] < 3.0, [round(v, 2) for v in c])
        g = fr(m['release'])
        check(sid, 'READ 3: finish at the rim (<= 1.6 m)', d(pos(g, 'O2'), RIM) <= 1.6, f"{d(pos(g, 'O2'), RIM):.2f} m")
        help_ = min(d(pos(g, k), pos(g, 'O2')) for k in ('X4', 'X5'))
        check(sid, 'READ 3: interior help tries to arrive (X4/X5 within 2.6 m at release)', help_ <= 2.6, f'{help_:.2f} m')

with open(a.out, 'w') as fo:
    fo.write('# Triple Screen Zone Overload - tactical validator\n\n')
    fo.write(f"{sum(1 for r in rows if r[0] == 'PASS')}/{len(rows)} PASS\n\n| | scope | check | value |\n|---|---|---|---|\n")
    for r in rows:
        fo.write(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]} |\n')
for r in rows:
    if r[0] == 'FAIL':
        print('FAIL', r[1], r[2], r[3])
print(f"{sum(1 for r in rows if r[0] == 'PASS')}/{len(rows)} PASS")
sys.exit(1 if fails else 0)
