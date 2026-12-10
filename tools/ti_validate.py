#!/usr/bin/env python3
"""E2A Triple Impact (2-3 vs 3-2) - tactical + physical validator of the shared simulation (tactical/plays/ti-*.json).
Every number is measured on the play tracks (engine metres, rim (0, 1.575)); nothing is assumed.
  python3 tools/ti_validate.py [--report out.json]   (exit 1 on any FAIL)"""
import argparse, json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PL = os.path.join(ROOT, 'template', 'tactical', 'plays')
RIM = (0.0, 1.575)
NAMES = ['form23', 'form32', 'morph', 'reorg23', 'm2m', 'm2m2', 'drive23', 'drive32', 'wing23', 'wing32']
P = {n: json.load(open(os.path.join(PL, f'ti-{n}.json'))) for n in NAMES}
R = []


def chk(play, name, ok, val):
    R.append({'play': play, 'check': name, 'ok': bool(ok), 'value': val})


def pos(p, k, t):
    w = p['tracks'][k]
    if t <= w[0][0]:
        return (w[0][1], w[0][2])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]))
    return (w[-1][1], w[-1][2])


d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
DEF = ['X1', 'X2', 'X3', 'X4', 'X5']
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']

# ---------------------------------------------------------------- generic physics, every play
for n, p in P.items():
    ids = [q['id'] for q in p['players']]
    chk(n, '5 attackers + 5 defenders', sorted(ids) == sorted(OFF + DEF), str(len(ids)))
    T = p['duration']; dt = 1 / 60
    vmax, amax, sep_min, oob = 0.0, 0.0, 9.0, 0.0
    who = {}
    air = [(e['t0'] - 0.45, e['t1'] + 0.6) for e in p['ball'] if e['type'] == 'layup']
    vel = lambda k, t: ((pos(p, k, t + 0.05)[0] - pos(p, k, t - 0.05)[0]) / 0.1, (pos(p, k, t + 0.05)[1] - pos(p, k, t - 0.05)[1]) / 0.1)
    for k in ids:
        for i in range(int(T / dt)):
            t = i * dt
            a, b = pos(p, k, t), pos(p, k, t + dt)
            v = d(a, b) / dt
            if v > vmax:
                vmax, who['v'] = v, f'{k}@{t:.2f}'
            if 0.05 < t < T - 0.15 and not any(x <= t <= y for x, y in air):
                v0, v1 = vel(k, t), vel(k, t + 0.1)
                acc = math.hypot(v1[0] - v0[0], v1[1] - v0[1]) / 0.1
                if acc > amax:
                    amax, who['a'] = acc, f'{k}@{t:.2f}'
            oob = max(oob, abs(a[0]) - 7.3, 0.2 - a[1])
    for i in range(int(T / 0.05) + 1):
        t = i * 0.05
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                s = d(pos(p, ids[x], t), pos(p, ids[y], t))
                if s < sep_min:
                    sep_min, who['s'] = s, f'{ids[x]}-{ids[y]}@{t:.2f}'
    chk(n, 'peak speed <= 7.0 m/s (human sprint cap for these actions)', vmax <= 7.0, f'{vmax:.2f} m/s {who.get("v")}')
    chk(n, 'peak |accel| <= 10 m/s2 (0.1 s velocity windows; no instant direction change)', amax <= 10.0, f'{amax:.2f} {who.get("a")}')
    chk(n, 'bodies never overlap (centre distance >= 0.55 m)', sep_min >= 0.55, f'{sep_min:.2f} m {who.get("s")}')
    chk(n, 'in bounds (|x| <= 7.3, y >= 0.2)', oob <= 0, f'{oob:.2f}')
    # one ball: hold/pass/shot events are contiguous
    t, okb = 0.0, True
    for e in p['ball']:
        a0 = e['t0'] if 't0' in e else e['from']
        if abs(a0 - t) > 0.02:
            okb = False
        t = e['t1'] if 't1' in e else e['to']
    chk(n, 'one ball, continuous possession timeline (no gap, no duplicate)', okb, f'end {t}')
    for e in p['ball']:
        if e['type'] == 'pass':
            L = d(pos(p, e['from'], e['t0']), pos(p, e['to'], e['t1']))
            sp = L / (e['t1'] - e['t0'])
            chk(n, f'pass {e["from"]}->{e["to"]} speed 5-13 m/s', 5 <= sp <= 13, f'{L:.2f} m in {e["t1"] - e["t0"]:.2f} s = {sp:.1f} m/s')
            # lane: no body within 0.35 m of the straight line (except passer / receiver) at mid-flight
            tm = (e['t0'] + e['t1']) / 2
            A, B = pos(p, e['from'], e['t0']), pos(p, e['to'], e['t1'])
            worst = 9
            for k in ids:
                if k in (e['from'], e['to']):
                    continue
                Q = pos(p, k, tm)
                ux, uy = B[0] - A[0], B[1] - A[1]
                f = max(0, min(1, ((Q[0] - A[0]) * ux + (Q[1] - A[1]) * uy) / (ux * ux + uy * uy)))
                worst = min(worst, d(Q, (A[0] + f * ux, A[1] + f * uy)))
            chk(n, f'pass {e["from"]}->{e["to"]} lane clear (>= 0.45 m from any other body at mid-flight)', worst >= 0.45, f'{worst:.2f} m')

# ---------------------------------------------------------------- formations
for n, z in (('form23', '2-3'), ('form32', '3-2')):
    p = P[n]
    for t in (0.0, 6.0, p['duration']):
        ys = {k: pos(p, k, t)[1] for k in DEF}
        top = [k for k in DEF if ys[k] > 5.0]; low = [k for k in DEF if ys[k] < 4.0]
        want = (2, 3) if z == '2-3' else (3, 2)
        chk(n, f'{z}: {want[0]} defenders in the top line, {want[1]} in the bottom line (t={t})', (len(top), len(low)) == want,
            f'top {top} low {low}')
o1 = pos(P['form32'], 'O1', 0.0)
near = min(d(o1, pos(P['form32'], k, 0.0)) for k in DEF)
x5 = pos(P['form32'], 'X5', 0.0)
chk('form32', '3-2 is NOT a 1-2-2: nobody pressures the top (nearest defender to O1 >= 2.5 m)', near >= 2.5, f'{near:.2f} m')
chk('form32', '3-2 rover on the free-throw line (y 5.3-6.3, |x| < 0.5)', 5.3 <= x5[1] <= 6.3 and abs(x5[0]) < 0.5, f'{x5}')
for n in ('form23', 'form32'):
    c = sum(1 for k in DEF if d(pos(P[n], k, 0.0), RIM) <= 3.5)
    chk(n, 'defenders within 3.5 m of the rim at the set formation (shown in version C)', c == (3 if n == 'form23' else 2), str(c))
    w = sum(1 for k in DEF if abs(pos(P[n], k, 0.0)[0]) >= 3.0 and pos(P[n], k, 0.0)[1] >= 5.0)
    chk(n, 'defenders already on the wings (|x| >= 3 m, y >= 5 m) at the set formation', w == (0 if n == 'form23' else 2), str(w))

# ---------------------------------------------------------------- morph (state I)
p = P['morph']; M = p['marks']
mv = {k: d(pos(p, k, 0.0), pos(p, k, p['duration'])) for k in DEF}
chk('morph', 'X5 changes line (moves up >= 2.5 m: middle of the key -> FT line)', mv['X5'] >= 2.5, f'{mv["X5"]:.2f} m')
chk('morph', 'the other four re-adjust (each moves 0.5-3 m)', all(0.5 <= mv[k] <= 3.0 for k in ('X1', 'X2', 'X3', 'X4')),
    ', '.join(f'{k} {mv[k]:.2f}' for k in ('X1', 'X2', 'X3', 'X4')))
chk('morph', 'transformation at human speed (takes >= 1.2 s)', M['set'] - M['go'] >= 1.2, f'{M["set"] - M["go"]:.2f} s')
end = {k: pos(p, k, p['duration']) for k in DEF}
chk('morph', 'ends exactly in the 3-2 of ti-form32', all(d(end[k], pos(P['form32'], k, 0.0)) < 0.02 for k in DEF), 'ok')

# ---------------------------------------------------------------- D / E rim attack
for n in ('drive23', 'drive32'):
    p = P[n]; M = p['marks']
    c = sum(1 for k in DEF if d(pos(p, k, M['pass1']), RIM) <= 3.5)
    chk(n, 'defenders within 3.5 m of the rim at the start of the action (ball at the top)', c == (3 if n == 'drive23' else 2), str(c))
    worst = max(d(pos(p, 'X2', t / 20), pos(p, 'O2', t / 20)) for t in range(int((M['drive'] + 0.4) * 20), int(M['decide'] * 20)))
    chk(n, 'X2 contains the drive on the hip (<= 1.7 m from O2 during the drive)', worst <= 1.7, f'{worst:.2f} m')
    o2 = pos(p, 'O2', M['decide'])
    infront = [k for k in DEF if k != 'X2' and d(pos(p, k, M['decide']), o2) <= 2.3 and pos(p, k, M['decide'])[1] < o2[1] + 0.3]
    chk(n, 'help arrives in front of the drive (>= 1 helper within 2.3 m, basket side) at the stop', len(infront) >= 1, str(infront))
    rimd = d(o2, RIM)
    chk(n, 'the drive is stopped outside the restricted area (stop >= 2.5 m from the rim: no layup)', rimd >= 2.5, f'{rimd:.2f} m')
p = P['drive32']; M = p['marks']
s = d(pos(p, 'X4', M['pass2']), pos(p, 'O4', M['pass2']))
chk('drive32', 'the ball-side post left the corner to help (X4 >= 3 m from O4 at the kick-out)', s >= 3.0, f'{s:.2f} m')
s = d(pos(p, 'X4', M['catch2']), pos(p, 'O4', M['catch2']))
chk('drive32', 'corner catch with a late closeout (X4 >= 1.2 m at the catch)', s >= 1.2, f'{s:.2f} m')
p = P['drive23']; M = p['marks']
s = d(pos(p, 'X4', M['pass2']), pos(p, 'O4', M['pass2']))
chk('drive23', '2-3: X4 stayed home near the corner while X5 helped (X4 <= 3.2 m from O4 at the kick-out)', s <= 3.2, f'{s:.2f} m')
s = d(pos(p, 'X4', M['catch2']), pos(p, 'O4', M['catch2']))
chk('drive23', '2-3: short closeout, X4 on the corner catch (<= 1.4 m)', s <= 1.4, f'{s:.2f} m')
s3 = d(pos(P['drive32'], 'X4', P['drive32']['marks']['catch2']), pos(P['drive32'], 'O4', P['drive32']['marks']['catch2']))
chk('drive23', 'same kick-out, the 3-2 closeout is longer than the 2-3 one', s3 > s + 0.4, f'3-2 {s3:.2f} m vs 2-3 {s:.2f} m')

# ---------------------------------------------------------------- F / G / H wing + corner
for n in ('wing23', 'wing32'):
    p = P[n]; M = p['marks']
    s = d(pos(p, 'X1', M['catch1']), pos(p, 'O3', M['catch1']))
    R.append({'play': n, 'check': 'MEASURE closeout distance X1-O3 at the wing catch', 'ok': True, 'value': f'{s:.2f} m'})
    if n == 'wing23':
        chk(n, '2-3: the top guard is still far at the catch (>= 2.0 m: credible shot window)', s >= 2.0, f'{s:.2f} m')
        s2 = d(pos(p, 'X1', M['release']), pos(p, 'O3', M['release']))
        chk(n, '2-3: late but real contest at the release (0.9-2.0 m)', 0.9 <= s2 <= 2.0, f'{s2:.2f} m')
        sh = pos(p, 'O3', M['release'])
        chk(n, 'shooter behind the arc at the release (> 6.9 m from the rim)', d(sh, RIM) > 6.9, f'{d(sh, RIM):.2f} m')
    else:
        chk(n, '3-2: the wing defender meets the catch (<= 1.5 m)', s <= 1.5, f'{s:.2f} m')
        c = d(pos(p, 'X3', M['catch2']), pos(p, 'O5', M['catch2']))
        chk(n, '3-2 corner: the post is still running out at the corner catch (>= 1.8 m)', c >= 1.8, f'{c:.2f} m')
        R.append({'play': n, 'check': 'MEASURE corner closeout run of X3 (block -> corner)', 'ok': True,
                  'value': f'{d(pos(p, "X3", M["x3go"]), pos(p, "X3", M["x3set"])):.2f} m in {M["x3set"] - M["x3go"]:.2f} s'})
        cx = abs(pos(p, 'O5', M['catch2'])[0])
        chk(n, 'corner shooter beyond the corner three line (|x| >= 6.80)', cx >= 6.8, f'{cx:.2f}')

# ---------------------------------------------------------------- M man-to-man problem
for n, drv in (('m2m', 'O2'), ('m2m2', 'O3')):
    p = P[n]; M = p['marks']
    rr = d(pos(p, drv, M['release']), RIM)
    chk(n, 'layup released near the rim (<= 1.6 m)', rr <= 1.6, f'{rr:.2f} m')
    late = min(d(pos(p, k, M['release']), pos(p, drv, M['release'])) for k in DEF)
    chk(n, 'help is late but real (nearest defender 0.6-2.0 m at the release)', 0.6 <= late <= 2.0, f'{late:.2f} m')

fails = [r for r in R if not r['ok']]
for r in R:
    print(('PASS ' if r['ok'] else 'FAIL ') + f"{r['play']:8s} {r['check']}: {r['value']}")
print(f'\n{len(R) - len(fails)}/{len(R)} PASS')
ap = argparse.ArgumentParser(); ap.add_argument('--report'); a = ap.parse_args()
if a.report:
    json.dump({'results': R, 'pass': len(R) - len(fails), 'total': len(R)}, open(a.report, 'w'), indent=1)
sys.exit(1 if fails else 0)
