#!/usr/bin/env python3
"""Informational second opinion: the Innovation Lab ball-control validator (read-only checkout /home/user/wt/_lab,
tools/e2a_ball_control.py, stricter than test-play: pass orientation / lower body / no-travel on the RENDERED motion)
on every situation play. Not a gate (many flags come from the master plays themselves); each flag is tagged
'master prefix' (event before the pause) or 'after the pause'.
    python3 tools/learn_situations/lab_ball_report.py OUT.md"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sitlib import REPO  # noqa: E402
LAB = '/home/user/wt/_lab/tools/e2a_ball_control.py'


def main(out):
    doc = json.load(open(os.path.join(REPO, 'interactive', 'learn-situations', 'situations.json')))
    tpl = os.path.join(REPO, 'template')
    rows, tot, ok_all = [], 0, 0
    for s in doc['situations']:
        for c in s['choices']:
            pid = c['outcome_play']
            f = os.path.join(tpl, 'tactical', 'plays', pid + '.json')
            dump, js = f'/tmp/labbc_{pid}.dump.json', f'/tmp/labbc_{pid}.json'
            subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', f, dump, '60'], cwd=tpl, capture_output=True)
            subprocess.run([sys.executable, '-I', LAB, '--play', f, '--dump', dump, '--out', '/tmp/labbc.md', '--json', js], capture_output=True)
            res = json.load(open(js))
            kind = (json.load(open(f)).get('learnMeta') or {}).get('kind') or 'authored'
            kind = {'master': 'master play', 'graft': 'master + sibling master'}.get(kind, 'authored branch')
            bad = [r for r in res if not r['ok']]
            tot += 1
            ok_all += not bad
            for r in bad:
                v = r['value']
                t = None
                if isinstance(v, list) and v:
                    x = v[0]
                    t = x.get('t0', x.get('from')) if isinstance(x, dict) else (x[0] if isinstance(x, list) else x)
                where = 'master prefix' if isinstance(t, (int, float)) and t < s['pause_t'] else 'after the pause'
                rows.append(f'| {pid} | {kind} | {r["check"].split(":")[0]} | {where} | `{json.dumps(v)[:150]}` |')
    with open(out, 'w') as fh:
        fh.write(f'# Lab ball-control second opinion (informational)\n\n{ok_all}/{tot} plays 8/8 PASS. Flags:\n\n| play | outcome kind | check | where | value |\n|---|---|---|---|---|\n')
        fh.write('\n'.join(rows) + '\n')
    print(f'{ok_all}/{tot} plays clean; {len(rows)} flags -> {out}')


if __name__ == '__main__':
    main(sys.argv[1])
