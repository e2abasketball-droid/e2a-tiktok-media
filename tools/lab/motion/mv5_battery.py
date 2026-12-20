#!/usr/bin/env python3
"""E2A Innovation Lab - Motion Constraints V5 battery (2026-12-20). OPT-IN, measurement only.

Bakes every catalogue play (tools/lab/play_catalog.py, 23) + lab-lm-right with template/src/lab/motion/bake.mts into NEW
play files under --out (never into template/tactical/plays/), then measures before / after with the QC V2 tools:
  * compare_fix.measure  (qc2 kinematics + bodies + base and Lab ball validators: ACCEL / BODY_YAW_RATE / ... counts)
  * inspector.windows/measure (the 15 transition types: acc / jerk / yaw peaks per window; foot slides with --skeleton)
  * sync: every player's displacement at every ball-event time (from the bake report)

  python3 -I tools/lab/motion/mv5_battery.py --out /tmp/lab/anim/battery [--skeleton] [--safe] [--plays horns-rp-a-help ...]
"""
import argparse
import collections
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
sys.path[:0] = [os.path.join(LAB, 'qc'), LAB]
import compare_fix as CF  # noqa: E402
import inspector as INS  # noqa: E402
import motion_checks as MC  # noqa: E402
import play_catalog as PC  # noqa: E402
sys.path.insert(0, HERE)
import mv5_bake_safe as MS  # noqa: E402
import qc2  # noqa: E402
from limits import LIMITS as L  # noqa: E402

EXTRA = ['lab-lm-right']


def bake(src, dst, rep):
    p = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', 'src/lab/motion/bake.mts', src, dst, '--report', rep],
                       cwd=TEMPLATE, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr[-800:])
    return json.loads(p.stdout.strip().splitlines()[-1])


def transitions(path, skeleton, td, tag):
    play = json.load(open(path))
    d = qc2.dump_play(path, os.path.join(td, f'{tag}.t.json'))
    D = json.load(open(d))
    S = MC.series(D)
    M = None
    if skeleton:
        md, _ = qc2.dump_skeleton(path, os.path.join(td, f'{tag}.tm.json'))
        M = json.load(open(md)) if md else None
    return [dict(INS.measure(S, M, w, D['fps']), play=play['id'].replace('--mv5', '')) for w in INS.windows(play, S, D['fps'])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--skeleton', action='store_true')
    ap.add_argument('--plays', nargs='*')
    ap.add_argument('--safe', action='store_true', help='body-checked bake (mv5_bake_safe.py): reverts runs that add body errors')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ids = a.plays or [p for v in PC.CONCEPTS.values() for p in v] + EXTRA
    rows, tb, ta = [], [], []
    for pid in ids:
        src = os.path.join(PLAYS, pid + '.json')
        dst = os.path.join(a.out, pid + '--mv5.json')
        rep = os.path.join(a.out, pid + '.mv5report.json')
        if a.safe:
            R0 = MS.safe_bake(src, dst, rep, log=lambda m: None)
            info = {'changed': R0['changed'], 'kept': R0['kept'], 'maxAccScale': max([1] + [u['accScale'] for u in R0['runs']])}
        else:
            info = bake(src, dst, rep)
        with tempfile.TemporaryDirectory() as td:
            B, A = CF.measure(src, a.skeleton, td, 'b'), CF.measure(dst, a.skeleton, td, 'a')
            tb += transitions(src, a.skeleton, td, 'b'); ta += transitions(dst, a.skeleton, td, 'a')
        bc, ac = B['counts'], A['counts']
        errs = lambda c: {k: v for k, v in c.items() if k.startswith('ERROR') and 'ACCEL' not in k and 'YAW' not in k}  # noqa: E731
        R = json.load(open(rep))
        row = {'play': pid, 'runs_changed': info['changed'], 'runs_kept': info['kept'],
               'acc_error': [bc.get('ERROR ACCEL', 0), ac.get('ERROR ACCEL', 0)],
               'acc_heuristic': [bc.get('HEURISTIC ACCEL', 0), ac.get('HEURISTIC ACCEL', 0)],
               'yaw_error': [bc.get('ERROR BODY_YAW_RATE', 0), ac.get('ERROR BODY_YAW_RATE', 0)],
               'yaw_heuristic': [bc.get('HEURISTIC BODY_YAW_RATE', 0), ac.get('HEURISTIC BODY_YAW_RATE', 0)],
               'peak_acc': [max(v['acc_max'] for v in B['per_player'].values()), max(v['acc_max'] for v in A['per_player'].values())],
               'other_errors_before': errs(bc), 'other_errors_after': errs(ac),
               'new_errors': sorted(set(errs(ac)) - set(errs(bc))) + [k for k in errs(ac) if k in errs(bc) and errs(ac)[k] > errs(bc)[k]],
               'event_dev_max_m': R['maxEventDev'], 'max_acc_scale': info['maxAccScale'],
               'fallbacks': sum('fallback-authored' in r['rules'] for r in R['runs'])}
        if a.skeleton:
            row['slide_skeleton'] = [sum(v for k, v in bc.items() if 'SLIDE' in k and 'skeleton' in k), sum(v for k, v in ac.items() if 'SLIDE' in k and 'skeleton' in k)]
        if a.safe:
            row['safe_reverted'] = sum(len(v) for v in R['safe']['reverted'].values())
            row['safe_left'] = R['safe']['new_body_errors_left']
        rows.append(row)
        print(json.dumps(row), flush=True)
    sb, sa = INS.summarize(tb), INS.summarize(ta)
    trans = {k: {'desc': sb[k]['desc'], 'before': {x: sb[k].get(x) for x in ('n', 'acc_median', 'acc_p90', 'acc_max', 'share_acc_error', 'share_acc_warn', 'yaw_p90', 'jerk_p90', 'foot_slide_share', 'foot_slide_p90')},
                 'after': {x: sa[k].get(x) for x in ('n', 'acc_median', 'acc_p90', 'acc_max', 'share_acc_error', 'share_acc_warn', 'yaw_p90', 'jerk_p90', 'foot_slide_share', 'foot_slide_p90')}} for k in sb}
    s = lambda k, i: int(sum(r[k][i] for r in rows))  # noqa: E731
    tot = {'plays': len(rows), 'runs_changed': sum(r['runs_changed'] for r in rows), 'fallbacks': sum(r['fallbacks'] for r in rows),
           **{k: [s(k, 0), s(k, 1)] for k in ('acc_error', 'acc_heuristic', 'yaw_error', 'yaw_heuristic')},
           'plays_with_new_errors': [r['play'] for r in rows if r['new_errors']],
           'event_dev_median_m': round(float(np.median([r['event_dev_max_m'] for r in rows])), 3),
           'event_dev_max_m': max(r['event_dev_max_m'] for r in rows),
           'windows_acc_error': [sum(x['acc_peak'] > L['acc_error'] for x in tb), sum(x['acc_peak'] > L['acc_error'] for x in ta)]}
    json.dump({'rows': rows, 'total': tot, 'transitions': trans}, open(os.path.join(a.out, 'mv5_battery.json'), 'w'), indent=1)
    print('TOTAL', json.dumps(tot))


if __name__ == '__main__':
    main()
