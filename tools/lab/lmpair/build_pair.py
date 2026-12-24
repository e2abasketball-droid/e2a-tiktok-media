#!/usr/bin/env python3
"""THE LAST MAN clean Wrong vs Right pair (Innovation Lab S2 wave 4, lmpair).

    python3 -I tools/lab/lmpair/build_pair.py [--out DIR] [--install] [--json REPORT]

1. gen_lm_pair.py (lab copy of the published lastman/v2/plays_lm2.py, new ids lab-lm-wrong-v4 / lab-lm-right-v4,
   t_go 0.62 = one live dribble, X2 trails 0.95 m so the kick-out lane is open, micro-key drop + feasible re-time)
   -> DIR (default /tmp/lab/lmpair/plays). Published Last Man files and every existing play are never written.
2. gates.py on both plays (structure, human_limits, test-play, ball suite, ball_state V2, lint/feasible, qc2 motion,
   qc2 --bb, turn_budget --measure).
3. prefix proof: engine dumps (60 Hz) of both plays: max player/ball difference up to the FORK mark, first time a player
   differs by > 5 cm.
4. --install: copy both plays to template/tactical/plays/ only if 2+3 pass and the ids are new (or byte-identical).
Exit 0 = pair clean."""
import argparse
import filecmp
import json
import math
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
IDS = ('lab-lm-wrong-v4', 'lab-lm-right-v4')
TOL = 0.05
sys.path.insert(0, HERE)


def dump(path, out, hz=60):
    r = subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', path, out, str(hz)],
                       cwd=TEMPLATE, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-300:])
    return json.load(open(out))['frames']


def prefix_proof(fa, fb, fork, tol=TOL):
    """-> {max_diff_to_fork_m, first_divergence_t, first_divergence_player}"""
    worst, first, who = 0.0, None, None
    for a, b in zip(fa, fb):
        for k, v in a['P'].items():
            d = math.hypot(v[0] - b['P'][k][0], v[1] - b['P'][k][1])
            if a['t'] <= fork + 1e-6:
                worst = max(worst, d)
            if first is None and d > tol:
                first, who = round(a['t'], 3), k
        if a['t'] <= fork + 1e-6:
            worst = max(worst, math.dist(a['B'], b['B']))
    return {'max_diff_to_fork_m': round(worst, 4), 'first_divergence_t': first, 'first_divergence_player': who, 'fork_t': fork}


def generate(out):
    env = dict(os.environ, LMPAIR_OUT=out)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'gen_lm_pair.py')], cwd=TEMPLATE, env=env, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-500:])
    return [os.path.join(out, i + '.json') for i in IDS]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/tmp/lab/lmpair/plays')
    ap.add_argument('--install', action='store_true')
    ap.add_argument('--json')
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    paths = generate(a.out)
    import gates
    os.makedirs(os.path.join(a.out, 'gates'), exist_ok=True)
    G = [gates.gate(p, os.path.join(a.out, 'gates')) for p in paths]
    for g in G:
        print(f'{g["play"]}: {"PASS" if not g["blocking"] else "FAIL"} {g["checks"].get("test_play")} | suite {g["checks"].get("ball_suite")} | '
              f'bs2 {g["checks"].get("ball_state_v2")} | lint {g["checks"].get("lint_play")} | qc2bb {g["checks"].get("qc2_bb")}')
        for b in g['blocking']:
            print('   BLOCK', b)
    fork = json.load(open(paths[0]))['marks']['FORK']
    assert fork == json.load(open(paths[1]))['marks']['FORK']
    fa = dump(paths[0], os.path.join(a.out, 'wrong.d60.json'))
    fb = dump(paths[1], os.path.join(a.out, 'right.d60.json'))
    pp = prefix_proof(fa, fb, fork)
    print('prefix', pp)
    ok = all(not g['blocking'] for g in G) and pp['max_diff_to_fork_m'] < TOL
    rep = {'ok': ok, 'plays': list(IDS), 'gates': G, 'prefix': pp}
    if a.install:
        if not ok:
            print('NOT installed: pair not clean')
        else:
            for p in paths:
                dst = os.path.join(PLAYS, os.path.basename(p))
                if os.path.exists(dst) and not filecmp.cmp(p, dst, shallow=False):
                    raise SystemExit(f'refusing to overwrite a different {dst}')
                shutil.copyfile(p, dst)
            rep['installed'] = [os.path.join(PLAYS, i + '.json') for i in IDS]
            print('installed', rep['installed'])
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1, default=str)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
