#!/usr/bin/env python3
"""E2A QC V2 - runs the opt-in accel_retime prototype over the 23 catalogue plays and measures before/after with
compare_fix.py (qc2 metrics, ball validators, sync at ball events and marks). Prototype plays go to --out, never to
template/tactical/plays/.
  python3 -I tools/lab/qc/fix_battery.py --out /tmp/lab/qc/fix/all
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import accel_retime as R  # noqa: E402
import play_catalog as PC  # noqa: E402

KEYS = ('ERROR ACCEL', 'HEURISTIC ACCEL')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--max-sync', type=float, default=0.25)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = []
    for pid in [p for v in PC.CONCEPTS.values() for p in v]:
        play = json.load(open(os.path.join(R.PLAYS, pid + '.json')))
        new, log = R.retime(play, max_sync=a.max_sync)
        out = os.path.join(a.out, new['id'] + '.json')
        json.dump(new, open(out, 'w'))
        c = os.path.join(a.out, pid + '.cmp.json')
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'compare_fix.py'), '--before', pid, '--after', out, '--out', c],
                       capture_output=True, check=True)
        r = json.load(open(c))
        b, af = r['metrics_before'], r['metrics_after']
        other = lambda cnt: sum(v for k, v in cnt.items() if k.startswith('ERROR') and k not in KEYS)  # noqa: E731
        row = {'play': pid, 'runs_retimed': len(log),
               'acc_error_spans': [b['counts'].get('ERROR ACCEL', 0), af['counts'].get('ERROR ACCEL', 0)],
               'acc_heuristic_spans': [b['counts'].get('HEURISTIC ACCEL', 0), af['counts'].get('HEURISTIC ACCEL', 0)],
               'other_errors': [other(b['counts']), other(af['counts'])],
               'peak_acc_play': [max(v['acc_max'] for v in b['per_player'].values()), max(v['acc_max'] for v in af['per_player'].values())],
               'sync_max_m': max(v['max_dev_at_ball_events_and_marks_m'] for v in r['sync'].values())}
        rows.append(row)
        print(json.dumps(row))
    t = lambda k, i: int(sum(r[k][i] for r in rows))  # noqa: E731
    tot = {'plays': len(rows), 'runs_retimed': sum(r['runs_retimed'] for r in rows),
           'acc_error_spans': [t('acc_error_spans', 0), t('acc_error_spans', 1)],
           'acc_heuristic_spans': [t('acc_heuristic_spans', 0), t('acc_heuristic_spans', 1)],
           'other_errors': [t('other_errors', 0), t('other_errors', 1)],
           'sync_median_m': round(float(np.median([r['sync_max_m'] for r in rows])), 3),
           'sync_max_m': round(max(r['sync_max_m'] for r in rows), 3)}
    json.dump({'rows': rows, 'total': tot}, open(os.path.join(a.out, 'fix_battery.json'), 'w'), indent=1)
    print('TOTAL', json.dumps(tot))


if __name__ == '__main__':
    main()
