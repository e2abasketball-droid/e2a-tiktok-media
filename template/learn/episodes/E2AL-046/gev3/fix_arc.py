#!/usr/bin/env python3
"""E2AL-046 V3 (Graphics Engine V3 remake) props = V2 props + feet-off-the-3-point-line fixes.

QC of the remake (25 Dec 2026): attackers who park (speed < 0.6 m/s) next to the arc read as standing ON the line with
the new bodies. Each one below is moved radially OUT so his parked spot is TARGET m from the attacked rim, with a 0.6 s
smoothstep blend that ends where he parks (no speed spike), then held to the end of the play (all three park until the
end). The defender guarding him (closest X within 1.8 m at the park) gets the same offset so the matchup distance is
unchanged. Ball events untouched (the ball follows its holder).

  FIX-1 early   O2  park 8.42 s at 6.82 m (picks up his dribble)          -> 7.27 m
  FIX-2 sw-diag O3  park 9.4 s at 6.62 m (INSIDE the line, ends his drive) -> 7.10 m
  FIX-3 esc-mid O2  park 9.2 s at 7.00 m, O3 10.8 s at 7.04 m (3 on 2)     -> 7.10 m

  python3 learn/episodes/E2AL-046/gev3/fix_arc.py      (from template/) -> gev3/e2al046.gev3.props.json
"""
import bisect, json, math, os
D = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(D, '..', 'e2al046.props.json')
OUT = os.path.join(D, 'e2al046.gev3.props.json')
RIM = (0.0, 1.575)
BLEND = 0.6
FIXES = [('early', 'O2', 8.42, 7.27), ('sw-diag', 'O3', 9.4, 7.10), ('esc-mid', 'O2', 9.2, 7.10), ('esc-mid', 'O3', 10.8, 7.10)]


def pos(pts, t):
    ts = [q[0] for q in pts]; i = bisect.bisect_right(ts, t)
    if i <= 0: return pts[0][1:3]
    if i >= len(pts): return pts[-1][1:3]
    a, b = pts[i - 1], pts[i]; u = (t - a[0]) / (b[0] - a[0] + 1e-9)
    return (a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)


def ramp(t, t1, off):
    t0 = t1 - BLEND
    if t <= t0: return 0.0
    if t >= t1: return off
    u = (t - t0) / BLEND
    return off * u * u * (3 - 2 * u)


p = json.load(open(SRC))
plays = p['episode']['plays']
for name, pid, tpark, target in FIXES:
    pl = plays[name]
    tr = pl['tracks'][pid]
    at = pos(tr, tpark)
    d = math.dist(at, RIM)
    ux, uy = (at[0] - RIM[0]) / d, (at[1] - RIM[1]) / d
    off = target - d
    guard = min((k for k in pl['tracks'] if k.startswith('X')), key=lambda k: math.dist(pos(pl['tracks'][k], tpark), at))
    gd = math.dist(pos(pl['tracks'][guard], tpark), at)
    movers = [pid] + ([guard] if gd < 1.8 else [])
    for m in movers:
        pl['tracks'][m] = [[q[0], round(q[1] + ux * ramp(q[0], tpark, off), 4), round(q[2] + uy * ramp(q[0], tpark, off), 4)] + list(q[3:])
                           for q in pl['tracks'][m]]
    pl.setdefault('notes', []).append(f'gev3: {pid} moved {off:.2f} m out from the 3-point line at {tpark} s ({"+" + guard if gd < 1.8 else "no guard"}), fix_arc.py')
    print(f'{name:8s} {pid} {d:.2f} -> {math.dist(pos(pl["tracks"][pid], tpark + 0.01), RIM):.2f} m, moved {movers} (guard {guard} at {gd:.2f} m)')
json.dump(p, open(OUT, 'w'))
