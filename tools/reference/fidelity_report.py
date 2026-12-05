#!/usr/bin/env python3
"""Reference fidelity of a reconstructed play (2026-12-05, Off-Ball Screen to Seal).

Compares what the ENGINE draws (template/scripts/dump-play-frames.mts) with the tracked reference markers
(tools/reference/diagram_tracker.py) at every 0.1 s of the reference, through the play's timeMap
(t_play = (t_ref - tRef0) * K + hold0; engine x = xs * v, y = u). Reports per-player mean / max error, the worst
moments, and the error at the event keyframes. Documented corrections are listed so a large error is explained, not
hidden. Exit 1 when a player's error outside the documented windows exceeds --max (default 0.6 m).

  python3 -I tools/reference/fidelity_report.py --dump dump.json --ref reference_tracking_0p1s.json --until 11.9 --out report.md
"""
import argparse, json, math, sys

ap = argparse.ArgumentParser()
ap.add_argument('--dump', required=True); ap.add_argument('--ref', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--until', type=float, default=99); ap.add_argument('--since', type=float, default=0)
ap.add_argument('--max', type=float, default=0.6); ap.add_argument('--windows', default='{}', help='json {id: [[t0_ref, t1_ref, why], ...]} documented corrections')
ap.add_argument('--title', default=''); ap.add_argument('--play', required=True, help='the play json (for its timeMap)')
a = ap.parse_args()
D = json.load(open(a.dump)); R = json.load(open(a.ref))['samples']
tm = json.load(open(a.play))['timeMap']
fps = D['fps']; F = D['frames']
W = json.loads(a.windows)
ids = sorted(R[0]['players'])
err = {k: [] for k in ids}
for s in R:
    tr = s['t']
    if tr < a.since - 1e-6 or tr > a.until + 1e-6:
        continue
    t = (tr - tm['tRef0']) * tm['K'] + tm['hold0']
    i = int(round(t * fps))
    if i >= len(F):
        break
    for k in ids:
        x, y = F[i]['P'][k][0], F[i]['P'][k][1]
        u, v = y, x * tm['xs']
        e = math.hypot(u - s['players'][k]['u'], v - s['players'][k]['v'])
        doc = next((w[2] for w in W.get(k, []) if w[0] <= tr <= w[1]), None)
        err[k].append((tr, e, s['players'][k]['q'], doc))
fail = 0
L = [f'# Reference fidelity {a.title}', '', f'Samples every 0.1 s of the reference, {a.since}-{a.until} s; time map K={tm["K"]}, tRef0={tm["tRef0"]}, hold0={tm["hold0"]}.',
     f'Tolerance outside documented corrections: {a.max} m (diagram calibration uncertainty is about 0.4 m).', '',
     '| Player | mean (m) | max (m) | worst at (ref s) | max outside documented windows (m) | verdict |', '|---|---|---|---|---|---|']
for k in ids:
    es = err[k]
    if not es:
        continue
    mean = sum(e for _, e, _, _ in es) / len(es)
    mx = max(es, key=lambda r: r[1])
    und = [r for r in es if r[3] is None and r[2] not in ('occluded',)]
    mu = max((r[1] for r in und), default=0)
    ok = mu <= a.max
    fail += not ok
    L.append(f'| {k} | {mean:.2f} | {mx[1]:.2f} | {mx[0]:.1f}{" (" + mx[3] + ")" if mx[3] else ""} | {mu:.2f} | {"PASS" if ok else "FAIL"} |')
L += ['', 'Documented corrections:'] + [f'- {k} {w[0]}-{w[1]} s: {w[2]}' for k, ws in W.items() for w in ws]
open(a.out, 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
sys.exit(1 if fail else 0)
