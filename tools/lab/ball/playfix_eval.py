#!/usr/bin/env python3
"""E2A INNOVATION LAB - playfix (2026-12-20): one before/after table per play with EVERY ball / motion validator the Lab has.

For each play (id of template/tactical/plays or a JSON path):
  1. base + Lab A2 suite  (tools/e2a_ball_control.py + tools/lab/e2a_ball_rules_ext.py, 60 Hz dump-play-frames)
  2. ball_state V2        (tools/lab/ball/ball_state.py) on the centre-of-mass model AND on V3.3 solved feet
                          (tools/lab/ball/dump_feet33.mts --compile, the same path as run_ball_v2.py catalog --feet)
  3. qc2 motion           (tools/lab/qc/qc2.py --play ... --feet ...): ERROR / HEURISTIC counts per check + peak accel

  python3 -I tools/lab/ball/playfix_eval.py lab-lm-right lab-lm-right-v2 --out /tmp/lab/playfix/eval
Writes <out>/eval.json and <out>/EVAL.md. Exit 0 always (it is a measurement report).
"""
import argparse
import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
TEMPLATE = os.path.join(REPO, 'template')
sys.path[:0] = [HERE, LAB]
import ball_state as bs  # noqa: E402
import run_ball_suite as suite  # noqa: E402


def play_path(p):
    return os.path.abspath(p) if p.endswith('.json') else os.path.join(TEMPLATE, 'tactical', 'plays', f'{p}.json')


def evaluate(pid, out):
    pp = play_path(pid)
    name = os.path.basename(pp)[:-5]
    d = os.path.join(out, name)
    os.makedirs(d, exist_ok=True)
    dp, fp = os.path.join(d, 'dump60.json'), os.path.join(d, 'feet33.json')
    subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', pp, dp, '60'], cwd=TEMPLATE,
                   check=True, capture_output=True)
    r = subprocess.run(['node', '--experimental-strip-types', '--import', os.path.join(HERE, 'json_hook.mjs'),
                        os.path.join(HERE, 'dump_feet33.mts'), pp, fp, '30', '--compile'], cwd=REPO, capture_output=True, text=True)
    feet = json.load(open(fp)) if r.returncode == 0 and os.path.exists(fp) else None
    P, D = json.load(open(pp)), json.load(open(dp))
    res = suite.results(pp, dp)
    row = {'play': name, 'suite_fail': sorted(k for k, v in res.items() if not v), 'suite_pass': f'{sum(res.values())}/{len(res)}'}
    com = bs.run(P, D, None)
    row['bs_com_fail'], row['bs_com_warn'] = com['fail'], com['warn']
    row['bs_com_errors'] = [{k: e.get(k) for k in ('t', 'code', 'level', 'basis', 'who', 'info')} for e in com['errors']]
    if feet:
        rf = bs.run(P, D, feet)
        row['bs_feet_fail'], row['bs_feet_warn'] = rf['fail'], rf['warn']
        row['bs_feet_errors'] = [{k: e.get(k) for k in ('t', 'code', 'level', 'basis', 'who', 'info')} for e in rf['errors']]
        row['travel'] = [{k: s.get(k) for k in ('player', 't_gather', 't_end', 'verdict', 'basis', 'steps_feet', 'reasons')}
                         for s in rf['travel_segments']]
    else:
        row['bs_feet_fail'] = None
    q = os.path.join(d, 'qc2')
    os.makedirs(q, exist_ok=True)
    cmd = [sys.executable, '-I', os.path.join(LAB, 'qc', 'qc2.py'), '--play', pp, '--dump', dp, '--out', q]
    if feet:
        cmd += ['--feet', fp]
    subprocess.run(cmd, capture_output=True, text=True)
    rep = json.load(open(os.path.join(q, 'qc2.json')))
    c = collections.Counter((f['cls'], f['check']) for f in rep['findings'] if f['cls'] != 'HUMAN')
    row['qc2_counts'] = rep['counts']
    row['qc2_errors'] = sorted(f'{k[1]} x{v}' for k, v in c.items() if k[0] == 'ERROR')
    row['qc2_error_detail'] = [{k: f.get(k) for k in ('check', 'player', 't0', 't1', 'value', 'limit', 'note')}
                               for f in rep['findings'] if f['cls'] == 'ERROR']
    row['peak_accel'] = rep['measures'].get('max_accel_0.1s', {})
    return row


def to_md(rows):
    md = ['| play | base+A2 suite FAIL | ball_state CoM FAIL | ball_state V3.3 feet FAIL | qc2 ERROR | qc2 ERROR / HEUR | peak accel (m/s2) |',
          '|---|---|---|---|---|---|---|']
    for r in rows:
        pk = ', '.join(f'{k} {v}' for k, v in sorted(r['peak_accel'].items(), key=lambda kv: -kv[1])[:3])
        md.append(f"| {r['play']} | {', '.join(r['suite_fail']) or '-'} ({r['suite_pass']}) | {', '.join(r['bs_com_fail']) or '-'} | "
                  f"{'n/a' if r['bs_feet_fail'] is None else ', '.join(r['bs_feet_fail']) or '-'} | {', '.join(r['qc2_errors']) or '-'} | "
                  f"{r['qc2_counts'].get('ERROR', 0)} / {r['qc2_counts'].get('HEURISTIC', 0)} | {pk} |")
    md += ['', '### ERROR detail', '', '| play | source | t | check | who | value | note |', '|---|---|---|---|---|---|---|']
    for r in rows:
        for e in r['bs_com_errors']:
            if e['level'] == 'FAIL':
                md.append(f"| {r['play']} | ball_state CoM | {e['t']:.2f} | {e['code']} | {e['who']} | {e['basis']} | {str(e['info'])[:110]} |")
        for e in r.get('bs_feet_errors', []):
            if e['level'] == 'FAIL':
                md.append(f"| {r['play']} | ball_state feet | {e['t']:.2f} | {e['code']} | {e['who']} | {e['basis']} | {str(e['info'])[:110]} |")
        for e in r['qc2_error_detail']:
            md.append(f"| {r['play']} | qc2 | {e['t0']}-{e['t1']} | {e['check']} | {e['player']} | {e['value']} | {str(e['note'])[:110]} |")
    return '\n'.join(md) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('plays', nargs='+')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = []
    for p in a.plays:
        rows.append(evaluate(p, a.out))
        print(rows[-1]['play'], 'suite', rows[-1]['suite_fail'], 'bs', rows[-1]['bs_com_fail'], rows[-1]['bs_feet_fail'], 'qc2', rows[-1]['qc2_errors'], flush=True)
    json.dump(rows, open(os.path.join(a.out, 'eval.json'), 'w'), indent=1, default=str)
    open(os.path.join(a.out, 'EVAL.md'), 'w').write(to_md(rows))
    print(to_md(rows))


if __name__ == '__main__':
    main()
