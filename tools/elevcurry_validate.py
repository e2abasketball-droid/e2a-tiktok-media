#!/usr/bin/env python3
"""E2A tactical validator - WARRIORS ELEVATOR (E2A Originals EP01, owner directive 2026-12-13 sec. 44-50, 78).

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts, engine coordinates) for a single-option elevator play
that declares play.elevator {centre, axis, normal, doors [L, R], cutter, chaser} and marks built/cut/gapIn/through/close0/shut/
x2stop/pass/catch/release/make. Exit 1 on any FAIL.
  python3 -I tools/elevcurry_validate.py --play P.json --dump D.json --out report.md
"""
import argparse, json, math, sys

ap = argparse.ArgumentParser()
for k in ('play', 'dump', 'out'):
    ap.add_argument('--' + k, required=True)
A = ap.parse_args()
PL = json.load(open(A.play)); F = json.load(open(A.dump))['frames']; M = PL['marks']; E = PL['elevator']
L, R = E['doors']; CUT, CH = E['cutter'], E['chaser']
C, AX, NP = E['centre'], E['axis'], E['normal']
RIM = (0.0, 1.575)
rows, fails = [], 0


def fr(t): return min(F, key=lambda f: abs(f['t'] - t))
def pos(f, k): return tuple(f['P'][k][:2])
def spd(f, k): return math.hypot(*f['P'][k][2:4])
def d(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])
def hd(f, k): h = f['P'][k][4]; return (math.cos(h), math.sin(h))
def ang(u, v):
    n = math.hypot(*u) * math.hypot(*v)
    return math.degrees(math.acos(max(-1, min(1, (u[0] * v[0] + u[1] * v[1]) / n)))) if n > 1e-9 else 0.0
def along(p): return (p[0] - C[0]) * AX[0] + (p[1] - C[1]) * AX[1]
def across(p): return (p[0] - C[0]) * NP[0] + (p[1] - C[1]) * NP[1]
def check(name, ok, val):
    global fails
    rows.append(('PASS' if ok else 'FAIL', name, val)); fails += 0 if ok else 1


ft = fr(M['through'])
a_l, a_r, a_c = across(pos(ft, L)), across(pos(ft, R)), across(pos(ft, CUT))
check('G1 Curry goes BETWEEN the two screeners (through)', min(a_l, a_r) < a_c < max(a_l, a_r), f'L {a_l:.2f} / Curry {a_c:.2f} / R {a_r:.2f} m')
gap_min = min(min(d(pos(f, CUT), pos(f, L)), d(pos(f, CUT), pos(f, R))) for f in F if M['gapIn'] <= f['t'] <= M['close0'] + 0.3)
check('G2 no body intersection with the doors while passing (>= 0.55 m)', gap_min >= 0.55, f'{gap_min:.2f} m')
f0 = fr(M['close0'])
check('G3 doors start closing only after his back has cleared (>= 0.35 m past)', along(pos(f0, CUT)) >= 0.35, f'{along(pos(f0, CUT)):.2f} m')
for k in (L, R):
    mv = max(spd(f, k) for f in F if M['built'] + 0.05 <= f['t'] <= M['close0'] - 0.03)
    check(f'G4 {k} stationary with the door open before Curry ({M["built"]}->{M["close0"]})', mv <= 0.15, f'{mv:.3f} m/s')
    mv = max(spd(f, k) for f in F if M['shut'] + 0.03 <= f['t'] <= M['shut'] + 0.9)
    check(f'G5 {k} stationary after the shut (legal screen, hold 0.9 s)', mv <= 0.15, f'{mv:.3f} m/s')
dl = min(d(pos(f0, CH), pos(f0, L)), d(pos(f0, CH), pos(f0, R)))
check('G6 time and distance: chaser >= 1.6 m from the doors when they start to close (FIBA 33.7, 2 normal steps)', dl >= 1.6, f'{dl:.2f} m')
check('G7 chaser meets the doors >= 0.12 s after they are set', M['x2stop'] >= M['shut'] + 0.12, f"x2stop {M['x2stop']} vs shut {M['shut']}")
fs = fr(M['x2stop']); dc = min(d(pos(fs, CH), pos(fs, L)), d(pos(fs, CH), pos(fs, R)))
check('G8 chaser is physically held by a door at the stop (0.5-1.0 m, no overlap)', 0.5 <= dc <= 1.0, f'{dc:.2f} m')
# defensive intelligence: the chaser reacts and keeps working (never frozen outside the bump)
frozen, run_, prev = 0.0, 0.0, None
for f in F:
    if M['cut'] + 0.4 <= f['t'] <= M['make'] and not (M['x2stop'] - 0.05 <= f['t'] <= M['x2stop'] + 0.3):
        run_ = run_ + (f['t'] - prev) if (prev is not None and spd(f, CH) < 0.3) else 0.0
        frozen = max(frozen, run_)
    prev = f['t']
check('G9 chaser never frozen > 0.35 s after the cut (except the 0.3 s bump)', frozen <= 0.35, f'{frozen:.2f} s')
lag = M['x2read'] - M['cut']
check('G10 chaser reaction to the burst 0.15-0.45 s (human, not psychic, not asleep)', 0.15 <= lag <= 0.45, f'{lag:.2f} s')
check('G11 chaser goes AROUND (outside) the right door after the shut', any(abs(across(pos(f, CH))) > abs(across(pos(f, R))) + 0.3 and f['t'] > M['x2stop'] for f in F), 'route around O5')
# Curry: change of pace, not constant speed
sp = [spd(f, CUT) for f in F if 0.3 <= f['t'] <= M['plant']]; sb = [spd(f, CUT) for f in F if M['cut'] <= f['t'] <= M['through']]
check('G12 Curry changes pace (jog <= 3.2 m/s, burst >= 5.5 m/s)', max(sp) <= 3.2 and max(sb) >= 5.5, f'jog max {max(sp):.2f}, burst max {max(sb):.2f} m/s')
# ball and passing
own = {f['h'] for f in F if f['h']}
check('G13 one ball, holders only O1 then O2', own <= {'O1', 'O2'}, str(sorted(own)))
fp = fr(M['pass']); pd = (pos(fr(M['catch']), CUT)[0] - pos(fp, 'O1')[0], pos(fr(M['catch']), CUT)[1] - pos(fp, 'O1')[1])
check('G14 passer body faces the pass at release (<= 50 deg, no backwards pass)', ang(hd(fp, 'O1'), pd) <= 50, f'{ang(hd(fp, "O1"), pd):.0f} deg')
fc = fr(M['catch'])
check('G15 Curry faces the passer at the catch (<= 70 deg)', ang(hd(fc, CUT), (-pd[0], -pd[1])) <= 70, f'{ang(hd(fc, CUT), (-pd[0], -pd[1])):.0f} deg')
fr_ = fr(M['release']); rd = (RIM[0] - pos(fr_, CUT)[0], RIM[1] - pos(fr_, CUT)[1])
check('G16 Curry squared to the rim at the release (<= 25 deg)', ang(hd(fr_, CUT), rd) <= 25, f'{ang(hd(fr_, CUT), rd):.0f} deg')
check('G17 behind the arc at the release (>= 6.75 m)', d(pos(fr_, CUT), RIM) >= 6.75, f'{d(pos(fr_, CUT), RIM):.2f} m')
sw_c, sw_r = d(pos(fc, CH), pos(fc, CUT)), d(pos(fr_, CH), pos(fr_, CUT))
check('G18 SHOOTING WINDOW real: chaser >= 2.0 m at the catch and >= 1.5 m at the release', sw_c >= 2.0 and sw_r >= 1.5, f'catch {sw_c:.2f} m, release {sw_r:.2f} m')
mind = min(d(pos(f, a), pos(f, b)) for f in F for i, a in enumerate(f['P']) for b in list(f['P'])[i + 1:])
check('G19 no two bodies overlap (>= 0.5 m)', mind >= 0.5, f'{mind:.2f} m')
dur = M['make'] - M['cut']
check('G20 real-game pace: burst -> ball through the rim 3-5 s', 3.0 <= dur <= 5.0, f'{dur:.2f} s')
md = ['# Elevator (Curry) validator - engine dump', '', f"play `{PL['id']}` · {len(rows) - fails}/{len(rows)} PASS", '', '| | check | value |', '|---|---|---|']
md += [f'| {s} | {n} | {v} |' for s, n, v in rows]
open(A.out, 'w').write('\n'.join(md) + '\n')
for s, n, v in rows:
    print(s, n, '-', v)
print(f'{len(rows) - fails}/{len(rows)} PASS')
sys.exit(1 if fails else 0)
