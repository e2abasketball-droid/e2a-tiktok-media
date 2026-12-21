#!/usr/bin/env python3
"""Run every standard play gate (pipeline10 gate_play: structure, human_limits, test-play, ball suite, ball_state V2,
lint/feasible, qc2 motion) PLUS qc2 --bb (bb_checks) and turn_budget on one or more play files.
  python3 -I tools/lab/lmpair/gates.py PLAY.json [PLAY2.json ...] [--work DIR] [--json OUT]
Exit 0 only if every play has 0 blocking findings."""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'pipeline'))
import stages  # noqa: E402  (adds the Lab tool dirs to sys.path)

PY = sys.executable


def bb_gate(path, work):
    out = os.path.join(work, 'qc2bb_' + os.path.basename(path)[:-5])
    r = subprocess.run([PY, '-I', os.path.join(REPO, 'tools', 'lab', 'qc', 'qc2.py'), '--play', path, '--bb', '--no-skeleton',
                        '--out', out], capture_output=True, text=True, cwd=REPO)
    try:
        q = json.load(open(os.path.join(out, 'qc2.json')))
    except Exception:
        return [f'QC2_BB crash rc {r.returncode}: {(r.stderr or r.stdout)[-200:]}'], None
    errs = [f for f in q['findings'] if f['cls'] == 'ERROR']
    return [f'QC2BB {f["check"]} {f.get("player") or f.get("who") or ""} {f.get("t0")}: {f.get("msg") or f.get("note") or ""}'[:200]
            for f in errs], q['counts']


def turn_gate(path):
    tb = os.path.join(REPO, 'tools', 'lab', 'motion', 'turn_budget.py')
    if not os.path.exists(tb):
        return None
    r = subprocess.run([PY, '-I', tb, path, '--measure'], capture_output=True, text=True, cwd=REPO)
    return {'rc': r.returncode, 'tail': (r.stdout + r.stderr).strip().splitlines()[-4:]}


def gate(path, work):
    g = stages.gate_play(path, work)
    bb, counts = bb_gate(path, work)
    g['checks']['qc2_bb'] = counts
    g['blocking'] += bb
    g['checks']['turn_budget'] = turn_gate(path)
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('plays', nargs='+')
    ap.add_argument('--work', default='/tmp/lab/lmpair/gates')
    ap.add_argument('--json')
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    res, bad = [], 0
    for p in a.plays:
        g = gate(os.path.abspath(p), a.work)
        res.append(g)
        bad += bool(g['blocking'])
        print(f'== {g["play"]}: {"PASS" if not g["blocking"] else "FAIL"} ({len(g["blocking"])} blocking)')
        for k, v in g['checks'].items():
            print(f'   {k}: {json.dumps(v, default=str)[:160]}')
        for b in g['blocking']:
            print('   BLOCK', b)
        for b in g['advisory']:
            print('   advisory', b)
    if a.json:
        json.dump(res, open(a.json, 'w'), indent=1, default=str)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
