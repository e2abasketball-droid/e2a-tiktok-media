#!/usr/bin/env python3
"""E2A BSTS V2 GATES (owner brief V2 2026-12-11 18:26Z: handoff gate, X1 gate, defence gate, post-score ball).

Reads what the ENGINE draws (template/scripts/dump-play-frames.mts, 60 Hz) for tactical/plays/bsts-v2.json.
Measurements in court metres, centre to centre; diagram x = -engine x. These numbers are documentation only (never on screen).
  python3 -I tools/bsts_v2_gates.py --play bsts-v2.json --dump dump.json --out gates.md [--json gates.json]
Exit 1 on any FAIL.
"""
import argparse, json, math, sys

ap = argparse.ArgumentParser()
ap.add_argument('--play', required=True); ap.add_argument('--dump', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--json')
a = ap.parse_args()
RIM = (0.0, 1.575)
P = json.load(open(a.play)); D = json.load(open(a.dump)); F = D['frames']; M = P['marks']
pos = lambda f, k: (-f['P'][k][0], f['P'][k][1])
spd = lambda f, k: math.hypot(f['P'][k][2], f['P'][k][3])
win = lambda t0, t1: [f for f in F if t0 - 1e-6 <= f['t'] <= t1 + 1e-6]
rows, fails, data = [], 0, {}


def check(scope, name, ok, val):
    global fails
    rows.append(('PASS' if ok else 'FAIL', scope, name, val)); fails += 0 if ok else 1


ev = P['ball']
ho = next(e for e in ev if e['type'] == 'pass' and e.get('style') == 'handoff')
lob = next(e for e in ev if e['type'] == 'pass' and e['from'] == 'O1' and e.get('style') == 'overhead')
o1_holds = [e for e in ev if e['type'] == 'hold' and e['player'] == 'O1' and e['from'] >= ho['t1'] - 1e-6 and e['to'] <= lob['t0'] + 1e-6]
drib = next(e for e in o1_holds if e.get('dribble'))
pick = drib['to']

# ---------------- HANDOFF GATE ----------------
sc = 'handoff'
tr = win(ho['t0'] - 0.05, ho['t1'] + 0.05)
dmin = min(math.dist(pos(f, 'O1'), pos(f, 'O4')) for f in tr)
check(sc, 'APPROACH with intent: O1 >= 2.4 m/s when the ball is handed over', spd(min(F, key=lambda f: abs(f['t'] - ho['t0'])), 'O1') >= 2.4,
      round(spd(min(F, key=lambda f: abs(f['t'] - ho['t0'])), 'O1'), 2))
check(sc, 'HANDOFF_CONTACT: giver and receiver within hand reach (0.6-1.05 m centre to centre)', 0.6 <= dmin <= 1.05, round(dmin, 2))
jumps = []
for f0, f1 in zip(F, F[1:]):
    v = math.dist(f0['B'], f1['B']) / (f1['t'] - f0['t'])
    if v > 26:
        jumps.append((round(f1['t'], 2), round(v, 1)))
check(sc, 'POSSESSION_TRANSFER: one ball, no teleport (ball speed <= 26 m/s every frame)', not jumps, jumps[:3] or 'max ok')
hold_to_dribble = drib['from'] - ho['t1']
check(sc, 'DRIBBLE_INITIATION: first dribble starts <= 0.2 s after the transfer (one rip/gather beat)', hold_to_dribble <= 0.2, round(hold_to_dribble, 3))
# floor contacts (ball z minima < 0.3 m) while O1 holds the dribble
dz = [(f['t'], f['B'][2]) for f in win(drib['from'], drib['to'])]
mins_all = [t for (t0, z0), (t, z), (t2, z2) in zip(dz, dz[1:], dz[2:]) if z < z0 and z <= z2 and z < 0.3]
mins = [t for t in mins_all if t <= M['o1stop'] + 0.05]      # the EXIT (hand-off -> stop); later = live dribble while reading
first_floor = mins[0] - ho['t1'] if mins else 9
check(sc, 'DRIBBLE_INITIATION: ball on the floor <= 0.45 s after the transfer (no walking with the ball)', first_floor <= 0.45, round(first_floor, 2))
gaps = [b - a_ for a_, b in zip([ho['t1']] + mins_all, mins_all + [drib['to']])]
check(sc, 'CONTROLLED_DRIBBLE: 2-4 floor contacts on the exit, live dribble never > 0.6 s without a floor contact', 2 <= len(mins) <= 4 and max(gaps[:-1] or [0]) <= 0.6,
      {'contacts': [round(t, 2) for t in mins], 'max_gap': round(max(gaps[:-1] or [0]), 2)})
ex = win(ho['t1'], M['o1stop'] + 0.3)
vs = [(f['t'], spd(f, 'O1')) for f in ex]
tpk, vpk = max(vs, key=lambda q: q[1])
v_rcv = spd(min(F, key=lambda f: abs(f['t'] - ho['t1'])), 'O1')
check(sc, 'EXPLOSIVE_EXIT: O1 accelerates after the catch (peak >= 4.2 m/s, >= +1.2 m/s over the catch speed)', vpk >= 4.2 and vpk - v_rcv >= 1.2,
      {'catch': round(v_rcv, 2), 'peak': round(vpk, 2), 'peak_t': round(tpk, 2)})
t_stop = next((t for t, v in vs if t > tpk and v < 0.4), None)
check(sc, 'DECELERATION: sporty stop (< 0.4 m/s) within 1.1 s of the peak', t_stop is not None and t_stop - tpk <= 1.1,
      None if t_stop is None else round(t_stop - tpk, 2))
walk = [round(f['t'], 2) for f in win(pick, lob['t0']) if spd(f, 'O1') > 1.3 and f['h'] == 'O1']
p0 = pos(min(F, key=lambda f: abs(f['t'] - pick - 0.15)), 'O1')
far = max(math.dist(pos(f, 'O1'), p0) for f in win(pick + 0.15, lob['t0']))
check(sc, 'TRIPLE_THREAT_OR_PASS_READY: after the pick-up only a legal jab/pivot (body <= 1.3 m/s, <= 0.4 m from the stop spot)',
      not walk and far <= 0.4, {'fast_frames': walk[:3], 'max_from_stop_m': round(far, 2)})
redrib = [e for e in ev if e['type'] == 'hold' and e['player'] == 'O1' and e.get('dribble') and e['from'] > pick + 1e-6 and e['from'] < lob['t0']]
check(sc, 'no illegal re-dribble after the pick-up', not redrib, len(redrib))
data['handoff'] = {'t0': ho['t0'], 't1': ho['t1'], 'min_dist': round(dmin, 3), 'catch_speed': round(v_rcv, 2), 'peak_speed': round(vpk, 2),
                   'floor_contacts': [round(t, 2) for t in mins], 'pickup': pick, 'stop_t': t_stop}

# ---------------- X1 GATE ----------------
sc = 'X1'
rec = P['recovery']['X1_rec']
t_free = rec['free'] or ho['t1']
X = []
for f in win(ho['t0'] - 0.6, lob['t0']):
    o, x = pos(f, 'O1'), pos(f, 'X1')
    u = (RIM[0] - o[0], RIM[1] - o[1]); n = math.hypot(*u); u = (u[0] / n, u[1] / n)
    rel = (x[0] - o[0], x[1] - o[1])
    X.append((f['t'], math.hypot(*rel), rel[0] * u[0] + rel[1] * u[1], spd(f, 'X1')))
check(sc, 'X1 never behind the receiver: always on the rim side of O1 (projection > 0) from the hand-off to the pass', min(r[2] for r in X) > 0,
      round(min(r[2] for r in X), 2))
mx = max(X, key=lambda r: r[1])
check(sc, 'advantage is temporary: max separation <= 2.5 m', mx[1] <= 2.5, {'max': round(mx[1], 2), 't': round(mx[0], 2)})
stab = [r for r in X if M['o1stop'] + 0.1 <= r[0] <= M['retreat']]   # stop + live read (before the hesitation probe)
probe = [r for r in X if M['retreat'] <= r[0] <= M['jab0']]
check(sc, 'during the hesitation probe / retreat dribble X1 stays attached (<= 1.6 m)', probe and max(r[1] for r in probe) <= 1.6, round(max(r[1] for r in probe), 2) if probe else None)
check(sc, 'stabilised separation 0.7-1.3 m (O1 stopped, before the jab)', stab and all(0.7 <= r[1] <= 1.3 for r in stab),
      {'min': round(min(r[1] for r in stab), 2), 'max': round(max(r[1] for r in stab), 2)})
# (V3 2026-12-11) the recovery is measured on the hand-off/exit window (hand-off -> pick-up): the planned drop step on the
# jab (the real lob window) is not a lost man; if X1 never goes over 1.3 m there, the recovery is immediate
hx = [r for r in X if r[0] <= M['pickup']]
mx = max(hx, key=lambda r: r[1])
t_back = mx[0] if mx[1] <= 1.3 else next((r[0] for r in X if r[0] > mx[0] and r[1] <= 1.3), None)
check(sc, 'recovers to <= 1.3 m within 0.9 s of the max separation', t_back is not None and t_back - mx[0] <= 0.9,
      None if t_back is None else round(t_back - mx[0], 2))
idle, s0 = [], None
for r in X:
    if r[3] < 0.05:
        s0 = r[0] if s0 is None else s0
    else:
        if s0 is not None and r[0] - s0 > 0.5:
            idle.append((round(s0, 2), round(r[0], 2)))
        s0 = None
check(sc, 'no idle: X1 never frozen > 0.5 s (stance keeps small foot adjustments)', not idle, idle or 'ok')
check(sc, 'no teleport: X1 speed <= 7.0 m/s', max(r[3] for r in X) <= 7.0, round(max(r[3] for r in X), 2))
data['X1'] = {'rows_every_0.1s': [[round(r[0], 2), round(r[1], 2), round(r[2], 2), round(r[3], 2)] for r in X if abs(r[0] * 10 - round(r[0] * 10)) < 0.009],
              'states': rec['states'], 'contact_O4': rec['contact'], 'free': rec['free']}

# ---------------- DEFENCE GATE (all five) ----------------
sc = 'defence'
for k in ['X1', 'X2', 'X3', 'X4', 'X5']:
    s0, sp = None, []
    for f in win(0, M['make']):
        if spd(f, k) < 0.05:
            s0 = f['t'] if s0 is None else s0
        else:
            if s0 is not None and f['t'] - s0 >= 0.8:
                sp.append((round(s0, 2), round(f['t'], 2)))
            s0 = None
    check(sc, f'{k} never frozen >= 0.8 s during live action', not sp, sp or 'ok')
# ---------------- POST-SCORE BALL ----------------
sc = 'after the score'
near = []
for f in win(M['make'], P['duration']):
    if f['B'][2] < 2.2:
        for k in f['P']:
            dd = math.dist((f['B'][0], f['B'][1]), (f['P'][k][0], f['P'][k][1]))
            if dd < 0.4:
                near.append((round(f['t'], 2), k, round(dd, 2)))
check(sc, 'the made ball drops through the net with nobody under it (ball >= 0.4 m from every body centre)', not near, near[:3] or 'ok')

with open(a.out, 'w') as fo:
    fo.write('# BSTS V2 gates (engine dump)\n\n| | scope | check | value |\n|---|---|---|---|\n')
    for r in rows:
        fo.write(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]} |\n')
    fo.write(f'\n{len(rows) - fails}/{len(rows)} PASS\n')
if a.json:
    json.dump(data, open(a.json, 'w'), indent=1)
for r in rows:
    if r[0] == 'FAIL':
        print('FAIL', r[1], '-', r[2], '-', r[3])
print(f'{len(rows) - fails}/{len(rows)} PASS')
sys.exit(1 if fails else 0)
