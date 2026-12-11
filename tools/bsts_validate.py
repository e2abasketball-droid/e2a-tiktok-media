#!/usr/bin/env python3
"""E2A tactical validator - BOX SCREEN-THE-SCREENER (owner brief 2026-12-11, sec. 5, 13-23, 34, 44, 59).

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts) for tactical/plays/bsts.json: box start and identities,
the two cross screens (legal, set, contact, defenders fight and recover), wing entry + HANDOFF (reach, one ball), clear-out
screen, SCREEN THE SCREENER (blind back screen: set early, stationary, >= 1 step, outside X5's field of vision), the cut,
the real passing window, the lob over the defence, the finish at the rim and honest defence (no frozen defender, help late
but real, no switch invented).
  python3 -I tools/bsts_validate.py --play bsts.json --dump dump.json --out report.md
Engine frame: +x drawn on the LEFT (yaw 0); "diagram x" = -engine x (negative = picture LEFT). Exit 1 on any FAIL.
"""
import argparse, json, math, sys

ap = argparse.ArgumentParser()
ap.add_argument('--play', required=True); ap.add_argument('--dump', required=True); ap.add_argument('--out', required=True)
a = ap.parse_args()
RIM = (0.0, 1.575)
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
rows, fails = [], 0


def check(scope, name, ok, val):
    global fails
    rows.append(('PASS' if ok else 'FAIL', scope, name, val))
    fails += 0 if ok else 1


d = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1])
P = json.load(open(a.play)); D = json.load(open(a.dump)); F = D['frames']; M = P['marks']
fr = lambda t: min(F, key=lambda f: abs(f['t'] - t))
pos = lambda f, k: (-f['P'][k][0], f['P'][k][1])
spd = lambda f, k: math.hypot(f['P'][k][2], f['P'][k][3])
win = lambda t0, t1: [f for f in F if t0 - 1e-6 <= f['t'] <= t1 + 1e-6]
r2 = lambda p: [round(c, 2) for c in p]

# ---------------- 1 start: box + O1 with the ball ----------------
sc = 'box'
f = fr(0.0); o = {k: pos(f, k) for k in OFF}
check(sc, 'five attackers and five defenders', len(f['P']) == 10, sorted(f['P']))
check(sc, 'O1 has the ball outside the arc (right slot)', f['h'] == 'O1' and d(o['O1'], RIM) > 6.75 and o['O1'][0] > 1.5, r2(o['O1']))
check(sc, 'BOX: O4 low LEFT, O2 low RIGHT (near the blocks)', o['O4'][0] < -2 and o['O2'][0] > 2 and max(o['O4'][1], o['O2'][1]) < 3.0, (r2(o['O4']), r2(o['O2'])))
check(sc, 'BOX: O5 left elbow, O3 right elbow (FT line level)', o['O5'][0] < -2 and o['O3'][0] > 2 and all(5.2 < o[k][1] < 6.5 for k in ('O3', 'O5')), (r2(o['O5']), r2(o['O3'])))
check(sc, 'BOX is a rectangle (pairs aligned within 0.3 m)', abs(o['O4'][0] - o['O5'][0]) < 0.3 and abs(o['O2'][0] - o['O3'][0]) < 0.3 and abs(o['O4'][1] - o['O2'][1]) < 0.3 and abs(o['O5'][1] - o['O3'][1]) < 0.3, '')
for x in DEF:
    m = 'O' + x[1]
    check(sc, f'{x} guards {m} (closest attacker at the start, between him and the rim)', min(OFF, key=lambda k: d(pos(f, x), o[k])) == m and d(pos(f, x), RIM) < d(o[m], RIM), round(d(pos(f, x), o[m]), 2))
check(sc, 'action starts quickly (first screener moving before 0.5 s)', min(h['t'] for h in F if spd(h, 'O2') > 0.5) < 0.5, '')


def screen(scope, scr, cutter, dfn, t_set, t_hit, t_end, max_contact=0.75):
    still = max(spd(h, scr) for h in win(t_set + 0.05, t_end))
    check(scope, f'{scr} stationary while screening (legal, no moving screen)', still <= 0.35, f'{still:.2f} m/s')
    check(scope, f'{scr} set before the contact (>= 0.25 s)', t_hit - t_set >= 0.25, f'{t_hit - t_set:.2f} s')
    dmin = min(d(pos(h, scr), pos(h, dfn)) for h in win(t_hit - 0.3, t_hit + 0.4))
    check(scope, f'{dfn} meets the screen (contact, centre distance <= {max_contact} m)', dmin <= max_contact, f'{dmin:.2f} m')
    check(scope, f'never through the body ({scr}-{dfn} >= 0.5 m)', dmin >= 0.5, f'{dmin:.2f} m')
    cmin = min(d(pos(h, scr), pos(h, cutter)) for h in win(t_set - 0.3, t_hit + 0.3))
    check(scope, f'{cutter} uses the screen (passes within 1.6 m of {scr})', cmin <= 1.6, f'{cmin:.2f} m')
    # recovery: the defender moves >= 2.5 m/s within 0.6 s after the contact (fights, never parked)
    rec = next((h['t'] for h in win(t_hit, t_hit + 1.2) if spd(h, dfn) >= 2.5), None)
    check(scope, f'{dfn} recovers within 0.6 s of the contact (compact recovery, not frozen)', rec is not None and rec - t_hit <= 0.6, None if rec is None else f'{rec - t_hit:.2f} s')
    stuck = max((sum(1 for h in win(t, t + 0.6) if spd(h, dfn) < 0.25) / max(1, len(win(t, t + 0.6))) for t in [t_hit + i * 0.1 for i in range(10)]), default=0)
    check(scope, f'{dfn} never frozen in the screen (< 70 % of any 0.6 s still)', stuck < 0.7, f'{stuck * 100:.0f} %')


# ---------------- 2 cross screens ----------------
screen('cross screen LOW', 'O2', 'O4', 'X4', M['scr1Set'], M['scr1Hit'], M['scr1Hit'] + 0.4)
screen('cross screen HIGH', 'O5', 'O3', 'X3', M['scr2Set'], M['scr2Hit'], M['scr2Hit'] + 0.35)
check('cross screens', 'low action first, high action after (hierarchy: 0.2-1.0 s apart)', 0.2 <= M['scr2Hit'] - M['scr1Hit'] <= 1.0, f"{M['scr2Hit'] - M['scr1Hit']:.2f} s")
g = fr(M['o4wing'])
check('cross screens', 'O4 ends on the RIGHT wing outside the arc, O3 on the LEFT wing', pos(g, 'O4')[0] > 4 and d(pos(g, 'O4'), RIM) > 6.75 and pos(fr(M['o3wing']), 'O3')[0] < -4, (r2(pos(g, 'O4')), r2(pos(fr(M['o3wing']), 'O3'))))
check('cross screens', 'X4 / X3 still attached after the screens (<= 2.4 m)', d(pos(g, 'X4'), pos(g, 'O4')) <= 2.4 and d(pos(fr(M['o3wing']), 'X3'), pos(fr(M['o3wing']), 'O3')) <= 2.4,
      (round(d(pos(g, 'X4'), pos(g, 'O4')), 2), round(d(pos(fr(M['o3wing']), 'X3'), pos(fr(M['o3wing']), 'O3')), 2)))
# ---------------- 3 wing entry + handoff ----------------
sc = 'handoff'
check(sc, 'O1 -> O4 pass on the wing catch (holder O4 after the pass)', fr(M['catch1'] + 0.05)['h'] == 'O4', fr(M['catch1'] + 0.05)['h'])
hw = win(M['hoT0'], M['hoT1'])
check(sc, 'HANDOFF O4 -> O1 hand to hand (chests <= 1.0 m through the exchange)', max(d(pos(h, 'O4'), pos(h, 'O1')) for h in hw) <= 1.0, f"{max(d(pos(h, 'O4'), pos(h, 'O1')) for h in hw):.2f} m")
zb = [h['B'][2] for h in hw]; mv = d((-hw[0]['B'][0], hw[0]['B'][1]), (-hw[-1]['B'][0], hw[-1]['B'][1]))
check(sc, 'hand to hand, not a throw: ball stays at hand height (0.85-1.35 m) and moves <= 0.8 m', min(zb) >= 0.85 and max(zb) <= 1.35 and mv <= 0.8, f'z {min(zb):.2f}-{max(zb):.2f} m, {mv:.2f} m')
check(sc, 'O1 owns the ball after the handoff', fr(M['hoT1'] + 0.1)['h'] == 'O1', fr(M['hoT1'] + 0.1)['h'])
check(sc, 'O4 stops to give it (<= 0.6 m/s at the exchange)', max(spd(h, 'O4') for h in hw) <= 0.6, f"{max(spd(h, 'O4') for h in hw):.2f} m/s")
check(sc, 'O1 takes it on the move (>= 1.5 m/s)', min(spd(h, 'O1') for h in hw) >= 1.5, f"{min(spd(h, 'O1') for h in hw):.2f} m/s")
# ---------------- 4 clear-out + O5's second screen ----------------
screen('clear-out screen', 'O5', 'O4', 'X4', M['scr3Set'], M['scr3Hit'], M['scr3Hit'] + 0.3)
g = fr(M['lob'])
check('clear-out', 'O4 ends on the LEFT side (still a threat, not vanished)', pos(g, 'O4')[0] < -1.5, r2(pos(g, 'O4')))
check('clear-out', 'O3 in the LEFT corner by the lob', pos(g, 'O3')[0] < -6.3 and pos(g, 'O3')[1] < 2.6, r2(pos(g, 'O3')))
# ---------------- 5 screen the screener ----------------
sc = 'screen the screener'
check(sc, 'the screener = earlier screener (O5 screened at least twice before being screened)', M['scr2Hit'] < M['scr3Hit'] < M['bsHit'], '')
still = max(spd(h, 'O2') for h in win(M['bsSet'] + 0.05, M['bsHit'] + 0.25))
check(sc, 'O2 stationary from set to contact (legal back screen)', still <= 0.35, f'{still:.2f} m/s')
check(sc, 'back screen set before O5 starts the cut (>= 0.25 s)', M['o5cut'] - M['bsSet'] >= 0.25, f"{M['o5cut'] - M['bsSet']:.2f} s")
gs = fr(M['bsSet'] + 0.05); ds = d(pos(gs, 'O2'), pos(gs, 'X5'))
check(sc, 'BLIND screen: >= 1 normal step (0.9 m) from X5 when set (FIBA)', ds >= 0.9, f'{ds:.2f} m')
check(sc, 'O2 is on the RIM side of X5 (back screen, not a down screen)', d(pos(gs, 'O2'), RIM) < d(pos(gs, 'X5'), RIM), '')
def angle(p, q, r):
    v1, v2 = (q[0] - p[0], q[1] - p[1]), (r[0] - p[0], r[1] - p[1])
    return math.degrees(math.acos(max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))))))


x5, o2 = pos(gs, 'X5'), pos(gs, 'O2')
look = next((e['at'] for e in P.get('v33extra', {}).get('X5', []) if e['t'] <= M['bsSet']), 'ball')
ang_look = angle(x5, pos(gs, look) if look != 'ball' else (-gs['B'][0], gs['B'][1]), o2)
ang_ball = angle(x5, (-gs['B'][0], gs['B'][1]), o2)
check(sc, f"X5's attention ({look}) points away from the screener (> 100 deg) = he does not see it coming", ang_look > 100, f'{ang_look:.0f} deg (ball {ang_ball:.0f} deg = peripheral)')
gh = win(M['bsHit'] - 0.3, M['bsHit'] + 0.4); dmin = min(d(pos(h, 'O2'), pos(h, 'X5')) for h in gh)
check(sc, 'X5 meets the screen (contact <= 0.75 m, never through)', 0.5 <= dmin <= 0.75, f'{dmin:.2f} m')
rec = next((h['t'] for h in win(M['bsHit'], M['bsHit'] + 1.2) if spd(h, 'X5') >= 2.5), None)
check(sc, 'X5 recovers within 0.6 s (compact, accelerates to O5)', rec is not None and rec - M['bsHit'] <= 0.6, None if rec is None else f"{rec - M['bsHit']:.2f} s")
check(sc, 'no switch invented: X2 ends on O2 (the popper), X5 on O5', d(pos(fr(M['make']), 'X2'), pos(fr(M['make']), 'O2')) < 2.2, round(d(pos(fr(M['make']), 'X2'), pos(fr(M['make']), 'O2')), 2))
check(sc, 'O2 pops after the contact (second threat, >= 1.5 m)', d(pos(fr(M['bsHit']), 'O2'), pos(fr(M['make']), 'O2')) >= 1.5, '')
# ---------------- 6 cut, window, lob, finish ----------------
sc = 'cut + lob + finish'
cut = win(M['o5cut'], M['catch5'])
L = sum(d(pos(cut[i], 'O5'), pos(cut[i - 1], 'O5')) for i in range(1, len(cut))); direct = d(pos(cut[0], 'O5'), pos(cut[-1], 'O5'))
check(sc, 'the cut is DIRECT (path <= 1.25 x straight line)', L <= 1.25 * direct, f'{L:.2f} / {direct:.2f} m')
check(sc, 'the cut is explosive (top speed >= 5.0 m/s)', max(spd(h, 'O5') for h in cut) >= 5.0, f"{max(spd(h, 'O5') for h in cut):.2f} m/s")
gw = fr(M['window'])
check(sc, 'window is REAL at the window mark (X5 behind O5: O5 closer to the rim)', d(pos(gw, 'O5'), RIM) < d(pos(gw, 'X5'), RIM), '')
check(sc, 'lob released AFTER the window opens', M['lob'] >= M['window'], f"{M['lob'] - M['window']:.2f} s")
lowest = 9.0
for h in win(M['lob'], M['catch5']):
    if h.get('fl'):
        bb = (-h['B'][0], h['B'][1]); z = h['B'][2]
        for k in DEF:
            if d(bb, pos(h, k)) < 0.7:
                lowest = min(lowest, z)
check(sc, 'LOB over the defence (wherever it passes over a defender >= 2.75 m)', lowest >= 2.75, f'{lowest:.2f} m' if lowest < 9 else 'no defender under the flight')
apex = max(h['B'][2] for h in win(M['lob'], M['catch5']))
check(sc, 'it is a lob, not a bullet (apex >= 3.3 m)', apex >= 3.3, f'{apex:.2f} m')
gc = fr(M['catch5'] + 0.02)
check(sc, 'O5 catches near the rim (<= 2.0 m)', gc['h'] == 'O5' and d(pos(gc, 'O5'), RIM) <= 2.0, f"{d(pos(gc, 'O5'), RIM):.2f} m")
check(sc, 'separation from X5 at the catch is real but small (1.2-3.0 m)', 1.2 <= d(pos(gc, 'O5'), pos(gc, 'X5')) <= 3.0, f"{d(pos(gc, 'O5'), pos(gc, 'X5')):.2f} m")
gr = fr(M['release'])
check(sc, 'help arrives: X3 within 1.8 m of O5 at the release (contest, late)', d(pos(gr, 'X3'), pos(gr, 'O5')) <= 1.8, f"{d(pos(gr, 'X3'), pos(gr, 'O5')):.2f} m")
check(sc, 'help is late: X3 > 1.0 m from O5 at the catch', d(pos(gc, 'X3'), pos(gc, 'O5')) > 1.0, f"{d(pos(gc, 'X3'), pos(gc, 'O5')):.2f} m")
check(sc, 'X1 pressures the passer (<= 1.6 m at the lob)', d(pos(fr(M['lob']), 'X1'), pos(fr(M['lob']), 'O1')) <= 1.6, f"{d(pos(fr(M['lob']), 'X1'), pos(fr(M['lob']), 'O1')):.2f} m")
check(sc, 'finish = layup at the rim (no dunk invented)', any(e['type'] == 'layup' for e in P['ball']) and not any(e['type'] == 'dunk' for e in P['ball']), '')
check(sc, 'score only after the release (make > release)', M['make'] > M['release'], '')
# ---------------- 7 defence alive ----------------
for k in DEF:
    w = win(M['scr1Set'], M['lob'])
    worst = 0.0; run_ = 0.0
    for i in range(1, len(w)):
        run_ = run_ + (w[i]['t'] - w[i - 1]['t']) if spd(w[i], k) < 0.15 else 0.0
        worst = max(worst, run_)
    check('defence alive', f'{k} never still > 1.5 s during the action', worst <= 1.5, f'{worst:.2f} s')
holders = {h['h'] for h in F if h['h']}
check('ball', 'one ball, only legal holders (O1, O4, O5)', holders <= {'O1', 'O4', 'O5'}, sorted(holders))
n = sum(1 for r in rows if r[0] == 'PASS')
md = ['# BOX SCREEN-THE-SCREENER validator', '', f'**{n}/{len(rows)} PASS** (engine dump {a.dump})', '', '| | scope | check | value |', '|---|---|---|---|']
md += [f'| {r[0]} | {r[1]} | {r[2]} | {r[3]} |' for r in rows]
open(a.out, 'w').write('\n'.join(md) + '\n')
for r in rows:
    if r[0] == 'FAIL':
        print('FAIL', r[1], '-', r[2], '-', r[3])
print(f'{n}/{len(rows)} PASS')
sys.exit(1 if fails else 0)
