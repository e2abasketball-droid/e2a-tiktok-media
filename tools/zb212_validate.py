#!/usr/bin/env python3
"""E2A tactical validator - 2-1-2 WEAK-SIDE PIN & SKIP (PROJECT ZONE BREAKER, owner brief 2026-12-10, sec. 7-19 + 94).

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts) for the two reads (zb212-three / zb212-inside):
2-1-2 shape (middle defender at the high-post area, not a 2-3), zone shift on the wing catch, legal pin (blind, set early,
stationary, contact distance), skip-pass window over the top line, defenders alive during the flight, read A late
contest (no wide-open fabricated three), read B closeout + inside window with honest help, shared decision state.
  python3 -I tools/zb212_validate.py --plays three.json inside.json --dumps d3.json di.json --out report.md
Engine frame: +x drawn on the LEFT (yaw 0); "diagram x" = -engine x (negative = picture LEFT). Exit 1 on any FAIL.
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


def behind_arc(p):
    return (abs(p[0]) >= 6.6 and p[1] <= 2.99) or d(p, RIM) >= 6.75


def load(pp, dp):
    P = json.load(open(pp)); D = json.load(open(dp)); F = D['frames']
    fr = lambda t: min(F, key=lambda f: abs(f['t'] - t))
    pos = lambda f, k: (-f['P'][k][0], f['P'][k][1])
    spd = lambda f, k: math.hypot(f['P'][k][2], f['P'][k][3])
    return P, F, fr, pos, spd


plays = [load(p, q) for p, q in zip(a.plays, a.dumps)]
P0, F0, fr0, pos0, spd0 = plays[0]
M = P0['marks']; sc = 'common'
f = fr0(0.0)
check(sc, 'five attackers and five defenders', len(f['P']) == 10 and all(k in f['P'] for k in OFF + DEF), sorted(f['P']))
check(sc, 'O1 starts with the ball at the top', f['h'] == 'O1' and pos0(f, 'O1')[1] > 8.0, f['h'])
# --- offence 1-3-1 start
o = {k: pos0(f, k) for k in OFF}
check(sc, 'offence 1-3-1: O2 right wing / O3 left wing behind the arc', o['O2'][0] > 4 and o['O3'][0] < -4 and behind_arc(o['O2']) and behind_arc(o['O3']), (o['O2'], o['O3']))
check(sc, 'offence 1-3-1: O4 at the high post, O5 low left', abs(o['O4'][0]) < 1.2 and 5.3 < o['O4'][1] < 6.8 and o['O5'][0] < -2 and o['O5'][1] < 2.2, (o['O4'], o['O5']))
# --- defence 2-1-2 shape (not a relabelled 2-3)
x = {k: pos0(f, k) for k in DEF}
check(sc, '2-1-2: two top defenders X1 (left) / X2 (right) above the FT line', x['X1'][0] < -1 and x['X2'][0] > 1 and min(x['X1'][1], x['X2'][1]) > 6.3, (x['X1'], x['X2']))
check(sc, '2-1-2: X5 in the middle at the high-post area (>= 4.3 m from the baseline, |x| < 0.8)', abs(x['X5'][0]) < 0.8 and x['X5'][1] >= 4.3, x['X5'])
check(sc, '2-1-2: X5 clearly higher than the low pair (>= 2.2 m) = not a 2-3 centre', x['X5'][1] - max(x['X3'][1], x['X4'][1]) >= 2.2, f"{x['X5'][1] - max(x['X3'][1], x['X4'][1]):.2f} m")
check(sc, '2-1-2: two low defenders X4 (left) / X3 (right) near the blocks', x['X4'][0] < -1.8 and x['X3'][0] > 1.8 and max(x['X3'][1], x['X4'][1]) < 3.0, (x['X4'], x['X3']))
# --- phase 0 circulation: zone shifts and resets (no advantage)
g = fr0(M['c0'] + 0.5)
check(sc, 'phase 0: ball to O3, X1 steps out to the left wing (zone follows the ball)', g['h'] == 'O3' and pos0(g, 'X1')[0] < -3.2, [round(c, 2) for c in pos0(g, 'X1')])
g = fr0(M['pass1'] - 0.1)
check(sc, 'phase 0: ball back at the top, zone reset (X1/X2 symmetric within 0.6 m)', g['h'] == 'O1' and abs(pos0(g, 'X1')[0] + pos0(g, 'X2')[0]) < 0.6, (pos0(g, 'X1'), pos0(g, 'X2')))
# --- phase 1 shift on the wing catch
g = fr0(M['catch1'] + 1.0)
check(sc, 'O1 -> O2 (right wing)', fr0(M['catch1'] + 0.05)['h'] == 'O2', fr0(M['catch1'] + 0.05)['h'])
check(sc, 'X2 takes the ball (<= 1.6 m from O2)', d(pos0(g, 'X2'), pos0(g, 'O2')) <= 1.6, f"{d(pos0(g, 'X2'), pos0(g, 'O2')):.2f} m")
check(sc, 'X1 sinks to the middle (|x| < 1.0, below 6.8)', abs(pos0(g, 'X1')[0]) < 1.0 and pos0(g, 'X1')[1] < 6.8, pos0(g, 'X1'))
check(sc, 'X5 slides ball side (x > 0.8) and protects the post (y < 4.8)', pos0(g, 'X5')[0] > 0.8 and pos0(g, 'X5')[1] < 4.8, pos0(g, 'X5'))
x3show = max(pos0(h, 'X3')[1] for h in F0 if M['catch1'] <= h['t'] <= M['skip'])
check(sc, 'X3 shows help toward the ball then returns low', x3show > 2.8 and pos0(fr0(M['skip']), 'X3')[1] < 2.6, f'max y {x3show:.2f}')
gx4 = pos0(fr0(M['skip']), 'X4')
check(sc, 'X4 stays as weak-side help in the lane (not all five leave the left side)', -2.0 < gx4[0] < -0.8 and gx4[1] < 3.0, gx4)
left = sum(1 for k in DEF if pos0(fr0(M['skip']), k)[0] < -0.2)
check(sc, 'defence keeps coherent weak-side help (>= 2 defenders left of the middle at the skip)', left >= 2, left)
g = fr0(M['skip'])
check(sc, 'O4 occupies the middle: ball-side elbow, X5 within 2.2 m (must respect him)', d(pos0(g, 'O4'), pos0(g, 'X5')) <= 2.2 and pos0(g, 'O4')[1] > 4.8, f"{d(pos0(g, 'O4'), pos0(g, 'X5')):.2f} m")
check(sc, 'O3 in the LEFT corner behind the line before the skip', behind_arc(pos0(g, 'O3')) and pos0(g, 'O3')[0] < -6.6 and pos0(g, 'O3')[1] < 2.0, pos0(g, 'O3'))
check(sc, 'O2 keeps the ball on the right wing until the skip (one ball)', all(h['h'] == 'O2' for h in F0 if M['catch1'] + 0.05 <= h['t'] <= M['skip'] - 0.02), '')
o2mv = sum(d(pos0(F0[i], 'O2'), pos0(F0[i - 1], 'O2')) for i in range(1, len(F0)) if M['catch1'] <= F0[i]['t'] <= M['skip'])
check(sc, 'O2 is a live threat (squares up / jabs >= 0.8 m of foot movement)', o2mv >= 0.8, f'{o2mv:.2f} m')
# --- pin screen
ts = M['pinSet']
still = max(spd0(h, 'O5') for h in F0 if ts + 0.05 <= h['t'] <= M['skip'] + 0.3)
check(sc, 'PIN: O5 stationary from set through contact (no moving screen)', still <= 0.3, f'{still:.2f} m/s')
check(sc, 'PIN: set >= 1.0 s before the skip', M['skip'] - ts >= 1.0, f"{M['skip'] - ts:.2f} s")
ds = d(pos0(fr0(ts + 0.1), 'O5'), pos0(fr0(ts + 0.1), 'X4'))
check(sc, 'PIN is blind: >= 1 normal step (0.9 m) from X4 when set', ds >= 0.9, f'{ds:.2f} m')
gb = fr0(ts + 0.2); bx = pos0(gb, 'O2'); x4 = pos0(gb, 'X4'); o5 = pos0(gb, 'O5')
vb = (bx[0] - x4[0], bx[1] - x4[1]); vs = (o5[0] - x4[0], o5[1] - x4[1])
ang = math.degrees(math.acos((vb[0] * vs[0] + vb[1] * vs[1]) / (math.hypot(*vb) * math.hypot(*vs))))
check(sc, "PIN outside X4's field of vision (angle ball-X4-screener > 110 deg)", ang > 110, f'{ang:.0f} deg')
gs = fr0(M['skip']); x4 = pos0(gs, 'X4'); o3 = pos0(gs, 'O3'); o5 = pos0(gs, 'O5')
u = ((o3[0] - x4[0]) / d(o3, x4), (o3[1] - x4[1]) / d(o3, x4)); w = (o5[0] - x4[0], o5[1] - x4[1])
along = w[0] * u[0] + w[1] * u[1]; off = abs(w[0] * u[1] - w[1] * u[0])
check(sc, "PIN sits ON X4's straight recovery line to the corner (lateral offset <= 0.35 m)", off <= 0.35 and 0.6 < along < 2.0, f'offset {off:.2f} m, along {along:.2f} m')
# --- skip pass
lowest = 9.0
for h in F0:
    if h.get('fl') and M['skip'] <= h['t'] <= M['skipCatch']:
        b = (-h['B'][0], h['B'][1]); z = h['B'][2]
        for k in DEF:
            if d(b, pos0(h, k)) < 0.7:
                lowest = min(lowest, z)
check(sc, 'SKIP window: wherever the ball passes over a defender it is above standing reach (>= 2.75 m)', lowest >= 2.75, f'{lowest:.2f} m' if lowest < 9 else 'no defender under the flight')
ft = M['skipCatch'] - M['skip']
check(sc, 'SKIP speed: flight 0.8-1.1 s over ~13 m (not a slow lob)', 0.8 <= ft <= 1.1, f'{ft:.2f} s')
apex = max(h['B'][2] for h in F0 if M['skip'] <= h['t'] <= M['skipCatch'])
check(sc, 'SKIP height: apex 3.0-4.0 m (over the top line, not a balloon)', 3.0 <= apex <= 4.0, f'{apex:.2f} m')
# --- shared decision state
for P, F, fr, pos, spd in plays[1:]:
    e = max(d(pos(fr(t), k), pos0(fr0(t), k)) for t in (M['decide'] * i / 30 for i in range(31)) for k in OFF + DEF)
    check(P['id'], 'identical to the other read up to PIN_SKIP_DECISION_STATE', e <= 0.01, f'{e:.3f} m')
for k in DEF:
    tr = sum(d(pos0(F0[i], k), pos0(F0[i - 1], k)) for i in range(1, len(F0)) if F0[i]['t'] <= M['decide'])
    check(sc, f'{k} alive (moves >= 1.0 m before the decision)', tr >= 1.0, f'{tr:.2f} m')
# --- per read
for P, F, fr, pos, spd in plays:
    m, sid = P['marks'], P['id']
    holders = [h['h'] for h in F]
    seq = [h for i, h in enumerate(holders) if h and (i == 0 or h != holders[i - 1])]
    check(sid, 'ball possession sequence', True, ' -> '.join(seq))
    react = [k for k in ('X1', 'X3', 'X5') if d(pos(fr(m['skip']), k), pos(fr(m['skipCatch']), k)) >= 0.6]
    check(sid, 'top/help defenders react DURING the skip flight (X1, X3, X5 move >= 0.6 m)', len(react) == 3, react)
    x4s = d(pos(fr(m['skip']), 'X4'), pos(fr(m['skip'] + 0.45), 'X4'))
    check(sid, 'X4 starts recovering during the flight (not after the catch)', x4s >= 0.25, f'{x4s:.2f} m in 0.45 s')
    mn, who = 9.0, ''
    for h in F[::3]:
        for i, p in enumerate(OFF + DEF):
            for q in (OFF + DEF)[i + 1:]:
                dd = d(pos(h, p), pos(h, q))
                if dd < mn:
                    mn, who = dd, f'{p}-{q} @{h["t"]:.2f}'
    check(sid, 'no bodies through each other (min centre distance >= 0.5 m)', mn >= 0.5, f'{mn:.2f} m {who}')
    dmin = min(d(pos(h, 'X4'), pos(h, 'O5')) for h in F if m['skip'] <= h['t'] <= m['skip'] + 1.2)
    check(sid, 'X4 meets the pin: contact distance 0.5-0.75 m (legal body contact, no overlap)', 0.5 <= dmin <= 0.75, f'{dmin:.2f} m')
    vmax = max((spd(h, k), k) for h in F for k in OFF + DEF)
    check(sid, 'no teleport / superhuman speed (<= 7.5 m/s)', vmax[0] <= 7.5, f'{vmax[0]:.2f} m/s {vmax[1]}')
    stuck = max((sum(1 for h in F if m['skip'] <= h['t'] <= m['skipCatch'] + 0.6 and spd(h, 'X4') < 0.4) / 120.0), 0)
    check(sid, 'X4 never parked on the screen (< 0.15 s below 0.4 m/s after the skip)', stuck < 0.15, f'{stuck:.2f} s')
    oob = [(k, h['t']) for h in F for k in OFF + DEF if abs(pos(h, k)[0]) > 7.3 or pos(h, k)[1] < 0.3]
    check(sid, 'everyone inside the court', not oob, oob[:2])
    if sid.endswith('three'):
        g = fr(m['skipCatch'])
        check(sid, 'READ A: X4 delayed by the pin (>= 2.3 m from O3 at the catch)', d(pos(g, 'X4'), pos(g, 'O3')) >= 2.3, f"{d(pos(g, 'X4'), pos(g, 'O3')):.2f} m")
        g = fr(m['release'])
        dd = d(pos(g, 'X4'), pos(g, 'O3'))
        check(sid, 'READ A: late contest, not a fabricated open three (X4 1.1-2.4 m at release)', 1.1 <= dd <= 2.4, f'{dd:.2f} m')
        check(sid, 'READ A: corner three behind the line', behind_arc(pos(g, 'O3')), pos(g, 'O3'))
        fin = d(pos(fr(m['make']), 'X4'), pos(fr(m['make']), 'O3'))
        check(sid, 'READ A: X4 keeps closing (contest) after the release', fin < dd, f'{fin:.2f} m')
    else:
        g = fr(m['pass'])
        dd = d(pos(g, 'X4'), pos(g, 'O3'))
        check(sid, 'READ B: X4 recovered (<= 1.3 m from O3 when O3 passes): no comfortable shot', dd <= 1.3, f'{dd:.2f} m')
        g = fr(m['catch'])
        hp = min(d(pos(g, k), pos(g, 'O5')) for k in DEF)
        check(sid, 'READ B: inside window at the catch (nearest defender to O5 >= 1.2 m)', hp >= 1.2, f'{hp:.2f} m')
        worst = 9.0
        for h in F:
            if h.get('fl') and m['pass'] <= h['t'] <= m['catch']:
                b = (-h['B'][0], h['B'][1])
                worst = min(worst, min(d(b, pos(h, k)) for k in DEF))
        check(sid, 'READ B: bounce pass never goes through a defender (min distance >= 0.6 m)', worst >= 0.6, f'{worst:.2f} m')
        g = fr(m['release'])
        check(sid, 'READ B: finish at the rim (<= 1.6 m)', d(pos(g, 'O5'), RIM) <= 1.6, f"{d(pos(g, 'O5'), RIM):.2f} m")
        hh = min(d(pos(g, k), pos(g, 'O5')) for k in ('X3', 'X5'))
        check(sid, 'READ B: X5/X3 rotate and arrive to contest (honest help, <= 2.0 m at release)', hh <= 2.0, f'{hh:.2f} m')
        x5mv = d(pos(fr(m['skip']), 'X5'), pos(fr(m['release']), 'X5'))
        check(sid, 'READ B: X5 is not frozen (moves >= 1.5 m to the paint)', x5mv >= 1.5, f'{x5mv:.2f} m')
with open(a.out, 'w') as fo:
    fo.write('# 2-1-2 Weak-Side Pin & Skip - tactical validator\n\n')
    fo.write(f"{sum(1 for r in rows if r[0] == 'PASS')}/{len(rows)} PASS\n\n| | scope | check | value |\n|---|---|---|---|\n")
    for r in rows:
        fo.write(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]} |\n')
for r in rows:
    if r[0] == 'FAIL':
        print('FAIL', r[1], r[2], r[3])
print(f"{sum(1 for r in rows if r[0] == 'PASS')}/{len(rows)} PASS")
sys.exit(1 if fails else 0)
