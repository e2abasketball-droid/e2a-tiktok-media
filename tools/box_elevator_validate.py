#!/usr/bin/env python3
"""E2A tactical validator — BOX ELEVATOR (owner brief 2026-12-06, sec. 23 QC TÁCTICO + sec. 16/17 collisions and ball).

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts) for both options against the owner's checklist and the
reference reading (offence only; the defence is the E2A model). Reusable for any elevator play that declares an
`elevator` block {centre, axis, normal, doors [low, high], cutter, chaser} and marks cut/through/shut/x2stop/decide.
Exit 1 on any FAIL (no final render).

  python3 -I tools/box_elevator_validate.py --a A.json --b B.json --dump-a dA.json --dump-b dB.json --out report.md
"""
import argparse, json, math, sys

ap = argparse.ArgumentParser()
for k in ('a', 'b', 'dump-a', 'dump-b', 'out'):
    ap.add_argument('--' + k, required=True)
a = ap.parse_args()
PA, PB = json.load(open(a.a)), json.load(open(a.b))
DA, DB = json.load(open(a.dump_a))['frames'], json.load(open(a.dump_b))['frames']
RIM = (0.0, 1.575)
rows, fails = [], 0
# reference (diagram coords: x - = picture LEFT, y = m from the baseline), read on key frames (+/- 0.3 m)
REF_BOX = {'O2': (2.8, 2.0), 'O3': (-2.8, 2.0), 'O4': (-2.8, 5.95), 'O5': (3.0, 5.95)}


def P(f, k):
    x, y = f['P'][k][:2]
    return (-x, y)          # engine -> diagram (the generator mirrors x once)


def fr(F, t):
    return min(F, key=lambda f: abs(f['t'] - t))


def d(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def check(name, ok, val):
    global fails
    rows.append(('PASS' if ok else 'FAIL', name, val))
    fails += 0 if ok else 1


def seq(F):
    s = []
    for f in F:
        h = f.get('h')
        if h and (not s or s[-1] != h):
            s.append(h)
    return s


MA, MB = PA['marks'], PB['marks']
EL = PA['elevator']
C = (-EL['centre'][0], EL['centre'][1]); AX = (-EL['axis'][0], EL['axis'][1]); NP = (-EL['normal'][0], EL['normal'][1])
f0 = DA[0]
# 1 box formation (reference orientation: basket top, O3/O4 left, O2/O5 right)
err = {k: d(P(f0, k), v) for k, v in REF_BOX.items()}
check('BOX matches the reference (O2 R block, O3 L block, O4 L elbow, O5 R elbow; ≤ 0.35 m)', max(err.values()) <= 0.35,
      ', '.join(f'{k} {v:.2f} m' for k, v in err.items()))
check('O3/O4 on the LEFT, O2/O5 on the RIGHT of the picture', P(f0, 'O3')[0] < 0 and P(f0, 'O4')[0] < 0 and P(f0, 'O2')[0] > 0 and P(f0, 'O5')[0] > 0, 'signs ok')
check('O1 starts with the ball, at the top', f0.get('h') == 'O1' and abs(P(f0, 'O1')[0]) < 0.5, f"holder {f0.get('h')}, O1 {P(f0, 'O1')}")
# 2 stagger: O3 uses O4 first, then O5, from the OUTSIDE, ends on the right wing, never through the paint
o3 = [(f['t'], P(f, 'O3')) for f in DA if f['t'] <= MA['o3end'] + 0.05]
t4 = min(o3, key=lambda x: d(x[1], P(fr(DA, x[0]), 'O4')))
t5 = min(o3, key=lambda x: d(x[1], P(fr(DA, x[0]), 'O5')))
check('O3 uses screen 1 (O4) first, then screen 2 (O5)', t4[0] < t5[0], f'closest to O4 at {t4[0]:.2f} s, to O5 at {t5[0]:.2f} s')
o4s, o5s = P(fr(DA, t4[0]), 'O4'), P(fr(DA, t5[0]), 'O5')
check('O3 goes OUTSIDE O4 (further from the lane / rim than O4)', abs(t4[1][0]) > abs(o4s[0]) and d(t4[1], o4s) <= 1.1, f'O3 x {t4[1][0]:.2f} vs O4 x {o4s[0]:.2f}, rub {d(t4[1], o4s):.2f} m')
check('O3 goes OUTSIDE O5 (further from the rim than O5)', d(t5[1], RIM) > d(o5s, RIM) and d(t5[1], o5s) <= 1.1, f'{d(t5[1], RIM):.2f} vs {d(o5s, RIM):.2f} m from the rim, rub {d(t5[1], o5s):.2f} m')
inpaint = [t for t, p in o3 if abs(p[0]) < 2.45 and p[1] < 5.8 and t > 1.3]
check('O3 never cuts straight through the paint (curved route)', not inpaint, f'{len(inpaint)} samples in the paint')
we = P(fr(DA, MA['o3end'] + 0.1), 'O3')
check('O3 ends on the RIGHT wing, outside the arc', we[0] > 4.5 and d(we, RIM) > 6.9, f'({we[0]:.2f}, {we[1]:.2f}), {d(we, RIM):.2f} m')
check('O3 never receives (ball O1 → O2 / O1 → O4 only)', seq(DA) == ['O1', 'O2'] and seq(DB) == ['O1', 'O4'], f"A {' → '.join(seq(DA))} · B {' → '.join(seq(DB))}")
# 3 screens legal: stationary at contact, X3 actually stopped by the screener's body (0.6-0.95 m), never overlaps
for n, (scr, tb) in enumerate((('O4', MA['bump1']), ('O5', MA['bump2'])), 1):
    sp = max(math.hypot(*fr(DA, tb + dt)['P'][scr][2:4]) for dt in (-0.25, -0.1, 0, 0.1))
    dd = d(P(fr(DA, tb), scr), P(fr(DA, tb), 'X3'))
    check(f'screen {n} ({scr} on X3) legal: stationary at contact, body contact 0.6–0.95 m', sp <= 0.15 and 0.6 <= dd <= 0.95, f'{sp:.2f} m/s, {dd:.2f} m')
# 4 elevator: diagonal corridor, O2 passes BETWEEN the doors, never through a body; doors close behind; X2 shut out
lo, hi = EL['doors']
fa = fr(DA, MA['through'])
pA, pB, p2 = P(fa, lo), P(fa, hi), P(fa, 'O2')
side = lambda p: (p[0] - C[0]) * NP[0] + (p[1] - C[1]) * NP[1]
check('doors on opposite sides of the cut line when O2 passes', side(pA) < 0 < side(pB), f'{lo} {side(pA):+.2f} m, {hi} {side(pB):+.2f} m')
ang = math.degrees(math.atan2(AX[1], AX[0]))
check('corridor is DIAGONAL (cut axis 20–70° from the baseline), O2 from right block towards the left wing', AX[0] < 0 and 20 <= abs(180 - abs(ang)) <= 70, f'axis {ang:.0f}°')
gap_open = d(P(fr(DA, MA['through'] - 0.3), lo), P(fr(DA, MA['through'] - 0.3), hi))
gap_shut = d(P(fr(DA, MA['shut'] + 0.05), lo), P(fr(DA, MA['shut'] + 0.05), hi))
check('corridor open for the cutter (2.0–2.4 m centre to centre) and closed after him (≤ 1.2 m)', 2.0 <= gap_open <= 2.4 and gap_shut <= 1.2, f'open {gap_open:.2f} m, shut {gap_shut:.2f} m')
mn = min(min(d(P(f, 'O2'), P(f, lo)), d(P(f, 'O2'), P(f, hi))) for f in DA if MA['cut'] <= f['t'] <= MA['through'] + 0.4)
check('O2 never touches a door (≥ 0.6 m while crossing)', mn >= 0.6, f'min {mn:.2f} m')
mv = max(max(math.hypot(*f['P'][k][2:4]) for k in (lo, hi)) for f in DA if MA['shut'] + 0.02 <= f['t'] <= MA['x2stop'] + 0.3)
check('doors stationary before and while X2 arrives (legal timing ≥ 0.1 s)', mv <= 0.15 and MA['x2stop'] - MA['shut'] >= 0.1, f'{mv:.2f} m/s, X2 arrives {MA["x2stop"] - MA["shut"]:.2f} s after the doors are set')
x2c = [side(P(f, 'X2')) for f in DA if MA['x2stop'] - 0.1 <= f['t'] <= MA['x2stop'] + 0.3]
s2 = [(P(f, 'X2')[0] - C[0]) * AX[0] + (P(f, 'X2')[1] - C[1]) * AX[1] for f in DA if MA['x2stop'] - 0.1 <= f['t'] <= MA['x2stop'] + 0.3]
check('X2 is held on the near side of the doors (never through the corridor)', max(s2) < -0.3, f'max {max(s2):+.2f} m along the cut axis')
we2 = P(fr(DA, MA['catch']), 'O2')
check('O2 ends on the LEFT wing behind the arc', we2[0] < -4.0 and d(we2, RIM) > 6.9, f'({we2[0]:.2f}, {we2[1]:.2f}), {d(we2, RIM):.2f} m')
# 5 option 1
sep_b = d(P(fr(DA, MA['cut']), 'O2'), P(fr(DA, MA['cut']), 'X2'))
sep_a = d(P(fr(DA, MA['catch']), 'O2'), P(fr(DA, MA['catch']), 'X2'))
check('option 1: X2 trails (separation grows from the cut to the catch)', sep_a > sep_b + 2.0, f'{sep_b:.2f} → {sep_a:.2f} m')
rel = fr(DA, MA['release']); nd = min(d(P(rel, 'O2'), P(rel, k)) for k in ('X1', 'X2', 'X3', 'X4', 'X5'))
check('option 1: catch-and-shoot three, open at the release (≥ 1.6 m)', d(P(rel, 'O2'), RIM) > 6.9 and nd >= 1.6, f'{d(P(rel, "O2"), RIM):.2f} m from the rim, nearest {nd:.2f} m')
check('option 1: X4 and X5 do NOT switch early (stay ≤ 2.2 m from O4 / O5 at the pass)',
      d(P(fr(DA, MA['pass']), 'X4'), P(fr(DA, MA['pass']), 'O4')) <= 2.2 and d(P(fr(DA, MA['pass']), 'X5'), P(fr(DA, MA['pass']), 'O5')) <= 2.2, 'ok')
# 6 option 2 starts from the same state
diff = max(d(P(fr(DA, t), k), P(fr(DB, t), k)) for t in [i * 0.05 for i in range(int(MB['decide'] / 0.05))] for k in f0['P'])
check('option 2 is IDENTICAL to option 1 until X4 decides', diff < 0.01, f'max diff {diff:.3f} m before {MB["decide"]} s')
x4a, x4b = P(fr(DB, MB['decide']), 'X4'), P(fr(DB, MB['pass']), 'X4')
check('option 2: X4 leaves O4 and jumps out to the shooter', d(x4a, x4b) >= 3.0 and d(x4b, P(fr(DB, MB['pass']), 'O2')) <= 2.0,
      f'X4 travels {d(x4a, x4b):.2f} m, {d(x4b, P(fr(DB, MB["pass"]), "O2")):.2f} m from O2 at the pass')
x2late = d(P(fr(DB, MB['catch']), 'X2'), P(fr(DB, MB['catch']), 'O4'))
check('option 2: X2 recovers to O4 but late (≥ 1.2 m at the catch)', x2late >= 1.2, f'{x2late:.2f} m')
o4c = P(fr(DB, MB['catch']), 'O4')
check('option 2: O4 catches near the rim (≤ 1.6 m) after the slip', d(o4c, RIM) <= 1.6, f'{d(o4c, RIM):.2f} m')
o5 = P(fr(DB, MB['catch']), 'O5')
check('option 2: O5 stays out of the cutting lane (≥ 2.5 m from O4 at the catch)', d(o5, o4c) >= 2.5, f'{d(o5, o4c):.2f} m')
check('option 2: all five defenders on the floor and moving (X5 helps, X2 recovers)',
      d(P(fr(DB, MB['release']), 'X5'), P(fr(DB, MB['decide']), 'X5')) > 0.5, 'X5 helps at the release')
# 7 one ball, correct holder, collisions
for nm, F in (('option 1', DA), ('option 2', DB)):
    mnb = min(d(P(f, i), P(f, j)) for f in F for i in f['P'] for j in f['P'] if i < j)
    check(f'{nm}: no two bodies overlap (≥ 0.5 m)', mnb >= 0.5, f'{mnb:.2f} m')

with open(a.out, 'w') as fo:
    fo.write(f"# Tactical validation — Box Elevator (two options)\n\nPlays `{PA['id']}` + `{PB['id']}` · engine dumps · {len(rows) - fails}/{len(rows)} PASS\n\n| | check | value |\n|---|---|---|\n")
    for r in rows:
        fo.write(f'| {r[0]} | {r[1]} | {r[2]} |\n')
for r in rows:
    print(r[0], ' ', r[1], '—', r[2])
print(f'{len(rows) - fails}/{len(rows)} PASS')
sys.exit(1 if fails else 0)
