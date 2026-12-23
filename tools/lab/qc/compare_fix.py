#!/usr/bin/env python3
"""E2A QC V2 - before/after metrics for an opt-in motion fix (e.g. accel_retime.py): the same qc2 measurements on the
original play and on the prototype play, plus how far every player moved at the ball events (sync check) and whether the
ball validators still pass.

  python3 -I tools/lab/qc/compare_fix.py --before horns-rp-a-help --after /tmp/x/horns-rp-a-help--qcaccel.json \
          [--skeleton] --out /tmp/x/compare.json
"""
import argparse
import collections
import json
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import motion_checks as MC  # noqa: E402
import qc2  # noqa: E402


def measure(path, skeleton, td, tag):
    d = qc2.dump_play(path, os.path.join(td, f'{tag}.d.json'))
    D = json.load(open(d))
    S = MC.series(D)
    f = MC.kinematics(D, S) + MC.bodies(D)
    ball, _ = qc2.existing_ball(path, d)
    out = {'per_player': {p: {'acc_max': round(float(s['amag'].max()), 1), 'jerk_max': round(float(s['jerk'].max()), 0),
                              'speed_max': round(float(s['speed'].max()), 2)} for p, s in S.items()},
           'counts': dict(collections.Counter(f'{x["cls"]} {x["check"]}' for x in f + ball)), 'S': S}
    if skeleton:
        md, err = qc2.dump_skeleton(path, os.path.join(td, f'{tag}.m.json'))
        if md:
            M = json.load(open(md))
            fe = MC.feet(M)
            out['counts'].update({f'{k} (skeleton)': v for k, v in collections.Counter(f'{x["cls"]} {x["check"]}' for x in fe).items()})
            for p, pl in M['players'].items():
                pel = np.array([q['J']['pelvis'][:2] for q in pl['frames']])
                hz = M['hz']
                v = np.gradient(pel, 1 / hz, axis=0)
                a = np.zeros_like(v)
                a[1:-1] = (v[2:] - v[:-2]) * hz / 2
                out['per_player'][p]['pelvis_acc_max'] = round(float(np.hypot(*a.T).max()), 1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--before', required=True); ap.add_argument('--after', required=True)
    ap.add_argument('--skeleton', action='store_true'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    b, af = qc2.resolve_play(a.before), qc2.resolve_play(a.after)
    with tempfile.TemporaryDirectory() as td:
        B, A = measure(b, a.skeleton, td, 'b'), measure(af, a.skeleton, td, 'a')
    play = json.load(open(b))
    times = sorted({round(float(e[k]), 3) for e in play['ball'] for k in ('t0', 't1', 'from', 'to') if isinstance(e.get(k), (int, float))})
    times += sorted({round(float(v), 3) for v in (play.get('marks') or {}).values() if isinstance(v, (int, float))})
    fps = 60
    sync = {}
    for p in B['S']:
        dev = [float(np.hypot(*(B['S'][p]['pos'][min(len(B['S'][p]['pos']) - 1, int(round(t * fps)))] -
                                 A['S'][p]['pos'][min(len(A['S'][p]['pos']) - 1, int(round(t * fps)))]))) for t in times]
        full = float(np.hypot(*(B['S'][p]['pos'] - A['S'][p]['pos']).T).max())
        sync[p] = {'max_dev_at_ball_events_and_marks_m': round(max(dev), 3), 'max_dev_any_time_m': round(full, 3)}
    for X in (A, B):
        X.pop('S')
    rep = {'before': os.path.basename(b), 'after': os.path.basename(af), 'metrics_before': B, 'metrics_after': A, 'sync': sync,
           'event_times': times}
    json.dump(rep, open(a.out, 'w'), indent=1)
    print(json.dumps({'counts_before': B['counts'], 'counts_after': A['counts'], 'sync': sync}, indent=1))


if __name__ == '__main__':
    main()
