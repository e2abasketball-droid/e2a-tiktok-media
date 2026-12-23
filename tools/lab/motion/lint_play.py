#!/usr/bin/env python3
"""E2A INNOVATION LAB - play motion linter (Wave D, anim2, 2026-12-20).

Lists every infeasible movement segment of a play file, with player, time and the needed fix in plain terms. No node, no
render: tracks are sampled with the python port of the engine sampler (feasible.EngineTrack == play.ts posAt).

  python3 -I tools/lab/motion/lint_play.py template/tactical/plays/horns-rp-b-stay-v2.json   [--json out.json] [-q]
  python3 -I tools/lab/motion/lint_play.py --catalog [--plays id ...] [--md table.md]           # batch table

Classes
  ERROR  the move fails an existing gate: qc2 ACCEL (> 14 m/s^2 over a 0.1 s window for >= 0.1 s, tools/lab/qc/qc2.py,
         limits.py) or test-play.mts 'acceleration <= 22 m/s^2' (1/120 s finite differences). Exit code 1.
  WARN   the run (rest-to-rest segment, as play.ts splits tracks) is shorter than the generator design limits allow
         (feasible.LIMITS = Motion V5 constants: start 7*max(0.35,1-v/9), braking 7, lateral 7.5 m/s^2), or a key interval
         < 12 ms makes the engine spline spike (micro knot).
Every finding carries a fix: how much earlier the run must start, or later arrive, or how much shorter/wider it must be,
computed with feasible.py under QC_SAFE (least change that clears qc2) and LIMITS (design target).
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
sys.path.insert(0, HERE)
import feasible as F  # noqa: E402

ACC_ERROR, ACC_WINDOW, FPS = 14.0, 0.10, 60       # = tools/lab/qc/limits.py acc_error / acc_window, qc2 dump at 60 Hz
SPIKE_ERROR, SPIKE_DT = 22.0, 1 / 120             # = template/scripts/test-play.mts
MICRO_KNOT = 0.012                                # s
PLAYFIX_V2 = ['lab-lm-right-v2', 'lab-lm-wrong-v2', 'horns-rp-b-stay-v2', 'horns-rp-a-help-v2']


def resolve(p):
    if os.path.exists(p):
        return p
    q = os.path.join(PLAYS, f'{p}.json')
    if os.path.exists(q):
        return q
    raise SystemExit(f'play not found: {p}')


def runs_mask(m, min_len):
    out, i, n = [], 0, len(m)
    while i < n:
        if m[i]:
            j = i
            while j + 1 < n and m[j + 1]:
                j += 1
            if j - i + 1 >= min_len:
                out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def qc2_accel(E, dur):
    """qc2 motion_checks.series/kinematics ACCEL ERROR on this track (same sampling, same window, same min length)."""
    t = np.arange(0, int(round(dur * FPS)) + 1) / FPS
    pos = np.array([E.pos(x) for x in t])
    dt = 1 / FPS
    w = max(1, int(round(ACC_WINDOW * FPS / 2)))
    vel = np.gradient(pos, dt, axis=0)
    sp = np.hypot(vel[:, 0], vel[:, 1])
    acc = np.zeros_like(vel)
    acc[w:-w] = (vel[2 * w:] - vel[:-2 * w]) / (2 * w * dt)
    am = np.hypot(acc[:, 0], acc[:, 1])
    u = vel / np.maximum(sp, 1e-6)[:, None]
    at = (acc * u).sum(1)
    out = []
    for i0, i1 in runs_mask(am > ACC_ERROR, max(2, int(round(ACC_WINDOW * FPS)))):
        k = i0 + int(np.argmax(am[i0:i1 + 1]))
        kind = 'brake' if at[k] < -0.5 * am[k] else 'speed-up' if at[k] > 0.5 * am[k] else 'turn'
        out.append({'t0': float(t[i0]), 't1': float(t[i1]), 'value': float(am[k]), 'kind': kind, 'speed': float(sp[k])})
    return out, float(am.max())


def testplay_spikes(E, dur):
    """test-play.mts acceleration loop (prevV from the previous 1/120 s step)."""
    out, prev, t, k = [], None, 0.0, 0
    vals = []
    while t <= dur:
        a, b = E.pos(t), E.pos(t + SPIKE_DT)
        v = ((b[0] - a[0]) / SPIKE_DT, (b[1] - a[1]) / SPIKE_DT)
        if k > 0:
            vals.append((t, math.hypot(v[0] - prev[0], v[1] - prev[1]) / SPIKE_DT))
        prev = v
        k += 1
        t += SPIKE_DT
    hot = [x for x in vals if x[1] > SPIKE_ERROR]
    for t0, a in hot:
        if out and t0 - out[-1]['t1'] < 0.05:
            out[-1]['t1'] = t0
            out[-1]['value'] = max(out[-1]['value'], a)
        else:
            out.append({'t0': t0, 't1': t0, 'value': a})
    return out, max((x[1] for x in vals), default=0.0)


def run_path(E, r, hz=200):
    t0, t1 = r['t'][0], r['t'][-1]
    n = max(2, int((t1 - t0) * hz) + 1)
    poly = [E.pos(t0 + (t1 - t0) * i / (n - 1)) for i in range(n)]
    return F.Path(poly)


def run_fix(E, r, pid):
    """plain-language fix for one run under QC_SAFE (least change) and LIMITS (design)."""
    path = run_path(E, r)
    t0, t1 = r['t'][0], r['t'][-1]
    q = F.plan_path(path, t1, t0, L=F.QC_SAFE, who=pid)
    d = F.plan_path(path, t1, t0, L=F.LIMITS, who=pid)
    micro = [(a, b) for a, b in zip(r['t'], r['t'][1:]) if b - a < MICRO_KNOT]
    return path, q, d, micro


def fix_text(path, q, d, micro):
    parts = []
    if micro:
        a, b = micro[0]
        parts.append(f'drop the key at {b:.4f} s ({(b - a) * 1000:.1f} ms after the one at {a:.4f} s): the engine spline spikes on micro intervals')
    if not q.feasible:
        st = (f'start >= {q.lead_needed:.2f} s earlier (<= {q.latest_start:.2f} s) or ' if q.latest_start >= 0
              else 'cannot start earlier (play time 0): ')
        s = f'clear qc2: {st}arrive at >= {q.t_start + q.t_min:.2f} s, or shorten by {q.shortfall_m:.2f} m'
        if q.stats['min_radius'] < 1.0 and q.stats['peak_lat'] > 0.5 * q.stats['peak_acc']:
            s += f', or open the turn (tightest r = {q.stats["min_radius"]:.2f} m)'
        parts.append(s)
    elif not micro:
        parts.append(f'duration is enough for qc2 ({q.t_arrive - q.t_start:.2f} s >= {q.t_min:.2f} s): re-time the run with '
                     f'feasible.plan_path (speed profile shape is the problem, not the time)')
    if not d.feasible:
        parts.append(f'design target: >= {d.t_min:.2f} s for {path.length:.2f} m'
                     + (f' (start <= {d.latest_start:.2f} s)' if d.latest_start >= 0 else ' (arrive later or shorten: no earlier start possible)'))
    return '; '.join(parts)


def lint(play_path):
    rep = lint_dict(json.load(open(play_path)))
    rep['file'] = os.path.relpath(os.path.abspath(play_path), REPO)
    return rep


def lint_dict(P):
    dur = float(P['duration'])
    findings, stats = [], {}
    for pid, wp in P['tracks'].items():
        E = F.EngineTrack(wp)
        acc, amax = qc2_accel(E, dur)
        spk, smax = testplay_spikes(E, dur)
        stats[pid] = {'qc2_acc_max': round(amax, 1), 'testplay_acc_max': round(smax, 1)}
        cache = {}

        def info(t0, t1):
            r = next((g for g in E.runs if g['t'][0] - 0.12 <= t1 and t0 <= g['t'][-1] + 0.12), None)
            if r is None:
                return None, 'no run near (check standing keys)'
            k = id(r)
            if k not in cache:
                cache[k] = run_fix(E, r, pid)
            return r, fix_text(*cache[k])
        for a in acc:
            r, fx = info(a['t0'], a['t1'])
            findings.append({'cls': 'ERROR', 'check': 'ACCEL(qc2)', 'player': pid, 't0': round(a['t0'], 3), 't1': round(a['t1'], 3),
                             'value': round(a['value'], 1), 'what': f'{a["kind"]} at {a["speed"]:.1f} m/s',
                             'run': [r['t'][0], r['t'][-1]] if r else None, 'fix': fx})
        for s in spk:
            r, fx = info(s['t0'], s['t1'])
            findings.append({'cls': 'ERROR', 'check': 'SPIKE(test-play)', 'player': pid, 't0': round(s['t0'], 3), 't1': round(s['t1'], 3),
                             'value': round(s['value'], 1), 'what': '1/120 s acceleration', 'run': [r['t'][0], r['t'][-1]] if r else None, 'fix': fx})
        for r in E.runs:
            k = id(r)
            if k not in cache:
                cache[k] = run_fix(E, r, pid)
            path, q, d, micro = cache[k]
            if path.length < 0.05:
                continue
            if micro:
                findings.append({'cls': 'WARN', 'check': 'MICRO_KNOT', 'player': pid, 't0': micro[0][0], 't1': micro[0][1], 'value': None,
                                 'what': 'key interval < 12 ms', 'run': [r['t'][0], r['t'][-1]], 'fix': fix_text(path, q, d, micro)})
            if not d.feasible:
                findings.append({'cls': 'WARN', 'check': 'RUN_TOO_SHORT', 'player': pid, 't0': r['t'][0], 't1': r['t'][-1],
                                 'value': round(d.t_min - (d.t_arrive - d.t_start), 2),
                                 'what': f'{path.length:.2f} m in {d.t_arrive - d.t_start:.2f} s (design needs {d.t_min:.2f} s)',
                                 'run': [r['t'][0], r['t'][-1]], 'fix': fix_text(path, q, d, [])})
    findings.sort(key=lambda f: (f['cls'] != 'ERROR', f['t0'], f['player']))
    return {'play': P.get('id', '?'), 'file': None, 'duration': dur,
            'errors': sum(f['cls'] == 'ERROR' for f in findings), 'warns': sum(f['cls'] == 'WARN' for f in findings),
            'findings': findings, 'stats': stats}


def print_report(rep, quiet=False):
    print(f'{rep["play"]}: {rep["errors"]} ERROR, {rep["warns"]} WARN')
    for f in rep['findings']:
        if quiet and f['cls'] != 'ERROR':
            continue
        v = '' if f['value'] is None else f' {f["value"]}'
        print(f'  {f["cls"]:5} {f["check"]:16} {f["player"]} {f["t0"]:.2f}-{f["t1"]:.2f} s{v} ({f["what"]})\n        fix: {f["fix"]}')


def catalog_ids():
    sys.path.insert(0, os.path.dirname(HERE))
    from play_catalog import CONCEPTS
    return [p for ids in CONCEPTS.values() for p in ids] + PLAYFIX_V2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('play', nargs='?')
    ap.add_argument('--json')
    ap.add_argument('-q', '--quiet', action='store_true', help='errors only')
    ap.add_argument('--catalog', action='store_true', help='23 catalogue plays + playfix v2 plays (or --plays)')
    ap.add_argument('--plays', nargs='*')
    ap.add_argument('--md')
    a = ap.parse_args()
    if a.catalog or a.plays:
        ids = a.plays or catalog_ids()
        reps = [lint(resolve(p)) for p in ids]
        rows = ['| play | ERROR qc2 | ERROR test-play | WARN run too short | WARN micro knot | worst qc2 acc (player) | first error -> fix |',
                '|---|---|---|---|---|---|---|']
        for r in reps:
            c = lambda k: sum(f['check'] == k for f in r['findings'])
            w = max(r['stats'].items(), key=lambda kv: kv[1]['qc2_acc_max'])
            e = next((f for f in r['findings'] if f['cls'] == 'ERROR'), None)
            ef = f'{e["player"]} {e["t0"]:.2f} s {e["value"]} -> {e["fix"][:110]}' if e else '-'
            rows.append(f'| {r["play"]} | {c("ACCEL(qc2)")} | {c("SPIKE(test-play)")} | {c("RUN_TOO_SHORT")} | {c("MICRO_KNOT")} | '
                        f'{w[1]["qc2_acc_max"]} ({w[0]}) | {ef} |')
        tot = (sum(r['errors'] for r in reps), sum(r['warns'] for r in reps))
        rows.append(f'\n{len(reps)} plays, {tot[0]} ERROR, {tot[1]} WARN; plays with ERROR: {sum(r["errors"] > 0 for r in reps)}')
        txt = '\n'.join(rows)
        print(txt)
        if a.md:
            open(a.md, 'w').write(txt + '\n')
        if a.json:
            json.dump(reps, open(a.json, 'w'), indent=1)
        sys.exit(1 if tot[0] else 0)
    if not a.play:
        ap.error('play file or --catalog')
    rep = lint(resolve(a.play))
    print_report(rep, a.quiet)
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1)
    sys.exit(1 if rep['errors'] else 0)


if __name__ == '__main__':
    main()
