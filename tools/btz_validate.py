#!/usr/bin/env python3
"""E2A tactical validator for "Break the Zone from Within" (owner brief 2026-12-06, sec. 21 QC TÁCTICO).

Checks what the ENGINE draws (template/scripts/dump-play-frames.mts) against the owner's tactical checklist and the
reference reading. Reusable for any "screen the zone from within" play that declares marks scr1/scr1End/scr2/scr2End,
pass1..3 / catch1..3 and zone.lines. Exit 1 on any FAIL (no final render).

  python3 -I tools/btz_validate.py --play template/tactical/plays/btz-main.json --dump dump.json --out report.md
"""
import argparse, json, math, sys

ap = argparse.ArgumentParser()
ap.add_argument('--play', required=True); ap.add_argument('--dump', required=True); ap.add_argument('--out', required=True)
a = ap.parse_args()
P = json.load(open(a.play)); D = json.load(open(a.dump)); F = D['frames']; M = P['marks']
RIM = (1.575, 0.0)
rows, fails = [], 0


def uv(f, k):
    x, y = f['P'][k][:2]
    return (y, x * P['timeMap']['xs'])


def fr(t):
    return min(F, key=lambda f: abs(f['t'] - t))


def d(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def speed(f, k):
    return math.hypot(f['P'][k][2], f['P'][k][3])


def check(name, ok, val):
    global fails
    rows.append(('PASS' if ok else 'FAIL', name, val))
    fails += 0 if ok else 1


# 1 ball sequence: exactly O1 -> O3 -> O2 -> O4, one ball, no extra pass
seq = []
for f in F:
    h = f.get('h')
    if h and (not seq or seq[-1] != h):
        seq.append(h)
check('ball sequence is exactly O1 → O3 → O2 → O4 (no extra pass, no handoff)', seq == ['O1', 'O3', 'O2', 'O4'], ' → '.join(seq))
passes = [b for b in P['ball'] if b['type'] == 'pass']
check('three passes declared, no dribble before the finish', len(passes) == 3 and not any(b.get('dribble') for b in P['ball']),
      ', '.join(f"{b['from']}→{b['to']} ({b.get('style')})" for b in passes))
# 2 O1 relocates to the upper wing, then back to the top
f0, fs1, fs2e = fr(0), fr(M['scr1']), fr(M['scr2End'])
o1a, o1b, o1c = uv(f0, 'O1'), uv(fs1, 'O1'), uv(fs2e, 'O1')
check('O1 passes and relocates to the upper wing (lateral ≥ 3 m to the O2/O4 side)', o1b[1] - o1a[1] >= 3.0, f'v {o1a[1]:.2f} → {o1b[1]:.2f} m')
check('O1 returns to the top during screen 2 (|v| ≤ 1.2 m, outside the arc)', abs(o1c[1]) <= 1.2 and d(o1c, RIM) > 6.75, f'v {o1c[1]:.2f}, {d(o1c, RIM):.2f} m from the rim')
# 3 O3 keeps the ball during both screens
hold = all(fr(t).get('h') == 'O3' for t in (M['scr1'], (M['scr1'] + M['scr2End']) / 2, M['scr2End']))
check('O3 holds the ball while both screens happen', hold, 'holder O3 at screen 1 start, mid, screen 2 end')
# 4 screens: who, where, stationary, different angles
angs = []
for n, (t0, t1, dk, side) in enumerate(((M['scr1'], M['scr1End'], 'X1', +1), (M['scr2'], M['scr2End'], 'X2', -1)), 1):
    ds = [d(uv(f, 'O2'), uv(f, dk)) for f in F if t0 <= f['t'] <= t1]
    sp = max(speed(f, 'O2') for f in F if t0 + 0.05 <= f['t'] <= t1 - 0.05)
    fm = fr((t0 + t1) / 2); o, x = uv(fm, 'O2'), uv(fm, dk)
    angs.append(math.degrees(math.atan2(x[1] - o[1], x[0] - o[0])))
    check(f'screen {n}: O2 on {dk} (0.55–0.9 m centre to centre for the whole window)', min(ds) >= 0.55 and max(ds) <= 0.9, f'{min(ds):.2f}–{max(ds):.2f} m')
    check(f'screen {n}: stationary (≤ 0.15 m/s)', sp <= 0.15, f'{sp:.3f} m/s')
    if n == 1:
        check('screen 1 on the upper side of X1 (between X1 and the O1/O2 wing)', o[1] > x[1] + 0.4, f'O2 v {o[1]:.2f} vs X1 v {x[1]:.2f}')
    else:
        check('screen 2 under / inside X2 (X2 sealed on the high side)', o[1] < x[1] - 0.3 and o[0] < x[0] + 0.2, f'O2 ({o[0]:.2f},{o[1]:.2f}) vs X2 ({x[0]:.2f},{x[1]:.2f})')
da = abs((angs[0] - angs[1] + 180) % 360 - 180)
check('screen 2 has a different angle from screen 1 (≥ 45°)', da >= 45, f'{da:.0f}°')
# 5 O2 dives inside, catches in the lane, first line beaten
fc2 = fr(M['catch2']); o2 = uv(fc2, 'O2')
check('O2 catches inside the zone (in the lane, high-post area)', o2[0] < 5.8 and abs(o2[1]) < 2.45, f'catch at u {o2[0]:.2f} v {o2[1]:.2f}')
first = P['zone']['lines']['first']
fp = fr(M['pass2']); src = uv(fp, 'O3')
line = [uv(fc2, k) for k in first]
behind = all(o2[0] < q[0] + 0.2 for q in line[1:]) or o2[0] < min(q[0] for q in line)
def inter(p1, p2, q1, q2):
    def cr(o, a_, b_): return (a_[0] - o[0]) * (b_[1] - o[1]) - (a_[1] - o[1]) * (b_[0] - o[0])
    return cr(p1, p2, q1) * cr(p1, p2, q2) < 0 and cr(q1, q2, p1) * cr(q1, q2, p2) < 0
cross = [f'{first[i]}–{first[i + 1]}' for i in range(len(first) - 1) if inter(src, o2, line[i], line[i + 1])]
check('pass O3 → O2 goes through the first line', bool(cross), f'crosses the segment {cross}')
# 6 off-ball timing: O4 and O5 start when O2 dives
def start(k, t_from):
    for f in F:
        if f['t'] >= t_from and speed(f, k) > 1.0:
            return f['t']
    return None
tc = M['cutGo']; t4, t5 = start('O4', 0.0), start('O5', 0.0)
check('O4 starts his baseline run when O2 dives (±0.6 s)', t4 is not None and abs(t4 - tc) <= 0.6, f'O4 {t4} s, cut {tc} s')
check('O5 leaves the corner when O2 dives (±0.8 s)', t5 is not None and abs(t5 - tc) <= 0.8, f'O5 {t5} s')
# 7 X4 reacts (not before O2 dives), leaves his spot, space behind him
tx4 = start('X4', 0.0)
x4h, x4c = uv(f0, 'X4'), uv(fr(M['catch3']), 'X4')
check('X4 reacts to the dive (never before O2 starts it, before the inside catch)', tx4 is not None and tx4 >= tc - 1e-6 and tx4 < M['catch2'], f'X4 moves at {tx4:.2f} s, {tx4 - tc:+.2f} s after the dive starts ({tc}), catch {M["catch2"]}')
check('X4 leaves his spot (≥ 2.5 m) towards the ball', d(x4h, x4c) >= 2.5, f'{d(x4h, x4c):.2f} m')
fc3 = fr(M['catch3']); o4 = uv(fc3, 'O4')
check('O4 catches BEHIND X4 (closer to the baseline than X4)', o4[0] < x4c[0] - 1.0, f'O4 u {o4[0]:.2f} vs X4 u {x4c[0]:.2f}')
check('O4 catches near the rim (≤ 2.8 m)', d(o4, RIM) <= 2.8, f'{d(o4, RIM):.2f} m')
nd = min(d(o4, uv(fc3, k)) for k in ('X1', 'X2', 'X3', 'X4', 'X5'))
check('advantage is spatial: nearest defender ≥ 1.6 m at the catch, all five defenders still on the floor', nd >= 1.6, f'{nd:.2f} m')
o2b = uv(fr(M['pass3']), 'O2'); x2b = uv(fr(M['pass3']), 'X2')
check('X2 stays close to O2 from the high side when he receives (≤ 1.3 m)', d(o2b, x2b) <= 1.3, f'{d(o2b, x2b):.2f} m')
# 8 the finish is a simple layup (no dunk)
lay = [b for b in P['ball'] if b['type'] in ('layup', 'shot', 'dunk')]
check('finish = one simple layup by O4', len(lay) == 1 and lay[0]['type'] == 'layup' and lay[0]['player'] == 'O4', str([(b['type'], b.get('player')) for b in lay]))

with open(a.out, 'w') as fo:
    fo.write(f"# Tactical validation — {P['title']}\n\nPlay `{P['id']}` · dump {D['fps']} fps · {len(rows) - fails}/{len(rows)} PASS\n\n| | check | value |\n|---|---|---|\n")
    for r in rows:
        fo.write(f'| {r[0]} | {r[1]} | {r[2]} |\n')
for r in rows:
    print(r[0], ' ', r[1], '—', r[2])
print(f'{len(rows) - fails}/{len(rows)} PASS')
sys.exit(1 if fails else 0)
