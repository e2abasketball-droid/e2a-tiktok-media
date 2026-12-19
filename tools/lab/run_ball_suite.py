#!/usr/bin/env python3
"""E2A INNOVATION LAB - A2 suite runner (2026-12-19).

Runs the base validator (tools/e2a_ball_control.py) + the Lab extension (tools/lab/e2a_ball_rules_ext.py) on
  (a) the deterministic fixtures (tools/lab/ball_fixtures.py): every intentional violation MUST be caught and every other
      covered check MUST pass (a validator that misses a planted error is itself a FAIL), and/or
  (b) real engine dumps of existing plays (--play ids, dumped with scripts/dump-play-frames.mts): baseline report only.

  python3 -I tools/lab/run_ball_suite.py --fixtures /tmp/lab_fx --out /tmp/lab_fx/SUITE.md
  python3 -I tools/lab/run_ball_suite.py --plays spain-a-roll hammer-b-rim --out /tmp/real.md
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
TEMPLATE = os.path.join(os.path.dirname(TOOLS), 'template')
sys.path.insert(0, HERE)
import e2a_ball_rules_ext as ext  # noqa: E402


def key(check):
    return check.split(':')[0].split(' ')[0]


def base_rows(play_path, dump_path):
    with tempfile.TemporaryDirectory() as td:
        j = os.path.join(td, 'r.json')
        subprocess.run([sys.executable, '-I', os.path.join(TOOLS, 'e2a_ball_control.py'), '--play', play_path, '--dump', dump_path,
                        '--out', os.path.join(td, 'r.md'), '--json', j], check=True, capture_output=True)
        return json.load(open(j))


def results(play_path, dump_path):
    res = {}
    for r in base_rows(play_path, dump_path):
        k = key(r['check'])
        res[k] = res.get(k, True) and r['ok']
    for r in ext.run(json.load(open(play_path)), json.load(open(dump_path))):
        if r['ok'] is not None:
            res[r['check']] = r['ok']
    return res


def run_fixtures(fx):
    exp = json.load(open(os.path.join(fx, 'expect.json')))
    lines, total_ok = [], True
    for fid, e in exp.items():
        res = results(os.path.join(fx, f'{fid}.play.json'), os.path.join(fx, f'{fid}.dump.json'))
        must_fail = set(e['must_fail'])
        gaps = set(e.get('known_gap', []))
        missed = sorted(k for k in must_fail if res.get(k, True))
        false_alarm = sorted(k for k, v in res.items() if not v and k not in must_fail)
        gap_txt = [f'{k} (known gap, {"still missed" if res.get(k, True) else "NOW CAUGHT"})' for k in sorted(gaps)]
        ok = not missed and not false_alarm
        total_ok &= ok
        lines.append((fid, ok, e['title'], sorted(must_fail), missed + gap_txt, false_alarm))
    return lines, total_ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fixtures'); ap.add_argument('--plays', nargs='*', default=[]); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    md = ['# E2A Lab A2 - ball/pass/body validation suite', '']
    rc = 0
    if a.fixtures:
        lines, ok = run_fixtures(a.fixtures)
        md += [f"## Fixtures: {sum(l[1] for l in lines)}/{len(lines)} behave as expected", '',
               '| | fixture | planted violation(s) | missed by validators | false alarms |', '|---|---|---|---|---|']
        md += [f"| {'PASS' if l[1] else 'FAIL'} | {l[0]} - {l[2]} | {', '.join(l[3]) or 'none (clean)'} | "
               f"{', '.join(l[4]) or '-'} | {', '.join(l[5]) or '-'} |" for l in lines]
        rc |= 0 if ok else 1
    if a.plays:
        md += ['', '## Real engine dumps (baseline, 60 Hz, scripts/dump-play-frames.mts)', '',
               '| play | failing checks | passing |', '|---|---|---|']
        with tempfile.TemporaryDirectory() as td:
            for pid in a.plays:
                # an id of template/tactical/plays, or a path to any play JSON (e.g. a candidate fix not yet in the library)
                pp = os.path.abspath(pid) if pid.endswith('.json') else os.path.join(TEMPLATE, 'tactical', 'plays', f'{pid}.json')
                pid = os.path.basename(pid)[:-5] if pid.endswith('.json') else pid
                dp = os.path.join(td, f'{pid}.dump.json')
                r = subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', pp, dp, '60'],
                                   cwd=TEMPLATE, capture_output=True, text=True)
                if r.returncode or not os.path.exists(dp):
                    md.append(f"| {pid} | DUMP_FAILED ({(r.stderr.strip().splitlines() or ['?'])[-1][:120]}) | - |")
                    continue
                res = results(pp, dp)
                bad = sorted(k for k, v in res.items() if not v)
                md.append(f"| {pid} | {', '.join(bad) or '-'} | {sum(res.values())}/{len(res)} |")
                rc |= 1 if bad else 0
    open(a.out, 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))
    sys.exit(rc)


if __name__ == '__main__':
    main()
