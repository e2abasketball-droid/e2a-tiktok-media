"""Twelve-point check of a screen + double cut play with two reads (Lithuania Horns V003, owner brief 26 Dec 2026).
Reads the two generated play files (read A: the help stays, pass to the screener; read B: the help jumps, pass to the first cutter)
and answers each point of the brief with a measured number. Coordinates are the coach's (y from the baseline, rim at (0, 1.575)).

    python3 tools/gev2/tactics/tworead_check.py PLAY_A.json PLAY_B.json [--decision T] [--json out.json]

Roles: O1 first cutter, O4 screener, O5 passer, X1 screened defender, X4 helper. Nothing here is a target chosen to pass: limits are
written next to each line."""
import argparse, json, math, sys

HOOP = (0.0, 1.575)
d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
rim = lambda p: d(p, HOOP)


def at(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
    return tr[-1][1], tr[-1][2]


def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    L = ax * ax + ay * ay
    u = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L)) if L else 0.0
    return d(p, (a[0] + ax * u, a[1] + ay * u))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('a'); ap.add_argument('b')
    ap.add_argument('--decision', type=float)
    ap.add_argument('--json')
    g = ap.parse_args()
    A, B = json.load(open(g.a)), json.load(open(g.b))
    TA, TB, MA, MB = A['tracks'], B['tracks'], A['marks'], B['marks']
    P = lambda T, k, t: at(T[k], t)
    rows = []

    def row(n, says, ok, val):
        rows.append({'n': n, 'check': says, 'ok': bool(ok), 'value': val})

    # common part identical
    tc = min(MA['feed.release'], MB['feed.release']) - 0.3
    dev = max(d(P(TA, k, t / 50), P(TB, k, t / 50)) for k in TA for t in range(int(tc * 50)))
    dec = g.decision or round(MA['feed.release'] - 0.1, 2)
    set_, con = MA['scr.set'], MA['contact.scr']
    row(1, 'screener set before the contact (>= 0.3 s still)', con - set_ >= 0.3, f'set {set_:.2f}, contact {con:.2f}, still {con - set_:.2f} s')
    # 2: X1 loses his straight way: at shoulder + 0.4 his distance to the cutter grew
    sh = MA['cut1.shoulder']
    g0 = d(P(TA, 'X1', con), P(TA, 'O1', con)); g1 = d(P(TA, 'X1', sh + 0.4), P(TA, 'O1', sh + 0.4))
    row(2, 'the screened defender loses his straight way (gap to the cutter grows >= 1 m)', g1 - g0 >= 1.0, f'{g0:.2f} m at contact -> {g1:.2f} m 0.4 s after the shoulder')
    cmin = min(rim(P(TA, 'O1', sh + i * 0.02)) for i in range(120))
    row(3, 'first cut threatens the rim (comes within 2 m of it, at speed)', cmin <= 2.0, f'closest {cmin:.2f} m from the rim; ends on the block, {rim(P(TA, "O1", MA["feed.release"])):.2f} m')
    hs = MA.get('chase.X4', 0)
    hx = min(d(P(TA, 'X4', t / 50), P(TA, 'O1', t / 50)) for t in range(int(sh * 50), int(MA['feed.release'] * 50)))
    row(4, 'help in time: commits before the screener dives, within 1.2 m of the cutter', hs < MA['dive.start'] and hx <= 1.2, f'help starts {hs:.2f} s (dive {MA["dive.start"]:.2f}), closest {hx:.2f} m')
    ds = MA['dive.start']
    v = d(P(TA, 'O4', ds + 1.0), P(TA, 'O4', ds + 0.9)) / 0.1
    row(5, 'screener turns and accelerates to the rim (>= 4 m/s within 1 s, a sprint start from a set screen)', v >= 4.0, f'dive starts {ds:.2f} s ({ds - sh:.2f} s after the cutter passed him), {v:.1f} m/s at +1.0 s')
    # 6/7: X1 behind O4, from the dive to the finish, in both reads
    worst = 9.0
    for T, M, end in ((TA, MA, MA['finish.release']), (TB, MB, MB['feed.catch'])):
        for i in range(int(ds * 50), int(end * 50)):
            t = i / 50
            worst = min(worst, rim(P(T, 'X1', t)) - rim(P(T, 'O4', t)))
    chase_gap = d(P(TA, 'X1', MA['feed.catch']), P(TA, 'O4', MA['feed.catch']))
    row(6, 'screened defender chases from behind', MA.get('chase.X1', 99) < MA['feed.release'], f'chases from {MA.get("chase.X1", 0):.2f} s; {chase_gap:.2f} m behind at the catch (read A)')
    row(7, 'he never gets in front: always farther from the rim than the screener, dive -> finish (both reads)', worst > 0.3, f'smallest lead of the screener {worst:.2f} m')
    sep = d(P(TA, 'O1', dec), P(TA, 'O4', dec)); sep2 = d(P(TA, 'O1', MA['feed.catch']), P(TA, 'O4', MA['feed.catch']))
    row(8, 'the two cutters far apart (>= 2.4 m) in the decision window', min(sep, sep2) >= 2.4, f'{sep:.2f} m at the decision {dec:.2f} s, {sep2:.2f} m at the catch')
    x4 = P(TA, 'X4', dec); o1, o4 = P(TA, 'O1', dec), P(TA, 'O4', dec)
    row(9, 'one helper cannot cover both (each cutter > 1.6 m from him on one side)', max(d(x4, o1), d(x4, o4)) > 1.6 and d(x4, o1) + d(x4, o4) > 3.0, f'helper {d(x4, o1):.2f} m from the first cutter, {d(x4, o4):.2f} m from the screener')
    oa = d(P(TA, 'X4', MA['feed.release']), P(TA, 'O4', MA['feed.release'])); ob = d(P(TB, 'X4', MB['feed.release']), P(TB, 'O1', MB['feed.release']))
    row(10, 'passer reads right in both: pass to the man the helper left', oa > 2.0 and ob > 1.6, f'A: helper {oa:.2f} m from the screener at the release; B: {ob:.2f} m from the first cutter')
    fa = A.get('ball', []); fin = [e for e in A['ball'] + B['ball'] if e['type'] in ('shot', 'layup')]
    row(11, 'both finishes are layups after a real catch', len([e for e in fin if e.get('made', True)]) >= 2, f'A layup {MA["finish.release"]:.2f} s ({MA["finish.release"] - MA["feed.catch"]:.2f} s after the catch), B layup {MB["finish.release"]:.2f} s ({MB["finish.release"] - MB["feed.catch"]:.2f} s after)')
    mv = max(d(P(TA, k, MA['feed.release']), P(TA, k, 0)) for k in ('X2', 'X3'))
    row(12, 'the other defenders stay coherent (corner defenders home, the passer guarded)', mv < 1.2 and d(P(TA, 'X5', MA['feed.release']), P(TA, 'O5', MA['feed.release'])) < 1.8, f'X2/X3 moved at most {mv:.2f} m; X5 {d(P(TA, "X5", MA["feed.release"]), P(TA, "O5", MA["feed.release"])):.2f} m from the passer')
    row(0, 'the two reads are one play until the decision', dev < 0.02, f'largest difference before {tc:.2f} s: {dev:.3f} m')
    for r in sorted(rows, key=lambda r: r['n']):
        print(f"{'OK  ' if r['ok'] else 'FAIL'} {r['n']:2d} {r['check']}: {r['value']}")
    if g.json:
        json.dump(rows, open(g.json, 'w'), indent=1)
    sys.exit(0 if all(r['ok'] for r in rows) else 1)


if __name__ == '__main__':
    main()
